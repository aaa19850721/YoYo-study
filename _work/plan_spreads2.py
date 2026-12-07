# -*- coding: utf-8 -*-
"""新规则：除封面p01外，所有宽图都拆（关键词/正文/复习）。"""
import os, json, glob
from PIL import Image
from spread_common import ROOT, OCR_JSON, SPREAD_BOOKS, find_book_dir, pnum

d = json.load(open(OCR_JSON, encoding='utf-8'))
plan = {}
for nm in SPREAD_BOOKS:
    bd = find_book_dir(nm)
    if not bd:
        print('MISS DIR', nm); continue
    files = sorted([f for f in glob.glob(bd+'/pages/p*.jpg')], key=pnum)
    spreads = []
    for f in files:
        no = pnum(f)
        w, h = Image.open(f).size
        if no == 1:
            continue
        if w >= 1400 and w/h >= 1.15:
            spreads.append(no)
    newn = len(files) + len(spreads)
    plan[nm] = {'dir': bd, 'old': len(files), 'new': newn, 'spreads': spreads}
    print('%-28s 旧%2d 新%2d 切:%s' % (nm[:26], len(files), newn, spreads))

out = os.path.join(os.path.dirname(OCR_JSON), 'spread_plan2.json')
json.dump(plan, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', out)
