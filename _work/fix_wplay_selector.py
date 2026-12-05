# -*- coding: utf-8 -*-
"""修复拼读卡「例词发音」竖排：.wgrid .wplay 误伤 wgrid pgrid。
改为 .wgrid:not(.pgrid) .wplay —— 第三步单词卡仍为圆形按钮，第四步拼读卡恢复横向胶囊。
同时改模板源头与全部已生成 HTML。"""
import glob, os

OLD = ".wgrid .wplay{width:34px;height:34px;padding:0;border-radius:50%;justify-content:center;font-size:17px;margin-top:0;flex:none}"
NEW = ".wgrid:not(.pgrid) .wplay{width:34px;height:34px;padding:0;border-radius:50%;justify-content:center;font-size:17px;margin-top:0;flex:none}"

files = ['_grammar/gen_rrr/base_template.html'] + sorted(glob.glob('RRR/**/*.html', recursive=True))
changed = 0
skipped = []
for f in files:
    s = open(f, encoding='utf-8').read()
    n = s.count(OLD)
    if n == 0:
        if '例词发音' in s:
            skipped.append(f)
        continue
    if n != 1:
        print('!! 多处命中', f, n)
        continue
    open(f, 'w', encoding='utf-8').write(s.replace(OLD, NEW))
    changed += 1

print('修改文件数:', changed)
print('含例词发音但未命中(需人工确认):', len(skipped))
for f in skipped[:10]:
    print('  ', f)
