# -*- coding: utf-8 -*-
"""生成最终正文数据: seg来源保持原样, ocr来源用坐标OCR清洗结果替换。
输出 _w_summary_clean.json (供build.py用), 字段同_w_summary_rows.json但body已清洗。
"""
import json, re

BASE = 'D:/YoYo/YoYo-study/YoYo-study'
rows = json.load(open(BASE+'/_w_summary_rows.json', encoding='utf-8'))
clean = json.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/clean_body.json', encoding='utf-8'))

out = []
changed = 0
for r in rows:
    r = dict(r)
    if r['body_src'] == 'seg':
        # 保持原样
        pass
    else:
        ok = r['ocr_key']
        if ok in clean and clean[ok]['body']:
            pages = clean[ok]['body']
            newbody = [pages[p] for p in sorted(pages, key=lambda x:int(x)) if pages[p].strip()]
            if newbody:
                r['body'] = newbody
                changed += 1
        else:
            print('WARN no clean data:', ok)
    out.append(r)

json.dump(out, open(BASE+'/_w_summary_clean.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('总书', len(out), '清洗替换', changed, '保持(seg)', len(out)-changed)

# 检查句数变化(book-level)
from collections import Counter
diff = sum(1 for a,b in zip(rows,out) if len(a['body'])!=len(b['body']))
print('句数变化书:', diff)
for a,b in zip(rows,out):
    if len(a['body'])!=len(b['body']):
        print('  %s  %d->%d'%(a['eng'],len(a['body']),len(b['body'])))
