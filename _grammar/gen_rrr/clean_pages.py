# -*- coding: utf-8 -*-
"""渲染 238/239/240 的书页图片：正文页文字气泡涂白 + 封面页保留文字"""
import base64, io, json, re, pymupdf
import numpy as np
from PIL import Image
from scipy import ndimage

PDF_DIR = r'D:\YoYo\蒙彼利埃小学\英语\红火箭\红火箭原书PDF\10 Early 3 非虚构（蓝色）'
BOOKS = {
    238: '238_Early 3_46_Look in the Mirror.pdf',
    239: '239_Early 3_47_Ringing Bells.pdf',
    240: '240_Early 3_48_Water from Rain.pdf',
}
SCALE = 1000 / 437.04          # 与 235 相同：页宽 437 -> 1000px
FIRST = 3                       # 正文从 PDF 第3页(0基)开始，共15页
N_PAGES = 15
WHITE_TH = 232                  # 近白阈值
MIN_BUBBLE = 2000               # 气泡最小面积(px)，兼顾右上角关键词小气泡
JPEG_Q = 82


def clean_bubble_text(img: Image.Image):
    """把白色文字气泡整体涂成纸色（与235一致的平整白块），保留照片细节。
    返回 (img, zone)：zone 为本次涂白区域的掩膜，供边缘残留清理用"""
    a = np.asarray(img.convert('RGB')).copy()
    bright = a.mean(axis=2)
    white = bright >= WHITE_TH
    lab, n = ndimage.label(white)
    zone = np.zeros_like(white)
    if n == 0:
        return img, zone
    sizes = ndimage.sum(white, lab, range(1, n + 1))
    changed = 0
    for i in np.argsort(sizes)[::-1]:
        if sizes[i] < MIN_BUBBLE:
            break                      # 后面的更小，直接停
        comp = lab == int(i) + 1
        filled = ndimage.binary_fill_holes(comp)
        holes = filled & ~comp
        if holes.sum() < 30:           # 没有被围住的文字
            continue
        ys, xs = np.where(comp)
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        # 守卫0：整页近白纸面（占比>60%）不是气泡页，跳过——虚构类书页
        # 纸面占80%+，若不跳过会把整页插画涂光
        if white.mean() > 0.60:
            continue
        # 守卫1：气泡是紧凑的圆角矩形（填充率高）；雪地/云等不规则白色区域跳过
        # 守卫1b：只擦句子大气泡（宽≥220）；右上角关键词小标签按235惯例保留
        if comp.sum() / (h * w) < 0.65 or h < 60 or w < 220:
            continue
        # 守卫1c：气泡面积不得超过页面 30%（照片里的小气泡），防止整页纸面被涂
        if comp.sum() > a.shape[0] * a.shape[1] * 0.30:
            continue
        # 守卫2：纸色均匀（标准差小）；照片白噪声大则跳过
        std = bright[comp].std()
        if std > 9:
            continue
        # 守卫3：孔洞为细笔画文字（占比 < 55%；文字密集的气泡可达40%+）
        if holes.sum() > comp.sum() * 0.55:
            continue
        # 整块气泡内部（含文字）涂成纸张中位色，避免浮雕残影
        fill = np.median(a[comp], axis=0)
        a[filled] = fill
        zone |= filled
        changed += int(filled.sum())
    return Image.fromarray(a), zone


def find_label_pills(a: np.ndarray, bright: np.ndarray) -> np.ndarray:
    """检测右上角关键词小胶囊(白底+暗字)，返回保护掩膜(按235惯例保留标签)"""
    white = bright >= WHITE_TH
    lab, n = ndimage.label(white)
    protect = np.zeros_like(white)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        # 胶囊尺寸：高30-90、宽60-210（句子气泡更宽更高，不会被误判）
        if not (30 <= h <= 90 and 60 <= w <= 210):
            continue
        comp = lab[sl] == i + 1
        if comp.sum() / (h * w) < 0.30:
            continue
        if bright[sl][comp].std() > 8:
            continue
        filled = ndimage.binary_fill_holes(comp)
        protect[sl] |= filled
    return ndimage.binary_dilation(protect, iterations=6)


def inpaint_mask(a: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """逐行线性插值修补：横跨笔画两端取真实背景色，快且无浮雕残影"""
    out = a.copy()
    H, W = mask.shape
    for y in range(H):
        xs = np.where(mask[y])[0]
        if len(xs) == 0:
            continue
        splits = np.where(np.diff(xs) > 1)[0]
        for r in np.split(xs, splits + 1):
            x0, x1 = r[0], r[-1]
            left, right = max(x0 - 1, 0), min(x1 + 1, W - 1)
            if left == right:
                continue
            t = np.linspace(0.0, 1.0, right - left + 1)[:, None]
            seg = out[y, left, :][None, :] * (1 - t) + out[y, right, :][None, :] * t
            out[y, left:right + 1, :] = seg.astype(np.uint8)
    return out


def erase_text_strokes(img: Image.Image, zone: np.ndarray = None,
                       extra_protect: np.ndarray = None) -> Image.Image:
    """第二道工序：擦掉直接印在照片/纸面上的文字（无独立白气泡包裹）。
    检测字符大小的暗色笔画并按行聚类，用中值滤波(周边真实背景色)修补"""
    a = np.asarray(img.convert('RGB')).copy()
    bright = a.mean(axis=2)
    protect = find_label_pills(a, bright)
    if extra_protect is not None:
        protect |= extra_protect
    dark = bright < 135
    dark &= ~protect                       # 标签里的字不擦
    lab, n = ndimage.label(dark)
    if n == 0:
        return img
    cand = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if not (12 <= h <= 115 and 3 <= w <= 85):   # 放宽：捕获 tell/W 等大字
            continue
        area = int((lab[sl] == i + 1).sum())
        if area < 30:
            continue
        cand.append((i + 1, sl[0].start + h / 2, sl[1].start, sl[1].stop, h, w))
    # 按纵向位置聚类成文字行
    cand.sort(key=lambda t: t[1])
    lines, cur = [], []
    for c in cand:
        if cur and abs(c[1] - sum(x[1] for x in cur) / len(cur)) > 30:
            lines.append(cur)
            cur = []
        cur.append(c)
    if cur:
        lines.append(cur)
    mask = np.zeros_like(dark)
    for ln in lines:
        if len(ln) < 3:
            continue
        x0, x1 = min(x[2] for x in ln), max(x[3] for x in ln)
        if x1 - x0 < 90:
            continue
        y0 = sum(x[1] for x in ln) / len(ln)
        hh = max(x[4] for x in ln)
        # 行内所有字符级组件(含 i 点/句号等小件)全部纳入
        for c in cand:
            if abs(c[1] - y0) < 28 and c[2] >= x0 - 60 and c[3] <= x1 + 60 \
                    and c[4] <= hh + 25 and c[5] <= 90:
                mask[lab == c[0]] = True
    if mask.sum() < 120:
        return img
    mask = ndimage.binary_dilation(mask, iterations=3)
    a = inpaint_mask(a, mask)
    # 第三道：气泡边缘残留（贴着涂白区边缘的字符，如贴边的 W/tell、漏网小点）
    if zone is not None and zone.any():
        near = ndimage.binary_dilation(zone, iterations=30) & ~zone
        near &= ~protect
        dark2 = (bright < 195) & near
        lab2, n2 = ndimage.label(dark2)
        mask2 = np.zeros_like(dark2)
        for i, sl in enumerate(ndimage.find_objects(lab2)):
            if sl is None:
                continue
            h = sl[0].stop - sl[0].start
            w = sl[1].stop - sl[1].start
            if not (6 <= h <= 130 and 3 <= w <= 95):
                continue
            if int((lab2[sl] == i + 1).sum()) < 15:
                continue
            comp2 = lab2[sl] == i + 1
            # 环绕检查：若组件嵌在深色背景里(如猫毛/深色物体)则不动，避免误伤照片
            ring = ndimage.binary_dilation(comp2, iterations=6) & ~comp2
            if ring.any() and np.median(bright[sl][ring]) < 150:
                continue
            mask2[sl] |= comp2
        if mask2.sum() >= 40:
            mask2 = ndimage.binary_dilation(mask2, iterations=3)
            a = inpaint_mask(a, mask2)
    return Image.fromarray(a)


def render_page(doc, pg):
    pix = doc[pg].get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE))
    return Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')


if __name__ == '__main__':
    for num, fname in BOOKS.items():
        doc = pymupdf.open(f'{PDF_DIR}\\{fname}')
        imgs = []
        # 封面(PDF第0页，保留文字)
        cover = render_page(doc, 0)
        cover.save(f'cover_{num}.jpg', quality=JPEG_Q)
        # 正文页(涂白文字)
        for pg in range(FIRST, FIRST + N_PAGES):
            im = render_page(doc, pg)
            im, zone = clean_bubble_text(im)
            im = erase_text_strokes(im, zone)
            buf = io.BytesIO()
            im.save(buf, 'JPEG', quality=JPEG_Q)
            imgs.append('data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode())
        doc.close()
        # 写回 new_{num}.json 的 PAGE_IMGS
        jpath = f'new_{num}.json'
        d = json.load(open(jpath, encoding='utf-8'))
        d['PAGE_IMGS'] = json.dumps(imgs, ensure_ascii=False)
        json.dump(d, open(jpath, 'w', encoding='utf-8'), ensure_ascii=False)
        print(num, '正文图', len(imgs), '张已涂白, 封面 cover_%d.jpg' % num,
              '单图约%dKB' % (len(imgs[0]) // 1024))
