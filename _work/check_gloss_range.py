import re, glob, os
for b in range(217, 241):
    fs = glob.glob('RRR/**/%d_*.html' % b, recursive=True)
    if not fs:
        print(b, '未找到'); continue
    s = open(fs[0], encoding='utf-8').read()
    mg = re.search(r'const GLOSS\s*=\s*(\{.*?\});', s, re.S)
    if mg:
        n = mg.group(1).count('pos:')
        print(b, os.path.basename(fs[0])[:32], 'GLOSS条目数', n)
    else:
        print(b, os.path.basename(fs[0])[:32], '无GLOSS')
