# -*- coding: utf-8 -*-
"""补全3本缺关键词/句型的书: 从 Key words 页 OCR 文本提取。"""
import json, os, re
BASE = os.path.dirname(__file__)
p = os.path.join(BASE, 'extracted.json')
rows = json.load(open(p, encoding='utf-8'))

# 从 body_pages.json Key words 页提取
bp = json.load(open(os.path.join(BASE, 'body_pages.json'), encoding='utf-8'))
kw_pages = {}
for book, v in bp.items():
    pages = v.get('pages', [])
    if len(pages) > 1:
        kw_pages[book] = pages[1]['text']

# 书名 -> Key words 页文本匹配
def find_kw_text(en):
    best = ''
    for book, t in kw_pages.items():
        # 书名规范化匹配
        b = re.sub(r'[^a-z]', '', book.lower())
        e = re.sub(r'[^a-z]', '', en.lower())
        if e and e in b:
            if len(t) > len(best): best = t
    return best

def parse_kw(t):
    m = re.search(r'Key Words\s+(.*?)(?:Sentence Struct|微信|$)', t, re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''

def parse_sent(t):
    m = re.search(r'Sentence Struct(?:ure|ures)\s+(.*?)(?:微信|$)', t, re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''

fixed = 0
for r in rows:
    if r['keywords'] and r['sentence']:
        continue
    t = find_kw_text(r['en'])
    if not t:
        continue
    if not r['keywords']:
        kw = parse_kw(t)
        if kw: r['keywords'] = kw; fixed += 1
    if not r['sentence']:
        st = parse_sent(t)
        if st: r['sentence'] = st

json.dump(rows, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('patched fields', fixed)
for r in rows:
    if not r['keywords'] or not r['sentence']:
        print('STILL MISSING', r['en'], '| kw', bool(r['keywords']), '| sent', bool(r['sentence']))
