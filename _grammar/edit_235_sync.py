# -*- coding: utf-8 -*-
"""给 235 互动页增加「复习记录文件」持久层（与 237 共用 RRR/复习记录.jsonl）：
- 每本书一行 JSONL，lesson 主键 = 课程文件名（不含 .html）
- 保存 235 全部 state 字段：steps/days/record/wrongs/mastery/quizzes/wordMemo/phMemo/fillAnswers + rate
- 用词造句补充作答持久化（state.fillAnswers）
- localStorage 即时缓存 + 文件真相源（连接一次后自动写回 / 重开自动反读）
- 幂等：重复运行不会重复插入
"""
import io, sys

P = r'D:\YoYo\YoYo-study\YoYo-study\RRR\235_Early 3_43_Good Things from Trees.html'
s = io.open(P, encoding='utf-8').read()

if 'id="syncCard"' in s:
    print('ALREADY_PATCHED')
    sys.exit(0)

# ---------- 1) CSS ----------
css_anchor = "@media(max-width:640px){.info-grid{grid-template-columns:1fr}}\n</style>"
SYNC_CSS = """@media(max-width:640px){.info-grid{grid-template-columns:1fr}}
.sync-card{margin:18px 0 0;padding:16px 18px;border:2px solid #ded0ff;border-radius:var(--radius);background:linear-gradient(135deg,#faf7ff,#f0f7ff)}
.sync-title{font-size:14pt;font-weight:800;color:var(--purple);margin-bottom:6px}
.sync-desc{font-size:11.5pt;color:var(--muted);line-height:1.7;margin-bottom:10px}
.sync-desc b{color:var(--purple)}
.sync-status{display:inline-block;font-size:11pt;font-weight:700;color:var(--purple);background:#fff;border:1px solid #ded0ff;border-radius:999px;padding:5px 12px;margin-bottom:12px}
.sync-btns{display:flex;gap:10px;flex-wrap:wrap;justify-content:center}
.sync-btn{border:2px solid #ded0ff;background:#fff;color:var(--purple);font-size:11.5pt;font-weight:800;padding:9px 14px;border-radius:999px;cursor:pointer;transition:transform .15s,box-shadow .15s;-webkit-tap-highlight-color:transparent}
.sync-btn:hover{transform:translateY(-2px);box-shadow:0 6px 14px rgba(107,79,196,.18)}
.sync-btn.primary{background:var(--purple);color:#fff;border-color:var(--purple)}
@media(max-width:640px){.sync-btns{flex-direction:column}.sync-btn{width:100%}}
</style>"""
assert s.count(css_anchor) == 1, ('css anchor', s.count(css_anchor))
s = s.replace(css_anchor, SYNC_CSS, 1)

# ---------- 2) HTML：同步卡片插在 resetAll 按钮前 ----------
html_anchor = '<button data-page-node-id="30cnDN4DtZtmqon4Ek2B96" class="reset" id="resetAll">'
SYNC_HTML = """<div class="sync-card" id="syncCard">
  <div class="sync-title">📁 复习记录文件</div>
  <div class="sync-desc">复习进度同时保存在本机和 <b>RRR/复习记录.jsonl</b>（每本书占一行，与 237 等课共用同一文件）。首次点「连接 / 新建文件」，在弹出的窗口里进入 RRR 目录、选中 <b>复习记录.jsonl</b>；之后会自动读写。单词学习、自然拼读、短语卡、语法加油站、用词造句、闯关小测的结果都会一起保存，即使页面被改动，重新连接同一个文件就能读回来。</div>
  <div class="sync-status" id="syncStatus">未连接文件 · 进度仅保存在本机</div>
  <div class="sync-btns">
    <button class="sync-btn primary" id="syncConnect">🔗 连接 / 新建文件</button>
    <button class="sync-btn" id="syncSave">💾 立即保存</button>
    <button class="sync-btn" id="syncRestore">📥 从文件读回</button>
  </div>
</div>
"""
assert s.count(html_anchor) == 1, ('html anchor', s.count(html_anchor))
s = s.replace(html_anchor, SYNC_HTML + html_anchor, 1)

# ---------- 3) 改造 save()：加防抖写文件（235 save 原文与 237 相同） ----------
save_anchor = 'function save(){localStorage.setItem(LS,JSON.stringify(state));}'
save_new = """let fileHandle=null,__syncTimer=null;
function save(){localStorage.setItem(LS,JSON.stringify(state));queueSync();}"""
assert s.count(save_anchor) == 1, ('save anchor', s.count(save_anchor))
s = s.replace(save_anchor, save_new, 1)

# ---------- 4) 改造 resetAll：同时删除文件里本课这一行 ----------
reset_anchor = "document.getElementById('resetAll').onclick=()=>{\n if(confirm('确定清除本书所有复习记录吗？此操作不可撤销。')){localStorage.removeItem(LS);location.reload();}\n};"
reset_new = """document.getElementById('resetAll').onclick=async()=>{
 if(!confirm('确定清除本书所有复习记录吗？本机和文件里本课的这一行都会删除。'))return;
 localStorage.removeItem(LS);
 if(fileHandle){try{await removeLessonRow(fileHandle);}catch(e){}}
 location.reload();
};"""
assert s.count(reset_anchor) == 1, ('reset anchor', s.count(reset_anchor))
s = s.replace(reset_anchor, reset_new, 1)

# ---------- 5) 用词造句作答持久化 ----------
# 5a) 渲染时恢复已作答状态（如果 state.fillAnswers[i] 有记录）
render_old = """document.getElementById('frameList').innerHTML=FRAMES.map((f,i)=>
 `<div class="fill-card" data-fi="${i}">
   <div class="fill-sent" id="fs${i}">${sentWithBlank(f,false)}</div>"""
render_new = """state.fillAnswers=state.fillAnswers||{};
document.getElementById('frameList').innerHTML=FRAMES.map((f,i)=>{
 const _fa=state.fillAnswers[i], _done=_fa&&_fa.ok;
 return `<div class="fill-card" data-fi="${i}">
   <div class="fill-sent" id="fs${i}">${sentWithBlank(f,!!_done)}</div>"""
assert s.count(render_old) == 1, ('fill render old', s.count(render_old))
s = s.replace(render_old, render_new, 1)
# 5b) 关闭 map 回调（原 .join('') 改为先 return 再 join）
join_old = """ </div>`).join('');
document.querySelectorAll('[data-fo]').forEach(b=>b.onclick=()=>{
 const i=+b.dataset.fi, f=FRAMES[i], okWord=(b.dataset.fo===f.knock);"""
join_new = """ </div>`;}).join('');
document.querySelectorAll('[data-fo]').forEach(b=>b.onclick=()=>{
 const i=+b.dataset.fi, f=FRAMES[i], okWord=(b.dataset.fo===f.knock);
 state.fillAnswers[i]={ok:okWord,word:b.dataset.fo,ts:Date.now()};save();"""
assert s.count(join_old) == 1, ('fill join old', s.count(join_old))
s = s.replace(join_old, join_new, 1)

# ---------- 6) 文件同步模块（state 整体序列化，含 235 全部字段） ----------
SYNC_JS = r"""

/* ===== 复习记录文件（JSONL，每本书一行；file:// 下经用户授权读写） ===== */
const LESSON_KEY = decodeURIComponent((location.pathname.split('/').pop()||'').replace(/\.html$/i,''));
const IDB_NAME='rr_review_file_store', IDB_KEY='review_jsonl';
const statusEl=document.getElementById('syncStatus');
function setSyncStatus(msg){if(statusEl)statusEl.textContent=msg;}

function idbOpen(){
 return new Promise((res,rej)=>{
  const rq=indexedDB.open(IDB_NAME,1);
  rq.onupgradeneeded=()=>{try{rq.result.createObjectStore('handles');}catch(e){}};
  rq.onsuccess=()=>res(rq.result);
  rq.onerror=()=>rej(rq.error);
 });
}
async function idbSetHandle(h){
 const db=await idbOpen();
 return new Promise((res,rej)=>{
  const tx=db.transaction('handles','readwrite');
  tx.objectStore('handles').put(h,IDB_KEY);
  tx.oncomplete=()=>res();tx.onerror=()=>rej(tx.error);
 });
}
async function idbGetHandle(){
 try{
  const db=await idbOpen();
  return await new Promise((res,rej)=>{
   const tx=db.transaction('handles','readonly');
   const rq=tx.objectStore('handles').get(IDB_KEY);
   rq.onsuccess=()=>res(rq.result||null);rq.onerror=()=>rej(rq.error);
  });
 }catch(e){return null;}
}

async function permOK(h,mode){
 try{
  let p=await h.queryPermission({mode:mode});
  if(p!=='granted')p=await h.requestPermission({mode:mode});
  return p==='granted';
 }catch(e){return false;}
}
async function readRows(h){
 if(!await permOK(h,'readwrite'))throw new Error('permission');
 const file=await h.getFile();
 const text=await file.text();
 return text.split(/\r?\n/).filter(l=>l.trim()).map(l=>{try{return JSON.parse(l);}catch(e){return null;}}).filter(Boolean);
}
async function writeRows(h,rows){
 if(!await permOK(h,'readwrite'))throw new Error('permission');
 const w=await h.createWritable();
 await w.write(rows.map(r=>JSON.stringify(r)).join('\n')+'\n');
 await w.close();
}
/* 整体序列化 state（含 steps/days/record/wrongs/mastery/quizzes/wordMemo/phMemo/fillAnswers），未来加字段也不漏 */
function rowFromState(){
 let rate=null;try{rate=localStorage.getItem(LS+'_rate');}catch(e){}
 return {lesson:LESSON_KEY,ts:Date.now(),state:JSON.parse(JSON.stringify(state)),rate:rate};
}
function mergeRowIntoState(row){
 if(row && row.state){
  try{
   const src=(typeof row.state==='string')?JSON.parse(row.state):row.state;
   if(src && typeof src==='object') state=src;
  }catch(e){}
 }
 /* 结构守卫：保证各模块字段存在，避免旧文件/缺字段报错 */
 state.steps=state.steps||{};state.days=state.days||{};
 state.record=state.record||{times:0,retell:0};state.wrongs=state.wrongs||{};state.mastery=state.mastery||{};
 state.quizzes=state.quizzes||[];state.wordMemo=state.wordMemo||{};state.phMemo=state.phMemo||{};state.fillAnswers=state.fillAnswers||{};
 localStorage.setItem(LS,JSON.stringify(state));
 if(row && row.rate!=null){try{localStorage.setItem(LS+'_rate',row.rate);}catch(e){}}
}
async function syncToFile(){
 if(!fileHandle)return;
 try{
  const rows=await readRows(fileHandle);
  const row=rowFromState();
  const idx=rows.findIndex(r=>r&&r.lesson===LESSON_KEY);
  if(idx>=0)rows[idx]=row;else rows.push(row);
  await writeRows(fileHandle,rows);
  setSyncStatus('已保存到文件 · '+new Date().toLocaleTimeString('zh-CN',{hour12:false}));
 }catch(e){
  setSyncStatus(e.message==='permission'?'保存失败：请点「连接文件」重新授权':('保存失败：'+e.message));
 }
}
function queueSync(){
 if(!fileHandle)return;
 clearTimeout(__syncTimer);
 __syncTimer=setTimeout(syncToFile,1200);
}
async function removeLessonRow(h){
 const rows=await readRows(h);
 await writeRows(h,rows.filter(r=>!(r&&r.lesson===LESSON_KEY)));
}
function applyAndReload(row){
 mergeRowIntoState(row);
 try{sessionStorage.setItem('__rr_file_restored','1');}catch(e){}
 location.reload();
}
async function autoRestore(h){
 h=h||fileHandle;
 if(!h)return;
 try{
  if(!await permOK(h,'readwrite'))return;
  const rows=await readRows(h);
  const row=rows.find(r=>r&&r.lesson===LESSON_KEY);
  if(row)applyAndReload(row);
 }catch(e){}
}
async function connectFile(){
 if(!window.showSaveFilePicker){setSyncStatus('当前浏览器不支持文件读写，请用 Edge / Chrome');return;}
 try{
  const h=await showSaveFilePicker({
   suggestedName:'复习记录.jsonl',
   types:[{description:'复习记录文件',accept:{'text/plain':['.jsonl','.txt','.json']}}]
  });
  fileHandle=h;
  try{await idbSetHandle(h);}catch(e){}
  setSyncStatus('已连接：'+h.name+' · 正在读取…');
  const rows=await readRows(h);
  const row=rows.find(r=>r&&r.lesson===LESSON_KEY);
  if(row){applyAndReload(row);}
  else{setSyncStatus('已连接：'+h.name+' · 本课暂无记录，点「立即保存」写入第一行');}
 }catch(e){
  if(e && e.name==='AbortError'){setSyncStatus('已取消连接');}
  else{setSyncStatus('连接失败：'+(e&&e.message||e));}
 }
}
async function restoreFromFile(){
 if(!fileHandle){setSyncStatus('请先点「连接 / 新建文件」');return;}
 try{
  const rows=await readRows(fileHandle);
  const row=rows.find(r=>r&&r.lesson===LESSON_KEY);
  if(!row){setSyncStatus('文件中还没有本课的复习记录');return;}
  applyAndReload(row);
 }catch(e){
  setSyncStatus(e.message==='permission'?'读取失败：请点「连接文件」重新授权':('读取失败：'+e.message));
 }
}
document.getElementById('syncConnect').onclick=connectFile;
document.getElementById('syncSave').onclick=()=>{if(!fileHandle){setSyncStatus('请先点「连接 / 新建文件」');return;}syncToFile();};
document.getElementById('syncRestore').onclick=restoreFromFile;

/* 页面加载：若已连接过文件且已授权，先从文件反读覆盖本机，再渲染（一次，避免 reload 循环） */
(async function(){
 const h=await idbGetHandle();
 if(!h)return;
 fileHandle=h;
 setSyncStatus('已记住文件：'+(h.name||'复习记录.jsonl')+' · 自动同步中');
 try{
  if(sessionStorage.getItem('__rr_file_restored'))return;
 }catch(e){}
 await autoRestore(h);
})();
"""
# 插到主脚本（resetAll 所在）末尾的 </script> 前
tail_anchor = reset_new + '\n</script>'
assert s.count(tail_anchor) == 1, ('tail anchor', s.count(tail_anchor))
s = s.replace(tail_anchor, reset_new + '\n' + SYNC_JS + '\n</script>', 1)

io.open(P, 'w', encoding='utf-8').write(s)
print('PATCHED ok, lines:', s.count('\n') + 1)
