# -*- coding: utf-8 -*-
"""红火箭 02~12 目录批量书页提取（264 本 PDF）：
- 正文页 PDF idx 3~17（书页 02~16），封面 PDF idx 0
- 去除：①底部纸面句子 ②照片/插画上的大白色句子气泡 ③页码
- 保留：插画内小对话气泡（Grrrr!/Hurray! 等）、右上角关键词小标签
- 输出：PDF 同目录同名文件夹 {stem}_p02~p16.jpg + {stem}_cover.jpg
用法：python batch_pages.py [目录关键词 ...]   不带参数=处理全部（跳过已有输出）
"""
import pymupdf, os, sys, io, glob
import numpy as np
from PIL import Image
from scipy import ndimage
import clean_pages as CP
import prereading_pages as PP

PDF_ROOT = r'D:\YoYo\蒙彼利埃小学\英语\红火箭\红火箭原书PDF'
SCALE = 1000 / 437.04
JPEG_Q = 85
FIRST, N_PAGES = 3, 15


def protect_small_bubbles(a, bright):
    """检测插画内小白色对话气泡（宽50-230、高28-100），返回保护掩膜。
    大句子气泡（宽>=220 且高>=60）由 clean_bubble_text 专门清除，
    这里保护的是拟声词等小气泡，避免 erase_text_strokes 擦掉其中的字。"""
    white = bright >= 218
    lab, n = ndimage.label(white)
    protect = np.zeros_like(white)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if not (28 <= h <= 105 and 50 <= w <= 235):
            continue
        comp = lab[sl] == i + 1
        if comp.sum() / (h * w) < 0.35:
            continue
        if bright[sl][comp].std() > 10:
            continue
        filled = ndimage.binary_fill_holes(comp)
        if (filled & ~comp).sum() < 20:      # 没有文字孔洞
            continue
        protect[sl] |= filled
    return ndimage.binary_dilation(protect, iterations=4)


def remove_page_number(a):
    """去除页码：底部 0.86H 以下的细长小组件（宽3-40/高8-34），
    支持红色页码（red channel 差）与深色页码；周围环中值浅色守卫防误伤插画。"""
    bright = a.mean(axis=2)
    H, W = bright.shape
    red = (a[:, :, 0].astype(int) - a[:, :, 2].astype(int) > 40) & (a[:, :, 0] > 90)
    cand = (bright < 200) | red
    lab, n = ndimage.label(cand)
    boxes = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if not (8 <= h <= 36 and 3 <= w <= 42) or sl[0].start < H * 0.80:
            continue
        # 页码贴左右边（15% 以内），不取页面中间的插画元素
        if not (sl[1].start < W * 0.15 or sl[1].stop > W * 0.85):
            continue
        comp = lab[sl] == i + 1
        ring = ndimage.binary_dilation(comp, iterations=8) & ~comp
        if ring.any() and np.median(bright[sl][ring]) < 185:
            continue                      # 嵌在插画暗区里，跳过
        # 填充色取组件周围环的局部背景色（草地/纸面各取各的，避免白方块）
        if ring.any():
            fill = np.median(a[sl][ring], axis=0)
        else:
            fill = np.median(a[max(sl[0].start-8, 0):min(sl[0].stop+8, H),
                               max(sl[1].start-8, 0):min(sl[1].stop+8, W)], axis=(0, 1))
        boxes.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop, fill))
    if not boxes:
        return a, False
    for y0, y1, x0, x1, fill in boxes:
        a[max(y0 - 2, 0):min(y1 + 3, H), max(x0 - 2, 0):min(x1 + 3, W)] = fill
    return a, True


def clean_page(a):
    """依次：底部句子 → 大白色句子气泡 → 残留笔画（保护小气泡）→ 页码"""
    orig = a.copy()
    std0 = a.mean(axis=2).std()
    a, strip = PP.remove_caption_strip(a)
    # 浅色纸面页守卫：若去句子后对比度骤降 >40%，说明底框扩散误涂了插画，
    # 回退原图、只靠后续 erase_text_strokes 修补文字笔画
    if std0 > 25 and a.mean(axis=2).std() < std0 * 0.6:
        a = orig
        strip = False
    im, zone = CP.clean_bubble_text(Image.fromarray(a))
    a = np.asarray(im).copy()
    bright = a.mean(axis=2)
    extra = protect_small_bubbles(a, bright)
    # 笔画修补守卫：浅色线描插画页（近白>65% 且对比度中等）里，插画线条会被
    # 误聚类成文字行大面积插值。这类页只靠 remove_caption_strip 处理底部句子。
    if not (bright >= 232).mean() > 0.65:
        im = CP.erase_text_strokes(Image.fromarray(a), zone, extra)
        a = np.asarray(im).copy()
    a, pageno = remove_page_number(a)
    return a, strip, pageno


def process_pdf(folder, fname):
    path = os.path.join(PDF_ROOT, folder, fname)
    stem = os.path.splitext(fname)[0]
    outdir = os.path.join(PDF_ROOT, folder, stem)
    os.makedirs(outdir, exist_ok=True)
    doc = pymupdf.open(path)
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE))
    Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB') \
        .save(os.path.join(outdir, f'{stem}_cover.jpg'), quality=JPEG_Q)
    stats = []
    for pg in range(FIRST, FIRST + N_PAGES):
        pix = doc[pg].get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE))
        a = np.asarray(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).copy()
        a, strip, pageno = clean_page(a)
        Image.fromarray(a).save(os.path.join(outdir, f'{stem}_p{pg - 1:02d}.jpg'), quality=JPEG_Q)
        stats.append((strip, pageno))
    doc.close()
    print(f'  输出 {stem}: 正文{N_PAGES} strip={sum(s for s, _ in stats)} '
          f'页码={sum(p for _, p in stats)}', flush=True)


def main():
    folders = [d for d in sorted(os.listdir(PDF_ROOT))
               if os.path.isdir(os.path.join(PDF_ROOT, d))
               and not d.startswith(('00', '01'))]
    keys = sys.argv[1:]
    only_books = {k if k.endswith('.pdf') else k + '.pdf' for k in keys if k.endswith('.pdf')}
    if keys and not only_books:
        folders = [d for d in folders if any(k in d for k in keys)]
    total = 0
    for folder in folders:
        books = sorted(glob.glob(os.path.join(PDF_ROOT, folder, '*.pdf')))
        if only_books:
            books = [p for p in books if os.path.basename(p) in only_books]
        if not books:
            continue
        print(f'\n===== {folder} =====', flush=True)
        for path in books:
            fname = os.path.basename(path)
            stem = os.path.splitext(fname)[0]
            outdir = os.path.join(PDF_ROOT, folder, stem)
            if os.path.exists(os.path.join(outdir, f'{stem}_p02.jpg')):
                print('  跳过已处理:', fname, flush=True)
                continue
            process_pdf(folder, fname)
            total += 1
    print(f'\n本次处理 {total} 本', flush=True)


if __name__ == '__main__':
    main()
