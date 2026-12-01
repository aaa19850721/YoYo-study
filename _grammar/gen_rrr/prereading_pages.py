# -*- coding: utf-8 -*-
"""Pre-Reading 粉色级别书页提取（字母页+场景页）：
- 字母页：底部灰色条 "X is for Y." 整块涂纸色；左下角页码修补
- 场景页：右下角页码修补（横向插值，不伤木纹背景）
- 插画内白气泡文字（如 Grrrr!）：白气泡整块涂平
- 封面保留文字
输出：PDF 同目录同名文件夹 pNN.jpg（PDF 页序号）+ {stem}_cover.jpg
"""
import pymupdf, os, sys, io
import numpy as np
from PIL import Image
from scipy import ndimage

PDF_DIR = r'D:\YoYo\蒙彼利埃小学\英语\红火箭\红火箭原书PDF'
SCALE = 1000 / 437.04
JPEG_Q = 85
FIRST = 3        # 正文从 PDF 第3页(0基)开始
N_PAGES = 15     # 共15页：PDF idx 3~17
BUBBLE_PAGES = set()   # 插画内对话气泡（如 Grrrr!）属插画内容，保留不去除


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


def paper_color(a, bright):
    """纸色 = 全页近白像素中位色"""
    m = bright >= 246
    if m.sum() < 100:
        m = bright >= 242
    return np.median(a[m], axis=0)


def remove_caption_strip(a):
    """去除底部字母句文字（如 "A is for apples." / "strawberries."）。
    句子可能在浅灰条上或直接印在纸面，可能分两行。
    策略：检测底部文字组件→聚行→逐行校验「行上下是浅色纸面」→整行矩形涂纸色。
    处理所有符合条件的行，但跳过插画内文字（其周围是彩色，亮度低）。"""
    bright = a.mean(axis=2)
    H, W = bright.shape
    y0, y1 = int(H * 0.66), int(H * 0.96)
    red = (a[:, :, 0].astype(int) - a[:, :, 2] > 40) & (a[:, :, 0] > 110)
    text = ((bright < 170) | red)[y0:y1]
    lab, n = ndimage.label(text)
    comps = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        area = int((lab[sl] == i + 1).sum())
        if 8 <= h <= H * 0.09 and w <= W * 0.25 and area >= 25:
            comps.append((sl[0].start + y0, sl[0].stop + y0,
                          sl[1].start, sl[1].stop, y0 + sl[0].start + h / 2))
    if not comps:
        return a, False
    # 聚行：按纵向中心，容差 H*2.2%
    comps.sort(key=lambda c: c[4])
    lines, cur = [], [comps[0]]
    for c in comps[1:]:
        if abs(c[4] - cur[-1][4]) > H * 0.022:
            lines.append(cur)
            cur = [c]
        else:
            cur.append(c)
    lines.append(cur)
    changed = False
    for line in lines:
        if len(line) < 3:
            continue
        ty0, ty1 = min(c[0] for c in line), max(c[1] for c in line)
        tx0, tx1 = min(c[2] for c in line), max(c[3] for c in line)
        if tx1 - tx0 < W * 0.25:
            continue
        # 校验：行上下紧邻带是浅色（纸面/灰条），亮度>=195；插画内文字周围是彩色会被排除
        band_h = max(4, int(H * 0.008))
        above = bright[max(ty0 - band_h - 3, 0):max(ty0 - 3, 1), tx0:tx1]
        below = bright[min(ty1 + 3, H - 1):min(ty1 + band_h + 3, H), tx0:tx1]
        if above.size == 0 or below.size == 0:
            continue
        # 上方是天空/插画（暗）也可，只要下方紧邻是浅色底框即可
        if np.median(below) < 195 and np.median(above) < 195:
            continue
        # 填充色 = 文字行 bbox 内「非文字」像素的中位色（即底框本身颜色）
        # 不能用行下方窄带：可能越过底框取到草地/插画色，造成割裂
        box = a[max(ty0, 0):min(ty1 + 1, H), max(tx0, 0):min(tx1 + 1, W)]
        bb = bright[max(ty0, 0):min(ty1 + 1, H), max(tx0, 0):min(tx1 + 1, W)]
        inner = box[bb >= 200].reshape(-1, 3)
        if inner.shape[0] < 50:
            sy0, sy1 = min(ty1 + 6, H - 1), min(ty1 + 18, H)
            inner = a[sy0:sy1, tx0:tx1].reshape(-1, 3)
        fill = np.median(inner, axis=0)
        # 以文字行中心为种子，扩散「接近底框色」的连通域（覆盖圆角底框）
        tyc = (ty0 + ty1) // 2
        zone = np.zeros((H, W), bool)
        ly0, ly1 = max(ty0 - int(H * 0.05), 0), min(ty1 + int(H * 0.05), H)
        lx0, lx1 = max(tx0 - int(W * 0.06), 0), min(tx1 + int(W * 0.06), W)
        frame_lo = np.percentile(bright[ly0:ly1, lx0:lx1], 60)
        zone[ly0:ly1, lx0:lx1] = bright[ly0:ly1, lx0:lx1] >= frame_lo
        lab2, _ = ndimage.label(zone)
        seed = lab2[tyc, max(tx0 - 2, 0)]
        if seed:
            region = lab2 == seed
            # 种子块总面积限制，防止扩散到整页插画
            if region.sum() < H * W * 0.12:
                # 把与种子同色、位于文字行所在的「同一水平带」的其它块也涂掉
                #（底框可能被文字笔画切成多块）
                band = np.zeros((H, W), bool)
                band[max(ty0 - 3, 0):min(ty1 + 4, H), max(tx0 - 3, 0):min(tx1 + 4, W)] = True
                a[region | (zone & band)] = fill
        # 兜底：整行 bbox 用底框色涂平
        a[max(ty0 - 3, 0):min(ty1 + 4, H), max(tx0 - 3, 0):min(tx1 + 4, W)] = fill
        changed = True
    return a, changed


def remove_page_number(a):
    """去除底部页码：识别「底部 + 左右角落 + 细长小暗组件（数字笔画）」。
    页码特征：宽 4~35px、高 10~30px、位于 0.90H 以下、贴左右边距；
    插画里的碎组件多为宽扁（宽>40 或高<10）或不在角落，不会误伤。"""
    bright = a.mean(axis=2)
    H, W = bright.shape
    dark = bright < 190
    lab, n = ndimage.label(dark)
    boxes = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if not (10 <= h <= 32 and 3 <= w <= 35):
            continue
        if sl[0].start < H * 0.90:          # 只查页面底部
            continue
        x0, x1 = sl[1].start, sl[1].stop
        if not (x0 < W * 0.10 or x1 > W * 0.90):   # 只查贴边角落
            continue
        boxes.append((sl[0].start, sl[0].stop, x0, x1))
    if not boxes:
        return a, False
    white_mask = bright >= 246
    if white_mask.sum() < 200:
        white_mask = bright >= 242
    fill = np.median(a[white_mask], axis=0)
    for y0, y1, x0, x1 in boxes:
        a[max(y0 - 3, 0):min(y1 + 4, H), max(x0 - 3, 0):min(x1 + 4, W)] = fill
    return a, True


def remove_speech_bubble(a):
    """插画内白气泡（含对话文字）整块涂平。严格守卫防误伤。"""
    bright = a.mean(axis=2)
    white = bright >= 218
    lab, n = ndimage.label(white)
    best = None
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if w < a.shape[1] * 0.2 or h < a.shape[0] * 0.08:
            continue
        if sl[0].start > a.shape[0] * 0.45:   # 只查上半页的对话气泡
            continue
        comp = lab[sl] == i + 1            # 只对候选做局部运算
        filled = ndimage.binary_fill_holes(comp)
        holes = filled & ~comp
        if holes.sum() < 200 or holes.sum() > comp.sum() * 0.5:
            continue
        if comp.sum() / (h * w) < 0.50:
            continue
        if bright[sl][comp].std() > 8:
            continue
        if best is None or comp.sum() > best[0]:
            full_f = np.zeros_like(white)
            full_f[sl] = filled
            best = (comp.sum(), full_f)
    if best is None:
        return a, False
    _, filled = best
    fill = np.median(a[filled], axis=0)
    a[filled] = fill
    return a, True


def process_pdf(folder, fname):
    path = os.path.join(PDF_DIR, folder, fname)
    stem = os.path.splitext(fname)[0]
    outdir = os.path.join(PDF_DIR, folder, stem)
    os.makedirs(outdir, exist_ok=True)
    doc = pymupdf.open(path)
    # 封面（保留文字）
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE))
    Image.open(__import__('io').BytesIO(pix.tobytes('png'))).convert('RGB') \
        .save(os.path.join(outdir, f'{stem}_cover.jpg'), quality=JPEG_Q)
    for pg in range(FIRST, FIRST + N_PAGES):
        pix = doc[pg].get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE))
        a = np.asarray(Image.open(__import__('io').BytesIO(
            pix.tobytes('png'))).convert('RGB')).copy()
        a, has_strip = remove_caption_strip(a)
        if pg in BUBBLE_PAGES:          # 只对明确含气泡的页清理，白纸页不能走气泡逻辑
            a, _ = remove_speech_bubble(a)
        a, _ = remove_page_number(a)
        # 命名：{PDF文件名}_p{书页码}.jpg，正文页码 = PDF 页索引 - 1（idx3 → 书页2）
        Image.fromarray(a).save(os.path.join(outdir, f'{stem}_p{pg - 1:02d}.jpg'), quality=JPEG_Q)
        print(f'{stem}_p{pg - 1:02d}.jpg strip={has_strip}')
    doc.close()
    print('输出目录:', outdir)


if __name__ == '__main__':
    import glob
    FOLDER = '01 Pre-Reading 虚构（粉色）'
    # 命令行指定书名则只处理这些，否则处理全部（跳过已有输出文件夹的）
    if len(sys.argv) > 1:
        books = sys.argv[1:]
    else:
        books = [os.path.basename(p) for p in glob.glob(os.path.join(PDF_DIR, FOLDER, '*.pdf'))]
    for fname in books:
        if not fname.endswith('.pdf'):
            fname += '.pdf'
        stem = os.path.splitext(fname)[0]
        outdir = os.path.join(PDF_DIR, FOLDER, stem)
        if os.path.exists(os.path.join(outdir, f'{stem}_p02.jpg')):
            print('跳过已处理:', fname)
            continue
        print(f'\n===== 处理 {fname} =====')
        process_pdf(FOLDER, fname)
