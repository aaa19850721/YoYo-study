# -*- coding: utf-8 -*-
"""index.html 优化：
1) 日历取消点亮星星，改为读取排班表配置，点击某天展示当天新学/复习书单
2) 右侧书本板块改名 Red Rocket Readers，新增 RRR 子目录下拉，按文件名降序展示卡片
"""
import json
import os
import re
import shutil

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(ROOT, 'index.html')
BACKUP = os.path.join(os.path.dirname(ROOT), '_index_before_20261203.html')

# ---------- 1. 准备数据 ----------
wb = openpyxl.load_workbook(os.path.join(ROOT, '红火箭分级阅读书目总表.xlsx'), read_only=True, data_only=True)
books = {}
for r in wb['书目总表'].iter_rows(values_only=True):
    if isinstance(r[0], int) and 1 <= r[0] <= 288:
        name = str(r[1] or '')
        m = re.match(r'^(\d+)_([^_]+)_(\d+)_(.+)$', name)
        books[str(r[0])] = {
            't': m.group(4) if m else name,
            'l': m.group(2) if m else str(r[2] or ''),
        }
assert len(books) == 288

dirs = {}
num2page = {}
for d in sorted(os.listdir(os.path.join(ROOT, 'RRR'))):
    p = os.path.join(ROOT, 'RRR', d)
    if not os.path.isdir(p):
        continue
    fs = [f for f in os.listdir(p) if f.lower().endswith('.html')]
    dirs[d] = fs
    for f in fs:
        m = re.match(r'^(\d+)_', f)
        if m:
            num2page[m.group(1)] = {'dir': d, 'file': f}

num2cover = {}
for f in os.listdir(os.path.join(ROOT, 'covers')):
    m = re.match(r'^(\d+)_', f)
    if m and f.lower().endswith('.webp'):
        num2cover[m.group(1)] = f

online = {}
s = open(INDEX, encoding='utf-8').read()
for m in re.finditer(r'href="([^"]+)"\s+data-online="([^"]+)"', s):
    fname = os.path.basename(m.group(1).replace('%20', ' '))
    online[fname] = m.group(2)

data = {'books': books, 'dirs': dirs, 'num2page': num2page,
        'num2cover': num2cover, 'online': online}
DATA_JS = json.dumps(data, ensure_ascii=False, separators=(',', ':'))

if not os.path.exists(BACKUP):
    shutil.copy2(INDEX, BACKUP)


def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit('替换 [%s] 命中 %d 次，预期 1 次' % (tag, n))
    s = s.replace(old, new, 1)


# ---------- 2. CSS ----------
CSS_OLD_START = s.index('/* 日历 */')
CSS_OLD_END = s.index('/* 书本卡片 */')
CSS_NEW = '''/* 日历 */
.cal{padding:4px 16px 15px}
.cal-bar{display:flex;align-items:center;justify-content:space-between;margin:6px 0 9px}
.cal-title{font-size:15px;font-weight:800;color:var(--purple-d)}
.nav{display:flex;gap:6px}
.nav button{
  width:28px;height:28px;border:1px solid var(--line);border-radius:9px;background:#faf8ff;
  color:var(--purple-d);font-size:16px;line-height:1;cursor:pointer;transition:.18s;
}
.nav button:hover{background:#efe8ff;transform:translateY(-1px)}
.weekdays,.days{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}
.weekdays{margin-bottom:5px}
.weekdays span{text-align:center;font-size:11px;font-weight:800;color:#a29bb4;padding:2px 0}
.weekdays span.we{color:#e08a5b}
.day{
  min-height:44px;border:1px solid #f0ebf8;border-radius:10px;background:#fdfcff;
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;
  position:relative;padding:2px;cursor:pointer;transition:background .15s,border-color .15s;
}
.day:hover{background:#f6f1ff;border-color:#cdbcf0}
.day.out{opacity:.32;pointer-events:none}
.day .num{font-size:12px;font-weight:700;color:#6b6580}
.day .dot{width:5px;height:5px;border-radius:50%;background:#cbb9ef;line-height:0}
.day.today .num{text-decoration:underline;text-underline-offset:2px}
.day.sel{border:2px solid var(--purple);background:linear-gradient(160deg,#f2ebff,#e9f1ff);box-shadow:0 0 0 2px rgba(123,97,214,.14)}
.day.sel .num{color:var(--purple-d);font-weight:900}
.day.sel .dot{background:var(--purple)}
.cal-foot{display:flex;align-items:center;justify-content:space-between;margin-top:11px;padding:9px 10px;
  background:linear-gradient(100deg,#fff8e8,#f7f1ff);border-radius:11px;font-size:11.5px;color:#6b6180}
.cal-foot b{color:var(--gold-d);font-size:14px}
.legend{display:flex;align-items:center;gap:5px}
.legend i{width:7px;height:7px;border-radius:50%;background:#cbb9ef;display:inline-block}
.legend i.sel{background:var(--purple)}
.day-plan{margin-top:10px;border:1px solid #e6ddf6;border-radius:13px;background:linear-gradient(120deg,#fbf9ff,#f5f9ff);padding:11px 12px}
.plan-head{display:flex;justify-content:space-between;align-items:center;gap:8px;padding-bottom:8px;margin-bottom:6px;border-bottom:1px dashed #ded4f4}
.plan-head b{font-size:13.5px;color:var(--purple-d)}
.plan-head span{font-size:11.5px;color:#8a82a0}
.plan-row{display:flex;align-items:flex-start;gap:8px;padding:5px 0;font-size:12.5px}
.plan-tag{flex:none;min-width:104px;padding:3px 7px;border-radius:7px;font-weight:800;font-size:11px;text-align:center}
.plan-tag.t1{background:#e9f6ee;color:#27865a}
.plan-tag.t2{background:#fff2df;color:#b37716}
.plan-tag.t3{background:#eee9ff;color:#6b4fc4}
.plan-books{line-height:1.7;word-break:break-word;color:#4c4465}
.pbook-link{color:#4b3a8f;font-weight:700;text-decoration:none;border-bottom:1px dotted #b7a6e8}
.pbook-link:hover{color:var(--purple)}
.pbook-id{color:#9b93ad;font-weight:700;margin-right:4px}
.plan-none{color:#b9b2c8}
.plan-empty{text-align:center;color:#8a82a0;padding:8px 0;font-size:12.5px}
.plan-empty span{font-size:11px;color:#aca4bd}

'''
s = s[:CSS_OLD_START] + CSS_NEW + s[CSS_OLD_END:]

# 书本板块新增样式，插在 .hint 后
rep('.hint{margin-top:12px;text-align:center;font-size:12px;color:#9b93ad}\n',
    '''.hint{margin-top:12px;text-align:center;font-size:12px;color:#9b93ad}
.dirpick{display:flex;align-items:center;gap:8px;margin-top:10px;flex-wrap:wrap}
.dirpick label{font-size:12px;font-weight:800;color:var(--purple-d);white-space:nowrap}
.dirpick select{flex:1;min-width:190px;padding:8px 10px;border:1.5px solid #e2d7fa;border-radius:10px;
  background:#faf8ff;color:#4c4465;font-size:12.5px;font-weight:700;font-family:inherit;cursor:pointer}
.dirpick select:focus{outline:none;border-color:var(--purple)}
.dirpick .sub{font-size:11px}
.nocover{width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;
  background:linear-gradient(150deg,#f3ecff,#e8f0ff);color:var(--purple-d);text-align:center;padding:10px}
.nocover b{font-size:21px}
.nocover span{font-size:12px;line-height:1.45;font-weight:700}
.emptybook{flex:1 0 100%;padding:36px 10px;text-align:center;color:#9b93ad;font-size:13px;line-height:1.9}
.emptybook span{font-size:11px;color:#b5aec5}
''', 'CSS 书本')

# ---------- 3. 日历 HTML ----------
rep('<span class="sub">打开主页即点亮当天</span>',
    '<span class="sub">点日期查看当天书单</span>', '日历副标题')

cal_old = '''        <div class="cal-foot">
          <span>本月点亮 <b id="monthCount">0</b> 天 · 累计 <b id="totalCount">0</b> 天</span>
          <span class="legend">
            <svg viewBox="0 0 24 24"><path d="M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.4 6.2 20.5l1.1-6.5L2.6 9.4l6.5-.9z"/></svg>
            已点亮
          </span>
        </div>'''
cal_new = '''        <div class="cal-foot">
          <span>排班起始 <b id="startDateLabel">—</b> · 共 288 本</span>
          <span class="legend"><i></i>有排班&nbsp;&nbsp;<i class="sel"></i>已选中</span>
        </div>
        <div class="day-plan" id="dayPlan"></div>'''
rep(cal_old, cal_new, '日历底部')

# ---------- 4. 书本板块 HTML ----------
books_start = s.index('    <section class="panel panel-books">')
books_end = s.index('    <section class="panel panel-know">')
books_new = '''    <section class="panel panel-books">
      <div class="panel-head">
        <h2>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#7b61d6" d="M4 4h7a3 3 0 0 1 3 3v13a2.5 2.5 0 0 0-2.5-2.5H4V4zm16 0h-4a3 3 0 0 0-3 3v13a2.5 2.5 0 0 1 2.5-2.5H20V4z"/></svg>
          Red Rocket Readers
        </h2>
        <span class="sub">选择级别目录，按书号从大到小排列</span>
      </div>
      <div class="books">
        <div class="dirpick">
          <label for="dirSel">级别目录</label>
          <select id="dirSel" aria-label="选择 RRR 子目录"></select>
          <span class="sub" id="bookCount"></span>
        </div>
        <div class="book-slider">
          <button type="button" class="slider-arrow" id="bookPrev" aria-label="向左滑动">‹</button>
          <div class="book-grid" id="bookGrid"></div>
          <button type="button" class="slider-arrow" id="bookNext" aria-label="向右滑动">›</button>
        </div>
        <div class="hint">点封面打开复习页；左右箭头可切换卡片。</div>
      </div>
    </section>

'''
s = s[:books_start] + books_new + s[books_end:]

# ---------- 5. 日历 JS ----------
cal_js_start = s.index('  /* ---------- 阅读打卡 ---------- */')
cal_js_end = s.index('  /* ---------- 历史上的今天 ---------- */')
CAL_JS = '''  /* ---------- 阅读打卡日历：按艾宾浩斯排班表展示当天书单 ---------- */
  var RR = RR_DATA;
  var BOOKS = RR.books, DIRS = RR.dirs, NUM2PAGE = RR.num2page, NUM2COVER = RR.num2cover, ONLINE = RR.online;
  var TOTAL_BOOKS = 288, TOTAL_DAYS = 298;
  var STORE_KEY = 'rocket_weekday_schedule_v1';
  function pad(n){ return n < 10 ? '0'+n : ''+n; }
  function pad2(n){ return String(n).padStart(2,'0'); }
  function pad3(n){ return String(n).padStart(3,'0'); }
  function esc(s){ return String(s).replace(/[&<>"']/g,function(c){
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function iso(d){ return d.getFullYear()+'-'+pad2(d.getMonth()+1)+'-'+pad2(d.getDate()); }
  function fmtDate(d){ return d.getFullYear()+'/'+(d.getMonth()+1)+'/'+d.getDate()+' 周'+'日一二三四五六'[d.getDay()]; }

  /* 读取排班表页面写入的配置（同源 localStorage）；未打开过排班表时用默认起始日 */
  var start = '2026-12-01', ops = [];
  try{
    var st = JSON.parse(localStorage.getItem(STORE_KEY) || 'null');
    if(st){
      if(st.start) start = st.start;
      if(Array.isArray(st.ops)) ops = st.ops.filter(function(o){
        return o && Number.isInteger(o.k) && o.k >= 1 && (o.delta === 1 || o.delta === -1);
      });
      else if(Array.isArray(st.skips)) ops = st.skips.filter(function(k){
        return Number.isInteger(k) && k >= 1;
      }).map(function(k){ return {k:k, delta:1}; });
    }
  }catch(e){}
  var sp = start.split('-').map(Number);
  var base = new Date(sp[0], sp[1]-1, sp[2]);

  /* 生成工作日序列，足够覆盖全部 298 个学习日及 +/− 调整 */
  var WD = [], cur = new Date(base);
  while(cur.getDay() === 0 || cur.getDay() === 6) cur.setDate(cur.getDate()+1);
  while(WD.length < 800){
    if(cur.getDay() >= 1 && cur.getDay() <= 5) WD.push(new Date(cur.getFullYear(),cur.getMonth(),cur.getDate()));
    cur.setDate(cur.getDate()+1);
  }
  function netAt(k){ var n=0; for(var i=0;i<ops.length;i++) if(ops[i].k<=k) n+=ops[i].delta; return n; }
  var date2day = {}, day2date = {};
  for(var k=1;k<=TOTAL_DAYS;k++){
    var idx = (k-1) + netAt(k);
    if(idx < 0 || idx >= WD.length) continue;
    var ds = iso(WD[idx]);
    day2date[k] = WD[idx];
    if(!(ds in date2day)) date2day[ds] = k;
  }
  document.getElementById('startDateLabel').textContent =
    base.getFullYear()+'/'+ (base.getMonth()+1) +'/'+ base.getDate();

  function tasksOf(d){
    return { first: d <= TOTAL_BOOKS ? d : null,
             second: (d-3 >= 1 && d-3 <= TOTAL_BOOKS) ? d-3 : null,
             third: (d-10 >= 1 && d-10 <= TOTAL_BOOKS) ? d-10 : null };
  }
  function bookHtml(n){
    var b = BOOKS[n], pg = NUM2PAGE[n], name = b ? b.t : ('第 '+n+' 本');
    var left = '<span class="pbook-id">#'+pad3(n)+'</span>';
    if(!pg) return left+'<span class="pbook-title">'+esc(name)+'</span>';
    var href = 'RRR/'+encodeURIComponent(pg.dir)+'/'+encodeURIComponent(pg.file);
    return '<a class="pbook-link" href="'+esc(href)+'" target="_blank" rel="noopener">#'+pad3(n)+' '+esc(name)+' ↗</a>';
  }
  function renderPlan(ds){
    var box = document.getElementById('dayPlan'), k = date2day[ds];
    if(!k){
      box.innerHTML = '<div class="plan-empty">'+esc(ds)+' 没有排班<br><span>排班只在工作日进行，或已超出 298 个学习日</span></div>';
      return;
    }
    var t = tasksOf(k), rows = [];
    rows.push('<div class="plan-head"><b>'+fmtDate(day2date[k])+'</b><span>第 '+k+' 个学习日</span></div>');
    [['新学',t.first,'t1'],['复习 ①',t.second,'t2'],['复习 ②',t.third,'t3']].forEach(function(r){
      rows.push('<div class="plan-row"><span class="plan-tag '+r[2]+'">'+r[0]+'</span><span class="plan-books">'+
        (r[1] ? bookHtml(r[1]) : '<span class="plan-none">—</span>')+'</span></div>');
    });
    box.innerHTML = rows.join('');
  }

  var now = new Date(), todayKey = iso(now);
  var view = new Date(now.getFullYear(), now.getMonth(), 1);
  var scheduledKeys = Object.keys(date2day).sort();
  var selKey = (todayKey in date2day) ? todayKey : (scheduledKeys[0] || '');
  var daysEl = document.getElementById('days');
  var titleEl = document.getElementById('calTitle');
  function renderCal(){
    var y = view.getFullYear(), m = view.getMonth();
    titleEl.textContent = y+' 年 '+(m+1)+' 月';
    var first = new Date(y,m,1).getDay(), total = new Date(y,m+1,0).getDate();
    var html = '';
    for(var i=0;i<first;i++) html += '<div class="day out"></div>';
    for(var d=1;d<=total;d++){
      var ds = y+'-'+pad2(m+1)+'-'+pad2(d);
      var has = (ds in date2day);
      var cls = 'day'+(has?' scheduled':'')+(ds===selKey?' sel':'')+(ds===todayKey?' today':'');
      html += '<div class="'+cls+'" data-date="'+ds+'"'+(has?' title="有排班，点击查看书单"':'')+'>'+
              '<span class="num">'+d+'</span>'+(has?'<span class="dot"></span>':'')+'</div>';
    }
    daysEl.innerHTML = html;
    renderPlan(selKey);
  }
  daysEl.addEventListener('click',function(ev){
    var el = ev.target.closest('.day[data-date]');
    if(!el) return;
    selKey = el.getAttribute('data-date');
    renderCal();
  });
  document.getElementById('prevM').addEventListener('click',function(){ view.setMonth(view.getMonth()-1); renderCal(); });
  document.getElementById('nextM').addEventListener('click',function(){ view.setMonth(view.getMonth()+1); renderCal(); });
  renderCal();

'''
s = s[:cal_js_start] + CAL_JS + s[cal_js_end:]

# ---------- 6. 书本 JS ----------
card_js_start = s.index('  /* ---------- 书本卡片：按点击位置 3D 倾斜，保持 0.5 秒后跳转 ---------- */')
card_js_end = s.rindex('})();')
CARD_JS = '''  /* ---------- 卡片区横向滑动（通用）：一行 3 张，左右箭头切换，scroll-snap 对齐 ---------- */
  function setupCarousel(gridId, prevId, nextId){
    var grid = document.getElementById(gridId);
    var prevBtn = document.getElementById(prevId);
    var nextBtn = document.getElementById(nextId);
    if(!grid || !prevBtn || !nextBtn) return function(){};
    function slideStep(){
      var c = grid.querySelector('.card');
      var w = c ? c.getBoundingClientRect().width : grid.clientWidth;
      var gap = parseFloat(getComputedStyle(grid).columnGap) || 14;
      return w + gap;
    }
    function updateArrows(){
      var maxScroll = grid.scrollWidth - grid.clientWidth;
      prevBtn.disabled = grid.scrollLeft <= 1;
      nextBtn.disabled = grid.scrollLeft >= maxScroll - 1;
    }
    prevBtn.addEventListener('click',function(){ grid.scrollBy({left:-slideStep(),behavior:'smooth'}); });
    nextBtn.addEventListener('click',function(){ grid.scrollBy({left:slideStep(),behavior:'smooth'}); });
    grid.addEventListener('scroll',updateArrows,{passive:true});
    window.addEventListener('resize',updateArrows);
    updateArrows();
    return updateArrows;
  }
  var updBook = setupCarousel('bookGrid','bookPrev','bookNext');
  setupCarousel('knowGrid','knowPrev','knowNext');

  /* ---------- Red Rocket Readers：按目录动态生成卡片 ---------- */
  var dirSel = document.getElementById('dirSel'), bookGrid = document.getElementById('bookGrid');
  var dirNames = Object.keys(DIRS);
  dirSel.innerHTML = dirNames.map(function(d){
    return '<option value="'+esc(d)+'">'+esc(d)+'（'+(DIRS[d]||[]).length+'）</option>';
  }).join('');
  var defaultDir = ('10 Early 3 非虚构（蓝色）' in DIRS) ? '10 Early 3 非虚构（蓝色）' :
    (dirNames.filter(function(d){ return (DIRS[d]||[]).length; })[0] || dirNames[0]);
  dirSel.value = defaultDir;
  function renderBooks(){
    var dir = dirSel.value || '';
    var fs = (DIRS[dir]||[]).slice().sort().reverse();  /* 文件名从大到小 */
    document.getElementById('bookCount').textContent = '共 '+fs.length+' 个页面';
    if(!fs.length){
      bookGrid.innerHTML = '<div class="emptybook">这个目录还没有复习页面<br><span>可先用「英语知识」里的学习手册</span></div>';
      updBook();
      return;
    }
    bookGrid.innerHTML = fs.map(function(f){
      var m = f.match(/^(\\d+)_/), n = m ? m[1] : '0';
      var cover = NUM2COVER[n], b = BOOKS[n];
      var title = b ? b.t : f.replace(/\\.html$/i,'');
      var href = 'RRR/'+encodeURIComponent(dir)+'/'+encodeURIComponent(f);
      var on = ONLINE[f] || '';
      return '<a class="card" href="'+esc(href)+'"'+(on?' data-online="'+esc(on)+'"':'')+
        ' aria-label="打开 '+esc(title)+'">'+
        (cover ? '<img src="covers/'+encodeURIComponent(cover)+'" alt="'+esc(title)+' 封面" loading="lazy">' :
                 '<div class="nocover"><b>#'+pad3(+n)+'</b><span>'+esc(title)+'</span></div>')+
        '<span class="card-tag">'+esc(title)+' →</span></a>';
    }).join('');
    updBook();
  }
  dirSel.addEventListener('change',renderBooks);
  renderBooks();

  /* 卡片点击（事件委托，兼容动态生成）：按点击位置 3D 倾斜，0.5 秒后跳转 */
  document.querySelectorAll('.book-grid').forEach(function(grid){
    grid.addEventListener('click',function(ev){
      var card = ev.target.closest('.card');
      if(!card || !grid.contains(card)) return;
      ev.preventDefault();
      if(card.dataset.tilting) return;
      card.dataset.tilting = '1';
      var r = card.getBoundingClientRect();
      var w = r.width || card.offsetWidth || 1, h = r.height || card.offsetHeight || 1;
      var hasPoint = (ev.detail !== 0) || !!(ev.clientX || ev.clientY);
      var px = hasPoint ? (ev.clientX-r.left)/w : 0.5, py = hasPoint ? (ev.clientY-r.top)/h : 0.5;
      px = Math.max(0,Math.min(1,px)); py = Math.max(0,Math.min(1,py));
      var rx = ((0.5-py)*16).toFixed(2), ry = ((px-0.5)*16).toFixed(2);
      card.style.transition = 'transform .12s ease-out, box-shadow .12s ease-out';
      card.style.transform = 'perspective(1000px) rotateX('+rx+'deg) rotateY('+ry+'deg) scale(1.02)';
      card.style.boxShadow = '0 18px 40px rgba(91,66,160,.32), 0 0 0 4px rgba(255,214,110,.4)';
      card.style.zIndex = '5';
      var onLibCdn = location.protocol !== 'file:' && location.pathname.indexOf('/page/') === 0;
      var tOn = card.getAttribute('data-online');
      var target = onLibCdn ? (tOn || card.getAttribute('href')) : card.getAttribute('href');
      setTimeout(function(){ location.href = target; }, 500);
    });
  });

'''
s = s[:card_js_start] + CARD_JS + s[card_js_end:]

# ---------- 7. 注入数据 ----------
rep("(function(){\n  /* ---------- 阅读打卡日历：按艾宾浩斯排班表展示当天书单 ---------- */",
    "(function(){\n  var RR_DATA = " + DATA_JS + ";\n\n  /* ---------- 阅读打卡日历：按艾宾浩斯排班表展示当天书单 ---------- */",
    '注入数据')

open(INDEX, 'w', encoding='utf-8', newline='').write(s)
print('完成：index.html %d → %d 字符；数据 %d 本书 / %d 目录 / %d 页面 / %d 封面 / %d 在线链接' %
      (len(open(BACKUP, encoding='utf-8').read()), len(s), len(books), len(dirs), len(num2page), len(num2cover), len(online)))
