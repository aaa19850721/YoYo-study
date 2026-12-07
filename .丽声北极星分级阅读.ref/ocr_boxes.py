# -*- coding: utf-8 -*-
"""带坐标OCR: 对每本书正文页逐页OCR, 保存每个文本框的归一化坐标。"""
import json, glob, os, sys
from PIL import Image
import numpy as np
from rapidocr_onnxruntime import RapidOCR

ROOT = r"D:\YoYo\蒙彼利埃小学\英语\Polaris_Graded"
BASE = os.path.dirname(__file__)
OUT = os.path.join(BASE, 'graded_boxes.json')
inv = {b['bookdir']: b for b in json.load(open(os.path.join(BASE, 'inventory.json'), encoding='utf-8'))}
bp = json.load(open(os.path.join(BASE, 'body_pages.json'), encoding='utf-8'))
br = json.load(open(os.path.join(BASE, 'body_range.json'), encoding='utf-8'))
ocr = RapidOCR()

# 支持断点: 已有结果先载入
result = {}
if os.path.exists(OUT):
    result = json.load(open(OUT, encoding='utf-8'))

books = list(br.keys())
only = sys.argv[1] if len(sys.argv) > 1 else None
for bi, book in enumerate(books):
    if only and only not in book:
        continue
    if book in result and not only:
        continue
    if book not in inv or book not in bp:
        continue
    rng = br[book]
    if rng.get('error'):
        continue
    pages = bp[book]['pages']
    pboxes = {}
    for idx in range(rng['body_start'], rng['body_end'] + 1):
        img = pages[idx]['img']
        fs = glob.glob(os.path.join(inv[book]['path'], '**', img), recursive=True)
        if not fs:
            continue
        im = Image.open(fs[0]).convert('RGB')
        w, h = im.size
        work = im.copy()
        if work.width > 1200:
            work.thumbnail((1200, 1800))
        rw, rh = work.size
        res, _ = ocr(np.array(work))
        boxes = []
        if res:
            for box, txt, score in res:
                ys = [p[1] for p in box]; xs = [p[0] for p in box]
                yt = round(min(ys)/rh, 4); yb = round(max(ys)/rh, 4)
                xl = round(min(xs)/rw, 4); xr = round(max(xs)/rw, 4)
                boxes.append([yt, yb, xl, xr, txt, round(float(score), 3)])
        pboxes[str(idx)] = boxes
    result[book] = {'level': rng['level'], 'part': rng['part'],
                    'body_start': rng['body_start'], 'body_end': rng['body_end'],
                    'pages': pboxes}
    json.dump(result, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"[{bi+1}/{len(books)}] {book[:38]} pages={len(pboxes)} boxes={sum(len(x) for x in pboxes.values())}")
print('DONE', OUT, 'books', len(result))
