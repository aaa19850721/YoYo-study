# -*- coding: utf-8 -*-
import re, glob, json, os, collections

def parse_gloss(raw):
    try: return json.loads(raw)
    except Exception:
        # JS 对象字面量：键无引号（234-240 金标准）
        return json.loads(re.sub(r'([{,]\s*)([A-Za-z_][\w ]*?)\s*:', r'\1"\2":', raw))

files = sorted(glob.glob('RRR/**/*.html', recursive=True),
               key=lambda f: int(re.match(r'(\d+)_', os.path.basename(f)).group(1)) if re.match(r'(\d+)_', os.path.basename(f)) else 999)
stat = collections.Counter(); problems = []
for f in files:
    b = os.path.basename(f); m = re.match(r'(\d+)_', b)
    if not m: continue
    num = int(m.group(1)); s = open(f, encoding='utf-8').read()
    mg = re.search(r'const GLOSS\s*=\s*(\{.*?\});', s, re.S)
    if not mg: problems.append((num,'无GLOSS')); continue
    try: d = parse_gloss(mg.group(1))
    except Exception as e: problems.append((num,'解析失败:'+str(e)[:25])); continue
    if not d: problems.append((num,'空GLOSS')); continue
    four = all(x in s for x in ['markGloss(en)','class="gloss-card"','gc-spk','.gloss-card{'])
    if not four: problems.append((num,'四要素缺失')); continue
    bad=[k for k,v in d.items() if isinstance(v,dict) and (not v.get('ipa') or not v.get('mean'))]
    junk=[k for k in d if re.match(r'^[A-Z][a-z]?$',k)]
    wp=[k for k,v in d.items() if isinstance(v,dict) and v.get('pos')=='word 单词']
    if bad: problems.append((num,'缺ipa/mean:'+str(bad[:2])))
    if junk: problems.append((num,'单字母junk:'+str(junk[:2])))
    if wp: problems.append((num,'不规范词性:'+str(wp[:2])))
    stat['正常']+=1
print('验证页面数:',len([f for f in files if re.match(r'\d+_',os.path.basename(f))]))
print('状态:',dict(stat))
print('问题数:',len(problems))
for p in problems[:30]: print('  ',p)
