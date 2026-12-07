# -*- coding: utf-8 -*-
"""对所有72本书的body页重新做带坐标OCR, 保存每个文本框的归一化y位置与文本。
输出 ocr_body_boxes.json: {bookkey: {pageNo: [[y_top_ratio, y_bottom_ratio, text], ...]}}
"""
import json, os, glob, sys
from rapidocr_onnxruntime import RapidOCR
from PIL import Image

OCR_JSON = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/ocr_pagetypes.json'
OUT = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/ocr_body_boxes.json'
ROOT = 'D:/YoYo/YoYo-study/YoYo-study/Polaris/Polaris_Phonics'

# 找书目录 by key (目录名精确匹配, 否则模糊)
dirs = {}
for p in glob.glob(ROOT + '/*/*/'):
    name = os.path.basename(p.rstrip('/\\'))
    dirs[name] = p

def find_dir(key):
    if key in dirs: return dirs[key]
    k = ''.join(key.lower().split())
    for name, p in dirs.items():
        if ''.join(name.lower().split()) == k: return p
    # 模糊: key去数字前缀
    import re
    k2 = re.sub(r'^\d+\s*', '', key).lower().strip()
    cands = [p for name, p in dirs.items() if k2 in name.lower()]
    return cands[0] if len(cands) == 1 else None

d = json.load(open(OCR_JSON, encoding='utf-8'))
engine = RapidOCR()
out = {}
only = sys.argv[1] if len(sys.argv) > 1 else None
for bi, (key, v) in enumerate(d.items()):
    if only and only not in key:
        continue
    bd = find_dir(key)
    if not bd:
        print('NODIR', key, file=sys.stderr); continue
    body_pages = [i+1 for i, t in enumerate(v['types']) if t == 'body']
    out[key] = {}
    for pno in body_pages:
        f = os.path.join(bd, 'pages', 'p%02d.jpg' % pno)
        if not os.path.exists(f):
            print('NOFILE', f, file=sys.stderr); continue
        h = Image.open(f).size[1]
        r, _ = engine(f)
        boxes = []
        if r:
            for box, txt, score in r:
                ys = [pt[1] for pt in box]
                yt, yb = min(ys)/h, max(ys)/h
                boxes.append([round(yt, 4), round(yb, 4), txt])
        out[key][str(pno)] = boxes
    print('[%d/%d] %s body页%d' % (bi+1, len(d), key, len(body_pages)), file=sys.stderr)

json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', OUT, 'books', len(out), file=sys.stderr)
