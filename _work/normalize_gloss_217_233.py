# -*- coding: utf-8 -*-
"""217-233 精修页 GLOSS 规范化（不重建词条，只规范词性 + 补短语 IPA）。
保留原有词条键与中文释义（精修内容），仅把 'word 单词' 按词库换成规范词性，
并给空 IPA 的短语逐词补音标。234-240 金标准不动。"""
import re, glob, json, sys
sys.path.insert(0, 'D:/YoYo/YoYo-study/YoYo-study/_grammar/gen_rrr')
import build_gloss as BG

WI = json.load(open('D:/YoYo/YoYo-study/YoYo-study/_grammar/gen_rrr/data/word_index.json', encoding='utf-8'))
PM = json.load(open('D:/YoYo/YoYo-study/YoYo-study/_grammar/gen_rrr/data/pos_map.json', encoding='utf-8'))

changed = 0
for b in range(217, 234):
    fs = glob.glob('D:/YoYo/YoYo-study/YoYo-study/RRR/**/%d_*.html' % b, recursive=True)
    if not fs:
        continue
    f = fs[0]
    s = open(f, encoding='utf-8').read()
    m = re.search(r'(const GLOSS\s*=\s*)(\{.*?\})(\s*;)', s, re.S)
    if not m:
        print('无GLOSS:', b); continue
    try:
        d = json.loads(m.group(2))
    except Exception as e:
        print('解析失败:', b, e); continue
    n_pos = n_ipa = 0
    for k, v in d.items():
        if not isinstance(v, dict):
            continue
        r = BG._lookup(k.lower(), WI, PM)
        if v.get('pos') == 'word 单词':
            if r and r[2]:
                v['pos'] = r[2]
                n_pos += 1
        if not v.get('ipa'):
            if ' ' in k:
                ipa = BG._phrase_ipa(k, WI)
            elif r and r[0]:
                ipa = r[0]
            else:
                ipa = ''
            if ipa:
                v['ipa'] = ipa
                n_ipa += 1
    newblk = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    s2 = s[:m.start(2)] + newblk + s[m.end(2):]
    if s2 != s:
        open(f, 'w', encoding='utf-8').write(s2)
        changed += 1
        print('书%d: 规范词性%d, 补短语IPA%d' % (b, n_pos, n_ipa))
print('修改文件数:', changed)
