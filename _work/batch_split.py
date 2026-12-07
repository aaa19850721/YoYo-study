# -*- coding: utf-8 -*-
"""批量执行跨页拆分：书名 -> 转写文件。"""
import os, subprocess, sys
from split_engine2 import run

MAP = {
    '02 Eggs for Ben': 'transcript_eggs.txt',
    '03 Tim Is Ill': 'transcript_tim.txt',
    '04 Fox Hops': 'transcript_fox.txt',
    '05 Cub in the Sun': 'transcript_cub.txt',
    '06 My Mum, the Vet': 'transcript_mum.txt',
    "08 Zeb's Web": 'transcript_zeb.txt',
    '12 Bugs! Bugs!': 'transcript_bugs.txt',
    '01 A Brave Dog': 'transcript_brave.txt',
    '02 A Box for Me': 'transcript_box.txt',
    '06  Gabe and Pete': 'transcript_gabe.txt',
    '07 Jake Can Bake': 'transcript_jake.txt',
    '08 Be Quiet': 'transcript_bequiet.txt',
    '09  Planet Five': 'transcript_planet.txt',
    '11 June Sings': 'transcript_june.txt',
    '12 The Tiger by the Lake': 'transcript_tiger.txt',
}
ONLY = sys.argv[1] if len(sys.argv) > 1 else None
import glob as _g
from spread_common import find_book_dir as _fbd, pnum as _pn
import json as _js
_plan=_js.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/spread_plan2.json',encoding='utf-8'))
for nm, tr in MAP.items():
    if ONLY and ONLY not in nm:
        continue
    bd=_fbd(nm)
    cur=len(_g.glob(bd+'/pages/p*.jpg'))
    if cur==_plan[nm]['new']:
        print('SKIP(已完成)',nm);continue
    print('\n##########', nm, '##########')
    r = run(nm, tr)
    if r:
        print('DONE', nm, '新页', r['new'], '有音频页', sorted(r['segs']))
