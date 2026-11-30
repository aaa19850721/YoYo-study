# -*- coding: utf-8 -*-
"""生成 phonics.html 自然拼读卡片页（v2）
新增：五大分类标注（源自资料库《自然拼读的分类》）、分类多选筛选、记忆度筛选、
按 字母音→短元音→辅音组合→长元音→多音节 顺序预排序（各子类内按规则+字母排序）"""
import openpyxl, re, collections, json

# ---------- 1. 解析 xlsx ----------
wb = openpyxl.load_workbook(r'D:\YoYo\YoYo-study\YoYo-study\红火箭读本正文汇总.xlsx', read_only=True)
ws = wb['正文汇总']
pts = collections.OrderedDict()
for row in ws.iter_rows(min_row=2, values_only=True):
    v = row[14]
    if not v: continue
    for line in str(v).split('\n'):
        line = line.strip()
        if not line: continue
        it = re.sub(r'^\d+、\s*', '', line)
        if '：' in it: head, rest = it.split('：', 1)
        else: head, rest = it, ''
        key = re.sub(r'\s+', '', head.lower())
        if key not in pts:
            pts[key] = {'name': head.strip(), 'examples': [], 'notes': []}
        p = pts[key]
        for ex in re.split(r'[、,，]', rest.split('（')[0]):
            ex = ex.strip()
            if ex and ex not in p['examples']: p['examples'].append(ex)
        for nt in re.findall(r'（([^）]+)）', rest):
            if nt not in p['notes']: p['notes'].append(nt)

# ---------- 2. 分类映射（源自资料库《自然拼读的分类》五大体系） ----------
VOWELS = set('aeiou')
MAGIC = {'a_e', 'i_e', 'o_e', 'u_e', 'e_e'}
RCTRL = {'ar', 'er', 'ir', 'or', 'ur', 'ear', 'our', 'air', 'are/air', 'oor'}
VTEAM = {'oo', 'ee', 'ea', 'oa', 'ow', 'ou', 'oi', 'oy', 'au', 'aw', 'ie',
         'igh', 'ight', 'ai', 'ay', 'eigh', 'ui', 'ue', 'ew', 'oe', 'all', 'al', 'alk'}
CCONS = {'sh', 'ch', 'th', 'wh', 'ph', 'ng', 'ck', 'tch', 'qu', 'ing'}
SPEC = {'gh（不发音）', 'kn', 'mb', 'dge', 'lk'}
# 词尾 y/ey 发元音的卡（先于词缀规则判断）
VOWEL_Y = {'y /aɪ/', 'y /i/', 'y /aɪ/ 词尾', 'y 结尾 /aɪ/', '词尾 y /i/',
           '词尾 ey /i/', '词尾 -y /ɪ/', 'ey /i/'}
CONS_LETTERS = set('bcdfghjklmnpqrstvwxz')

def classify(name, letter, ipa):
    n = name
    if n in VOWEL_Y:
        return ('长元音与元音组合', '元音组合')
    if '连缀' in n:
        return ('字母音', '辅音混合音')
    if n.startswith('短元音'):
        return ('短元音', '短元音')
    if '-pp-' in n:
        return ('多音节词拼读与词缀', '音节划分规则')
    if ('词尾' in n or '第三人称单数' in n or '双写加' in n or '动词加' in n
            or n.startswith(('-ed', '-ing', '-er', '-le', '-s'))):
        return ('多音节词拼读与词缀', '前缀与后缀')
    lk = letter.lower().replace(' ', '')
    lk0 = lk.lstrip('-')                     # 去掉词尾连字符（如 -ng）
    if lk0 in MAGIC:
        return ('长元音与元音组合', 'Magic E')
    if lk0 in RCTRL:
        return ('长元音与元音组合', 'R音节')
    if lk0 in SPEC or ('gh' in n and '不发音' in n):
        return ('辅音组合与特殊发音', '特殊辅音')
    if lk0 == 'ch' and ipa == '/k/':          # ch 发 /k/（school）属特殊发音
        return ('辅音组合与特殊发音', '特殊辅音')
    if lk0 == 'ey' or lk0 in VOWEL_Y or lk0 == 'y':
        return ('长元音与元音组合', '元音组合') if ipa != '/j/' else ('字母音', '辅音')
    if re.match(r'^[A-Z][a-z]$', letter) or len(letter) == 1:
        ch = letter[0].lower()
        if ch == 'c' and ipa == '/s/':
            return ('辅音组合与特殊发音', '特殊辅音')
        if ch == 'g' and ipa == '/dʒ/':
            return ('辅音组合与特殊发音', '特殊辅音')
        if ch == 'y':
            return ('字母音', '辅音') if ipa == '/j/' else ('长元音与元音组合', '元音组合')
        return ('字母音', '元音' if ch in VOWELS else '辅音')
    if lk0 in CCONS:
        return ('辅音组合与特殊发音', '常见辅音组合')
    if lk0 in VTEAM:
        return ('长元音与元音组合', '元音组合')
    if len(letter) >= 2 and all(c in CONS_LETTERS for c in lk0):
        return ('字母音', '辅音混合音')
    raise ValueError('未分类: ' + name)

# ---------- 3. 组装卡片数据 + 排序 ----------
CAT_ORDER = {'字母音': 0, '短元音': 1, '辅音组合与特殊发音': 2, '长元音与元音组合': 3, '多音节词拼读与词缀': 4}
SUB_ORDER = {('字母音', '元音'): 0, ('字母音', '辅音'): 1, ('字母音', '辅音混合音'): 2,
             ('短元音', '短元音'): 0,
             ('辅音组合与特殊发音', '常见辅音组合'): 0, ('辅音组合与特殊发音', '特殊辅音'): 1,
             ('长元音与元音组合', 'Magic E'): 0, ('长元音与元音组合', '元音组合'): 1, ('长元音与元音组合', 'R音节'): 2,
             ('多音节词拼读与词缀', '音节划分规则'): 0, ('多音节词拼读与词缀', '前缀与后缀'): 1}

cards = []
for p in pts.values():
    name = p['name']
    m = re.match(r'^(.*?)(\s*/[^/]+/)\s*$', name)
    letter = m.group(1).strip() if m else name
    ipa = m.group(2).strip() if m else ''
    if re.match(r'^[A-Z][a-z]$', letter) or re.match(r'^[A-Za-z]$', letter):
        kind = '字母'
    else:
        kind = '字母组合'
    cat, sub = classify(name, letter, ipa)
    cards.append({'name': name, 'letter': letter, 'ipa': ipa, 'kind': kind,
                  'cat': cat, 'sub': sub,
                  'examples': p['examples'], 'notes': p['notes'],
                  'count': len(p['examples'])})

cards.sort(key=lambda c: (CAT_ORDER[c['cat']], SUB_ORDER[(c['cat'], c['sub'])],
                          c['letter'].lower(), c['ipa']))
stat = collections.Counter((c['cat'], c['sub']) for c in cards)
for k in sorted(stat, key=lambda x: (CAT_ORDER[x[0]], SUB_ORDER[x])):
    print(f'{stat[k]:4d}  {k[0]} · {k[1]}')

DATA = json.dumps(cards, ensure_ascii=False, separators=(',', ':'))

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>红火箭分级阅读自然拼读 · 拼读卡片</title>
<style>
  :root{
    --bg:#fdeeea;
    --ink:#3d2f2c; --sub:#96827d;
    --accent:#d9534f; --accent2:#a83a35;
    --card-face:#ffffff;
    --shadow:0 2px 6px rgba(168,58,53,.10),0 8px 24px rgba(168,58,53,.12);
    --shadow-lift:0 4px 10px rgba(168,58,53,.14),0 18px 40px rgba(168,58,53,.20);
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{
    font-family:"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
    color:var(--ink);
    background:var(--bg);
    min-height:100vh;
    padding:32px 24px 60px;
  }
  .wrap{max-width:1080px;margin:0 auto}

  /* ===== 顶部固定栏 ===== */
  .topbar{
    position:sticky;top:0;z-index:50;
    background:var(--bg);
    padding:8px 0 14px;
    margin-bottom:10px;
    box-shadow:0 2px 8px rgba(168,58,53,.08);
  }
  header{text-align:center;margin-bottom:26px}
  header h1{margin-top:6px}
  h1{font-size:34px;font-weight:800;letter-spacing:1px;color:var(--accent2)}
  .subtitle{margin-top:6px;color:var(--sub);font-size:13px;letter-spacing:2px}

  /* ===== 搜索框与排序 ===== */
  .searchbar{display:flex;justify-content:center;align-items:center;gap:12px;margin-bottom:8px;flex-wrap:wrap}
  .searchbox{position:relative;width:380px;max-width:100%}
  .sortbtns{display:flex;gap:8px;flex-shrink:0}
  .sbtn{
    height:40px;padding:0 16px;border-radius:20px;cursor:pointer;
    border:1px solid #edd5d0;background:rgba(255,255,255,.85);
    color:#75605b;font-size:13.5px;font-weight:600;letter-spacing:.5px;
    transition:all .15s;user-select:none;
  }
  .sbtn:hover{transform:translateY(-1px);border-color:#d99a90;color:var(--accent2)}
  .sbtn.active{background:var(--accent);border-color:var(--accent);color:#fff;box-shadow:0 3px 8px rgba(168,58,53,.30)}

  /* 分类多选按钮 */
  .catbtns{display:flex;gap:6px;flex-wrap:wrap;justify-content:center}
  .cbtn{
    height:36px;padding:0 12px;border-radius:18px;cursor:pointer;
    border:1px solid #edd5d0;background:rgba(255,255,255,.85);
    color:#75605b;font-size:12.5px;font-weight:600;letter-spacing:.5px;
    transition:all .15s;user-select:none;
  }
  .cbtn:hover{transform:translateY(-1px);border-color:#d99a90;color:var(--accent2)}
  .cbtn.active{background:var(--accent);border-color:var(--accent);color:#fff;box-shadow:0 3px 8px rgba(168,58,53,.30)}

  /* 熟悉度筛选行 */
  .filterbar{display:flex;justify-content:center;align-items:center;gap:8px;margin-top:2px;flex-wrap:wrap}
  .flab{font-size:12.5px;color:var(--sub)}
  .fbtn{
    height:32px;padding:0 16px;border-radius:16px;cursor:pointer;
    border:1px solid #edd5d0;background:rgba(255,255,255,.85);
    color:#75605b;font-size:12.5px;font-weight:600;letter-spacing:.5px;
    transition:all .15s;user-select:none;
  }
  .fbtn:hover{transform:translateY(-1px);border-color:#d99a90}
  .fbtn.active[data-mf="know"]{background:#3f9d6b;border-color:#3f9d6b;color:#fff;box-shadow:0 3px 8px rgba(47,125,85,.30)}
  .fbtn.active[data-mf="half"]{background:#d19a3d;border-color:#d19a3d;color:#fff;box-shadow:0 3px 8px rgba(160,110,30,.30)}
  .fbtn.active[data-mf="forget"]{background:#c2685c;border-color:#c2685c;color:#fff;box-shadow:0 3px 8px rgba(150,70,60,.30)}

  .searchbox input{
    width:100%;height:46px;border:none;outline:none;
    border-radius:23px;padding:0 46px 0 46px;font-size:15px;color:var(--ink);
    background:var(--card-face);
    box-shadow:var(--shadow), inset 0 -2px 0 rgba(43,58,85,.06);
    transition:box-shadow .2s, transform .2s;
  }
  .searchbox input:focus{
    box-shadow:var(--shadow-lift), inset 0 -2px 0 rgba(217,83,79,.25);
    transform:translateY(-1px);
  }
  .searchbox .icon{position:absolute;left:16px;top:50%;transform:translateY(-50%);font-size:17px;color:var(--sub);pointer-events:none}
  .searchbox .clear{
    position:absolute;right:14px;top:50%;transform:translateY(-50%);
    width:22px;height:22px;border-radius:50%;border:none;cursor:pointer;
    background:#f4ded9;color:var(--sub);font-size:12px;line-height:1;display:none;
  }
  .searchbox .clear:hover{background:#ecd0c9}
  .count{text-align:center;color:var(--sub);font-size:12.5px;margin:8px 0 22px}

  /* ===== 瀑布流 ===== */
  .grid{display:flex;gap:22px;align-items:flex-start}
  .col{flex:1;min-width:0;display:flex;flex-direction:column}
  @media (max-width:980px){.grid{gap:16px}}
  @media (max-width:640px){.grid{gap:14px}}
  .scene{margin-bottom:22px;perspective:1400px;height:390px}

  /* ===== 卡片本体 ===== */
  .card{
    position:relative;width:100%;height:100%;
    transform-style:preserve-3d;
    transition:transform .65s cubic-bezier(.2,.75,.3,1.1);
    cursor:pointer;
  }
  .card.flipped{transform:rotateY(180deg)}
  .face{
    position:absolute;inset:0;border-radius:18px;
    backface-visibility:hidden;-webkit-backface-visibility:hidden;
    box-shadow:var(--shadow);
    overflow:hidden;
    background:rgba(239,83,80,.15);
    backdrop-filter:blur(20px) saturate(1.3);
    -webkit-backdrop-filter:blur(20px) saturate(1.3);
    border:1px solid rgba(239,83,80,.5);
  }
  @supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){
    .face{background:rgba(255,255,255,.88)}
  }
  .scene:hover .card:not(.flipped){transform:translateY(-8px) rotateX(4deg)}
  .scene:hover .card{box-shadow:var(--shadow-lift)}

  /* ---- 正面 ---- */
  .front{display:flex;flex-direction:column;align-items:center;justify-content:center;background:transparent}
  .ring{
    width:150px;height:150px;border-radius:50%;
    border:2px dashed rgba(217,83,79,.45);
    display:flex;flex-direction:column;align-items:center;justify-content:center;
    margin-bottom:18px;background:#ffffff;
    box-shadow:0 6px 16px rgba(168,58,53,.16), inset 0 2px 6px rgba(255,255,255,.9);
  }
  .letter{font-size:40px;font-weight:800;color:var(--accent2);letter-spacing:2px;line-height:1.1;text-align:center;max-width:170px;word-break:break-word}
  .letter.long{font-size:19px;letter-spacing:.5px}
  .letter.mid{font-size:28px;letter-spacing:1px}
  .ipa-in{margin-top:4px;font-size:17px;color:var(--accent);font-family:"Segoe UI",Consolas,serif;font-weight:600}
  .kind{
    margin-top:14px;padding:3px 14px;border-radius:12px;
    background:var(--accent);color:#fff;font-size:13px;font-weight:600;letter-spacing:1px;
    box-shadow:0 4px 10px rgba(168,58,53,.30);
  }
  .hint{position:absolute;bottom:16px;color:#b39d97;font-size:11.5px;letter-spacing:1px}

  /* ---- 播放按钮 ---- */
  .play{
    margin-top:18px;
    display:flex;align-items:center;gap:8px;
    padding:9px 22px;border-radius:24px;cursor:pointer;
    border:1px solid rgba(239,83,80,.55);
    background:rgba(239,83,80,.15);
    backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);
    color:#a83a35;font-size:13.5px;font-weight:700;letter-spacing:1px;
    box-shadow:0 4px 12px rgba(239,83,80,.22), inset 0 1px 3px rgba(255,255,255,.55);
    transition:transform .18s, box-shadow .18s, background .18s;
    user-select:none;
  }
  .play:hover{
    transform:translateY(-2px) scale(1.03);
    background:rgba(239,83,80,.28);
    box-shadow:0 8px 20px rgba(239,83,80,.35), inset 0 1px 3px rgba(255,255,255,.7);
  }
  .play:active{transform:scale(.96)}
  .play .spk{font-size:16px;line-height:1}
  .play.speaking{animation:pulse 1s ease-in-out infinite}
  @keyframes pulse{
    0%,100%{box-shadow:0 4px 12px rgba(239,83,80,.22), inset 0 1px 3px rgba(255,255,255,.55)}
    50%{box-shadow:0 4px 20px rgba(239,83,80,.6), inset 0 1px 3px rgba(255,255,255,.7)}
  }

  /* ---- 记忆度按钮 ---- */
  .memo{margin-top:14px;display:flex;gap:10px;user-select:none}
  .m{
    padding:6px 14px;border-radius:16px;cursor:pointer;
    font-size:13px;font-weight:600;letter-spacing:.5px;
    border:1px solid #edd5d0;background:rgba(255,255,255,.75);
    color:#75605b;transition:all .15s;
  }
  .m:hover{transform:translateY(-1px);border-color:#d99a90}
  .m.on-know{background:#3f9d6b;border-color:#3f9d6b;color:#fff;box-shadow:0 3px 8px rgba(47,125,85,.30)}
  .m.on-half{background:#d19a3d;border-color:#d19a3d;color:#fff;box-shadow:0 3px 8px rgba(160,110,30,.30)}
  .m.on-forget{background:#c2685c;border-color:#c2685c;color:#fff;box-shadow:0 3px 8px rgba(150,70,60,.30)}

  /* ---- 背面 ---- */
  .back{transform:rotateY(180deg);display:flex;flex-direction:column}
  .back::before{content:"";position:absolute;left:0;right:0;top:0;height:6px;background:var(--accent)}
  .back-inner{flex:1;overflow-y:scroll;padding:18px 18px 14px}
  .back-inner::-webkit-scrollbar{width:8px}
  .back-inner::-webkit-scrollbar-track{background:#f7ece9;border-radius:4px}
  .back-inner::-webkit-scrollbar-thumb{background:#d9aca6;border-radius:4px}
  .back-inner::-webkit-scrollbar-thumb:hover{background:#d99a90}
  .bhead{text-align:center;padding-bottom:10px;border-bottom:1px dashed #ecd7d2;margin-bottom:10px}
  .bword{font-size:26px;font-weight:800;color:var(--accent2)}
  .bipa{color:var(--accent);font-size:16px;margin-top:3px;font-family:"Segoe UI",Consolas,serif}
  .row{margin:8px 0;font-size:15px;line-height:1.7}
  .lab{
    display:inline-block;min-width:48px;margin-right:8px;
    font-size:13px;font-weight:700;color:#fff;text-align:center;
    padding:1.5px 9px;border-radius:10px;vertical-align:2px;
    background:var(--accent);
  }
  .lab.lab-cat{background:#e07b56}
  .lab.lab-note{background:#d19a3d}
  .lab.lab-kind{background:#b98a80}
  .lab.lab-cnt{background:#a08b85}
  .val{color:var(--ink)}
  .ph-word{
    display:inline-block;margin:2px 6px 2px 0;padding:1px 9px;border-radius:10px;
    background:rgba(239,83,80,.10);border:1px solid rgba(239,83,80,.35);
    color:#a83a35;font-size:14.5px;font-weight:600;cursor:pointer;
    transition:background .15s,transform .15s;user-select:none;
  }
  .ph-word:hover{background:rgba(239,83,80,.25);transform:translateY(-1px)}
  .flipback{text-align:center;color:#b3a29d;font-size:12px;padding:7px 0 9px;border-top:1px dashed #ecd7d2;letter-spacing:1px}
  .noresult{text-align:center;color:var(--sub);font-size:15px;padding:60px 0;display:none}
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <header>
      <h1>红火箭分级阅读自然拼读</h1>
      <div class="subtitle">RED ROCKET READERS · 拼读卡片</div>
    </header>
    <div class="searchbar">
      <div class="searchbox">
        <span class="icon">🔍</span>
        <input id="q" type="text" placeholder="模糊搜索拼读，如 oo / moon / /æ/ …" autocomplete="off">
        <button class="clear" id="clear" title="清空">×</button>
      </div>
      <div class="catbtns" id="catBtns">
        <button class="cbtn" data-cat="字母音">字母音</button>
        <button class="cbtn" data-cat="短元音">短元音</button>
        <button class="cbtn" data-cat="辅音组合与特殊发音">辅音组合</button>
        <button class="cbtn" data-cat="长元音与元音组合">长元音</button>
        <button class="cbtn" data-cat="多音节词拼读与词缀">多音节</button>
      </div>
      <div class="sortbtns">
        <button id="btnRandom" class="sbtn" title="点击随机打乱卡片顺序">🔀 随机排序</button>
        <button id="btnAlpha" class="sbtn" title="按字母 A→Z 排序；再点一次恢复分类顺序">🔤 字母排序</button>
      </div>
    </div>
    <div class="filterbar">
      <span class="flab">按熟悉度筛选：</span>
      <button class="fbtn" data-mf="know">会了</button>
      <button class="fbtn" data-mf="half">半熟</button>
      <button class="fbtn" data-mf="forget">忘了</button>
    </div>
    <div class="count" id="count"></div>
  </div>

  <div class="grid" id="grid"></div>
  <div class="noresult" id="noresult">没有找到匹配的拼读卡片 🐾</div>
</div>

<script>
const WORDS = __DATA__;

function esc(s){return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}

function buildCard(w){
  const exHtml = w.examples.map(e=>`<span class="ph-word" data-say="${esc(e)}">${esc(e)}</span>`).join("");
  const noteHtml = w.notes.length ? `<div class="row"><span class="lab lab-note">备注</span><span class="val">${esc(w.notes.join("；"))}</span></div>` : "";
  const lc = w.letter.length > 4 ? "letter long" : (w.letter.length > 2 ? "letter mid" : "letter");
  return `
    <div class="card">
      <div class="face front">
        <div class="ring"><div class="${lc}">${esc(w.letter)}</div><div class="ipa-in">${esc(w.ipa)}</div></div>
        <div class="kind">${esc(w.cat)} · ${esc(w.sub)}</div>
        <div class="play" data-word="${esc(w.examples.slice(0,3).join(", "))}"><span class="spk">🔊</span>例词发音</div>
        <div class="memo" data-word="${esc(w.name)}">
          <span class="m" data-m="know">会</span>
          <span class="m" data-m="half">半熟</span>
          <span class="m" data-m="forget">忘了</span>
        </div>
        <div class="hint">— 点击卡片翻面 —</div>
      </div>
      <div class="face back">
        <div class="back-inner">
          <div class="bhead">
            <div class="bword">${esc(w.name)}</div>
            <div class="bipa">${esc(w.kind)}&nbsp;&nbsp;${esc(w.ipa)}</div>
          </div>
          <div class="row"><span class="lab lab-cat">分类</span><span class="val">${esc(w.cat)} · ${esc(w.sub)}</span></div>
          <div class="row"><span class="lab">例词</span><span class="val">${exHtml}</span></div>
          ${noteHtml}
          <div class="row"><span class="lab lab-cnt">课文</span><span class="val">在红火箭课文中出现，共 ${w.count} 个例词</span></div>
        </div>
        <div class="flipback">— 点击返回 —</div>
      </div>
    </div>`;
}

/* 懒加载 */
const grid=document.getElementById("grid");
const scenes=WORDS.map((w,i)=>{
  const s=document.createElement("div");
  s.className="scene";
  s.dataset.idx=i;
  s.dataset.cat=w.cat;
  s.dataset.key=w.name+"|"+w.ipa+"|"+w.examples.join(" ")+"|"+w.notes.join(" ")+"|"+w.cat+"|"+w.sub;
  return s;
});
function fillScene(s){
  if(s.dataset.filled) return;
  s.dataset.filled="1";
  s.innerHTML=buildCard(WORDS[+s.dataset.idx]);
  applyMemo(WORDS[+s.dataset.idx].name,s);
}
const io=new IntersectionObserver(entries=>{
  entries.forEach(e=>{
    if(e.isIntersecting){ fillScene(e.target); io.unobserve(e.target); }
  });
},{rootMargin:"900px 0px"});
scenes.forEach(s=>io.observe(s));

/* JS 瀑布流 */
let cols=[];
let order=WORDS.map((_,i)=>i);
let sortMode="orig";
function colCount(){
  const w=window.innerWidth;
  return w<=640?1:(w<=980?2:3);
}
function distribute(){
  const n=colCount();
  if(n===cols.length) return;
  grid.innerHTML="";
  cols=[];
  for(let i=0;i<n;i++){
    const c=document.createElement("div");
    c.className="col";
    grid.appendChild(c); cols.push(c);
  }
  order.forEach((idx,i)=>cols[i%n].appendChild(scenes[idx]));
}

/* 排序 */
const btnRandom=document.getElementById("btnRandom");
const btnAlpha=document.getElementById("btnAlpha");
function refreshView(){
  btnRandom.classList.toggle("active",sortMode==="rand");
  btnAlpha.classList.toggle("active",sortMode==="alpha");
  cols.forEach(c=>c.innerHTML="");
  const n=colCount();
  order.forEach((idx,i)=>cols[i%n].appendChild(scenes[idx]));
  update();
}
btnRandom.addEventListener("click",()=>{
  order=WORDS.map((_,i)=>i);
  for(let i=order.length-1;i>0;i--){
    const j=Math.floor(Math.random()*(i+1));
    [order[i],order[j]]=[order[j],order[i]];
  }
  sortMode="rand"; refreshView();
});
btnAlpha.addEventListener("click",()=>{
  if(sortMode==="alpha"){
    order=WORDS.map((_,i)=>i); sortMode="orig";
  }else{
    order=WORDS.map((_,i)=>i)
      .sort((a,b)=>WORDS[a].letter.localeCompare(WORDS[b].letter,undefined,{sensitivity:"base"}));
    sortMode="alpha";
  }
  refreshView();
});

/* 翻转 + 发音 + 记忆度 */
grid.addEventListener("click",e=>{
  const pw=e.target.closest(".ph-word");
  if(pw){ speak(pw.dataset.say, null); return; }
  const play=e.target.closest(".play");
  if(play){ speak(play.dataset.word,play); return; }
  const mb=e.target.closest(".m");
  if(mb){ setMemo(mb.parentElement.dataset.word, mb.dataset.m); return; }
  const card=e.target.closest(".card");
  if(card) card.classList.toggle("flipped");
});

/* 记忆度 */
const MEMO_KEY="rocket_phonics_memo";
let memo={};
try{ memo=JSON.parse(localStorage.getItem(MEMO_KEY)||"{}"); }catch(_){ memo={}; }
const ON={know:"on-know",half:"on-half",forget:"on-forget"};
const WORD_IDX=new Map(WORDS.map((w,i)=>[w.name,i]));
function applyMemo(name,scene){
  scene = scene || scenes[WORD_IDX.get(name)];
  if(!scene || !scene.dataset.filled) return;
  const cur=memo[name];
  scene.querySelectorAll(".m").forEach(el=>{
    el.className="m"+(cur&&ON[cur]===ON[el.dataset.m]?" "+ON[el.dataset.m]:"");
  });
}
function setMemo(name,val){
  memo[name] = (memo[name]===val) ? undefined : val;
  if(!memo[name]) delete memo[name];
  try{ localStorage.setItem(MEMO_KEY,JSON.stringify(memo)); }catch(_){}
  applyMemo(name);
  update();
}
function memoStats(){
  let know=0,half=0,forget=0;
  for(const v of Object.values(memo)){
    if(v==="know") know++;
    else if(v==="half") half++;
    else if(v==="forget") forget++;
  }
  return `（其中会了 ${know} 个，半熟 ${half} 个，忘了 ${forget} 个）`;
}

/* 分类多选筛选 */
const catSet=new Set();
document.querySelectorAll(".cbtn").forEach(b=>{
  b.addEventListener("click",()=>{
    const c=b.dataset.cat;
    if(catSet.has(c)){ catSet.delete(c); b.classList.remove("active"); }
    else{ catSet.add(c); b.classList.add("active"); }
    update();
  });
});

/* 熟悉度筛选（多选） */
const memoFilter=new Set();
document.querySelectorAll(".fbtn").forEach(b=>{
  b.addEventListener("click",()=>{
    const mf=b.dataset.mf;
    if(memoFilter.has(mf)){ memoFilter.delete(mf); b.classList.remove("active"); }
    else{ memoFilter.add(mf); b.classList.add("active"); }
    update();
  });
});

/* 发音：Web Speech API + 在线兜底（本地无声自动切换） */
let enVoice=null;
function pickVoice(){
  const vs=speechSynthesis.getVoices();
  enVoice = vs.find(v=>/^en(-|_)(GB|US)$/i.test(v.lang) && /female|Google|Samantha|Serena|Zira|Hazel|Libby/i.test(v.name))
         || vs.find(v=>/^en(-|_)GB$/i.test(v.lang))
         || vs.find(v=>/^en/i.test(v.lang)) || null;
}
if("speechSynthesis" in window){
  pickVoice();
  speechSynthesis.onvoiceschanged=pickVoice;
}
let onlineAudio=null;
function playOnline(text,btn){
  try{
    if(onlineAudio){try{onlineAudio.pause();}catch(e){}}
    const a=new Audio("https://fanyi.baidu.com/gettts?lan=en&text="+encodeURIComponent(text)+"&spd=3&source=web&t="+Date.now());
    onlineAudio=a;
    if(btn){
      a.onended=()=>btn.classList.remove("speaking");
      a.onerror=()=>btn.classList.remove("speaking");
    }
    const p=a.play();
    if(p&&p.catch)p.catch(()=>{if(btn)btn.classList.remove("speaking");});
  }catch(e){ if(btn)btn.classList.remove("speaking"); }
}
function speak(word,btn){
  if(!("speechSynthesis" in window)){ playOnline(word,btn); return; }
  speechSynthesis.cancel();
  const vs=speechSynthesis.getVoices();
  if(!vs.some(v=>/^en/i.test(v.lang||""))){ playOnline(word,btn); return; }
  const u=new SpeechSynthesisUtterance(word);
  u.lang=enVoice?enVoice.lang:"en-GB"; if(enVoice) u.voice=enVoice;
  u.rate=0.75;
  u.pitch=1.05;
  let started=false,usedOnline=false;
  const fallback=()=>{
    if(usedOnline)return; usedOnline=true;
    try{speechSynthesis.cancel();}catch(e){}
    playOnline(word,btn);
  };
  u.onstart=()=>{started=true;};
  u.onend=()=>{ if(!usedOnline&&btn)btn.classList.remove("speaking"); };
  u.onerror=()=>fallback();
  if(btn)btn.classList.add("speaking");
  speechSynthesis.speak(u);
  setTimeout(()=>{ if(!started) fallback(); },1500);
}

/* 搜索 + 分类筛选 + 熟悉度筛选 */
const q=document.getElementById("q"), clear=document.getElementById("clear");
const count=document.getElementById("count"), noresult=document.getElementById("noresult");
function update(){
  const raw=q.value.trim().toLowerCase();
  clear.style.display=raw?"block":"none";
  const visible=[];
  for(const idx of order){
    const s=scenes[idx];
    const w=WORDS[idx];
    const key=s.dataset.key.toLowerCase();
    if(raw && !key.includes(raw)) continue;
    if(catSet.size && !catSet.has(w.cat)) continue;
    if(memoFilter.size && !(memo[w.name] && memoFilter.has(memo[w.name]))) continue;
    visible.push(s);
  }
  const n=colCount();
  cols.forEach(c=>c.innerHTML="");
  visible.forEach((s,i)=>cols[i%n].appendChild(s));
  count.textContent = (raw||catSet.size||memoFilter.size ? `匹配到 ${visible.length} 张卡片` : `共 ${WORDS.length} 张卡片`) + memoStats();
  noresult.style.display=visible.length?"none":"block";
}
q.addEventListener("input",update);
clear.addEventListener("click",()=>{q.value="";update();q.focus()});
distribute();
update();
let lastCols=colCount();
window.addEventListener("resize",()=>{
  const n=colCount();
  if(n!==lastCols){ lastCols=n; distribute(); update(); }
});
</script>
</body>
</html>
"""

html = HTML.replace('__DATA__', DATA)
open(r'D:\YoYo\YoYo-study\YoYo-study\Phonics\phonics.html', 'w', encoding='utf-8').write(html)
print('phonics.html 生成完成，大小 KB:', len(html.encode())//1024)
