# -*- coding: utf-8 -*-
"""2026-12-03 第二轮改造：
1) 排班表起始日增加显式保存按钮 + input 自动保存；
2) 首页日历增加「同步排班」按钮（重复读取 localStorage）；
3) Red Rocket Readers 移到英语知识下方，原位置新增「今天该读哪一本」板块。
每处替换均唯一性校验，失败即中止。
"""
import io
import os

ROOT = r'D:\YoYo\YoYo-study\YoYo-study'
SCHED = os.path.join(ROOT, '红火箭288本艾宾浩斯排班表.html')
INDEX = os.path.join(ROOT, 'index.html')


def read(p):
    with io.open(p, encoding='utf-8', newline='') as f:
        return f.read()


def write(p, s):
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)


def rep(s, old, new, tag):
    n = s.count(old)
    if n != 1:
        raise SystemExit('[%s] 命中 %d 次（预期 1 次）' % (tag, n))
    return s.replace(old, new)


# ---------------- 1. 排班表：保存按钮 ----------------
s = read(SCHED)
s = rep(
    s,
    '<span class="sub">起始日期可改，顺延状态自动保存在本机浏览器</span>',
    '<span class="sub">起始日期可改，改完请点「保存起始日」；顺延状态自动保存在本机浏览器</span>',
    '排班表副标题',
)
s = rep(
    s,
    '''      <div class="field">
        <label for="startDate">第 1 个学习日（可改）</label>
        <input type="date" id="startDate" value="2026-12-01">
      </div>
''',
    '''      <div class="field">
        <label for="startDate">第 1 个学习日（可改）</label>
        <input type="date" id="startDate" value="2026-12-01">
      </div>
      <div class="field">
        <label for="btnSaveStart">起始日保存</label>
        <button type="button" id="btnSaveStart">💾 保存起始日</button>
      </div>
''',
    '排班表保存按钮',
)
s = rep(
    s,
    "$('startDate').addEventListener('change', () => { saveState(); refresh(); });",
    """$('startDate').addEventListener('change', () => { saveState(); refresh(); });
/* 输入即保存：即使改完直接关掉页面，起始日也不会回退 */
$('startDate').addEventListener('input', () => { saveState(); });
$('btnSaveStart').addEventListener('click', () => {
  saveState(); refresh();
  const btn = $('btnSaveStart'), old = '💾 保存起始日';
  btn.textContent = '✅ 已保存';
  clearTimeout(btn._resetTimer);
  btn._resetTimer = setTimeout(() => { btn.textContent = old; }, 1800);
});""",
    '排班表保存事件',
)
write(SCHED, s)
print('排班表：已加入起始日保存按钮与自动保存')

# ---------------- 2/3. 首页 index.html ----------------
s = read(INDEX)

# CSS 网格区域
s = rep(
    s,
    '''.panel-hist{grid-area:2/1}
.panel-books{grid-area:1/2}
.panel-know{grid-area:2/2/4/3}
.panel-quote{grid-area:3/1}''',
    '''.panel-hist{grid-area:2/1}
.panel-today{grid-area:1/2}
.panel-know{grid-area:2/2}
.panel-books{grid-area:3/2}
.panel-quote{grid-area:3/1}''',
    'CSS 网格区域',
)
s = rep(
    s,
    '  .panel-hist,.panel-books,.panel-know,.panel-quote{grid-area:auto}',
    '  .panel-hist,.panel-today,.panel-books,.panel-know,.panel-quote{grid-area:auto}',
    'CSS 媒体查询',
)

# 新增样式
TODAY_CSS = '''/* 同步排班按钮 */
.sync-btn{
  border:1.5px solid #e2d7fa;background:#faf8ff;color:var(--purple-d);
  font-size:11.5px;font-weight:800;font-family:inherit;border-radius:999px;
  padding:5px 11px;cursor:pointer;transition:.18s;white-space:nowrap;
}
.sync-btn:hover{background:#efe8ff;border-color:#c9b3f5}
.sync-btn.busy{opacity:.6;pointer-events:none}
/* 今天该读哪一本 */
.today-date{margin-top:10px;padding:9px 12px;border-radius:11px;
  background:linear-gradient(100deg,#f2edff,#eef7ff);font-size:12.5px;font-weight:800;color:var(--purple-d)}
.today-none{
  flex:1 0 100%;padding:48px 10px;text-align:center;font-size:clamp(20px,3vw,28px);font-weight:900;
  letter-spacing:1px;background:linear-gradient(90deg,#ff6fa5,#ffb524,#8e7cf0,#2fb6c4);
  -webkit-background-clip:text;background-clip:text;color:transparent;
  animation:todayHue 3s ease-in-out infinite alternate;
}
@keyframes todayHue{from{filter:saturate(1)}to{filter:saturate(1.45) brightness(1.07)}}
.today-flag{position:absolute;top:8px;left:8px;z-index:2;padding:3px 8px;border-radius:999px;
  font-size:10.5px;font-weight:900;color:#fff;box-shadow:0 2px 8px rgba(0,0,0,.18)}
.today-flag.t1{background:#2ea66a}
.today-flag.t2{background:#d68b1e}
.today-flag.t3{background:#6b4fc4}
.today-card .card-tag{font-size:11.5px}
'''
s = rep(s, '@media(max-width:900px){', TODAY_CSS + '@media(max-width:900px){', 'CSS 新增样式')

# 日历头部加同步按钮
s = rep(
    s,
    '''        <div class="cal-bar">
          <div class="cal-title" id="calTitle"></div>
          <div class="nav">
            <button type="button" id="prevM" aria-label="上个月">‹</button>
            <button type="button" id="nextM" aria-label="下个月">›</button>
          </div>
        </div>''',
    '''        <div class="cal-bar">
          <div class="cal-title" id="calTitle"></div>
          <div style="display:flex;align-items:center;gap:7px">
            <div class="nav">
              <button type="button" id="prevM" aria-label="上个月">‹</button>
              <button type="button" id="nextM" aria-label="下个月">›</button>
            </div>
            <button type="button" class="sync-btn" id="syncSched" title="重新读取排班表的最新设置">↻ 同步排班</button>
          </div>
        </div>''',
    '同步按钮 HTML',
)

# 把原 books 区块取出，换成 today 区块；再把 books 区块插到 know 区块之后
MARK = '    <section class="panel panel-books">'
i0 = s.find(MARK)
if i0 < 0:
    raise SystemExit('未找到 panel-books 起始')
i1 = s.find('    </section>', i0)
if i1 < 0:
    raise SystemExit('未找到 panel-books 结束')
i1 += len('    </section>\n')
books_block = s[i0:i1]

TODAY_BLOCK = '''    <section class="panel panel-today">
      <div class="panel-head">
        <h2>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#7b61d6" d="M12 2 2.8 7v10L12 22l9.2-5V7L12 2zm0 2.3 6.8 3.7L12 11.7 5.2 8 12 4.3zM4.8 9.4l6.2 3.4v6.6l-6.2-3.4V9.4zm8.4 10V12.8l6.2-3.4v6.6l-6.2 3.4z"/></svg>
          今天该读哪一本
        </h2>
        <span class="sub" id="todaySub"></span>
      </div>
      <div class="books">
        <div class="today-date" id="todayDate"></div>
        <div class="book-slider">
          <button type="button" class="slider-arrow" id="todayPrev" aria-label="向左滑动">‹</button>
          <div class="book-grid" id="todayGrid"></div>
          <button type="button" class="slider-arrow" id="todayNext" aria-label="向右滑动">›</button>
        </div>
        <div class="hint">书单来自左侧日历；点封面打开复习页。排班有变时点日历上的「同步排班」。</div>
      </div>
    </section>
'''
s = s[:i0] + TODAY_BLOCK + s[i1:]
k0 = s.find('    <section class="panel panel-know">')
if k0 < 0:
    raise SystemExit('未找到 panel-know 起始')
k1 = s.find('    </section>', k0)
if k1 < 0:
    raise SystemExit('未找到 panel-know 结束')
k1 += len('    </section>\n')
s = s[:k1] + books_block + s[k1:]
print('首页：板块顺序已调整，今日书单板块已插入')

# JS：把排班读取抽成可重复执行的 readSchedule()
a = s.find('  /* 读取排班表页面写入的配置')
b = s.find('  function tasksOf(d){')
if a < 0 or b < 0 or b <= a:
    raise SystemExit('未找到排班读取代码块边界')
NEW_SCHED_JS = '''  /* 读取排班表页面写入的配置（同源 localStorage）；可点「同步排班」重新读取 */
  var start = '2026-12-01', ops = [], base = null;
  var WD = [], date2day = {}, day2date = {};
  function netAt(k){ var n=0; for(var i=0;i<ops.length;i++) if(ops[i].k<=k) n+=ops[i].delta; return n; }
  function readSchedule(){
    start = '2026-12-01'; ops = [];
    try{
      var st = JSON.parse(localStorage.getItem(STORE_KEY) || 'null');
      if(st){
        if(st.start) start = st.start;
        if(Array.isArray(st.ops)) ops = st.ops.filter(function(o){
          return o && Number.isInteger(o.k) && o.k >= 1 && o.k <= TOTAL_DAYS && (o.delta === 1 || o.delta === -1);
        });
        else if(Array.isArray(st.skips)) ops = st.skips.filter(function(k){
          return Number.isInteger(k) && k >= 1;
        }).map(function(k){ return {k:k, delta:1}; });
      }
    }catch(e){}
    var sp = start.split('-').map(Number);
    base = new Date(sp[0], sp[1]-1, sp[2]);
    WD = []; var cur = new Date(base);
    while(cur.getDay() === 0 || cur.getDay() === 6) cur.setDate(cur.getDate()+1);
    while(WD.length < 800){
      if(cur.getDay() >= 1 && cur.getDay() <= 5) WD.push(new Date(cur.getFullYear(),cur.getMonth(),cur.getDate()));
      cur.setDate(cur.getDate()+1);
    }
    date2day = {}; day2date = {};
    for(var k=1;k<=TOTAL_DAYS;k++){
      var idx = (k-1) + netAt(k);
      if(idx < 0 || idx >= WD.length) continue;
      var ds = iso(WD[idx]);
      day2date[k] = WD[idx];
      if(!(ds in date2day)) date2day[ds] = k;
    }
    document.getElementById('startDateLabel').textContent =
      base.getFullYear()+'/'+ (base.getMonth()+1) +'/'+ base.getDate();
  }
  readSchedule();

'''
s = s[:a] + NEW_SCHED_JS + s[b:]

# JS：renderToday 定义
s = rep(
    s,
    '  renderCal();\n\n  /* ---------- 历史上的今天 ---------- */',
    '''  renderCal();

  /* ---------- 今天该读哪一本：按当天排班生成绘本卡片 ---------- */
  function todayCardHtml(n, label, cls){
    var b = BOOKS[n], pg = NUM2PAGE[n], cover = NUM2COVER[n];
    var title = b ? b.t : ('第 '+n+' 本');
    var href = pg ? 'RRR/'+encodeURIComponent(pg.dir)+'/'+encodeURIComponent(pg.file) : '';
    var inner = cover
      ? '<img src="covers/'+encodeURIComponent(cover)+'" alt="'+esc(title)+' 封面" loading="lazy">'
      : '<div class="nocover"><b>#'+pad3(n)+'</b><span>'+esc(title)+'</span></div>';
    return (href ? '<a class="card today-card" href="'+esc(href)+'"' : '<div class="card today-card"')+
      ' aria-label="'+esc(label+' '+title)+'">'+
      '<span class="today-flag '+cls+'">'+esc(label)+'</span>'+inner+
      '<span class="card-tag">'+esc(title)+(href?' →':' · 暂无互动页')+'</span>'+
      (href ? '</a>' : '</div>');
  }
  function renderToday(){
    var tk = iso(new Date()), k = date2day[tk];
    var box = document.getElementById('todayGrid');
    document.getElementById('todayDate').textContent =
      tk.replace(/-/g,'/')+' · '+(k ? '第 '+k+' 个学习日' : '今天不排班');
    if(!k){
      document.getElementById('todaySub').textContent = '';
      box.innerHTML = '<div class="today-none">今天看看别的吧！</div>';
      if(typeof updToday === 'function') updToday();
      return;
    }
    var t = tasksOf(k), list = [];
    if(t.first) list.push([t.first,'新学','t1']);
    if(t.second) list.push([t.second,'复习①','t2']);
    if(t.third) list.push([t.third,'复习②','t3']);
    document.getElementById('todaySub').textContent = '共 '+list.length+' 本';
    box.innerHTML = list.map(function(x){ return todayCardHtml(x[0],x[1],x[2]); }).join('');
    if(typeof updToday === 'function') updToday();
  }

  /* ---------- 历史上的今天 ---------- */''',
    'renderToday 定义',
)

# JS：carousel 初始化 + 同步按钮
s = rep(
    s,
    '''  var updBook = setupCarousel('bookGrid','bookPrev','bookNext');
  setupCarousel('knowGrid','knowPrev','knowNext');
''',
    '''  var updBook = setupCarousel('bookGrid','bookPrev','bookNext');
  setupCarousel('knowGrid','knowPrev','knowNext');
  var updToday = setupCarousel('todayGrid','todayPrev','todayNext');
  renderToday();

  /* 同步排班：重新读取排班表写入的 localStorage，刷新日历与今日书单 */
  document.getElementById('syncSched').addEventListener('click', function(){
    var btn = this;
    btn.classList.add('busy'); btn.textContent = '↻ 读取中…';
    setTimeout(function(){
      readSchedule();
      todayKey = iso(new Date());
      var keys = Object.keys(date2day).sort();
      selKey = (todayKey in date2day) ? todayKey : (keys[0] || '');
      var n = new Date();
      view = new Date(n.getFullYear(), n.getMonth(), 1);
      renderCal(); renderToday();
      btn.classList.remove('busy'); btn.textContent = '✅ 已同步';
      setTimeout(function(){ btn.textContent = '↻ 同步排班'; }, 1600);
    }, 60);
  });
''',
    'carousel 与同步按钮',
)

# JS：无链接卡片不跳转
s = rep(
    s,
    '''      var card = ev.target.closest('.card');
      if(!card || !grid.contains(card)) return;
      ev.preventDefault();
''',
    '''      var card = ev.target.closest('.card');
      if(!card || !grid.contains(card)) return;
      var href = card.getAttribute('href');
      ev.preventDefault();
      if(!href) return;
''',
    '点击守卫',
)
s = rep(
    s,
    '      var target = onLibCdn ? (tOn || card.getAttribute(\'href\')) : card.getAttribute(\'href\');',
    '      var target = onLibCdn ? (tOn || href) : href;',
    '点击目标',
)

write(INDEX, s)
print('首页：同步按钮、今日书单渲染与卡片点击守卫已完成')
