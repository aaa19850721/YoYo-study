# -*- coding: utf-8 -*-
"""基于 body_pages.json 判定每本书正文页范围: Key words 后一页 到 Retell 前一页。"""
import json, re, os

BASE = os.path.dirname(__file__)
bp = json.load(open(os.path.join(BASE, 'body_pages.json'), encoding='utf-8'))
inv = json.load(open(os.path.join(BASE, 'inventory.json'), encoding='utf-8'))
by_book = {b['bookdir']: b for b in inv}

def find_kw(texts):
    for i, t in enumerate(texts):
        if re.search(r'key\s*words|核心词汇|sentence\s*struct|重点词汇', t, re.I):
            return i
    return None

def find_rt(texts):
    for i, t in enumerate(texts):
        if re.search(r'retell\s*the\s*story|retell|复述|回顾', t, re.I) and i > 0:
            return i
    return None

result = {}
for book, v in bp.items():
    if 'error' in v or 'pages' not in v:
        result[book] = {'error': True}
        continue
    texts = [p['text'] for p in v['pages']]
    n = len(texts)
    kw = find_kw(texts)
    rt = find_rt(texts)
    # 起点: Key words 后一页; 无则第1页(封面0后)
    start = (kw + 1) if kw is not None else 1
    # 终点: Retell 前一页; 无则最后一页
    end = (rt - 1) if rt is not None else (n - 1)
    if end < start:
        end = start
    result[book] = {
        'level': v.get('level'), 'part': v.get('part'), 'n_img': n,
        'kw_page': kw, 'rt_page': rt,
        'body_start': start, 'body_end': end,
        'body_imgs': [v['pages'][i]['img'] for i in range(start, end + 1)],
    }

json.dump(result, open(os.path.join(BASE, 'body_range.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

# 打印核对
for book, r in result.items():
    if r.get('error'):
        print('ERR', book); continue
    print(f"L{r['level']}{r['part']} {book[:38]:38s} kw={str(r['kw_page']):>4} rt={str(r['rt_page']):>4} 正文图{r['body_start']}-{r['body_end']} ({r['body_end']-r['body_start']+1}图)")
print('total', len(result))
