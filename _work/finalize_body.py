# -*- coding: utf-8 -*-
"""最终正文: 以clean_body.json为基础, 应用人工override修正确认的问题页,
自动修复粘连; seg来源保持原样。输出 _w_summary_final.json。
"""
import json, re

BASE = 'D:/YoYo/YoYo-study/YoYo-study'
rows = json.load(open(BASE+'/_w_summary_rows.json', encoding='utf-8'))
clean = json.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/clean_body.json', encoding='utf-8'))

# 人工确认的override: ocr_key -> {页码字符串: 正文}; 值为None表示该页删除(关键词页等)
OVERRIDE = {
    '03 Tim Is Ill': {
        '3': None,                       # 关键词页误判为body
        '8': 'She gets some milk for Tim.',
        '13': 'But Mum is!',
    },
    '07 The Clever Beaver': {'6': 'But the wolf calls his brothers.'},
    '12 Cowboy Roy': {'11': 'He looks after the cows and chases away the wild animals.'},
    "03  Annie's Autos": {'10': "But Paula can't find the cat and Annie can't mend the car."},
    '08 The Clever Child': {'14': 'How did you know it was a magpie? Because magpies like shiny things!'},
    '09  Planet Five': {'13': 'And half on Planet Nine!'},
    '01 A Brave Dog': {'7': 'But then the dog stops his game. He races back to Kate.'},
    '11 A Voice in the Dark': {'14': '"Wow!" says Dad. "You made a lighthouse!"'},
    '09 Grumpy Grandpa': {'11': 'My eyes are fine. BUT ...'},
    '11 June Sings': {
        '9': 'You sing like the cat! You sing like the dog!',   # 纯对话页
        '11': '"Don\'t be rude. Don\'t be mean to me. I am part of the family."',
    },
    '10 Zak to the Rescue!': {
        '14': '"I\'ll miss you so much!" "I think I need to change his settings again!"',  # 纯对话页
    },
}

# 自动粘连修复: 小写字母后紧跟大写字母 -> 插空格(仅限常见误粘连, 保守处理)
def fix_glue(t):
    t = re.sub(r'([a-z])([A-Z])', r'\1 \2', t)   # forTim -> for Tim
    t = re.sub(r'\s+', ' ', t).strip()
    return t

out = []
for r in rows:
    r = dict(r)
    if r['body_src'] == 'seg':
        pass  # 保持原样
    else:
        ok = r['ocr_key']
        if ok in clean and clean[ok]['body']:
            pages = clean[ok]['body']
            ov = OVERRIDE.get(ok, {})
            newbody = []
            for p in sorted(pages, key=lambda x:int(x)):
                ps = str(p)
                if ps in ov:
                    val = ov[ps]
                    if val is None: continue
                    newbody.append(val)
                else:
                    txt = pages[p].strip()
                    if txt:
                        newbody.append(fix_glue(txt))
            if newbody:
                r['body'] = newbody
    out.append(r)

json.dump(out, open(BASE+'/_w_summary_final.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('总书', len(out))

# 统计
diff = [(a['eng'], len(a['body']), len(b['body'])) for a,b in zip(rows,out) if len(a['body'])!=len(b['body'])]
print('句数变化:', diff)
# 空body检查
empty=[r['eng'] for r in out if not r['body'] or any(not x.strip() for x in r['body'])]
print('空正文书:', empty)
