# -*- coding: utf-8 -*-
"""批量 OCR 每本书每页图片，判定正文起止页（图片序号 + 印刷页码）。"""
import os, glob, json, re
from PIL import Image
import numpy as np
from rapidocr_onnxruntime import RapidOCR

ROOT = r"D:\YoYo\蒙彼利埃小学\英语\Polaris_Graded"
OUT = os.path.join(os.path.dirname(__file__), 'body_pages.json')
ocr = RapidOCR()

def pages_of(bookpath):
    imgs = sorted(glob.glob(os.path.join(bookpath, '**', '*.jpg'), recursive=True) +
                  glob.glob(os.path.join(bookpath, '**', '*.png'), recursive=True))
    return imgs

def ocr_text(path):
    im = Image.open(path).convert('RGB')
    # resize large for speed
    if im.width > 1100:
        im.thumbnail((1100, 1600))
    res, _ = ocr(np.array(im))
    if not res: return '', 0
    txt = ' '.join(r[1] for r in res)
    return txt, len(res)

inv = json.load(open(os.path.join(os.path.dirname(__file__), 'inventory.json'), encoding='utf-8'))
result = {}
for i, b in enumerate(inv):
    imgs = pages_of(b['path'])
    if not imgs:
        result[b['bookdir']] = {'error': 'no images'}
        continue
    pageinfo = []
    for p in imgs:
        txt, n = ocr_text(p)
        pageinfo.append({'img': os.path.basename(p), 'text': txt[:300], 'n': n})
    result[b['bookdir']] = {'level': b['level'], 'part': b['part'],
                            'n_img': len(imgs), 'pages': pageinfo}
    print(f"[{i+1}/48] {b['bookdir'][:36]} pages={len(imgs)}")
    json.dump(result, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('DONE', OUT)
