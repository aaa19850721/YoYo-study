# -*- coding: utf-8 -*-
"""为 Polaris 72 本绘本生成三步互动 HTML：盲听整本 / 连贯跟读 / 合书复述。"""
import json, os, re, sys, html as htmlmod
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gloss_supplement import SUPPLEMENT, NAME_CN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.dirname(os.path.abspath(__file__))
POLARIS = os.path.join(ROOT, 'Polaris', 'Polaris_Phonics')

wi = json.load(open(os.path.join(ROOT, '_grammar/gen_rrr/data/word_index.json'), encoding='utf-8'))
align = json.load(open(os.path.join(DATA, 'alignment.json'), encoding='utf-8'))

POS_MAP = {
    'n.':'n. 名词','v.':'v. 动词','adj.':'adj. 形容词','adv.':'adv. 副词',
    'num.':'num. 数词','det.':'det. 限定词','pron.':'pron. 代词','prep.':'prep. 介词',
    'conj.':'conj. 连词','interj.':'interj. 感叹词','aux.v.':'v. 助动词','mod.v.':'v. 情态动词','art.':'det. 冠词'
}

def base_word(w):
    """还原常见屈折变化到词库里的原形。"""
    cands=[w]
    if w.endswith("'s"): cands.append(w[:-2])
    if w.endswith('ies'): cands.append(w[:-3]+'y')
    if w.endswith('es'): cands += [w[:-2], w[:-1]]
    if w.endswith('s'): cands.append(w[:-1])
    if w.endswith('ing'): cands += [w[:-3], w[:-3]+'e']
    if w.endswith('ed'): cands += [w[:-2], w[:-1], w[:-3]]
    return cands

def lookup(w):
    """返回 (ipa, pos, mean) 或 None。"""
    lw = w.lower()
    # 缩写/短语先查补充词库（整词）
    if lw in SUPPLEMENT:
        return SUPPLEMENT[lw]
    # 主词库精确匹配
    if lw in wi and wi[lw]:
        e = wi[lw]
        return (e.get('ipa',''), POS_MAP.get(e.get('abbr',''), e.get('abbr','')+' 词'), e.get('cn',''))
    # 屈折变化
    for b in base_word(lw)[1:]:
        if b in wi and wi[b] and len(b) >= 2:
            e = wi[b]
            pos = POS_MAP.get(e.get('abbr',''), e.get('abbr',''))
            mean = e.get('cn','')
            if pos.startswith('n.'): mean = mean + '（'+w+' 为复数/变形）'
            elif pos.startswith('v.'): mean = mean + '（'+w+' 为变形）'
            return (e.get('ipa',''), pos, mean)
    # 人名
    if lw in NAME_CN:
        return ('', 'n. 专有名词', '人名：'+NAME_CN[lw])
    if w and w[0].isupper() and len(w) > 2:
        return ('', 'n. 专有名词', '专有名词（人名/地名）')
    return None

def build_gloss(body, keys, sights):
    """构建本书 GLOSS：正文单词/短语 + key words + sight words。"""
    words = []
    for s in body:
        words += re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", s)
    for k in keys + sights:
        words += re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", k)
    uniq = []
    for w in words:
        if w.lower() not in [u.lower() for u in uniq]:
            uniq.append(w)
    gloss = {}
    # 短语（长度降序，先加入）
    phrases = [p for p in SUPPLEMENT if ' ' in p or "'" in p or p.endswith("'s")]
    text_low = ' '.join(body).lower()
    for p in phrases:
        if p in text_low and p.replace("'", "") in text_low.replace("'", ''):
            gloss[p.lower()] = SUPPLEMENT[p]
    for w in uniq:
        r = lookup(w)
        if r and w.lower() not in gloss:
            gloss[w.lower()] = r
    return gloss

def js_str(s):
    return json.dumps(s, ensure_ascii=False)

def esc_html(s):
    return htmlmod.escape(s, quote=False)

def build_html(rec, path):
    eng = rec['eng']
    s = open(path, encoding='utf-8').read()
    # 提取 header 信息（title / subtitle / badges / phonics）
    title_m = re.search(r'<div class="title">(.*?)</div>', s, re.S)
    sub_m = re.search(r'<div class="subtitle">(.*?)</div>', s, re.S)
    badge_m = re.search(r'<div class="badges">(.*?)</div>', s, re.S)
    title = title_m.group(1) if title_m else eng
    sub_full = sub_m.group(1) if sub_m else '丽声北极星自然拼读绘本'
    sub_cn = sub_full.split(' · ')[0] if ' · ' in sub_full else sub_full
    badges = badge_m.group(1) if badge_m else '<span class="badge">丽声北极星自然拼读绘本</span>'
    # phonics 要点
    kp = re.search(r'<div class="keypoint"><b>拼读要点：</b>(.*?)</div>', s, re.S)
    phonics_tip = kp.group(1) if kp else '读的时候留意含本级别目标音的单词。'

    # PAGES / AUDIO
    pages_m = re.search(r'const PAGES=(\[.*?\]);', s, re.S)
    pages = json.loads(pages_m.group(1)) if pages_m else []
    audio_m = re.search(r'const AUDIO_SRC="([^"]*)";', s)
    audio_src = audio_m.group(1) if audio_m else ''
    silent_m = re.search(r'const SILENT_PAGES=new Set\(\[(.*?)\]\);', s)
    silent = [int(x) for x in re.findall(r'\d+', silent_m.group(1))] if silent_m else []
    has_audio = bool(audio_src)

    al = align.get(eng)
    if not al:
        print('NO ALIGN', eng); return False
    body = al['body']; pidx = al['pages']
    if len(pidx) != len(body):
        print('ALIGN LEN MISMATCH', eng); return False
    # 确保 pad
    while len(pages) < max(pidx, default=-1)+1:
        pages.append('')
    # 每段的图片 & 音频
    segimgs = [pages[i] if 0 <= i < len(pages) else '' for i in pidx]
    n = len(body)
    # 只有当页音频文件真实存在时才引用（5 本书只有整本音频、没有逐页音频）
    audio_dir = os.path.join(os.path.dirname(path), 'audio')
    def page_audio_exists(idx):
        return os.path.isfile(os.path.join(audio_dir, 'p'+str(idx+1).zfill(2)+'.mp3'))
    has_page_audio = all(page_audio_exists(i) for i in pidx)
    page_audio = [('audio/p'+str(i+1).zfill(2)+'.mp3') if has_page_audio else '' for i in pidx]
    seg_silent = [1 if (i in silent or not has_page_audio) else 0 for i in pidx]

    gloss = build_gloss(body, rec.get('keys',[]), rec.get('sights',[]))
    gloss_js = []
    for k in sorted(gloss, key=lambda x: -len(x)):
        ipa, pos, mean = gloss[k]
        gloss_js.append('  '+js_str(k)+':{ipa:'+js_str(ipa)+',pos:'+js_str(pos)+',mean:'+js_str(mean)+'}')
    gloss_src = 'const GLOSS={\n'+',\n'.join(gloss_js)+'\n};' if gloss_js else 'const GLOSS={};'

    # ----- 生成 HTML -----
    out = []
    out.append('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<title>'+esc_html(eng)+' · 互动复习</title>')
    out.append('''<style>
:root{--bg:#f7f4ff;--ink:#2b2233;--muted:#7b7180;--card:#fff;--red:#e5484d;--green:#3fae7a;--blue:#4a8fe7;--purple:#8b6fd6;--pink:#f2779a;--line:#e7dff3;--shadow:0 6px 22px rgba(90,60,140,.10);--radius:18px}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Arial,"PingFang SC","Microsoft YaHei",system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.6;background-image:radial-gradient(#e8ddff 1.5px,transparent 1.5px);background-size:26px 26px}
.wrap{max-width:1000px;margin:0 auto;padding:18px 16px 70px}
header{text-align:center;padding:12px 8px 14px}
.title{font-size:30px;font-weight:900;letter-spacing:.5px;background:linear-gradient(90deg,var(--purple),var(--pink));-webkit-background-clip:text;background-clip:text;color:transparent}
.subtitle{color:var(--muted);font-size:12pt;margin-top:2px}
.badges{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:10px}
.badge{background:#fff;border:1px solid var(--line);border-radius:999px;padding:5px 13px;font-size:12pt;color:var(--muted);box-shadow:var(--shadow)}
.badge b{color:var(--purple)}
.review-banner{background:linear-gradient(135deg,#efe7ff,#fdeaf3);border:2px solid #d9c8f5;border-radius:var(--radius);padding:12px 18px;margin:14px 0;text-align:center;font-size:12pt;color:#5b4478}
.review-banner b{color:var(--purple)}
.stepper{display:flex;gap:6px;margin-bottom:18px;overflow-x:auto;padding-bottom:4px}
.step{flex:1;min-width:130px;background:#fff;border:2px solid var(--line);border-radius:14px;padding:10px 8px;text-align:center;cursor:pointer;transition:.18s;position:relative}
.step:hover{transform:translateY(-2px)}
.step .si{font-size:20px}
.step .sn{font-size:12pt;font-weight:700;margin-top:2px}
.step .st{font-size:12pt;color:var(--muted)}
.step.active{border-color:var(--purple);box-shadow:var(--shadow)}
.step.done{background:linear-gradient(160deg,#eefaf3,#dcf3e7);border-color:var(--green)}
.step.done::after{content:"✓";position:absolute;top:-8px;right:-6px;width:22px;height:22px;border-radius:50%;background:var(--green);color:#fff;font-size:12pt;font-weight:900;display:flex;align-items:center;justify-content:center}
.sp{display:none;animation:fade .3s ease}
.sp.active{display:block}
@keyframes fade{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.step-card{background:#fff;border-radius:var(--radius);box-shadow:var(--shadow);padding:22px;border:2px solid var(--line)}
.step-head{display:flex;align-items:center;gap:12px;margin-bottom:4px}
.step-head .big{font-size:34px}
.step-head h2{font-size:22px;font-weight:900}
.step-meta{display:flex;gap:8px;margin:8px 0 14px;flex-wrap:wrap}
.chip-t{background:#f3eaff;color:#7c3fa8;border-radius:999px;padding:3px 11px;font-size:12pt;font-weight:700}
.chip-t.g{background:#e7f7ef;color:#1f8a5c}
.step-desc{color:var(--muted);font-size:12pt;margin-bottom:16px}
.keypoint{background:#faf7ff;border-left:4px solid var(--purple);border-radius:8px;padding:10px 14px;font-size:12pt;color:#6a5288;margin:14px 0}
.keypoint b{color:var(--purple)}
.done-btn{display:block;margin:20px auto 0;border:none;border-radius:12px;padding:11px 26px;font-weight:800;font-size:12pt;cursor:pointer;color:#fff;background:linear-gradient(135deg,var(--green),#63c996);box-shadow:var(--shadow)}
.done-btn:hover{filter:brightness(1.05)}
.done-btn.marked{background:#e7f7ef;color:var(--green);border:2px solid var(--green)}
.btn{border:none;border-radius:12px;padding:10px 18px;font-weight:700;font-size:12pt;cursor:pointer;color:#fff;background:linear-gradient(135deg,var(--purple),var(--pink));box-shadow:var(--shadow);transition:.15s}
.btn:hover{transform:translateY(-2px);filter:brightness(1.05)}
.btn.ghost{background:#fff;color:#6d28d9;border:2px solid var(--purple)}
.btn.sm{padding:7px 12px;font-size:12pt}
.toolrow{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap;justify-content:center}
.blind-toggle{display:flex;align-items:center;gap:10px;justify-content:center;background:#eef4fd;border-radius:12px;padding:10px;margin-bottom:14px;font-size:12pt;color:#2c6fc4;font-weight:700}
.switch{position:relative;width:46px;height:26px;background:#cbd5e1;border-radius:999px;cursor:pointer;transition:.2s}
.switch::after{content:"";position:absolute;top:3px;left:3px;width:20px;height:20px;background:#fff;border-radius:50%;transition:.2s}
.switch.on{background:var(--blue)}.switch.on::after{left:23px}
.listen-stage{background:linear-gradient(160deg,#eef4fd,#f0e9ff);border-radius:16px;padding:18px 16px}
.listen-text{font-size:22px;font-weight:900;line-height:1.6;text-align:center;margin:6px 0 4px}
.listen-text.blur{filter:blur(9px);user-select:none;color:#9bb4d6}
.seg-view{overflow-x:auto;scroll-snap-type:x mandatory;border-radius:16px;scrollbar-width:none;-ms-overflow-style:none}
.seg-view::-webkit-scrollbar{display:none}
.seg-track{display:flex;gap:14px}
.seg-card{position:relative;flex:0 0 100%;scroll-snap-align:center;background:#fff;border:2px solid var(--line);border-radius:14px;padding:14px 16px;box-sizing:border-box}
.slider-wrap{display:flex;align-items:center;gap:8px}
.slider-wrap .seg-view{flex:1;min-width:0}
.slider-arrow{flex:0 0 auto;width:48px;height:48px;border-radius:50%;border:2px solid var(--line);background:#fff;font-size:24px;color:var(--ink);cursor:pointer;transition:.15s;user-select:none;line-height:1}
.slider-arrow:hover:not(:disabled){transform:scale(1.1);border-color:var(--purple);color:var(--purple)}
.slider-arrow:disabled{opacity:.3;cursor:default}
.seg-pos{display:block;margin:10px auto 0;font-size:12pt;font-weight:800;color:var(--purple);min-width:110px;text-align:center}
.seg-card .seg-t{font-size:12pt;font-weight:800;color:var(--purple);margin-bottom:8px}
.seg-pics{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-bottom:10px}
.seg-pics img{width:100%;max-width:520px;height:auto;border-radius:8px;box-shadow:var(--shadow);border:2px solid #fff}
.seg-en{font-size:22px;font-weight:900;line-height:1.7;text-align:center;margin:4px 0 2px}
.seg-cn{font-size:12pt;color:var(--muted);font-weight:600;text-align:center;line-height:1.5;margin-top:8px}
.seg-ctrl{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;justify-content:center;align-items:center}
.icon-btn{width:42px;height:42px;flex:none;border:none;border-radius:50%;background:var(--blue);color:#fff;font-size:12pt;cursor:pointer;box-shadow:var(--shadow)}
.icon-btn.bookaudio{background:#0ea5e9}
.icon-btn.playing{animation:pulse .8s infinite;background:#0284c7}
.icon-btn.score{background:#8b5cf6}
.noaudio{display:inline-block;font-size:11pt;color:var(--muted);background:#f3f0f8;border-radius:999px;padding:9px 15px}
@keyframes pulse{50%{transform:scale(1.12)}}
.gloss-tok{cursor:pointer;border-bottom:1px dashed var(--purple);padding-bottom:1px;border-radius:3px}
.gloss-tok:hover{background:#faf7ff}
.gloss-card{position:absolute;display:none;width:280px;max-width:calc(100% - 16px);background:#EAF3DE;border:1px solid #C0DD97;border-radius:14px;padding:12px 14px;z-index:20;box-shadow:0 8px 24px rgba(60,100,30,.16)}
.gc-head{display:flex;align-items:center;justify-content:space-between;gap:12px}
.gc-term{font-size:18px;font-weight:900;color:#173404}
.gc-spk{flex:none;width:28px;height:28px;border:1px solid #C0DD97;background:#fff;color:#3B6D11;border-radius:8px;display:flex;align-items:center;justify-content:center;cursor:pointer}
.gc-spk.playing{background:#3B6D11;color:#fff}
.gc-meta{display:flex;align-items:center;gap:8px;margin-top:4px;flex-wrap:wrap}
.gc-ipa{font-size:13px;color:#3B6D11;font-weight:700}
.gc-pos{display:inline-block;font-size:11px;padding:2px 8px;border-radius:999px;background:#fff;color:#3B6D11;font-weight:800}
.gc-mean{font-size:14px;margin-top:8px;color:#173404;font-weight:800}
.retell-box{background:#faf7ff;border-radius:16px;padding:20px;text-align:center;border:2px dashed var(--purple)}
.retell-box .hint{font-size:12pt;color:var(--muted);margin-bottom:12px}
.book-closed{background:#fff;border-radius:14px;padding:18px;margin-top:8px;text-align:center;border:2px solid var(--line)}
.book-closed h4{font-size:12pt;margin-bottom:10px}
.seg-card .story-cn{font-size:12pt;color:var(--muted);font-weight:700;text-align:center;line-height:1.5;margin-top:8px}
.seg-card .story-reveal{display:none;margin-top:8px;background:#fff8f8;border-radius:10px;padding:10px}
.seg-card.revealed .story-reveal{display:block}
.seg-card .story-en{font-size:12pt;font-weight:800;color:#b91c1c;text-align:center;line-height:1.5;word-break:break-word}
.story-hide{display:block;margin:8px auto 0;border:1.5px solid var(--purple);background:#fff;color:var(--purple);border-radius:8px;padding:3px 9px;font-size:12pt;font-weight:700;cursor:pointer}
#storyTrack .seg-pics img{cursor:pointer}
.retell-word{font-size:12pt;color:var(--muted);margin-top:10px;min-height:24px;font-weight:700;text-align:center}
@media(max-width:640px){.slider-arrow{width:40px;height:40px;font-size:20px}.title{font-size:24px}.step{min-width:115px}}
</style>
<style id="yyHomeStyle">
#yyHomeBtn{position:fixed;right:18px;top:16px;z-index:9999;display:inline-flex;align-items:center;gap:7px;padding:9px 15px;border-radius:999px;background:#fff;color:#6b4fc4;border:2px solid #ded0ff;box-shadow:0 6px 18px rgba(80,55,150,.18);font-size:14pt;font-weight:800;text-decoration:none;transition:transform .18s,box-shadow .18s,background .18s;-webkit-tap-highlight-color:transparent}
#yyHomeBtn:hover{transform:translateY(-2px);background:#f8f4ff;box-shadow:0 10px 24px rgba(80,55,150,.26)}
#yyHomeBtn:active{transform:translateY(0)}
#yyHomeBtn svg{width:16px;height:16px;flex:none}
@media(max-width:520px){#yyHomeBtn{right:10px;top:10px;padding:9px 12px;font-size:14pt}}
</style>
</head>
<body>
<a id="yyHomeBtn" href="https://aaa19850721.github.io/YoYo-study/Polaris.html" title="返回主页"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2.6 2.5 11h2.8v9.4h5.3v-6h3v6h5.3V11h2.8L12 2.6z"/></svg>返回主页</a>
<div class="wrap">
<header>
<div class="title">'''+esc_html(title)+'''</div>
<div class="subtitle">'''+esc_html(sub_cn)+''' · 丽声北极星自然拼读绘本 · 互动复习</div>
<div class="badges">'''+badges+'''</div>
</header>
<div class="review-banner">📚 <b>复习三步走</b>：先盲听整本练耳朵 → 再连贯跟读读顺 → 最后合书复述讲出来。点右上角步骤可切换。</div>
<div class="stepper" id="stepper">
  <div class="step active" data-s="0"><div class="si">👂</div><div class="sn">1 盲听整本</div><div class="st">5 分钟</div></div>
  <div class="step" data-s="1"><div class="si">🗣️</div><div class="sn">2 连贯跟读</div><div class="st">8 分钟</div></div>
  <div class="step" data-s="2"><div class="si">💬</div><div class="sn">9 合书复述</div><div class="st">5 分钟</div></div>
</div>

<!-- ===== STEP 1 盲听整本 ===== -->
<section class="sp active" data-s="0">
<div class="step-card">
  <div class="step-head"><span class="big">👂</span><h2>第一步 · 盲听整本</h2></div>
  <div class="step-meta"><span class="chip-t b">5 分钟</span><span class="chip-t g">听力</span></div>
  <div class="step-desc">复习先练耳朵：<b>盖住文字只看图听音</b>，整本连贯听 1–2 遍，再点开关看文字核对。能听懂大意就算过关，不逐词翻译。</div>
  <div class="blind-toggle"><span>🙈 盲听模式（遮住文字，只看图听音）</span><div class="switch on" id="blindSw"></div></div>
  <div class="listen-stage">
    <div class="slider-wrap">
      <button type="button" class="slider-arrow" id="lPrev" aria-label="上一段">←</button>
      <div class="seg-view" id="lView"><div class="seg-track" id="lTrack"></div></div>
      <button type="button" class="slider-arrow" id="lNext" aria-label="下一段">→</button>
    </div>
    <span class="seg-pos" id="lPos"></span>
    <div class="toolrow">
      <button type="button" class="btn sm" id="listenAll">▶ 盲听整本（1 遍）</button>
      <button type="button" class="btn ghost sm" id="listenStop">⏹ 停止</button>
    </div>
  </div>
  <div class="keypoint"><b>复习要点：</b>故意遮住文字制造适度难度，逼大脑靠声音和图回忆——这是从"看懂"到"听懂"的关键。<span class="kp-phonics"></span></div>
  <button type="button" class="done-btn" data-step="0">✓ 完成这一步</button>
</div>
</section>

<!-- ===== STEP 2 连贯跟读 ===== -->
<section class="sp" data-s="1">
<div class="step-card">
  <div class="step-head"><span class="big">🗣️</span><h2>第二步 · 连贯跟读</h2></div>
  <div class="step-meta"><span class="chip-t">8 分钟</span><span class="chip-t g">流利度</span><span class="chip-t">'''+str(n)+''' 句正文</span></div>
  <div class="step-desc">一页一句，看图听音，跟着读出声音。点正文里<b>带虚线的单词</b>可弹出浅绿色词条卡（音标+词性+中文），点小喇叭听发音。先听范读，再自己读一遍，注意语音语调，不要一句一停。</div>
  <div class="slider-wrap">
    <button type="button" class="slider-arrow" id="segPrev" aria-label="上一段">←</button>
    <div class="seg-view" id="segView"><div class="seg-track" id="segTrack"></div></div>
    <button type="button" class="slider-arrow" id="segNext" aria-label="下一段">→</button>
  </div>
  <span class="seg-pos" id="segPos"></span>
  <div class="toolrow"><button type="button" class="btn sm" id="playAll">🔊 播放整本范读</button></div>
  <div class="keypoint"><b>复习要点：</b>从"读对"升级到"读顺"：按故事顺序连贯朗读，注意语气和节奏，不要一句一停。录一遍回听，听自己是否流畅、有感情。<span class="kp-phonics"></span></div>
  <button type="button" class="done-btn" data-step="1">✓ 完成这一步</button>
</div>
</section>

<!-- ===== STEP 9 合书复述 ===== -->
<section class="sp" data-s="2">
<div class="step-card">
  <div class="step-head"><span class="big">💬</span><h2>第九步 · 合书复述</h2></div>
  <div class="step-meta"><span class="chip-t g">5 分钟</span><span class="chip-t">输出</span></div>
  <div class="step-desc">合上书，<b>用自己的话把整本讲一遍</b>。先不看文字，看图回忆；卡住时再点图片显示英文。允许中英混说，重在敢讲、讲完整——把"看懂"变成"会用"。</div>
  <div class="retell-box">
    <div class="book-closed">
      <h4>看图提示（点图片显示英文，试着按顺序讲出来）</h4>
      <div class="slider-wrap">
        <button type="button" class="slider-arrow" id="storyPrev" aria-label="上一段">←</button>
        <div class="seg-view" id="storyView"><div class="seg-track" id="storyTrack"></div></div>
        <button type="button" class="slider-arrow" id="storyNext" aria-label="下一段">→</button>
      </div>
      <span class="seg-pos" id="storyPos"></span>
      <div class="retell-word" id="retellWord">点每张图看句子文字，试着自己按顺序讲出来</div>
    </div>
  </div>
  <div class="keypoint"><b>复习要点：</b>先敢说，再说准——用自己的话串起故事主线就是成功。允许中英混说，重点是把整本按顺序讲完整。</div>
  <button type="button" class="done-btn" data-step="2">✓ 完成这一步</button>
</div>
</section>
</div>
<script>
''')
    out.append('const TITLE='+js_str(eng)+';')
    out.append('const PAGES='+js_str(pages)+';')
    out.append('const SEGS='+js_str(body)+';')
    out.append('const SEG_IMGS='+js_str(segimgs)+';')
    out.append('const SEG_IMGS_CLEAN='+js_str([s.replace('pages/', 'pages_clean/').replace('.jpg', '.webp') for s in segimgs])+';')
    out.append('const SEG_AUDIO='+js_str(page_audio)+';')
    out.append('const SEG_SILENT='+js_str(seg_silent)+';')
    out.append('const AUDIO_SRC='+js_str(audio_src)+';')
    out.append(gloss_src)
    out.append(r'''
/* ===== 通用工具 ===== */
function escRe(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');}
function markGloss(en){
  var keys=Object.keys(GLOSS).sort(function(a,b){return b.length-a.length;});
  if(!keys.length)return en;
  var re=new RegExp('\\b('+keys.map(escRe).join('|')+')\\b','gi');
  return en.replace(re,function(m){
    var k=m.toLowerCase();
    return (k in GLOSS)?'<span class="gloss-tok" data-g="'+k+'">'+m+'</span>':m;
  });
}
function placeGloss(el,card,host){
  var r=el.getBoundingClientRect(),p=host.getBoundingClientRect();
  var left=Math.max(8,Math.min(r.left-p.left,p.width-card.offsetWidth-8));
  var above=r.top-p.top-card.offsetHeight-12;
  var below=r.bottom-p.top+12;
  var top=above>=8?above:Math.min(below,p.height-card.offsetHeight-8);
  card.style.left=left+'px';card.style.top=Math.max(8,top)+'px';
}
var synth=window.speechSynthesis;
function stopSpeak(){try{synth.cancel();}catch(e){}document.querySelectorAll('.playing').forEach(function(x){x.classList.remove('playing');});}
function playOnline(text,btn){
  try{
    var a=new Audio('https://fanyi.baidu.com/gettts?lan=en&text='+encodeURIComponent(text)+'&spd=3&source=web&t='+Date.now());
    a.onended=function(){if(btn)btn.classList.remove('playing');};
    a.onerror=function(){if(btn)btn.classList.remove('playing');};
    if(btn)btn.classList.add('playing');
    var p=a.play();if(p&&p.catch)p.catch(function(){if(btn)btn.classList.remove('playing');});
  }catch(e){if(btn)btn.classList.remove('playing');}
}
function speak(text,btn){
  stopSpeak();
  if(!text)return;
  var settled=false,started=false;
  var fin=function(){if(settled)return;settled=true;if(btn)btn.classList.remove('playing');};
  var fallback=function(){if(settled)return;settled=true;try{synth.cancel();}catch(e){}playOnline(text,btn);};
  try{
    if(synth.paused)synth.resume();
    var u=new SpeechSynthesisUtterance(text);u.lang='en-GB';u.rate=0.85;u.pitch=1.05;
    if(btn)btn.classList.add('playing');
    u.onstart=function(){started=true;};u.onend=fin;u.onerror=fallback;
    synth.speak(u);
    setTimeout(function(){if(!started&&!settled)fallback();},2000);
    setTimeout(fin,Math.min(20000,5000+text.length*300));
  }catch(e){fallback();}
}
/* ===== 步骤切换 ===== */
var KEY='polaris_phonics_3step_'+TITLE;
var state={steps:{}};
try{state=JSON.parse(localStorage.getItem(KEY)||'{"steps":{}}')||{steps:{}};}catch(e){state={steps:{}};}
function save(){try{localStorage.setItem(KEY,JSON.stringify(state));}catch(e){}}
var playbackToken=0;
function showStep(i){
  document.querySelectorAll('.step').forEach(function(s,k){s.classList.toggle('active',k===i);});
  document.querySelectorAll('.sp').forEach(function(s,k){s.classList.toggle('active',k===i);});
  playbackToken++;listeningAll=false;stopSpeak();stopAllAudio();window.scrollTo({top:0,behavior:'smooth'});
}
document.querySelectorAll('.step').forEach(function(s){s.onclick=function(){showStep(+s.dataset.s);};});
function refreshProgress(){
  document.querySelectorAll('.step').forEach(function(s,k){s.classList.toggle('done',!!state.steps[k]);});
}
document.querySelectorAll('.done-btn').forEach(function(b){
  var i=+b.dataset.step;
  if(state.steps[i]){b.classList.add('marked');b.textContent='✓ 已完成（点可取消）';}
  b.onclick=function(){state.steps[i]=!state.steps[i];save();refreshProgress();b.classList.toggle('marked',!!state.steps[i]);b.textContent=state.steps[i]?'✓ 已完成（点可取消）':'✓ 完成这一步';};
});
refreshProgress();
/* ===== 通用滑块 ===== */
function makeSlider(viewId,prevId,posId,nextId,count){
  var view=document.getElementById(viewId),pos=document.getElementById(posId),prev=document.getElementById(prevId),next=document.getElementById(nextId);
  var GAP=14,idx=0,timer=null;
  var X=function(i){return i*(view.clientWidth+GAP);};
  var upd=function(){pos.textContent='第 '+(idx+1)+' / '+count+' 段';prev.disabled=idx<=0;next.disabled=idx>=count-1;};
  var go=function(i){idx=Math.max(0,Math.min(count-1,i));view.scrollTo({left:X(idx),behavior:'smooth'});upd();};
  prev.onclick=function(){go(idx-1);};next.onclick=function(){go(idx+1);};
  view.addEventListener('scroll',function(){clearTimeout(timer);timer=setTimeout(function(){idx=Math.max(0,Math.min(count-1,Math.round(view.scrollLeft/(view.clientWidth+GAP))));upd();},120);});
  window.addEventListener('resize',function(){view.scrollTo({left:X(idx)});});
  upd();return go;
}
var glossCardHtml='<div class="gloss-card"><div class="gc-head"><span class="gc-term"></span><button type="button" class="gc-spk" aria-label="播放词条读音"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M4 9v6h4l5 4V5L8 9H4zm12.5 3a4.5 4.5 0 0 0-2.5-4v8a4.5 4.5 0 0 0 2.5-4z"/></svg></button></div><div class="gc-meta"><span class="gc-ipa"></span><span class="gc-pos"></span></div><div class="gc-mean"></div></div>';
/* ===== 第一步 盲听整本 ===== */
var blind=true;
document.getElementById('blindSw').classList.add('on');
document.getElementById('blindSw').onclick=function(){blind=!blind;this.classList.toggle('on',blind);applyBlind();};
function applyBlind(){document.querySelectorAll('#lTrack .listen-text').forEach(function(el){el.classList.toggle('blur',blind);});}
document.getElementById('lTrack').innerHTML=SEGS.map(function(en,i){
  var hasBook=SEG_AUDIO[i]&&!SEG_SILENT[i];
  return '<div class="seg-card"><div class="seg-t">第 '+(i+1)+' 段 · 盲听</div>'+
    '<div class="seg-pics"><img src="'+(SEG_IMGS_CLEAN[i]||'')+'" alt="第 '+(i+1)+' 段配图" loading="lazy"></div>'+
    '<div class="listen-text'+(blind?' blur':'')+'">'+escHtml(en)+'</div>'+
    '<div class="seg-ctrl">'+
      '<button type="button" class="icon-btn" title="听这一段（在线发音）" data-ls="'+i+'">🔊</button>'+
      (hasBook?'<button type="button" class="icon-btn bookaudio" title="播放本段原书音频" data-la="'+i+'">🎵</button>':'')+
    '</div></div>';
}).join('');
function escHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
var lGo=makeSlider('lView','lPrev','lPos','lNext',SEGS.length);
var curAudio=null,listeningAll=false;
function stopAllAudio(){
  document.querySelectorAll('audio[data-seg]').forEach(function(a){try{a.pause();a.currentTime=0;}catch(e){}});
  if(curAudio){try{curAudio.pause();curAudio.currentTime=0;}catch(e){}curAudio=null;}
  document.querySelectorAll('.playing').forEach(function(x){x.classList.remove('playing');});
}
function playSeg(i,btn,onEnd){
  stopSpeak();stopAllAudio();
  var src=SEG_AUDIO[i];
  if(!src||SEG_SILENT[i]){speak(SEGS[i],btn);if(btn)setTimeout(function(){btn.classList.remove('playing');if(onEnd)onEnd();},Math.min(9000,2200+SEGS[i].length*90));return;}
  var a=new Audio(src);a.preload='none';a.dataset={seg:i};curAudio=a;
  if(btn)btn.classList.add('playing');
  a.onended=function(){if(btn)btn.classList.remove('playing');curAudio=null;if(onEnd)onEnd();};
  a.play().catch(function(){if(btn)btn.classList.remove('playing');speak(SEGS[i],btn);if(onEnd)setTimeout(onEnd,Math.min(9000,2200+SEGS[i].length*90));});
}
document.querySelectorAll('[data-ls]').forEach(function(b){b.onclick=function(){stopAllAudio();speak(SEGS[+b.dataset.ls],b);};});
document.querySelectorAll('[data-la]').forEach(function(b){b.onclick=function(){listeningAll=false;var i=+b.dataset.la;if(curAudio){stopAllAudio();return;}playSeg(i,b);};});
document.getElementById('listenAll').onclick=function(){
  listeningAll=true;var i=0;var tk=++playbackToken;
  (function next(){
    if(!listeningAll||i>=SEGS.length||tk!==playbackToken){listeningAll=false;return;}
    lGo(i);
    var b=document.querySelector('[data-la="'+i+'"]')||document.querySelector('[data-ls="'+i+'"]');
    playSeg(i,b,function(){i++;next();});
  })();
};
document.getElementById('listenStop').onclick=function(){listeningAll=false;stopAllAudio();stopSpeak();};
/* ===== 第二步 连贯跟读 + 浮动词条卡 ===== */
document.getElementById('segTrack').innerHTML=SEGS.map(function(en,i){
  var hasBook=SEG_AUDIO[i]&&!SEG_SILENT[i];
  return '<div class="seg-card"><div class="seg-t">第 '+(i+1)+' 句 · 连贯朗读</div>'+
    '<div class="seg-pics"><img src="'+(SEG_IMGS[i]||'')+'" alt="第 '+(i+1)+' 句配图" loading="lazy"></div>'+
    '<div class="seg-en">'+markGloss(en)+'</div>'+
    '<div class="seg-ctrl">'+
      '<button type="button" class="icon-btn bookaudio" title="听范读（原书音频）" data-fan="'+i+'">🔊</button>'+
      (hasBook?'':'<span class="noaudio">在线发音</span>')+
    '</div>'+glossCardHtml+'</div>';
}).join('');
makeSlider('segView','segPrev','segPos','segNext',SEGS.length);
document.querySelectorAll('[data-fan]').forEach(function(b){b.onclick=function(){playSeg(+b.dataset.fan,b);};});
function hideGlossCards(){document.querySelectorAll('#segTrack .gloss-card').forEach(function(c){c.style.display='none';});}
document.querySelectorAll('#segTrack .gloss-tok').forEach(function(el){
  el.addEventListener('click',function(e){
    e.stopPropagation();
    var host=el.closest('.seg-card'),card=host.querySelector('.gloss-card');
    var d=GLOSS[el.dataset.g];if(!d)return;
    hideGlossCards();
    card.querySelector('.gc-term').textContent=el.textContent;
    card.querySelector('.gc-ipa').textContent=d.ipa;
    card.querySelector('.gc-pos').textContent=d.pos;
    card.querySelector('.gc-mean').textContent=d.mean;
    card.style.display='block';placeGloss(el,card,host);
  });
});
document.querySelectorAll('#segTrack .gc-spk').forEach(function(btn){
  btn.addEventListener('click',function(e){e.stopPropagation();var t=btn.closest('.gloss-card').querySelector('.gc-term').textContent;speak(t,btn);});
});
document.addEventListener('click',hideGlossCards);
document.addEventListener('keydown',function(e){if(e.key==='Escape')hideGlossCards();});
var allBtn=document.getElementById('playAll');
allBtn.onclick=function(){
  if(AUDIO_SRC){
    stopAllAudio();var tk=++playbackToken;var a=new Audio(AUDIO_SRC);a.preload='none';curAudio=a;
    a.onended=function(){curAudio=null;};
    a.play().catch(function(){curAudio=null;playAllTts();});
  }else{playAllTts();}
};
function playAllTts(){
  var k=0;var tk=++playbackToken;stopSpeak();
  (function step(){
    if(k>=SEGS.length||tk!==playbackToken)return;
    var t=SEGS[k++];speak(t,null);
    setTimeout(step,Math.min(9000,2200+t.length*90));
  })();
}
/* ===== 第九步 合书复述 ===== */
document.getElementById('storyTrack').innerHTML=SEGS.map(function(en,i){
  return '<div class="seg-card" data-si="'+i+'"><div class="seg-t">第 '+(i+1)+' 段 · 合书复述（点图片看英文）</div>'+
    '<div class="seg-pics"><img src="'+(SEG_IMGS_CLEAN[i]||'')+'" alt="第 '+(i+1)+' 段配图" loading="lazy"></div>'+
    '<div class="story-cn">第 '+(i+1)+' 幅图 · 试着用自己的话讲出来</div>'+
    '<div class="story-reveal"><div class="story-en">'+escHtml(en)+'</div><button type="button" class="story-hide">🙈 隐藏句子文字</button></div></div>';
}).join('');
document.querySelectorAll('#storyTrack .seg-card').forEach(function(card){
  var i=+card.dataset.si;
  var show=function(){
    document.querySelectorAll('#storyTrack .seg-card').forEach(function(c){c.classList.remove('revealed');});
    card.classList.add('revealed');
    document.getElementById('retellWord').textContent='第 '+(i+1)+' 段：'+SEGS[i];
  };
  card.querySelector('.seg-pics').onclick=show;
  card.querySelector('.story-cn').onclick=show;
  card.querySelector('.story-hide').onclick=function(e){e.stopPropagation();card.classList.remove('revealed');document.getElementById('retellWord').textContent='🙈 已隐藏英文句子，点图片可再次显示。';};
});
makeSlider('storyView','storyPrev','storyPos','storyNext',SEGS.length);
/* 拼读要点填充 */
document.querySelectorAll('.kp-phonics').forEach(function(el){el.textContent=' '+PHONICS_TIP;});
</script>
</body>
</html>
''')
    # 注入 phonics tip 常量
    insert = 'const PHONICS_TIP='+js_str('拼读要点：'+phonics_tip)+';\n'
    full = '\n'.join(out)
    full = full.replace('/* ===== 通用工具 ===== */', insert+'/* ===== 通用工具 ===== */', 1)
    open(path, 'w', encoding='utf-8').write(full)
    return True

def main():
    d = json.load(open(os.path.join(ROOT,'_w_summary_final.json'),encoding='utf-8'))
    only = sys.argv[1] if len(sys.argv)>1 else None
    ok=0;fail=[]
    for r in d:
        eng=r['eng']
        if only and only not in eng: continue
        # 找到 html 文件
        matches=[]
        for root,dirs,files in os.walk(POLARIS):
            for fn in files:
                base=fn[:-5] if fn.endswith('.html') else fn
                def normname(x): return x.replace('？','').replace('?','').replace('’',"'").replace('‘',"'").strip()
                if normname(base)==normname(eng):
                    matches.append(os.path.join(root,fn))
        if not matches:
            fail.append((eng,'NO FILE'));continue
        try:
            if build_html(r, matches[0]): ok+=1
        except Exception as e:
            fail.append((eng,repr(e)))
    print('OK',ok,'FAIL',len(fail))
    for f in fail[:20]:print(f)

if __name__=='__main__':
    main()
