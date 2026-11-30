# -*- coding: utf-8 -*-
"""grammar.html 背面补充：每张卡片涵盖的全部课堂语法要点（来自 xlsx 本课新语法列，
分类逻辑复用 _grammar/classify.py，保证与正面 count 完全一致）"""
import re, json, sys, collections
sys.path.insert(0, '_grammar')
import classify  # noqa: 执行分类逻辑，得到 classify.pts / classify.mapping

# ---------- 1. 按课文出现顺序重解析每个要点的首条描述与首条例句 ----------
wb = classify.wb
ws = classify.ws
first = {}   # key(去空格头) -> {'name':, 'desc':, 'ex':, 'order':int}
order = 0
for row in ws.iter_rows(min_row=2, values_only=True):
    v = row[13]
    if not v: continue
    for line in str(v).split('\n'):
        line = line.strip()
        if not line: continue
        it = re.sub(r'^\d+、\s*', '', line)
        if '：' in it: head, rest = it.split('：', 1)
        else: head, rest = it, ''
        key = re.sub(r'\s+', '', head); key = re.sub(r'(的用法|的位置|结构|语序)$', '', key)
        if key not in first:
            desc = rest.split('（')[0].strip() if rest.strip() else ''
            exm = re.findall(r'（([^）]+)）', rest)
            first[key] = {'name': head.strip(), 'desc': desc, 'ex': exm[0].strip() if exm else '', 'order': order}
            order += 1

# ---------- 2. 按卡片聚合全部要点（保持课文出现顺序）----------
cards = collections.OrderedDict()
for k, hit in classify.mapping.items():
    if hit is None: continue
    name = hit[0]
    c = cards.setdefault(name, [])
    f = first.get(k)
    if not f: continue
    t = f['name'] + (('：' + f['desc']) if f['desc'] else '')
    if f['ex']: t += '（' + f['ex'] + '）'
    c.append({'t': t, 'order': f['order']})
for name in cards:
    cards[name].sort(key=lambda p: p['order'])
    for p in cards[name]: del p['order']

# ---------- 3. 解析 grammar.html 现有 WORDS，附加 points ----------
P = 'Grammar/grammar.html'
html = open(P, encoding='utf-8').read()
m = re.search(r'const WORDS = \[\n(.*?)\n\];', html, re.S)
assert m, 'WORDS array not found'
body = m.group(1)
words = [json.loads(x) for x in re.findall(r'\{[^{}]*\}', body)]
assert len(words) == 39, len(words)

missing = [w['name'] for w in words if w['name'] not in cards]
assert not missing, '卡片缺少要点数据: %s' % missing
for w in words:
    pts = cards[w['name']]
    assert len(pts) == w['count'], (w['name'], len(pts), w['count'])
    w['points'] = pts

# ---------- 4. 重新生成 WORDS 数组 ----------
lines = []
for w in words:
    lines.append('  ' + json.dumps(w, ensure_ascii=False, separators=(',', ':')) + ',')
new_block = 'const WORDS = [\n' + '\n'.join(lines) + '\n];'
html = html[:m.start()] + new_block + html[m.end():]

# ---------- 5. buildCard 背面插入要点区块 ----------
old_back = """          ${exHtml}
        </div>
        <div class="flipback">— 点击返回 —</div>"""
new_back = """          <div class="bsec">涵盖的课堂语法要点（${w.points.length}）</div>
          ${w.points.map((p,i)=>`<span class="pt"><b>${i+1}、</b>${esc(p.t)}</span>`).join("")}
          <div class="bsec">典型例句</div>
          ${exHtml}
        </div>
        <div class="flipback">— 点击返回 —</div>"""
if new_back not in html:
    assert old_back in html, 'back template not found'
    html = html.replace(old_back, new_back)

# ---------- 6. CSS：小节标题 + 要点条目样式 ----------
old_css = '  .ex{display:block;color:#54608a;margin-top:8px;font-size:16.5px;line-height:1.65;padding-left:2px}'
new_css = old_css + """
  .bsec{margin:14px 0 2px;font-size:13px;font-weight:800;color:var(--accent);letter-spacing:1px}
  .bsec:first-of-type{margin-top:0}
  .pt{display:block;color:#54608a;margin-top:7px;font-size:14px;line-height:1.6;padding-left:2px}
  .pt b{color:var(--accent);font-weight:600}"""
if '.bsec{margin:14px 0 2px' not in html:
    assert old_css in html, 'css anchor not found'
    html = html.replace(old_css, new_css)

# ---------- 7. 搜索 key 加入全部要点，便于按要点关键词搜卡片 ----------
old_key = '  s.dataset.key=w.name+"|"+w.group+"|"+w.summary;'
new_key = '  s.dataset.key=w.name+"|"+w.group+"|"+w.summary+"|"+(w.points||[]).map(p=>p.t).join("；");'
if new_key not in html:
    assert old_key in html, 'key anchor not found'
    html = html.replace(old_key, new_key)

open(P, 'w', encoding='utf-8').write(html)
total = sum(len(cards[n]) for n in cards)
print('OK: 39 卡全部注入要点，共', total, '条（与 count 总和一致）')
print('人称代词要点数:', len(cards['人称代词']))
