# -*- coding: utf-8 -*-
"""235页：语法说明默认展开 + 短语卡/语法加油站加记忆度按钮 + 复习记录统计卡片。
幂等：每处替换前校验 old 恰好出现一次。读时归一 \n，写回保持 \r\n。"""
import sys

P = r"D:\YoYo\YoYo-study\YoYo-study\RRR\235_Early 3_43_Good Things from Trees.html"
with open(P, "r", encoding="utf-8") as f:
    s = f.read()

def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        print("FAIL [%s] occurs %d times" % (tag, n))
        sys.exit(1)
    s = s.replace(old, new, 1)
    print("OK   [%s]" % tag)

# 1) step-desc 文案更新（短语卡）
rep(
 '<div class="step-desc">本课短语来自《读本正文汇总》的「本课新短语」列。点短语展开课文例句，先自己读一遍，再点「听例句」核对发音。</div>',
 '<div class="step-desc">本课短语来自《读本正文汇总》的「本课新短语」列。点短语展开课文例句，先自己读一遍，再点「听例句」核对发音，最后点「会 / 半熟 / 忘了」打标，复习记录页会自动汇总。</div>',
 "step5 desc")

# 2) step-desc 文案更新（语法加油站，说明改为默认展开）
rep(
 '<div class="step-desc">本课语法点来自《读本正文汇总》的「本课新语法」列。点开每条语法点，读例句并跟着说一遍，体会句型的用法。</div>',
 '<div class="step-desc">本课语法点来自《读本正文汇总》的「本课新语法」列。每条语法说明已直接展开，读例句并跟着说一遍，再点「会 / 半熟 / 忘了」打标，复习记录页会自动汇总。</div>',
 "step6 desc")

# 3) state 初始化：补 pzMemo / gxMemo
rep(
 "state.wordMemo=state.wordMemo||{};state.phMemo=state.phMemo||{};\nlet fileHandle=null,__syncTimer=null;",
 "state.wordMemo=state.wordMemo||{};state.phMemo=state.phMemo||{};state.pzMemo=state.pzMemo||{};state.gxMemo=state.gxMemo||{};\nlet fileHandle=null,__syncTimer=null;",
 "state init")

# 4) 复习记录页：在自然拼读统计卡片后插入短语卡/语法统计卡片
old_cards = '''<div class="wrong-card">
  <h3>🔤 自然拼读统计 <span class="wrong-count" id="phStat">0 / 7</span></h3>
  <div class="step-desc" style="margin-bottom:4px">第四步拼读卡片里点「会 / 半熟 / 忘了」会实时汇总在这里。</div>
  <div class="wrong-list" id="phList"></div>
</div>'''
new_cards = old_cards + '''
<div class="wrong-card">
  <h3>🧩 短语卡统计 <span class="wrong-count" id="pzStat">0 / 0</span></h3>
  <div class="step-desc" style="margin-bottom:4px">第五步短语卡里点「会 / 半熟 / 忘了」会实时汇总在这里。</div>
  <div class="wrong-list" id="pzListStat"></div>
</div>
<div class="wrong-card">
  <h3>🧭 语法加油站统计 <span class="wrong-count" id="gxStat">0 / 4</span></h3>
  <div class="step-desc" style="margin-bottom:4px">第六步语法加油站里点「会 / 半熟 / 忘了」会实时汇总在这里。</div>
  <div class="wrong-list" id="gxListStat"></div>
</div>'''
rep(old_cards, new_cards, "record cards")

# 5) 短语卡渲染：加记忆度按钮 + 事件
old_pz = '''/* ===== STEP5 短语卡渲染（仿 RoadRules_Summary_PS 短语卡模块） ===== */
const pzList=document.getElementById('pzList');
pzList.innerHTML=PHRASE_CARDS.length?PHRASE_CARDS.map(p=>
 `<div class="pz-item"><div class="head"><span>${escV(p.p)}</span><span class="cn">${escV(p.cn)}</span></div>
  <div class="body">例句：${escV(p.full)} <button class="btn sm ghost" data-pzs="${escV(p.full)}">🔊 听例句</button></div></div>`).join('')
 :'<div class="wrong-empty" style="margin-bottom:8px">🌱 本课「本课新短语」列为空，没有新短语卡，直接进入下一步吧。以后该列有内容时会自动生成短语卡。</div>';
pzList.querySelectorAll('.pz-item .head').forEach(h=>h.onclick=()=>h.parentElement.classList.toggle('open'));
pzList.querySelectorAll('[data-pzs]').forEach(b=>b.onclick=()=>speak(b.dataset.pzs,b));'''
new_pz = '''/* ===== STEP5 短语卡渲染（仿 RoadRules_Summary_PS 短语卡模块） ===== */
const pzList=document.getElementById('pzList');
pzList.innerHTML=PHRASE_CARDS.length?PHRASE_CARDS.map(p=>
 `<div class="pz-item"><div class="head"><span>${escV(p.p)}</span><span class="cn">${escV(p.cn)}</span></div>
  <div class="body">例句：${escV(p.full)} <button class="btn sm ghost" data-pzs="${escV(p.full)}">🔊 听例句</button></div>
  <div class="wmemo" data-pz="${escV(p.p)}">
    <span class="wm" data-m="know">会</span><span class="wm" data-m="half">半熟</span><span class="wm" data-m="forget">忘了</span>
  </div></div>`).join('')
 :'<div class="wrong-empty" style="margin-bottom:8px">🌱 本课「本课新短语」列为空，没有新短语卡，直接进入下一步吧。以后该列有内容时会自动生成短语卡。</div>';
pzList.querySelectorAll('.pz-item .head').forEach(h=>h.onclick=()=>h.parentElement.classList.toggle('open'));
pzList.querySelectorAll('[data-pzs]').forEach(b=>b.onclick=()=>speak(b.dataset.pzs,b));
function applyPzMemo(p){
 const scene=pzList.querySelector('.wmemo[data-pz="'+CSS.escape(p)+'"]');
 if(!scene)return;
 const cur=state.pzMemo[p];
 scene.querySelectorAll('.wm').forEach(el=>{
  el.className='wm'+((cur&&el.dataset.m===cur)?' on-'+cur:'');
 });
}
pzList.addEventListener('click',e=>{
 const mb=e.target.closest('.wm');
 if(mb){const p=mb.parentElement.dataset.pz;
  state.pzMemo[p]=(state.pzMemo[p]===mb.dataset.m)?undefined:mb.dataset.m;
  if(!state.pzMemo[p])delete state.pzMemo[p];
  save();applyPzMemo(p);renderPzStats();return;}
});
PHRASE_CARDS.forEach(p=>applyPzMemo(p.p));'''
rep(old_pz, new_pz, "step5 render+memo")

# 6) 语法加油站渲染：默认展开 + 记忆度按钮 + 事件
old_gx = '''/* ===== STEP6 语法加油站渲染（仿 RoadRules_Summary_PS 语法加油站模块） ===== */
const gxList=document.getElementById('gxList');
gxList.innerHTML=GRAMMAR.map((g,i)=>
 `<div class="gx-acc"><div class="head"><span class="n">${i+1}</span>${escV(g.t)}<span class="chip">${escV(g.tag)}</span></div>
  <div class="body"><div class="gx-rule">${g.body}</div></div></div>`).join('');
gxList.querySelectorAll('.gx-acc .head').forEach(h=>h.onclick=()=>h.parentElement.classList.toggle('open'));'''
new_gx = '''/* ===== STEP6 语法加油站渲染（仿 RoadRules_Summary_PS 语法加油站模块） ===== */
const gxList=document.getElementById('gxList');
gxList.innerHTML=GRAMMAR.map((g,i)=>
 `<div class="gx-acc open"><div class="head"><span class="n">${i+1}</span>${escV(g.t)}<span class="chip">${escV(g.tag)}</span></div>
  <div class="body"><div class="gx-rule">${g.body}</div>
   <div class="wmemo" data-gx="${escV(g.t)}">
     <span class="wm" data-m="know">会</span><span class="wm" data-m="half">半熟</span><span class="wm" data-m="forget">忘了</span>
   </div>
  </div></div>`).join('');
gxList.querySelectorAll('.gx-acc .head').forEach(h=>h.onclick=()=>h.parentElement.classList.toggle('open'));
function applyGxMemo(t){
 const scene=gxList.querySelector('.wmemo[data-gx="'+CSS.escape(t)+'"]');
 if(!scene)return;
 const cur=state.gxMemo[t];
 scene.querySelectorAll('.wm').forEach(el=>{
  el.className='wm'+((cur&&el.dataset.m===cur)?' on-'+cur:'');
 });
}
gxList.addEventListener('click',e=>{
 const mb=e.target.closest('.wm');
 if(mb){const t=mb.parentElement.dataset.gx;
  state.gxMemo[t]=(state.gxMemo[t]===mb.dataset.m)?undefined:mb.dataset.m;
  if(!state.gxMemo[t])delete state.gxMemo[t];
  save();applyGxMemo(t);renderGxStats();return;}
});
GRAMMAR.forEach(g=>applyGxMemo(g.t));'''
rep(old_gx, new_gx, "step6 render+memo")

# 7) 统计函数 + 调用
old_stat = '''NEWWORDS.forEach(w=>applyWMemo(w.word));PHONICS.forEach(w=>applyPMemo(w.name));
renderWordStats();renderPhonicsStats();'''
new_stat = '''function renderPzStats(){
 const list=document.getElementById('pzListStat');
 if(!PHRASE_CARDS.length){
  document.getElementById('pzStat').textContent='0 / 0';
  list.innerHTML='<div class="wrong-empty">本课没有新短语，无需统计。</div>';
  return;
 }
 const g={know:[],half:[],forget:[],none:[]};
 PHRASE_CARDS.forEach(p=>{const v=state.pzMemo[p.p];(g[v]||g.none).push(p);});
 document.getElementById('pzStat').textContent=(PHRASE_CARDS.length-g.none.length)+' / '+PHRASE_CARDS.length;
 let html='';
 for(const k of ['know','half','forget']){
  if(g[k].length) html+=g[k].map(p=>`<div class="wrong-item">
    <span class="wi-w">${escV(p.p)}</span><span class="wi-cn">${escV(p.cn)}</span>
    <span class="wi-n" style="background:${MEMO_LABEL[k][1]}">${MEMO_LABEL[k][0]}</span></div>`).join('');
 }
 if(g.none.length) html+=`<div class="wrong-empty">还有 ${g.none.length} 条短语未标记：${g.none.map(p=>p.p).join('、')}</div>`;
 list.innerHTML=html;
}
function renderGxStats(){
 const list=document.getElementById('gxListStat');
 const g={know:[],half:[],forget:[],none:[]};
 GRAMMAR.forEach(gm=>{const v=state.gxMemo[gm.t];(g[v]||g.none).push(gm);});
 document.getElementById('gxStat').textContent=(GRAMMAR.length-g.none.length)+' / '+GRAMMAR.length;
 let html='';
 for(const k of ['know','half','forget']){
  if(g[k].length) html+=g[k].map(gm=>`<div class="wrong-item">
    <span class="wi-w">${escV(gm.t)}</span><span class="wi-cn">${escV(gm.tag)}</span>
    <span class="wi-n" style="background:${MEMO_LABEL[k][1]}">${MEMO_LABEL[k][0]}</span></div>`).join('');
 }
 if(g.none.length) html+=`<div class="wrong-empty">还有 ${g.none.length} 条语法点未标记：${g.none.map(gm=>gm.t).join('、')}</div>`;
 list.innerHTML=html;
}
NEWWORDS.forEach(w=>applyWMemo(w.word));PHONICS.forEach(w=>applyPMemo(w.name));
renderWordStats();renderPhonicsStats();renderPzStats();renderGxStats();'''
rep(old_stat, new_stat, "stats funcs+call")

# 8) mergeRowIntoState 结构守卫
rep(
 " state.quizzes=state.quizzes||[];state.wordMemo=state.wordMemo||{};state.phMemo=state.phMemo||{};state.fillAnswers=state.fillAnswers||{};",
 " state.quizzes=state.quizzes||[];state.wordMemo=state.wordMemo||{};state.phMemo=state.phMemo||{};state.pzMemo=state.pzMemo||{};state.gxMemo=state.gxMemo||{};state.fillAnswers=state.fillAnswers||{};",
 "merge guard")

# 9) rowFromState 注释更新
rep(
 "/* 整体序列化 state（含 steps/days/record/wrongs/mastery/quizzes/wordMemo/phMemo/fillAnswers），未来加字段也不漏 */",
 "/* 整体序列化 state（含 steps/days/record/wrongs/mastery/quizzes/wordMemo/phMemo/pzMemo/gxMemo/fillAnswers），未来加字段也不漏 */",
 "rowFromState comment")

with open(P, "w", encoding="utf-8", newline="\r\n") as f:
    f.write(s)
print("DONE")
