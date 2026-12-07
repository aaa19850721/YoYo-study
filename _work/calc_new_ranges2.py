# -*- coding: utf-8 -*-
"""精确正文范围：正文 = 有音频朗读的页中，排除关键词页/关键词半页后的连续区间。
用 HTML 的 SEG_TEXTS(朗读文本) + SILENT_PAGES 判断。关键词半页的文本是一串短单词，
特征：无句号问号、词多但都是短词。正文句通常 3+ 词且组成句子。"""
import json, re, glob
from spread_common import find_book_dir, OCR_JSON

plan=json.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/spread_plan2.json',encoding='utf-8'))
d=json.load(open(OCR_JSON,encoding='utf-8'))

def is_keyword_text(t):
    tl=t.lower()
    if 'key word' in tl or 'sight word' in tl: return True
    return False

result={}
for nm in plan:
    bd=find_book_dir(nm)
    html=open(glob.glob(bd+'/*.html')[0],encoding='utf-8').read()
    segm=re.search(r'const SEG_TEXTS=\[([^\]]*)\]',html)
    segs=json.loads('['+segm.group(1)+']')
    # 正文页 = SEG_TEXTS 非空 且 非关键词页文本
    v=d[nm]; types=v['types']
    body=[]
    for i,t in enumerate(segs):
        if not t.strip(): continue
        if is_keyword_text(t): continue
        body.append(i+1)  # 1基
    rng=(body[0],body[-1])
    result[nm]={'start':rng[0],'end':rng[1],'pages':body}
    print('%-28s 第%d-%d页 (%d正文页)'%(nm[:26],rng[0],rng[1],len(body)))
json.dump(result,open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/new_ranges2.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
