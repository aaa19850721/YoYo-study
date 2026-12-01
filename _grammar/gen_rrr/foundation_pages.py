# -*- coding: utf-8 -*-
"""Foundation 26字母书 正文图片提取 v2
结构（31本全部12页）：0封面 1版权页 2-9正文(大字母+照片+底部单词) 10儿歌页 11笔画封底
v2：改用长游程检测定位照片矩形——照片黑色边框的上/下边是全页唯一
横向连续暗色游程>55%页宽的行，左/右边是纵向游程>40%页高的列。
大字母与单词的笔画游程都很短，即使与边框连通也不影响定位。
输出：PDF同目录下同名文件夹/pNN.jpg
"""
import io, os, glob
import pymupdf
import numpy as np
from PIL import Image

SRC = r'D:\YoYo\蒙彼利埃小学\英语\红火箭\红火箭原书PDF\00 Fundation 26字母'
TARGET_W = 1000
SKIP = {'ae'}            # ae.pdf 是系列介绍手册，无字母正文照片页

def run_bounds(col):
    """一列 bool 的最长连续 True 段的 (start, end)，无则 (None, None)"""
    x = np.concatenate(([0], col.astype(np.int8), [0]))
    d = np.diff(x)
    starts = np.where(d == 1)[0]
    ends = np.where(d == -1)[0]
    if len(starts) == 0:
        return None, None
    k = int(np.argmax(ends - starts))
    return int(starts[k]), int(ends[k] - 1)

def photo_rect(a):
    """v4：左右边框竖线的连续暗游程直接给出照片上下边界。
    过滤页边扫描阴影（游程贯穿整页，start≈0 或 end≈页底），
    修复 z/p06、n/p07 把底部单词一起裁进来的漏洞。"""
    bright = a.mean(axis=2)
    bg = np.median(np.concatenate([bright[:30].ravel(), bright[-30:].ravel()]))
    dark = bright < (bg - 7)                 # 自适应阈值（淡扫描边框也能捕获）
    H, W = dark.shape
    cand = []
    for x in range(W):
        s, e = run_bounds(dark[:, x])
        if s is None:
            continue
        # 照片边框竖线：起点在照片顶(0.04-0.35H)、终点在照片底(<0.92H)、足够长
        if 0.04 * H < s < 0.35 * H and e < 0.92 * H and (e - s) > 0.45 * H:
            cand.append((x, s, e))
    if not cand:
        return None
    xs = [c[0] for c in cand]
    x0, x1 = min(xs), max(xs)
    if x1 - x0 < 0.4 * W:
        return None
    y0 = int(np.median([c[1] for c in cand]))
    y1 = int(np.median([c[2] for c in cand]))
    if (y1 - y0) < 0.3 * H:
        return None
    return y0, y1, x0, x1

def main():
    pdfs = sorted(glob.glob(os.path.join(SRC, '*.pdf')))
    print(f'共 {len(pdfs)} 本')
    warn = []
    for pdf in pdfs:
        stem = os.path.splitext(os.path.basename(pdf))[0]
        if stem in SKIP:
            print(f'{stem:6s} -> 跳过（介绍手册）')
            continue
        outdir = os.path.join(SRC, stem)
        os.makedirs(outdir, exist_ok=True)
        doc = pymupdf.open(pdf)
        W = doc[0].rect.width
        scale = TARGET_W / W
        # 封面（第0页）→ 同名文件夹/{stem}_cover.jpg
        pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(scale, scale))
        Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB').save(
            os.path.join(outdir, f'{stem}_cover.jpg'), quality=90)
        cnt = 0
        for pg in range(2, len(doc) - 2):        # 跳过封面/版权页与儿歌/封底
            pix = doc[pg].get_pixmap(matrix=pymupdf.Matrix(scale, scale))
            im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
            a = np.asarray(im)
            H, Wd = a.shape[:2]
            # 满版照片页优先判断（背景非白）：整页即照片，无文字可去
            bgv = np.median(np.concatenate([a[:30].mean(axis=(1, 2)), a[-30:].mean(axis=(1, 2))]))
            if bgv < 220:
                im.save(os.path.join(outdir, f'{stem}_p{pg:02d}.jpg'), quality=90)
                cnt += 1
                continue
            r = photo_rect(a)
            if r is None:
                warn.append(f'{stem} p{pg}: 未找到边框且非满版照片')
                continue
            y0, y1, x0, x1 = r
            crop = im.crop((max(x0 - 2, 0), max(y0 - 2, 0), min(x1 + 3, Wd), min(y1 + 3, H)))
            crop.save(os.path.join(outdir, f'{stem}_p{pg:02d}.jpg'), quality=90)
            cnt += 1
        doc.close()
        print(f'{stem:6s} -> {cnt} 张')
    if warn:
        print('\n== 警告 ==')
        for w in warn:
            print(' ', w)

if __name__ == '__main__':
    main()
