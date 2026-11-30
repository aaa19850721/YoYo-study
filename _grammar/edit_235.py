# -*- coding: utf-8 -*-
"""改造 RRR/235 互动页：
步骤重排为 8 步：1盲听 2跟读 3单词学习(新) 4自然拼读(新) 5用词造句 6闯关小测 7合书复述 8复习记录(+单词/拼读统计)
"""
import json, re, sys

PATH = r'D:\YoYo\YoYo-study\YoYo-study\RRR\235_Early 3_43_Good Things from Trees.html'
html = open(PATH, encoding='utf-8').read()

WORDS = json.load(open(r'D:\YoYo\YoYo-study\YoYo-study\_grammar\rrr235_words.json', encoding='utf-8'))
WORDS_JS = json.dumps(WORDS, ensure_ascii=False)

PHONICS = [
]
PHONICS_JS = json.dumps(PHONICS, ensure_ascii=False)

# ---------- 1. 摘出"合书复述"整块并从原位删除 ----------
A = '<!--pnid:PjjxU34ZtmzbyVhGwqFKwf--><!-- ===== STEP 3 合书复述 ===== -->'
B = '<!--pnid:arvSb8LFF2OV7BuAodPDQf--><!-- ===== STEP 4 用词造句 ===== -->'
i0, i1 = html.index(A), html.index(B)
retell = html[i0:i1]
html = html[:i0] + html[i1:]
# 更新复述块内的编号
retell = retell.replace('class="sp" data-s="2"', 'class="sp" data-s="6"')
retell = retell.replace('<!-- ===== STEP 3 合书复述 ===== -->', '<!-- ===== STEP 7 合书复述 ===== -->')
retell = retell.replace('第三步 · 合书复述', '第七步 · 合书复述')
retell = retell.replace('class="done-btn" data-step="2"', 'class="done-btn" data-step="6"')

# ---------- 2. 复述块移到闯关小测之后 / RECORD 之前 ----------
R = '<!--pnid:XFfJIGJmZQIulpDWq8ZXLm--><!-- ===== RECORD ===== -->'
html = html.replace(R, retell + R, 1)

# ---------- 3. 新增两个步骤区块（插在"用词造句"之前） ----------
NEW_SECTIONS = '''<!-- ===== STEP 3 单词学习 ===== -->
<section class="sp" data-s="2">
<div class="step-card">
  <div class="step-head"><span class="big">🃏</span><h2>第三步 · 单词学习</h2></div>
  <div class="step-meta"><span class="chip-t b">5 分钟</span><span class="chip-t g">本课新单词 × 6</span></div>
  <div class="step-desc">本课新单词来自《读本正文汇总》的「本课新单词」列。点卡片翻面看中文、英文解释、形态和课文例句；先点🔊听发音跟读两遍，再点「会 / 半熟 / 忘了」给每个词打标，复习记录页会自动汇总。</div>
  <div class="wgrid" id="wgrid"></div>
  <div class="keypoint"><b>学习要点：</b>这 6 个词都是"树给我们的好吃的"：chocolate 巧克力、apricot 杏、mandarin 橘子、date 椰枣、nut 坚果、coconut 椰子。注意 chocolate 的 ch 发 /tʃ/，coconut 重音在第一个音节，date 在这里指"椰枣"不是"日期"。</div>
  <button class="done-btn" data-step="2">✓ 完成这一步</button>
</div>
</section>

<!-- ===== STEP 4 自然拼读 ===== -->
<section class="sp" data-s="3">
<div class="step-card">
  <div class="step-head"><span class="big">🔤</span><h2>第四步 · 自然拼读</h2></div>
  <div class="step-meta"><span class="chip-t b">5 分钟</span><span class="chip-t g">数据来自「本课新自然拼读」列</span></div>
  <div class="step-desc">本课自然拼读来自《读本正文汇总》的「本课新自然拼读」列。点卡片翻面看分类和例词；点例词小卡片可以听发音，试着用拼读规则把例词读出来，再点「会 / 半熟 / 忘了」打标。</div>
  <div class="wgrid pgrid" id="pgrid"></div>
  <div class="keypoint"><b>说明：</b>本课的「本课新自然拼读」列为空，说明这一课没有引入新的拼读点——课文中出现的拼读都只是已学规则的复现。可以直接进入下一步；以后若该列有内容，这里会自动生成拼读卡片。</div>
  <button class="done-btn" data-step="3">✓ 完成这一步</button>
</div>
</section>

'''
html = html.replace(B, NEW_SECTIONS + B, 1)

# ---------- 4. 重排步骤条 ----------
OLD_STEPPER = re.search(r'<div data-page-node-id="lrnXsPzXwYjkb8oiEGst29" class="stepper" id="stepper">.*?</div>\s*\n\s*\n', html, re.S)
if not OLD_STEPPER:
    OLD_STEPPER = re.search(r'<div data-page-node-id="lrnXsPzXwYjkb8oiEGst29" class="stepper" id="stepper">.*?</div>', html, re.S)
assert OLD_STEPPER, 'stepper not found'
NEW_STEPPER = '''<div data-page-node-id="lrnXsPzXwYjkb8oiEGst29" class="stepper" id="stepper">
  <div class="step active" data-s="0"><div class="si">👂</div><div class="sn">1 盲听整本</div><div class="st">5 分钟</div></div>
  <div class="step" data-s="1"><div class="si">🗣️</div><div class="sn">2 连贯跟读</div><div class="st">8 分钟</div></div>
  <div class="step" data-s="2"><div class="si">🃏</div><div class="sn">3 单词学习</div><div class="st">6 词</div></div>
  <div class="step" data-s="3"><div class="si">🔤</div><div class="sn">4 自然拼读</div><div class="st">本课 0 个</div></div>
  <div class="step" data-s="4"><div class="si">🕸️</div><div class="sn">5 用词造句</div><div class="st">5 分钟</div></div>
  <div class="step" data-s="5"><div class="si">🎯</div><div class="sn">6 闯关小测</div><div class="st">10 题</div></div>
  <div class="step" data-s="6"><div class="si">💬</div><div class="sn">7 合书复述</div><div class="st">5 分钟</div></div>
  <div class="step" data-s="7"><div class="si">📊</div><div class="sn">复习记录</div><div class="st">每周</div></div>
</div>

'''
html = html.replace(OLD_STEPPER.group(0), NEW_STEPPER, 1)

# ---------- 5. 用词造句 / 小测 / 记录 编号更新 ----------
html = html.replace('<!-- ===== STEP 4 用词造句 ===== -->', '<!-- ===== STEP 5 用词造句 ===== -->')
html = html.replace('<section data-page-node-id="VX8B2EVxzyHQW9gMbKb3lS" class="sp" data-s="3">',
                    '<section data-page-node-id="VX8B2EVxzyHQW9gMbKb3lS" class="sp" data-s="4">')
html = html.replace('第四步 · 用词造句', '第五步 · 用词造句')
html = html.replace('class="done-btn" data-step="3"', 'class="done-btn" data-step="4"')
html = html.replace('<section data-page-node-id="d8EFH1mRBTGtmNZd3cgm4Y" class="sp" data-s="4">',
                    '<section data-page-node-id="d8EFH1mRBTGtmNZd3cgm4Y" class="sp" data-s="5">')
html = html.replace('<section data-page-node-id="C2Uz6N09sWNwBngPnScrhU" class="sp" data-s="5">',
                    '<section data-page-node-id="C2Uz6N09sWNwBngPnScrhU" class="sp" data-s="7">')
# 错题本"只练错题"跳到小测：showStep(4) -> showStep(5)
html = html.replace('showStep(4);startQuiz(items);', 'showStep(5);startQuiz(items);')

# ---------- 6. 进度统计 & 顶部说明 ----------
html = html.replace('📈 本书复习进度（四步闭环）', '📈 本书复习进度（复习八步闭环）')
html = html.replace(''' const n=[0,1,2,3].filter(i=>state.steps[i]).length;
 document.getElementById('pct').textContent=n+" / 4 步完成";
 document.getElementById('barFill').style.width=(n/4*100)+"%";
 document.querySelectorAll('.step').forEach((s,k)=>s.classList.toggle('done',!!state.steps[k]&&k<4));''',
''' const DONE_STEPS=[0,1,2,3,4,6];
 const n=DONE_STEPS.filter(i=>state.steps[i]).length;
 document.getElementById('pct').textContent=n+" / "+DONE_STEPS.length+" 步完成";
 document.getElementById('barFill').style.width=(n/DONE_STEPS.length*100)+"%";
 document.querySelectorAll('.step').forEach((s,k)=>s.classList.toggle('done',!!state.steps[k]&&DONE_STEPS.includes(k)));''')
html = html.replace('按四步闭环再走一遍——先听、再读、再说、最后会用。',
                    '按八步闭环再走一遍——先听、再读、学单词、学拼读、会造句、闯小测、能复述，最后看记录。')

# ---------- 7. state 增加两组记忆度数据（含旧存档迁移：原第2步复述→6、第3步造句→4） ----------
html = html.replace('state.quizzes=state.quizzes||[];',
'''state.quizzes=state.quizzes||[];
/* 旧存档步骤编号迁移：原 step2=合书复述(现6)、step3=用词造句(现4) */
if(state.steps[2]&&!state.steps[6]){state.steps[6]=state.steps[2];delete state.steps[2];}
if(state.steps[3]&&!state.steps[4]){state.steps[4]=state.steps[3];delete state.steps[3];}
state.wordMemo=state.wordMemo||{};state.phMemo=state.phMemo||{};''')

# ---------- 8. 卡片 CSS ----------
CSS_ANCHOR = '@media(max-width:640px){.info-grid,.topic-grid{grid-template-columns:1fr}}'
CSS_NEW = '''/* ===== 单词 / 拼读卡片（仿 vocabulary.html / phonics.html） ===== */
.wgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:18px;margin-top:6px}
.wscene{perspective:1400px;height:420px}
.wcard{position:relative;width:100%;height:100%;transform-style:preserve-3d;
  transition:transform .65s cubic-bezier(.2,.75,.3,1.1);cursor:pointer}
.wcard.flipped{transform:rotateY(180deg)}
.wface{position:absolute;inset:0;border-radius:18px;backface-visibility:hidden;-webkit-backface-visibility:hidden;
  box-shadow:var(--shadow);overflow:hidden;background:rgba(139,111,214,.10);
  border:2px solid #ddd0f5;display:flex;flex-direction:column}
.wface.front{align-items:center;justify-content:center}
.wring{width:128px;height:128px;border-radius:50%;border:2px dashed rgba(139,111,214,.5);
  display:flex;flex-direction:column;align-items:center;justify-content:center;margin-bottom:12px;background:#fff;
  box-shadow:0 6px 16px rgba(90,60,140,.14)}
.wring .ww{font-size:24px;font-weight:900;color:#5b3fa8;text-align:center;max-width:160px;word-break:break-word;padding:0 10px;line-height:1.2}
.wring .ww.pletter{font-size:30px}
.wring .ww.ww-long{font-size:15px}
.wring .ww.ww-mid{font-size:18px}
.wring .wi{margin-top:3px;font-size:14px;color:var(--purple);font-weight:700}
.wabbr{margin-top:4px;padding:3px 14px;border-radius:12px;background:var(--purple);color:#fff;font-size:12pt;font-weight:700}
.wplay{margin-top:12px;display:flex;align-items:center;gap:7px;padding:8px 20px;border-radius:22px;cursor:pointer;
  border:2px solid #c9b6f0;background:#f3edff;color:#5b3fa8;font-size:12pt;font-weight:800;transition:.15s;user-select:none}
.wplay:hover{transform:translateY(-2px)}
.wplay.playing{animation:pulse .8s infinite}
.wmemo{margin-top:10px;display:flex;gap:8px;user-select:none}
.wm{padding:5px 13px;border-radius:14px;cursor:pointer;font-size:12pt;font-weight:700;
  border:2px solid var(--line);background:#fff;color:var(--muted);transition:.15s}
.wm.on-know{background:var(--green);border-color:var(--green);color:#fff}
.wm.on-half{background:var(--orange);border-color:var(--orange);color:#fff}
.wm.on-forget{background:var(--red);border-color:var(--red);color:#fff}
.whint{position:absolute;bottom:12px;color:#a99cc4;font-size:11px;letter-spacing:1px}
.wback{transform:rotateY(180deg)}
.wback::before{content:"";position:absolute;left:0;right:0;top:0;height:6px;background:var(--purple)}
.winner{flex:1;overflow-y:auto;padding:14px 16px 10px}
.winner::-webkit-scrollbar{width:8px}
.winner::-webkit-scrollbar-track{background:#f7f2fd;border-radius:4px}
.winner::-webkit-scrollbar-thumb{background:#d5c4ef;border-radius:4px}
.wbhead{text-align:center;padding-bottom:8px;border-bottom:1px dashed var(--line);margin-bottom:8px}
.wbword{font-size:22px;font-weight:900;color:#5b3fa8}
.wbipa{color:var(--purple);font-size:12pt;margin-top:2px}
.wrow{margin:6px 0;font-size:12pt;line-height:1.6}
.wlab{display:inline-block;min-width:44px;margin-right:8px;font-size:12pt;font-weight:800;color:#fff;text-align:center;
  padding:1px 9px;border-radius:10px;vertical-align:2px;background:var(--purple)}
.wlab.ex{background:var(--pink)}
.wval{color:var(--ink)}
.wex{display:block;color:#5a6b7d;margin-top:2px}
.pex{display:inline-block;margin:2px 6px 2px 0;padding:1px 9px;border-radius:10px;
  background:rgba(229,72,77,.10);border:1px solid rgba(229,72,77,.35);color:var(--red-d);
  font-size:12pt;font-weight:700;cursor:pointer;transition:.15s;user-select:none}
.pex:hover{background:rgba(229,72,77,.25);transform:translateY(-1px)}
.wflip{text-align:center;color:#a99cc4;font-size:11px;padding:6px 0 8px;border-top:1px dashed var(--line)}
/* 拼读卡片用红色系 */
.pgrid .wface{background:rgba(229,72,77,.08);border-color:#f3c9c9}
.pgrid .wring{border-color:rgba(229,72,77,.5)}
.pgrid .ww,.pgrid .wbword{color:var(--red-d)}
.pgrid .wi,.pgrid .wbipa{color:var(--red)}
.pgrid .wabbr,.pgrid .wlab{background:var(--red)}
.pgrid .wlab.cnt{background:#a08b85}
.pgrid .wback::before{background:var(--red)}
.pgrid .wplay{border-color:#eeb9b6;background:#fdeeee;color:var(--red-d)}
''' + CSS_ANCHOR
assert CSS_ANCHOR in html
html = html.replace(CSS_ANCHOR, CSS_NEW, 1)

# ---------- 9. 复习记录：两个统计卡片 ----------
RESET_ANCHOR = '<button data-page-node-id="30cnDN4DtZtmqon4Ek2B96" class="reset" id="resetAll">'
STATS_HTML = '''<div class="wrong-card">
  <h3>🃏 单词学习统计 <span class="wrong-count" id="wmStat">0 / 6</span></h3>
  <div class="step-desc" style="margin-bottom:4px">第三步单词卡片里点「会 / 半熟 / 忘了」会实时汇总在这里。</div>
  <div class="wrong-list" id="wmList"></div>
</div>
<div class="wrong-card">
  <h3>🔤 自然拼读统计 <span class="wrong-count" id="phStat">0 / 7</span></h3>
  <div class="step-desc" style="margin-bottom:4px">第四步拼读卡片里点「会 / 半熟 / 忘了」会实时汇总在这里。</div>
  <div class="wrong-list" id="phList"></div>
</div>
''' + RESET_ANCHOR
assert RESET_ANCHOR in html
html = html.replace(RESET_ANCHOR, STATS_HTML, 1)

# ---------- 10. JS：卡片渲染 + 打标 + 统计 ----------
JS_ANCHOR = '/* ===== QUIZ ===== */'
JS_NEW = '''/* ===== STEP3 单词学习（本课新单词卡片，仿 vocabulary.html） ===== */
const NEWWORDS=__WORDS_JS__;
function escV(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}
function vcard(w,i){
 const exs=w.exs.map((e,k)=>`<span class="wex"><b>${k+1}、</b>${escV(e)}</span>`).join("");
 return `
 <div class="wscene"><div class="wcard" data-wi="${i}">
  <div class="wface front">
    <div class="wring"><div class="ww ${w.word.length>10?'ww-long':(w.word.length>6?'ww-mid':'')}">${escV(w.word)}</div><div class="wi">${escV(w.ipa)}</div></div>
    <div class="wabbr">${escV(w.abbr)}</div>
    <div class="wplay" data-wsay="${escV(w.word)}"><span>🔊</span>播放发音</div>
    <div class="wmemo" data-w="${escV(w.word)}">
      <span class="wm" data-m="know">会</span><span class="wm" data-m="half">半熟</span><span class="wm" data-m="forget">忘了</span>
    </div>
    <div class="whint">— 点击卡片翻面 —</div>
  </div>
  <div class="wface wback">
    <div class="winner">
      <div class="wbhead"><div class="wbword">${escV(w.word)}</div><div class="wbipa">${escV(w.abbr)}&nbsp;&nbsp;${escV(w.ipa)}</div></div>
      <div class="wrow"><span class="wlab">中文</span><span class="wval">${escV(w.meaning)}</span></div>
      <div class="wrow"><span class="wlab ex">英文</span><span class="wval">${escV(w.en)}</span></div>
      <div class="wrow"><span class="wlab">形态</span><span class="wval">${escV(w.morph)}</span></div>
      <div class="wrow"><span class="wlab ex">例句</span>${exs}</div>
    </div>
    <div class="wflip">— 点击返回 —</div>
  </div>
 </div></div>`;
}
const wgrid=document.getElementById('wgrid');
wgrid.innerHTML=NEWWORDS.map((w,i)=>vcard(w,i)).join('');
function applyWMemo(word){
 const scene=wgrid.querySelector('.wmemo[data-w="'+CSS.escape(word)+'"]');
 if(!scene)return;
 const cur=state.wordMemo[word];
 scene.querySelectorAll('.wm').forEach(el=>{
  el.className='wm'+((cur&&el.dataset.m===cur)?' on-'+cur:'');
 });
}
wgrid.addEventListener('click',e=>{
 const play=e.target.closest('.wplay');
 if(play){speak(play.dataset.wsay,play);return;}
 const mb=e.target.closest('.wm');
 if(mb){const w=mb.parentElement.dataset.w;
  state.wordMemo[w]=(state.wordMemo[w]===mb.dataset.m)?undefined:mb.dataset.m;
  if(!state.wordMemo[w])delete state.wordMemo[w];
  save();applyWMemo(w);renderWordStats();return;}
 const card=e.target.closest('.wcard');
 if(card)card.classList.toggle('flipped');
});

/* ===== STEP4 自然拼读（本课拼读卡片，仿 phonics.html） ===== */
const PHONICS=__PHONICS_JS__;
function pcard(w,i){
 const exHtml=w.examples.map(e=>`<span class="pex" data-psay="${escV(e)}">${escV(e)}</span>`).join("");
 const noteHtml=w.notes.length?`<div class="wrow"><span class="wlab ex">备注</span><span class="wval">${escV(w.notes.join("；"))}</span></div>`:"";
 return `
 <div class="wscene"><div class="wcard" data-pi="${i}">
  <div class="wface front">
    <div class="wring"><div class="ww pletter">${escV(w.letter)}</div><div class="wi">${escV(w.ipa)}</div></div>
    <div class="wabbr">${escV(w.cat)} · ${escV(w.sub)}</div>
    <div class="wplay" data-psay="${escV(w.examples.slice(0,3).join(", "))}"><span>🔊</span>例词发音</div>
    <div class="wmemo" data-pw="${escV(w.name)}">
      <span class="wm" data-m="know">会</span><span class="wm" data-m="half">半熟</span><span class="wm" data-m="forget">忘了</span>
    </div>
    <div class="whint">— 点击卡片翻面 —</div>
  </div>
  <div class="wface wback">
    <div class="winner">
      <div class="wbhead"><div class="wbword">${escV(w.name)}</div><div class="wbipa">拼读&nbsp;&nbsp;${escV(w.ipa)}</div></div>
      <div class="wrow"><span class="wlab">分类</span><span class="wval">${escV(w.cat)} · ${escV(w.sub)}</span></div>
      <div class="wrow"><span class="wlab ex">例词</span><span class="wval">${exHtml}</span></div>
      ${noteHtml}
      <div class="wrow"><span class="wlab cnt">课文</span><span class="wval">在全部读本正文中累计出现 ${w.count} 次（本课重点练习）</span></div>
    </div>
    <div class="wflip">— 点击返回 —</div>
  </div>
 </div></div>`;
}
const pgrid=document.getElementById('pgrid');
pgrid.innerHTML=PHONICS.length?PHONICS.map((w,i)=>pcard(w,i)).join(''):'<div class="wrong-empty" style="grid-column:1/-1">🌱 本课没有新增自然拼读点（「本课新自然拼读」列为空），直接进入下一步吧。</div>';
function applyPMemo(name){
 const scene=pgrid.querySelector('.wmemo[data-pw="'+CSS.escape(name)+'"]');
 if(!scene)return;
 const cur=state.phMemo[name];
 scene.querySelectorAll('.wm').forEach(el=>{
  el.className='wm'+((cur&&el.dataset.m===cur)?' on-'+cur:'');
 });
}
pgrid.addEventListener('click',e=>{
 const pex=e.target.closest('.pex');
 if(pex){speak(pex.dataset.psay,pex);return;}
 const play=e.target.closest('.wplay');
 if(play){speak(play.dataset.psay,play);return;}
 const mb=e.target.closest('.wm');
 if(mb){const w=mb.parentElement.dataset.pw;
  state.phMemo[w]=(state.phMemo[w]===mb.dataset.m)?undefined:mb.dataset.m;
  if(!state.phMemo[w])delete state.phMemo[w];
  save();applyPMemo(w);renderPhonicsStats();return;}
 const card=e.target.closest('.wcard');
 if(card)card.classList.toggle('flipped');
});

/* ===== 复习记录：单词 / 拼读 记忆度统计 ===== */
const MEMO_LABEL={know:['会了','var(--green)'],half:['半熟','var(--orange)'],forget:['忘了','var(--red)']};
function renderWordStats(){
 const g={know:[],half:[],forget:[],none:[]};
 NEWWORDS.forEach(w=>{const v=state.wordMemo[w.word];(g[v]||g.none).push(w);});
 document.getElementById('wmStat').textContent=(NEWWORDS.length-g.none.length)+' / '+NEWWORDS.length;
 let html='';
 for(const k of ['know','half','forget']){
  if(g[k].length) html+=g[k].map(w=>`<div class="wrong-item">
    <button class="spk" data-wsk="${escV(w.word)}" title="听发音">🔊</button>
    <span class="wi-w">${escV(w.word)}</span><span class="wi-cn">${escV(w.meaning)}</span>
    <span class="wi-n" style="background:${MEMO_LABEL[k][1]}">${MEMO_LABEL[k][0]}</span></div>`).join('');
 }
 if(g.none.length) html+=`<div class="wrong-empty">还有 ${g.none.length} 个词未标记：${g.none.map(w=>w.word).join('、')}</div>`;
 const list=document.getElementById('wmList');
 list.innerHTML=html;
 list.querySelectorAll('[data-wsk]').forEach(b=>b.onclick=()=>speak(b.dataset.wsk,b));
}
function renderPhonicsStats(){
 const list=document.getElementById('phList');
 if(!PHONICS.length){
  document.getElementById('phStat').textContent='0 / 0';
  list.innerHTML='<div class="wrong-empty">本课没有新增自然拼读点，无需统计。</div>';
  return;
 }
 const g={know:[],half:[],forget:[],none:[]};
 PHONICS.forEach(w=>{const v=state.phMemo[w.name];(g[v]||g.none).push(w);});
 document.getElementById('phStat').textContent=(PHONICS.length-g.none.length)+' / '+PHONICS.length;
 let html='';
 for(const k of ['know','half','forget']){
  if(g[k].length) html+=g[k].map(w=>`<div class="wrong-item">
    <span class="wi-w">${escV(w.name)}</span><span class="wi-cn">${escV(w.examples.join('、'))}</span>
    <span class="wi-n" style="background:${MEMO_LABEL[k][1]}">${MEMO_LABEL[k][0]}</span></div>`).join('');
 }
 if(g.none.length) html+=`<div class="wrong-empty">还有 ${g.none.length} 个拼读点未标记：${g.none.map(w=>w.name).join('、')}</div>`;
 const list=document.getElementById('phList');
 list.innerHTML=html;
}
renderWordStats();renderPhonicsStats();

''' + JS_ANCHOR
assert JS_ANCHOR in html
html = html.replace(JS_ANCHOR, JS_NEW, 1)
html = html.replace('__WORDS_JS__', WORDS_JS).replace('__PHONICS_JS__', PHONICS_JS)

# 初始化已标记忆度的卡片
html = html.replace("renderWordStats();renderPhonicsStats();",
"""NEWWORDS.forEach(w=>applyWMemo(w.word));PHONICS.forEach(w=>applyPMemo(w.name));
renderWordStats();renderPhonicsStats();""")

open(PATH, 'w', encoding='utf-8').write(html)
print('完成，文件已写回')
