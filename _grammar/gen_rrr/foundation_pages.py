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

def longest_run(row):
    """一行/列 bool 数组的最长连续 True 长度"""
    x = np.concatenate(([0], row.astype(np.int8), [0]))
    d = np.diff(x)
    starts = np.where(d == 1)[0]
    ends = np.where(d == -1)[0]
    if len(starts) == 0:
        return 0
    return int((ends - starts).max())

def photo_rect(a):
    """v3：自适应阈值 + 列游程定左右边 + 行暗占比定上下边"""
    bright = a.mean(axis=2)
    bg = np.median(np.concatenate([bright[:30].ravel(), bright[-30:].ravel()]))
    dark = bright < (bg - 7)                 # 自适应阈值（扫描淡的边框也能捕获）
    H, W = dark.shape
    cols = np.fromiter((longest_run(dark[:, x]) for x in range(W)), dtype=int, count=W)
    cv = np.where(cols > 0.40 * H)[0]        # 左右边框：纵向长游程
    if len(cv) == 0:
        return None
    x0, x1 = int(cv.min()), int(cv.max())
    strip = dark[:, x0:x1 + 1]
    frac = strip.mean(axis=1)                # 每行在照片条带内的暗像素占比
    hit = np.where(frac > 0.75)[0]           # 上下边框行：占比高（接近整行暗线）
    if len(hit) == 0:
        return None
    y0, y1 = int(hit.min()), int(hit.max())
    if (y1 - y0) < 0.3 * H or (x1 - x0) < 0.4 * W:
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
            r = photo_rect(a)
            if r is None:
                # 兜底：满版照片页（背景非白、无文字）整页保存
                bgv = np.median(np.concatenate([a[:30].mean(axis=(1, 2)), a[-30:].mean(axis=(1, 2))]))
                if bgv < 220:
                    im.save(os.path.join(outdir, f'p{pg:02d}.jpg'), quality=90)
                    cnt += 1
                else:
                    warn.append(f'{stem} p{pg}: 未找到边框且非满版照片')
                continue
            y0, y1, x0, x1 = r
            crop = im.crop((max(x0 - 2, 0), max(y0 - 2, 0), min(x1 + 3, Wd), min(y1 + 3, H)))
            crop.save(os.path.join(outdir, f'p{pg:02d}.jpg'), quality=90)
            cnt += 1
        doc.close()
        print(f'{stem:6s} -> {cnt} 张')
    if warn:
        print('\n== 警告 ==')
        for w in warn:
            print(' ', w)

if __name__ == '__main__':
    main()
