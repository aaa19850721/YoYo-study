# -*- coding: utf-8 -*-
import re, glob, json, os, collections

files = sorted(glob.glob('RRR/**/*.html', recursive=True),
               key=lambda f: int(re.match(r'(\d+)_', os.path.basename(f)).group(1)) if re.match(r'(\d+)_', os.path.basename(f)) else 999)
stat = collections.Counter()
problems = []
for f in files:
    b = os.path.basename(f)
    m = re.match(r'(\d+)_', b)
    if not m: continue
    num = int(m.group(1))
    s = open(f, encoding='utf-8').read()
    mg = re.search(r'const GLOSS\s*=\s*(\{.*?\});', s, re.S)
    if not mg:
        problems.append((num, '无GLOSS')); continue
    raw = mg.group(1)
    try:
        d = json.loads(raw)
    except Exception as e:
        problems.append((num, '解析失败:'+str(e)[:30])); continue
    n = len(d)
    if n == 0:
        stat['空GLOSS'] += 1; problems.append((num, '空GLOSS')); continue
    # 四要素
    four = all(x in s for x in ['markGloss(en)', 'class="gloss-card"', 'gc-spk', '.gloss-card{'])
    if not four:
        problems.append((num, '四要素缺失')); continue
    # 质量：ipa/mean 齐全（短语允许有ipa；全部应该有）
    bad = [k for k,v in d.items() if isinstance(v,dict) and (not v.get('ipa') or not v.get('mean'))]
    junk = [k for k in d if re.match(r'^[A-Z][a-z]?$', k)]
    wordpos = [k for k,v in d.items() if isinstance(v,dict) and v.get('pos')=='word 单词']
    if bad: problems.append((num, '缺ipa/mean:'+str(bad[:2])))
    if junk: problems.append((num, '单字母junk:'+str(junk[:2])))
    stat['正常'] += 1

print('验证页面数:', len([f for f in files if re.match(r'\d+_', os.path.basename(f))]))
print('状态:', dict(stat))
print('问题数:', len(problems))
for p in problems[:30]: print('  ', p)

# 验收点：书1 pirate
f1 = glob.glob('RRR/**/1_*.html', recursive=True)[0]
s1 = open(f1, encoding='utf-8').read()
d1 = json.loads(re.search(r'const GLOSS\s*=\s*(\{.*?\});', s1, re.S).group(1))
print('\n=== 验收点：书1 pirate ===')
print('pirate词条:', d1.get('pirate'))
print('第一段正文含P is for pirate:', 'P is for pirate.' in s1)
