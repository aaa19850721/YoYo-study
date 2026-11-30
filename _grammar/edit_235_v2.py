# -*- coding: utf-8 -*-
"""235 互动页 v3 改造：
1) 第五步用词造句：去掉主题词汇网；题目改为从 xlsx Key Words/词汇表/本课新单词 挑 15 词生成
2) 自然拼读后新增「短语卡」步骤（仿 RoadRules_Summary_PS 短语卡模块，数据取「本课新短语」列，本课为空显示空状态）
3) 短语卡后新增「语法加油站」步骤（仿同文件语法加油站模块，数据取「本课新语法」列 4 条）
步骤重排为十步闭环：0盲听 1跟读 2单词 3拼读 4短语 5语法 6造句 7小测 8复述 9记录
"""
import re, io

P = r'RRR/235_Early 3_43_Good Things from Trees.html'
html = io.open(P, encoding='utf-8').read()
n0 = html

def rep(old, new, cnt=1):
    global html
    assert html.count(old) == cnt, 'count=%d for %r...' % (html.count(old), old[:60])
    html = html.replace(old, new)

# ============ 1. 文案：八步 → 十步 ============
rep('按八步闭环再走一遍——先听、再读、学单词、学拼读、会造句、闯小测、能复述，最后看记录。',
    '按十步闭环再走一遍——先听、再读、学单词、学拼读、看短语、学语法、会造句、闯小测、能复述，最后看记录。')
rep('📈 本书复习进度（复习八步闭环）', '📈 本书复习进度（复习十步闭环）')

# ============ 2. 步骤条：插入短语卡/语法，重编号 ============
old_stepper = '''  <div class="step" data-s="4"><div class="si">🕸️</div><div class="sn">5 用词造句</div><div class="st">5 分钟</div></div>
  <div class="step" data-s="5"><div class="si">🎯</div><div class="sn">6 闯关小测</div><div class="st">10 题</div></div>
  <div class="step" data-s="6"><div class="si">💬</div><div class="sn">7 合书复述</div><div class="st">5 分钟</div></div>
  <div class="step" data-s="7"><div class="si">📊</div><div class="sn">复习记录</div><div class="st">每周</div></div>'''
new_stepper = '''  <div class="step" data-s="4"><div class="si">🧩</div><div class="sn">5 短语卡</div><div class="st">本课 0 条</div></div>
  <div class="step" data-s="5"><div class="si">🧭</div><div class="sn">6 语法加油站</div><div class="st">4 条</div></div>
  <div class="step" data-s="6"><div class="si">✍️</div><div class="sn">7 用词造句</div><div class="st">15 题</div></div>
  <div class="step" data-s="7"><div class="si">🎯</div><div class="sn">8 闯关小测</div><div class="st">10 题</div></div>
  <div class="step" data-s="8"><div class="si">💬</div><div class="sn">9 合书复述</div><div class="st">5 分钟</div></div>
  <div class="step" data-s="9"><div class="si">📊</div><div class="sn">复习记录</div><div class="st">每周</div></div>'''
rep(old_stepper, new_stepper)

# ============ 3. 造句 section：去掉主题词汇网 + 重编号 ============
rep('''  <div data-page-node-id="OKgUxKiwfCn2Ktf5b5ujrK" class="guess-q" style="margin-top:4px"><!--pnid:STA13lJ0bG8VCawGt4vMVT-->🕸️ 主题词汇网（点词听发音，试着说出它的中文和用法）</div>
  <div data-page-node-id="k3vNKxu9NDbkZ4ak4uNfSO" class="topic-grid" id="topicGrid"></div>

  <div data-page-node-id="m5cKg3NvkA7k4oXuWfuihK" class="guess-q" style="margin-top:20px">''',
'''  <div data-page-node-id="m5cKg3NvkA7k4oXuWfuihK" class="guess-q" style="margin-top:4px">''')

rep('<section data-page-node-id="VX8B2EVxzyHQW9gMbKb3lS" class="sp" data-s="4">',
    '<section data-page-node-id="VX8B2EVxzyHQW9gMbKb3lS" class="sp" data-s="6">')
rep('第五步 · 用词造句</h2>', '第七步 · 用词造句</h2>')
rep('<!--pnid:arvSb8LFF2OV7BuAodPDQf--><!-- ===== STEP 5 用词造句 ===== -->',
    '<!-- ===== STEP 7 用词造句 ===== -->')
# 造句描述与要点
rep('复习的最后一环是<b data-page-node-id="IYdSpCFajfxUXgPPyV9N2M"><!--pnid:i4ZJCJ8KDaSlOsAP04HgkD-->把被动词汇变成主动词汇</b><!--pnid:F6yxmeYglSDHws5g84jqIJ-->：先看主题词汇网，把散落的词按主题串起来；再用造句框架，挑词口头造句。会用的词才是真正记住的词。',
    '这一步<b data-page-node-id="IYdSpCFajfxUXgPPyV9N2M">把被动词汇变成主动词汇</b>：15 道选词填空题里的单词选自《读本正文汇总》的 <b>Key Words、词汇表、本课新单词</b> 三列。读句子，从 3 个选项里点正确的词填进空里，填对可以点「听整句」跟读一遍。')
rep('<div data-page-node-id="m5cKg3NvkA7k4oXuWfuihK" class="guess-q" style="margin-top:4px"><!--pnid:c3EWlJ91EZdwS4K1DUnu1n-->✍️ 选词填空：读句子，从下面 3 个词里点一个正确的填进去</div>',
    '<div data-page-node-id="m5cKg3NvkA7k4oXuWfuihK" class="guess-q" style="margin-top:4px">✍️ 选词填空（15 题）：读句子，从 3 个选项里点一个正确的填进去</div>')
rep('核心词 from / give / good / grow / these / things / us / use 必须过关；Glossary 主题词（cacao beans / citrus / fruit / rubber trees / wood 等）靠图片认读即可。 口头造句不要求写对拼写，先建立"我能用英文表达"的感觉；说得不顺的词，标记到"复习记录"的未掌握清单。',
    '15 个单词的来源：Key Words（from、give、good、grow、these、things、use）＋ 词汇表（wood、fruit、citrus、place）＋ 本课新单词（chocolate、apricot、mandarin、coconut）。填对后跟着读整句，顺便把句子记熟；说得不顺的词，标记到「复习记录」的未掌握清单。')
rep('<button data-page-node-id="arQ41lNzl9wLvWdx4nNfoX" class="done-btn" data-step="4">',
    '<button data-page-node-id="arQ41lNzl9wLvWdx4nNfoX" class="done-btn" data-step="6">')

# ============ 4. 插入短语卡 + 语法加油站 section（在造句 section 前） ============
NEW_SECTIONS = '''<!-- ===== STEP 5 短语卡 ===== -->
<section class="sp" data-s="4">
<div class="step-card">
  <div class="step-head"><span class="big">🧩</span><h2>第五步 · 短语卡</h2></div>
  <div class="step-meta"><span class="chip-t b">3 分钟</span><span class="chip-t g">数据来自「本课新短语」列</span></div>
  <div class="step-desc">本课短语来自《读本正文汇总》的「本课新短语」列。点短语展开课文例句，先自己读一遍，再点「听例句」核对发音。</div>
  <div id="pzList"></div>
  <div class="keypoint"><b>学习要点：</b>短语是"现成的表达块"——整块记、整块用，说句子的时候直接调用，不用现场组词。每条短语都在课文里出现过，展开例句就能看到它的真实用法。</div>
  <button class="done-btn" data-step="4">✓ 完成这一步</button>
</div>
</section>

<!-- ===== STEP 6 语法加油站 ===== -->
<section class="sp" data-s="5">
<div class="step-card">
  <div class="step-head"><span class="big">🧭</span><h2>第六步 · 语法加油站</h2></div>
  <div class="step-meta"><span class="chip-t b">4 分钟</span><span class="chip-t g">数据来自「本课新语法」列</span></div>
  <div class="step-desc">本课语法点来自《读本正文汇总》的「本课新语法」列。点开每条语法点，读例句并跟着说一遍，体会句型的用法。</div>
  <div id="gxList"></div>
  <div class="keypoint"><b>学习要点：</b>give 的两种"给法"意思一样——人在前用 give us wood，物在前用 give wood to us；for 后面的动词要加 -ing（for making things）；these 后面接复数名词（These trees）。</div>
  <button class="done-btn" data-step="5">✓ 完成这一步</button>
</div>
</section>

'''
anchor = '<!-- ===== STEP 7 用词造句 ===== -->'
rep(anchor, NEW_SECTIONS + anchor)

# ============ 5. 小测/复述/记录 section 重编号 ============
rep('<section data-page-node-id="d8EFH1mRBTGtmNZd3cgm4Y" class="sp" data-s="5">',
    '<section data-page-node-id="d8EFH1mRBTGtmNZd3cgm4Y" class="sp" data-s="7">')
rep('<section data-page-node-id="9EWlCx5UGFKQzN65ETLsiE" class="sp" data-s="6">',
    '<section data-page-node-id="9EWlCx5UGFKQzN65ETLsiE" class="sp" data-s="8">')
rep('<!-- ===== STEP 7 合书复述 ===== -->', '<!-- ===== STEP 9 合书复述 ===== -->')
rep('第七步 · 合书复述</h2>', '第九步 · 合书复述</h2>')
rep('<button data-page-node-id="tCIFAH43Wf5FMv0LYDf5Np" class="done-btn" data-step="6">',
    '<button data-page-node-id="tCIFAH43Wf5FMv0LYDf5Np" class="done-btn" data-step="8">')
rep('<section data-page-node-id="C2Uz6N09sWNwBngPnScrhU" class="sp" data-s="7">',
    '<section data-page-node-id="C2Uz6N09sWNwBngPnScrhU" class="sp" data-s="9">')

# ============ 6. CSS：删主题词汇网样式，加短语卡/语法样式 ============
rep('''.topic-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:6px}
.topic-card{background:#fff;border-radius:14px;padding:14px 16px;border:2px solid var(--line);box-shadow:var(--shadow)}
.topic-card h4{font-size:12pt;color:var(--purple);margin-bottom:8px;display:flex;align-items:center;gap:6px}
.topic-words{display:flex;gap:6px;flex-wrap:wrap}
.topic-w{border:1.5px solid var(--line);background:#faf7ff;border-radius:999px;padding:5px 11px;font-size:12pt;font-weight:700;cursor:pointer}
.topic-w:hover{border-color:var(--purple)}''',
'''/* STEP5 短语卡 / STEP6 语法加油站（仿 RoadRules_Summary_PS） */
.pz-item{border-bottom:1px solid var(--line);padding:11px 2px}
.pz-item .head{display:flex;justify-content:space-between;align-items:baseline;gap:8px;cursor:pointer;font-weight:700;font-size:15px}
.pz-item .head::after{content:"▾";color:var(--muted);flex-shrink:0}
.pz-item.open .head::after{content:"▴"}
.pz-item .cn{color:var(--muted);font-size:13px;font-weight:normal}
.pz-item .body{display:none;color:#57534e;font-size:14px;padding-top:6px}
.pz-item.open .body{display:block}
.gx-acc{border:1px solid var(--line);border-radius:10px;margin-bottom:10px;overflow:hidden;background:#fff}
.gx-acc .head{padding:12px 16px;cursor:pointer;font-weight:700;font-size:15px;display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.gx-acc .head .n{background:var(--purple);color:#fff;border-radius:6px;font-size:12px;padding:1px 8px;flex-shrink:0}
.gx-acc .head .chip{background:#f3e6f7;color:#7c3fa8;border-radius:999px;font-size:11px;padding:1px 10px;font-weight:normal}
.gx-acc .body{display:none;padding:0 16px 14px;font-size:14px}
.gx-acc.open .body{display:block}
.gx-rule{background:#ebfbee;border-radius:10px;padding:12px 14px;font-size:14px;line-height:1.8}
.gx-rule b{color:#2f9e44}
.fill-src{font-size:12px;color:var(--muted);margin-bottom:6px}''')
rep('@media(max-width:640px){.info-grid,.topic-grid{grid-template-columns:1fr}}',
    '@media(max-width:640px){.info-grid{grid-template-columns:1fr}}')

# ============ 7. JS：删 TOPICS 数据与渲染 ============
rep('''const TOPICS=[{t:"树的馈赠：吃的东西",e:"🍫",ws:["chocolate","fruit","apples","oranges","coconuts","bananas"]},
 {t:"树的馈赠：做东西",e:"🪵",ws:["wood","houses","rubber","boots","balls","make things"]},
 {t:"树是动物和孩子的乐园",e:"🐿️",ws:["homes","squirrels","monkeys","birds","place to play"]}];
''', '')
rep('''/* ===== STEP4 主题词汇网 + 造句 ===== */
document.getElementById('topicGrid').innerHTML=TOPICS.map(t=>
 `<div class="topic-card"><h4>${t.e} ${t.t}</h4><div class="topic-words">${
   t.ws.map(w=>`<span class="topic-w" data-tw="${typeof w==='string'?w:w.w}">${typeof w==='string'?w:w.w}</span>`).join('')
 }</div></div>`).join('');
document.querySelectorAll('[data-tw]').forEach(b=>b.onclick=()=>speak(b.dataset.tw,b));
function sentWithBlank''', '''/* ===== STEP7 选词填空（15 词来自 Key Words/词汇表/本课新单词） ===== */
function sentWithBlank''')

# ============ 8. JS：替换 FRAMES 为 15 题 ============
old_frames_start = html.index('const FRAMES=[')
old_frames_end = html.index('];', old_frames_start) + 2
NEW_FRAMES = '''const FRAMES=[
 {sent:"Good things come from trees.",knock:"from",opts:["to","from","at"],cn:"从…来",src:"Key Words"},
 {sent:"These trees give us something good to eat.",knock:"give",opts:["give","grow","get"],cn:"给",src:"Key Words"},
 {sent:"These trees give us good things to eat.",knock:"good",opts:["new","good","big"],cn:"好的",src:"Key Words"},
 {sent:"They grow beans that we use to make chocolate.",knock:"grow",opts:["make","take","grow"],cn:"生长；长出",src:"Key Words"},
 {sent:"These trees give us good fruit, too.",knock:"These",opts:["These","They","This"],cn:"这些",src:"Key Words"},
 {sent:"We get something to make things like boots and balls.",knock:"things",opts:["trees","things","animals"],cn:"东西",src:"Key Words"},
 {sent:"We use beans to make chocolate.",knock:"use",opts:["eat","use","grow"],cn:"使用",src:"Key Words"},
 {sent:"They grow wood that we use to make houses.",knock:"wood",opts:["wood","water","beans"],cn:"木材",src:"词汇表"},
 {sent:"There are trees that give us fruit to eat.",knock:"fruit",opts:["homes","place","fruit"],cn:"水果",src:"词汇表"},
 {sent:"Citrus trees give us oranges and lemons.",knock:"Citrus",opts:["Citrus","Cocoa","Palm"],cn:"柑橘类",src:"词汇表"},
 {sent:"Big trees give us a good place to play.",knock:"place",opts:["plant","place","plate"],cn:"地方",src:"词汇表"},
 {sent:"They grow beans that we use to make chocolate.",knock:"chocolate",opts:["houses","chocolate","wood"],cn:"巧克力",src:"本课新单词"},
 {sent:"They grow good things like apples and apricots.",knock:"apricots",opts:["boots","balls","apricots"],cn:"杏子",src:"本课新单词"},
 {sent:"They grow oranges and mandarins.",knock:"mandarins",opts:["mandarins","apricots","coconuts"],cn:"橘子",src:"本课新单词"},
 {sent:"They grow dates and nuts and coconuts and bananas.",knock:"coconuts",opts:["apples","coconuts","boxes"],cn:"椰子",src:"本课新单词"},
];'''
html = html[:old_frames_start] + NEW_FRAMES + html[old_frames_end:]

# fill-card 模板加来源标签
rep(''' `<div class="fill-card" data-fi="${i}">
   <div class="fill-sent" id="fs${i}">${sentWithBlank(f,false)}</div>''',
''' `<div class="fill-card" data-fi="${i}">
   <div class="fill-src">📌 来源：${f.src||''} · ${escV(f.cn)}</div>
   <div class="fill-sent" id="fs${i}">${sentWithBlank(f,false)}</div>''')

# ============ 9. JS：短语卡 + 语法加油站数据与渲染 ============
rep('''/* ===== STEP4 自然拼读（本课拼读卡片，仿 phonics.html） ===== */
const PHONICS=[];''',
'''/* ===== STEP4 自然拼读（本课拼读卡片，仿 phonics.html） ===== */
const PHONICS=[];
/* ===== STEP5 短语卡数据（来自「本课新短语」列；本课该列为空，显示空状态，不兜底） ===== */
const PHRASE_CARDS=[];
/* ===== STEP6 语法加油站数据（来自「本课新语法」列） ===== */
const GRAMMAR=[
 {t:"give + 人 + 物：把某物给某人",tag:"双宾语句型",
  body:"give 后面先接<b>人</b>（宾格），再接<b>东西</b>。课文例句：<b>give us wood</b>（给我们木材）、<b>give us fruit</b>（给我们水果）。<br>试一试：Trees give us apples.（树给我们苹果。）"},
 {t:"give + 物 + to + 人：把某物给某人",tag:"give…to… 句型",
  body:"<b>东西</b>在前、<b>人</b>在后，中间用 <b>to</b> 连接，意思和「give + 人 + 物」一样。课文例句：<b>give homes to little animals</b>（给小动物提供家）。<br>两种说法可以互换：give us wood = give wood to us。"},
 {t:"for + doing：用来做……",tag:"介词 + 动名词",
  body:"for 后面的动词要加 <b>-ing</b>，表示「用来做什么」。课文例句：<b>wood for making things</b>（用来做东西的木材）。<br>同款说法：a place <b>for playing</b>（玩的地方）。"},
 {t:"these 的用法：这些……",tag:"指示代词",
  body:"<b>these</b> 指「近处的多个」，后面接<b>复数名词</b>。课文例句：<b>These trees</b> give us…（这些树给我们……）。<br>对比：近处一个用 <b>this tree</b>；远处的多个用 <b>those trees</b>。"},
];''')

# 渲染：插在 pgrid addEventListener 块之后
rep(''' const card=e.target.closest('.wcard');
 if(card)card.classList.toggle('flipped');
});

/* ===== 复习记录：单词 / 拼读 记忆度统计 ===== */''',
''' const card=e.target.closest('.wcard');
 if(card)card.classList.toggle('flipped');
});

/* ===== STEP5 短语卡渲染（仿 RoadRules_Summary_PS 短语卡模块） ===== */
const pzList=document.getElementById('pzList');
pzList.innerHTML=PHRASE_CARDS.length?PHRASE_CARDS.map(p=>
 `<div class="pz-item"><div class="head"><span>${escV(p.p)}</span><span class="cn">${escV(p.cn)}</span></div>
  <div class="body">例句：${escV(p.full)} <button class="btn sm ghost" data-pzs="${escV(p.full)}">🔊 听例句</button></div></div>`).join('')
 :'<div class="wrong-empty" style="margin-bottom:8px">🌱 本课「本课新短语」列为空，没有新短语卡，直接进入下一步吧。以后该列有内容时会自动生成短语卡。</div>';
pzList.querySelectorAll('.pz-item .head').forEach(h=>h.onclick=()=>h.parentElement.classList.toggle('open'));
pzList.querySelectorAll('[data-pzs]').forEach(b=>b.onclick=()=>speak(b.dataset.pzs,b));
/* ===== STEP6 语法加油站渲染（仿 RoadRules_Summary_PS 语法加油站模块） ===== */
const gxList=document.getElementById('gxList');
gxList.innerHTML=GRAMMAR.map((g,i)=>
 `<div class="gx-acc"><div class="head"><span class="n">${i+1}</span>${escV(g.t)}<span class="chip">${escV(g.tag)}</span></div>
  <div class="body"><div class="gx-rule">${g.body}</div></div></div>`).join('');
gxList.querySelectorAll('.gx-acc .head').forEach(h=>h.onclick=()=>h.parentElement.classList.toggle('open'));

/* ===== 复习记录：单词 / 拼读 记忆度统计 ===== */''')

# ============ 10. 存档迁移 + DONE_STEPS + 只练错题跳转 ============
rep('''if(state.steps[2]&&!state.steps[6]){state.steps[6]=state.steps[2];delete state.steps[2];}
if(state.steps[3]&&!state.steps[4]){state.steps[4]=state.steps[3];delete state.steps[3];}''',
'''if(state.steps[2]&&!state.steps[6]){state.steps[6]=state.steps[2];delete state.steps[2];}
if(state.steps[3]&&!state.steps[4]){state.steps[4]=state.steps[3];delete state.steps[3];}
/* v3 迁移：v2 存档里 6=复述→8、4=造句→6（先迁复述再迁造句，避免覆盖） */
if(state.steps[6]&&!state.steps[8]){state.steps[8]=state.steps[6];delete state.steps[6];}
if(state.steps[4]&&!state.steps[6]){state.steps[6]=state.steps[4];delete state.steps[4];}''')
rep('const DONE_STEPS=[0,1,2,3,4,6];', 'const DONE_STEPS=[0,1,2,3,4,5,6,8];')
rep("showStep(5);startQuiz(items);", "showStep(7);startQuiz(items);")

io.open(P, 'w', encoding='utf-8').write(html)
print('OK, changed chars:', len(n0), '->', len(html))
