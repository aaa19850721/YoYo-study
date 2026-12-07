# -*- coding: utf-8 -*-
"""从最终 HTML 计算正文范围：SEG_TEXTS 非空且不含 Key Words 的页即正文。"""
import json, re, glob, os
from spread_common import find_book_dir, OCR_JSON

plan=json.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/spread_plan2.json',encoding='utf-8'))
result={}
for nm in plan:
    bd=find_book_dir(nm)
    html=open(glob.glob(bd+'/*.html')[0],encoding='utf-8').read()
    segm=re.search(r'const SEG_TEXTS=\[([^\]]*)\]',html)
    segs=json.loads('['+segm.group(1)+']')
    body=[]
    for i,t in enumerate(segs,1):
        if not t.strip(): continue
        if 'key word' in t.lower() or 'sight word' in t.lower(): continue
        body.append(i)
    rng=(body[0],body[-1]) if body else None
    result[nm]={'range':rng,'body_pages':body,'n':len(body)}
    print('%-28s 正文 第%d-%d页 (%d页)'%(nm[:26],rng[0],rng[1],len(body)))
json.dump(result,open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/new_ranges.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
