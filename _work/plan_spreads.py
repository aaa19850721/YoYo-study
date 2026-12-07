# -*- coding: utf-8 -*-
"""为每本跨页书确定要切的页码：宽高比>1.35 且 非封面(p01) 且 非末尾复习页。
规则：跨页书里，宽图(>=1400宽)即为跨页；但 Land 结尾复习页也可能是宽图，用 OCR types 排除 review/noise。"""
import os, json, glob, re
from PIL import Image
from spread_common import ROOT, OCR_JSON, SPREAD_BOOKS, find_book_dir, pnum

d = json.load(open(OCR_JSON, encoding='utf-8'))
plan = {}
for nm in SPREAD_BOOKS:
    bd = find_book_dir(nm)
    if not bd:
        print('MISS DIR', nm); continue
    files = sorted([f for f in glob.glob(bd + '/pages/p*.jpg')], key=pnum)
    ocr = d.get(nm)
    spreads = []
    for f in files:
        no = pnum(f)
        w, h = Image.open(f).size
        typ = ocr['types'][no-1] if ocr and no-1 < len(ocr['types']) else '?'
        # 跨页：宽>=1400 且宽高比>=1.33，且类型不是 noise 封面(第1页) / review
        is_spread = (w >= 1400 and typ == 'body')
        if is_spread:
            spreads.append(no)
        print('  %-24s p%02d %4dx%4d r=%.2f %-8s %s' %
              (nm[:22], no, w, h, w/h, typ, 'SPREAD' if is_spread else ''))
    plan[nm] = {'dir': bd, 'old_pages': len(files), 'spreads': spreads,
                'types': ocr['types'] if ocr else [], 'texts': ocr['texts'] if ocr else []}
    print('==> %s 切页: %s  (旧%d -> 新%d)\n' % (nm, spreads, len(files), len(files)+len(spreads)))

json.dump(plan, open(os.path.join(os.path.dirname(OCR_JSON), 'spread_plan.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
