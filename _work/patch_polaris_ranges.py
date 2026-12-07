# -*- coding: utf-8 -*-
"""更新 Polaris.html 中16本跨页书的正文页数列。"""
import json, re, os

POLARIS=r'D:\YoYo\YoYo-study\YoYo-study\Polaris.html'
RANGES='C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/new_ranges.json'
rng=json.load(open(RANGES,encoding='utf-8'))

# 英文书名 -> 新范围
def key(nm):
    # 去掉前导序号与多余空格，小写
    s=re.sub(r'^\d+\s*','',nm).strip().lower()
    s=re.sub(r'\s+',' ',s)
    return s

keymap={key(nm):v['range'] for nm,v in rng.items()}
html=open(POLARIS,encoding='utf-8').read()

# 表格行：<td>英文书名</td><td>中文</td><td class="bodyrange">第X–Y页</td>
pat=re.compile(r'(<td>([^<]+)</td>\s*<td>[^<]*</td>\s*<td class="bodyrange">)第[\d]+–?[\d]*页(</td>)')
found=[]
def repl(m):
    title=m.group(2).strip()
    k=key(title)
    if k in keymap:
        s,e=keymap[k]
        found.append((title,'第%d–%d页'%(s,e)))
        return m.group(1)+'第%d–%d页'%(s,e)+m.group(3)
    return m.group(0)
html2=pat.sub(repl,html)
open(POLARIS,'w',encoding='utf-8').write(html2)
print('更新',len(found),'处:')
for t,r in found: print('  ',t,'->',r)

# 校验未匹配
print('\n未匹配的跨页书:')
allk=set(keymap)
matched={key(t) for t,_ in found}
for k in sorted(allk-matched): print('  MISS',k)
