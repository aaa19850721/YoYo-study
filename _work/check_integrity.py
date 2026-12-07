# -*- coding: utf-8 -*-
import os, re, json, glob
from spread_common import find_book_dir, OCR_JSON

plan=json.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/spread_plan2.json',encoding='utf-8'))
d=json.load(open(OCR_JSON,encoding='utf-8'))
print('%-28s %6s %6s %6s %6s %s'%('书','图页','HTML页','OCR页','目标','状态'))
for nm,v in plan.items():
    bd=v['dir']
    pages=len(glob.glob(bd+'/pages/p*.jpg'))
    hfs=glob.glob(bd+'/*.html')
    html=open(hfs[0],encoding='utf-8').read() if hfs else ''
    mp=re.search(r'const PAGES=\[([^\]]*)\]',html)
    hp=len(re.findall(r'pages/p\d+\.jpg',mp.group(1))) if mp else -1
    op=d.get(nm,{}).get('pages',-1)
    tgt=v['new']
    ok = pages==hp==op==tgt
    print('%-28s %6d %6d %6d %6d %s'%(nm[:26],pages,hp,op,tgt,'OK' if ok else 'FAIL'))
