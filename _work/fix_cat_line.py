# -*- coding: utf-8 -*-
"""修复拼读卡分类标签「音标 ·」末尾多余的分隔点。
sub 为空时只显示 cat，否则用 ' · ' 拼接。正面 wabbr 与背面「分类」两处都改。
同步模板源头 + 全部已生成 HTML。"""
import glob

HEAD_OLD = "function pcard(w,i){\n"
HEAD_NEW = "function pcard(w,i){\n const catLine=w.sub?escV(w.cat)+\" · \"+escV(w.sub):escV(w.cat);\n"

REPL = [
    ('<div class="wabbr">${escV(w.cat)} · ${escV(w.sub)}</div>',
     '<div class="wabbr">${catLine}</div>'),
    ('<span class="wval">${escV(w.cat)} · ${escV(w.sub)}</span>',
     '<span class="wval">${catLine}</span>'),
]

files = ['_grammar/gen_rrr/base_template.html'] + sorted(glob.glob('RRR/**/*.html', recursive=True))
changed, skipped = 0, []
for f in files:
    s = open(f, encoding='utf-8').read()
    # 必须三处都在（函数头 + 两处渲染）
    if HEAD_OLD not in s or any(old not in s for old, _ in REPL):
        skipped.append(f)
        continue
    # 确认尚未修改过
    if 'const catLine=' in s:
        skipped.append(f + ' (已修改?)')
        continue
    s = s.replace(HEAD_OLD, HEAD_NEW, 1)
    for old, new in REPL:
        assert s.count(old) == 1, (f, old, s.count(old))
        s = s.replace(old, new, 1)
    open(f, 'w', encoding='utf-8').write(s)
    changed += 1

print('修改文件数:', changed)
print('跳过:', len(skipped))
for f in skipped[:15]:
    print('  ', f)
