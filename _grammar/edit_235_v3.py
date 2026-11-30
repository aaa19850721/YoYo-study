# -*- coding: utf-8 -*-
"""235 页 v4 微调（用户 6 点）：
1) 目标徽章改为 Early 3；2) 删除副标题行；3) 删除进度卡（JS 加守卫）；
4) 删除复习版横幅；5) 步骤条左右加滚动箭头；6) 造句卡去掉来源行（防泄答案）
"""
import io
P = r'RRR/235_Early 3_43_Good Things from Trees.html'
s = io.open(P, encoding='utf-8').read()

def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, 'count=%d for %r...' % (s.count(old), old[:60])
    s = s.replace(old, new)

# 1. 目标徽章 → Early 3
rep('<!--pnid:fzFl1uWOiPQcrRyQfP232d-->目标 <b data-page-node-id="DcQPFGsKD5I2ivQIoPA4LG"><!--pnid:xYM6gmrWWhSQg35CrQKzMt-->读顺 · 会讲 · 会用</b></span>',
    '<!--pnid:fzFl1uWOiPQcrRyQfP232d-->Early <b data-page-node-id="DcQPFGsKD5I2ivQIoPA4LG"><!--pnid:xYM6gmrWWhSQg35CrQKzMt-->3</b></span>')

# 2. 删除副标题行
rep('  <div data-page-node-id="sMd4FsSqmc88EPfFZDIbGR" class="subtitle"><!--pnid:S5L1LtxogEZmkE4IfeJ7nc-->红火箭分级阅读 · 复习版 · Early 3（黄盒进阶）· 说明文</div>\n', '')

# 4. 删除复习版横幅
rep('<div data-page-node-id="3SUVffbARWtWLfBAmHjWss" class="review-banner"><!--pnid:2WXgfqaN1HAAmZqBj7J1LO-->🔁 <b data-page-node-id="Itj0AUSd28ScT9r0pB48mw"><!--pnid:ISpbK6OETj0kAR7P4oVm4e-->这是复习版</b><!--pnid:GOdHKh8jut9glSvG2D0jfZ-->：按十步闭环再走一遍——先听、再读、学单词、学拼读、看短语、学语法、会造句、闯小测、能复述，最后看记录。目标是"从认识到熟练"，不是重新学一遍。</div>\n\n', '')

# 3. 删除进度卡块
rep('''<div data-page-node-id="Dz99z7tVZLm9tVxyAQ2psf" class="progress-card">
  <div data-page-node-id="FAElX6LE2ljAjAosk7scFa" class="progress-head"><span data-page-node-id="4uHtFopgPmxOJAugVKN7Dr"><!--pnid:SkPf5W3t1ZHd2lEC0fQwWn-->📈 本书复习进度（复习十步闭环）</span><span data-page-node-id="6wM9zxDLqVAPsgQmG0SIzg" class="pct" id="pct"><!--pnid:iMe4ggBTrWFeqK57jb6OHa-->0 / 5 步完成</span></div>
  <div data-page-node-id="R8qLt54U0G6eVdcM7yfMtZ" class="bar"><i data-page-node-id="OHrsgvLUg9FM3VqIA6I653" id="barFill"></i></div>
</div>

''', '')

# 3b. refreshProgress 守卫（pct/barFill 已删）
rep('''function refreshProgress(){
 const DONE_STEPS=[0,1,2,3,4,5,6,8];
 const n=DONE_STEPS.filter(i=>state.steps[i]).length;
 document.getElementById('pct').textContent=n+" / "+DONE_STEPS.length+" 步完成";
 document.getElementById('barFill').style.width=(n/DONE_STEPS.length*100)+"%";
 document.querySelectorAll('.step').forEach((s,k)=>s.classList.toggle('done',!!state.steps[k]&&DONE_STEPS.includes(k)));
}''',
'''function refreshProgress(){
 const DONE_STEPS=[0,1,2,3,4,5,6,8];
 const n=DONE_STEPS.filter(i=>state.steps[i]).length;
 const pct=document.getElementById('pct');
 if(pct){pct.textContent=n+" / "+DONE_STEPS.length+" 步完成";
  document.getElementById('barFill').style.width=(n/DONE_STEPS.length*100)+"%";}
 document.querySelectorAll('.step').forEach((s,k)=>s.classList.toggle('done',!!state.steps[k]&&DONE_STEPS.includes(k)));
}''')

# 5. 步骤条左右滚动箭头
rep('<div data-page-node-id="lrnXsPzXwYjkb8oiEGst29" class="stepper" id="stepper">',
    '''<div class="stepper-wrap">
<button class="step-arrow" id="stepArrowL" title="向左滚动步骤条">‹</button>
<div data-page-node-id="lrnXsPzXwYjkb8oiEGst29" class="stepper" id="stepper">''')
rep('''  <div class="step" data-s="9"><div class="si">📊</div><div class="sn">复习记录</div><div class="st">每周</div></div>
</div>''',
'''  <div class="step" data-s="9"><div class="si">📊</div><div class="sn">复习记录</div><div class="st">每周</div></div>
</div>
<button class="step-arrow" id="stepArrowR" title="向右滚动步骤条">›</button>
</div>''')
# CSS
rep('.stepper{display:flex;gap:6px;margin-bottom:18px;overflow-x:auto;padding-bottom:4px}',
    '''.stepper{display:flex;gap:6px;margin-bottom:18px;overflow-x:auto;padding-bottom:4px;scroll-behavior:smooth}
.stepper-wrap{display:flex;align-items:center;gap:6px;margin-bottom:18px}
.stepper-wrap .stepper{margin-bottom:0;flex:1;min-width:0}
.step-arrow{flex-shrink:0;width:34px;height:56px;border:2px solid var(--line);background:#fff;border-radius:12px;font-size:20px;font-weight:800;color:var(--purple);cursor:pointer;box-shadow:var(--shadow)}
.step-arrow:hover{background:#faf7ff;border-color:var(--purple)}''')
# JS 滚动
rep('''document.querySelectorAll('.step').forEach(s=>s.onclick=()=>showStep(+s.dataset.s));''',
'''document.querySelectorAll('.step').forEach(s=>s.onclick=()=>showStep(+s.dataset.s));
document.getElementById('stepArrowL').onclick=()=>document.getElementById('stepper').scrollBy({left:-260,behavior:'smooth'});
document.getElementById('stepArrowR').onclick=()=>document.getElementById('stepper').scrollBy({left:260,behavior:'smooth'});''')

# 6. 造句卡去掉来源行
rep('''   <div class="fill-src">📌 来源：${f.src||''} · ${escV(f.cn)}</div>
''', '')
rep('.fill-src{font-size:12px;color:var(--muted);margin-bottom:6px}\n', '')

io.open(P, 'w', encoding='utf-8').write(s)
print('OK len', len(s))
