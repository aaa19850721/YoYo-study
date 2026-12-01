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
    """字母页底部灰条整块涂纸色。
    以底部句子文字（黑+红笔画）为锚点聚行，多候选行逐一校验；
    纸面纯白无灰条时退化为仅修补文字笔画。"""
    bright = a.mean(axis=2)
    H, W = bright.shape
    paper = np.median(bright[bright >= 246]) if (bright >= 246).sum() > 100 \
        else np.median(bright[bright >= 242])
    y0, y1 = int(H * 0.68), int(H * 0.92)
    red = (a[:, :, 0].astype(int) - a[:, :, 2] > 40) & (a[:, :, 0] > 110)
    text = ((bright < 170) | red)[y0:y1]
    lab, n = ndimage.label(text)
    comps = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        area = int((lab[sl] == i + 1).sum())
        if 8 <= h <= H * 0.09 and area >= 25:
            comps.append((sl[0].start + y0, sl[0].stop + y0,
                          sl[1].start, sl[1].stop, y0 + sl[0].start + h / 2))
    if not comps:
        return a, False
    # 聚行
    comps.sort(key=lambda c: c[4])
    lines, cur = [], [comps[0]]
    for c in comps[1:]:
        if abs(c[4] - cur[-1][4]) > H * 0.02:
            lines.append(cur)
            cur = [c]
        else:
            cur.append(c)
    lines.append(cur)
    for line in lines:
        if len(line) < 3:
            continue
        ty0, ty1 = min(c[0] for c in line), max(c[1] for c in line)
        tx0, tx1 = min(c[2] for c in line), max(c[3] for c in line)
        if tx1 - tx0 < W * 0.28:
            continue
        # 校验：文字行两侧 + 紧贴上沿是均匀的灰条色或纯纸色
        #（环不取下方大范围，避免被上方插画污染）
        pad = int(H * 0.02)
        ring = np.zeros((H, W), bool)
        ring[ty0:ty1, max(tx0 - pad, 0):max(tx0 - 3, 1)] = True      # 左侧
        ring[ty0:ty1, min(tx1 + 3, W - 1):min(tx1 + pad, W)] = True  # 右侧
        ring[max(ty0 - 6, 0):max(ty0 - 2, 1), tx0:tx1] = True        # 上沿
        rb = bright[ring]
        if not len(rb):
            continue
        rmed, rstd = np.median(rb), rb.std()
        stroke = np.zeros((H, W), bool)
        for c in line:
            if c[0] >= ty0 - H * 0.02 and c[3] <= tx1 + W * 0.05:
                stroke[max(c[0] - 3, 0):c[1] + 3, max(c[2] - 3, 0):c[3] + 3] = True
        if rmed >= paper - 4.5 and rstd <= 12:
            # 无灰条或极淡灰条（纸面近纯白）：仅修补文字笔画
            m = (bright < 190) & stroke
            if m.sum() < 120:
                continue
            m = ndimage.binary_dilation(m, iterations=2)
            return inpaint_mask(a, m), True
        if paper - 16 <= rmed <= paper - 2.5 and rstd <= 7:
            # 灰条：按条色连通域扩散 + 填平文字孔洞（纵向扫描会冲进彩图，不可用）
            sy0, sy1 = max(ty0 - int(H * 0.06), 0), min(ty1 + int(H * 0.06), H)
            sx0, sx1 = max(tx0 - int(W * 0.08), 0), min(tx1 + int(W * 0.08), W)
            zone = (bright < paper - 2) & (np.abs(bright - rmed) <= 12)
            local = np.zeros((H, W), bool)
            local[sy0:sy1, sx0:sx1] = zone[sy0:sy1, sx0:sx1]
            lab2, n2 = ndimage.label(local)
            tyc = (ty0 + ty1) // 2
            seed = lab2[tyc, max(tx0 - pad // 2, 0)]
            if seed == 0:
                continue
            comp2 = lab2 == seed
            filled = ndimage.binary_fill_holes(comp2)
            ys, xs = np.where(filled)
            if xs.max() - xs.min() < W * 0.35 or ys.max() - ys.min() < H * 0.03:
                continue
            a[filled] = paper_color(a, bright)
            return a, True
    return a, False


def remove_page_number(a):
    """修补角落页码：底部左右角窗口内，比行中值背景暗 30+ 的像素横向插值。
    对白纸面和木纹/插画底都适用。"""
    bright = a.mean(axis=2)
    H, W = bright.shape
    total = 0
    y0, y1 = int(H * 0.905), int(H * 0.995)
    for x0, x1 in [(int(W * 0.02), int(W * 0.14)), (int(W * 0.86), int(W * 0.99))]:
        win = bright[y0:y1, x0:x1]
        bg = np.median(win, axis=1, keepdims=True)
        m = win < bg - 30
        if m.sum() < 15:
            continue
        full = np.zeros_like(bright, bool)
        full[y0:y1, x0:x1] = m
        full = ndimage.binary_dilation(full, iterations=2)
        a = inpaint_mask(a, full)
        total += 1
    return a, total > 0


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
    process_pdf('01 Pre-Reading 虚构（粉色）', '1_Pre-Reading_1_Dress-up Day.pdf')
