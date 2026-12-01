# -*- coding: utf-8 -*-
"""修复浅色线描页残留的底部句子文字。
这类页（近白>65%）插画是浅色线条，通用 remove_caption_strip 会误涂插画、
erase_text_strokes 被跳过，导致底部句子残留。
策略：只在底部 0.62H~0.90H 内，检测「大字行」（字符组件 w25-45/h35-60），
按行聚簇后，取文字行 bbox 内浅色像素为中位底框色，涂平行区域（不外扩到插画）。
"""
import os, glob, multiprocessing as mp
import numpy as np
from PIL import Image
from scipy import ndimage
import batch_pages as B

ROOT = B.PDF_ROOT


def erase_bottom_text(a):
    bright = a.mean(axis=2)
    H, W = bright.shape
    dark = bright < 150
    lab, n = ndimage.label(dark)
    comps = []
    y0, y1 = int(H * 0.62), int(H * 0.92)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if sl[0].start < y0 or sl[0].start > y1:
            continue
        if not (8 <= h <= 65 and 3 <= w <= 45):     # 大小写字符全捕获
            continue
        if (lab[sl] == i + 1).sum() < 25:
            continue
        comps.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop,
                      y0 + sl[0].start + h / 2))
    if len(comps) < 3:
        return a, False
    comps.sort(key=lambda c: c[4])
    lines, cur = [], [comps[0]]
    for c in comps[1:]:
        if abs(c[4] - cur[-1][4]) > H * 0.038:
            lines.append(cur)
            cur = [c]
        else:
            cur.append(c)
    lines.append(cur)
    lines = [ln for ln in lines if len(ln) >= 2]
    if not lines:
        return a, False
    # 所有行合并成一个句子框：取统一 bbox 一次涂平，避免单行漏检字母
    all_ty0 = min(min(c[0] for c in ln) for ln in lines)
    all_ty1 = max(max(c[1] for c in ln) for ln in lines)
    all_tx0 = min(min(c[2] for c in ln) for ln in lines)
    all_tx1 = max(max(c[3] for c in ln) for ln in lines)
    if all_tx1 - all_tx0 < W * 0.3:
        return a, False
    box = a[all_ty0:all_ty1, all_tx0:all_tx1]
    bb = bright[all_ty0:all_ty1, all_tx0:all_tx1]
    inner = box[bb >= 200].reshape(-1, 3)
    if inner.shape[0] < 50:
        return a, False
    fill = np.median(inner, axis=0)
    a[max(all_ty0 - 8, 0):min(all_ty1 + 9, H),
      max(int(all_tx0 - W * 0.06), 0):min(int(all_tx1 + W * 0.06), W)] = fill
    return a, True

def process_stem(args):
    folder, stem = args
    d = os.path.join(ROOT, folder, stem)
    changed = []
    for f in sorted(glob.glob(os.path.join(d, f'{stem}_p*.jpg'))):
        im = Image.open(f).convert('RGB')
        a = np.asarray(im).copy()
        bright = a.mean(axis=2)
        if (bright >= 232).mean() < 0.65:      # 非浅色线描页跳过
            continue
        a2, ch = erase_bottom_text(a)
        if ch:
            Image.fromarray(a2).save(f, quality=B.JPEG_Q)
            changed.append(os.path.basename(f))
    return stem, changed


def main():
    jobs = []
    for d in sorted(os.listdir(ROOT)):
        if d.startswith(('00', '01')) or not os.path.isdir(os.path.join(ROOT, d)):
            continue
        for sub in sorted(os.listdir(os.path.join(ROOT, d))):
            if os.path.isdir(os.path.join(ROOT, d, sub)):
                jobs.append((d, sub))
    print(f'扫描 {len(jobs)} 本', flush=True)
    total = 0
    with mp.Pool(4) as pool:
        for stem, changed in pool.imap_unordered(process_stem, jobs):
            if changed:
                total += len(changed)
                print(f'{stem}: 修补 {len(changed)} 页 {changed[:6]}', flush=True)
    print(f'共修补 {total} 页', flush=True)


if __name__ == '__main__':
    main()
