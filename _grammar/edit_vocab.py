# -*- coding: utf-8 -*-
"""vocabulary.html 两项改造：
1) 动词卡片形态：过去式保留，将来时 -> 进行时（-ing 形式，含拼写规则）
2) 搜索框后新增词性多选筛选条
"""
import re, json, sys

PATH = r'D:\YoYo\YoYo-study\YoYo-study\Vocabulary\vocabulary.html'
html = open(PATH, encoding='utf-8').read()

# ---------- -ing 生成 ----------
SPECIAL = {'be': 'being', 'die': 'dying', 'tie': 'tying', 'see': 'seeing', 'lie': 'lying'}
# 单音节 CVC（或重读尾音节）需双写末尾辅音
DOUBLE = {'run', 'swim', 'get', 'sit', 'hop', 'hit', 'cut', 'put', 'dig', 'win',
          'stop', 'plan', 'clap', 'let', 'skip', 'chop', 'begin', 'forget'}

def ing(v):
    if v in SPECIAL:
        return SPECIAL[v]
    if v.endswith('y'):                       # play/carry/fry/hurry -> +ing
        return v + 'ing'
    if v.endswith('ie'):
        return v[:-2] + 'ying'
    if v.endswith(('ee', 'oe', 'ye')):        # see/feel -> +ing
        return v + 'ing'
    if v.endswith('e'):                       # make -> making
        return v[:-1] + 'ing'
    if v in DOUBLE:
        return v + v[-1] + 'ing'
    return v + 'ing'

lines = html.split('\n')
changed = 0
review = []
for i, ln in enumerate(lines):
    m = re.search(r'"word": "([a-z]+)", "abbr": "v\.",.*?"morph": "([^"]*)"', ln)
    if not m:
        continue
    verb, morph = m.group(1), m.group(2)
    if '将来时' not in morph:
        continue
    old = '将来时：will ' + verb
    if old not in morph:
        print('!! 未匹配形态:', verb, morph); sys.exit(1)
    new_morph = morph.replace(old, '进行时：' + ing(verb))
    lines[i] = ln.replace(morph, new_morph)
    changed += 1
    review.append((verb, morph, new_morph))

html2 = '\n'.join(lines)
print('动词形态替换: %d 个' % changed)
for v, o, n in review:
    print('  %-12s %s -> %s' % (v, o, n))

# ---------- 词性筛选条 ----------
CSS_ANCHOR = '  .count{ text-align:center;color:var(--sub);font-size:12.5px;margin:8px 0 22px }'
CSS_NEW = '''  .posbar{display:flex;justify-content:center;flex-wrap:wrap;gap:8px;margin-bottom:2px}
  .pbtn{
    height:30px;padding:0 14px;border-radius:15px;cursor:pointer;
    border:1px solid #cfe2d5;background:rgba(255,255,255,.85);
    color:#5f7268;font-size:12.5px;font-weight:600;letter-spacing:.5px;
    transition:all .15s;user-select:none;
  }
  .pbtn:hover{border-color:#8fbca0;color:var(--accent2)}
  .pbtn.on{background:var(--accent);border-color:var(--accent);color:#fff}
''' + CSS_ANCHOR
assert CSS_ANCHOR in html2
html2 = html2.replace(CSS_ANCHOR, CSS_NEW)

HTML_ANCHOR = '    <div class="count" id="count"></div>'
HTML_NEW = '''    <div class="posbar" id="posbar" title="点选词性，可多选筛选；全部不选则显示所有单词"></div>
    <div class="count" id="count"></div>'''
assert HTML_ANCHOR in html2
html2 = html2.replace(HTML_ANCHOR, HTML_NEW)

JS1_ANCHOR = '  s.dataset.key=w.word+"|"+w.meaning;'
JS1_NEW = JS1_ANCHOR + '\n  s.dataset.pos=w.abbr;'
assert JS1_ANCHOR in html2
html2 = html2.replace(JS1_ANCHOR, JS1_NEW)

JS2_ANCHOR = '''const q=document.getElementById("q"), clear=document.getElementById("clear");
const count=document.getElementById("count"), noresult=document.getElementById("noresult");'''
JS2_NEW = JS2_ANCHOR + '''

/* 词性多选筛选：全部不选 = 显示所有词性 */
const POS_LIST=[["n.","名词"],["v.","动词"],["adj.","形容词"],["adv.","副词"],["interj.","感叹词"],["pron.","代词"],["prep.","介词"],["num.","数词"],["det.","限定词"],["art.","冠词"],["conj.","连词"],["aux.v.","助动词"],["mod.v.","情态动词"]];
const selPos=new Set();
const posbar=document.getElementById("posbar");
POS_LIST.forEach(([p,name])=>{
  const b=document.createElement("button");
  b.className="pbtn";
  b.dataset.pos=p;
  b.textContent=name;
  posbar.appendChild(b);
});
posbar.addEventListener("click",e=>{
  const b=e.target.closest(".pbtn");
  if(!b)return;
  const p=b.dataset.pos;
  if(selPos.has(p)){ selPos.delete(p); b.classList.remove("on"); }
  else{ selPos.add(p); b.classList.add("on"); }
  update();
});'''
assert JS2_ANCHOR in html2
html2 = html2.replace(JS2_ANCHOR, JS2_NEW)

JS3_OLD = '''    const hit = !raw || key.includes(raw);'''
JS3_NEW = '''    const hit = (!raw || key.includes(raw)) && (selPos.size===0 || selPos.has(s.dataset.pos));'''
assert JS3_OLD in html2
html2 = html2.replace(JS3_OLD, JS3_NEW)

JS4_OLD = 'count.textContent = (raw ? `匹配到 ${visible.length} 张卡片` : `共 ${WORDS.length} 张卡片`) + memoStats();'
JS4_NEW = 'count.textContent = ((raw||selPos.size) ? `匹配到 ${visible.length} 张卡片` : `共 ${WORDS.length} 张卡片`) + memoStats();'
assert JS4_OLD in html2
html2 = html2.replace(JS4_OLD, JS4_NEW)

open(PATH, 'w', encoding='utf-8').write(html2)
print('已写回', PATH)
