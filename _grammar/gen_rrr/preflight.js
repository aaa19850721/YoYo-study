#!/usr/bin/env node
/**
 * 发布前总检：对一个或多个互动页 HTML 检查
 *  1) JS 语法（各 <script> 块用 node --check）
 *  2) 图片存在（PAGE_IMGS / QPIC / NEWWORDS.pic 引用的本地 webp）
 *  3) 数据块非空（CORE/KEY/SENTS/FRAMES/GLOSS/QPIC 等）
 *  4) 旧文案残留（游泳课专属词、占位符未替换）
 *  5) 首页链接可达（若传 --index，检查 num2page 指向的文件存在）
 * 用法: node preflight.js <html1> [html2 ...] [--index path/to/index.html]
 * 退出码: 0=全通过, 1=有问题
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const args = process.argv.slice(2);
let indexHtml = null;
const files = [];
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--index') { indexHtml = args[++i]; continue; }
  if (a.startsWith('--')) continue;
  if (a.endsWith('.html')) files.push(a);
}
if (!files.length) { console.error('用法: node preflight.js <html...> [--index index.html]'); process.exit(2); }

const ROOT = path.resolve(__dirname, '..', '..');
let problems = 0;
function bad(file, msg) { problems++; console.log(`[${path.basename(file)}] ${msg}`); }

// 提取数组/对象字面量（括号配平）
function lit(html, name) {
  const m = html.match(new RegExp('const\\s+' + name + '\\s*=\\s*(\\[|\\{)'));
  if (!m) return null;
  const open = m[1], close = open === '[' ? ']' : '}';
  const start = m.index + m[0].length - 1;
  let depth = 0, str = null, esc = false;
  for (let i = start; i < html.length; i++) {
    const c = html[i];
    if (str) { if (esc) esc = false; else if (c === '\\') esc = true; else if (c === str) str = null; }
    else {
      if (c === '"' || c === "'" || c === '`') str = c;
      else if (c === open) depth++;
      else if (c === close) { depth--; if (depth === 0) return html.slice(start, i + 1); }
    }
  }
  return null;
}

for (const file of files) {
  const html = fs.readFileSync(file, 'utf8');
  const dir = path.dirname(path.resolve(file));
  // 1) JS 语法
  const scripts = [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)];
  scripts.forEach((m, i) => {
    if (!m[1].trim()) return;
    try { execFileSync(process.execPath, ['--check', '-'], { input: m[1], stdio: 'pipe' }); }
    catch (e) { bad(file, `JS 语法错误 script#${i}: ${String(e.stderr || '').slice(0, 150)}`); }
  });
  // 2)+3) 数据块
  const need = ['CORE','KEY','ANIMALS','SENTS','FRAMES','GLOSS','QPIC'];
  const data = {};
  for (const n of need) {
    const s = lit(html, n);
    if (!s) { bad(file, `缺数据块 const ${n}`); continue; }
    try { data[n] = Function('return ' + s)(); }
    catch (e) { bad(file, `数据块 ${n} 解析失败`); continue; }
    if (Array.isArray(data[n]) && data[n].length === 0) bad(file, `数据块 ${n} 为空`);
  }
  // 图片存在：PAGE_IMGS
  const pi = lit(html, 'PAGE_IMGS');
  if (pi) {
    try {
      const imgs = Function('return ' + pi)();
      let miss = 0;
      for (const rel of imgs) {
        const p = path.resolve(dir, rel);
        if (!fs.existsSync(p)) { miss++; if (miss <= 3) bad(file, `缺书页图 ${rel}`); }
      }
      if (miss > 3) bad(file, `另有 ${miss - 3} 张书页图缺失`);
    } catch (e) {}
  }
  // 图片存在：QPIC 值 + NEWWORDS.pic
  const qpic = data.QPIC;
  if (qpic && typeof qpic === 'object') {
    let miss = 0;
    for (const k of Object.keys(qpic)) {
      const rel = qpic[k];
      if (typeof rel === 'string' && rel.includes('wordimgs/') && !fs.existsSync(path.resolve(dir, rel))) miss++;
    }
    if (miss) bad(file, `QPIC 缺图 ${miss} 张`);
  }
  const nw = lit(html, 'NEWWORDS');
  if (nw) {
    try {
      const arr = Function('return ' + nw)();
      let miss = 0;
      for (const x of arr) if (x.pic && !fs.existsSync(path.resolve(dir, x.pic))) miss++;
      if (miss) bad(file, `NEWWORDS 缺图 ${miss} 张`);
    } catch (e) {}
  }
  // 4) 旧文案残留 / 占位符未替换（237 是模板源，跳过）
  if (!path.basename(file).startsWith('237_')) {
    const leftovers = ['Learning to Swim', '学游泳', '{{TITLE}}', '{{TOPIC}}', '{{DATA_', '{{KP_'];
    for (const w of leftovers) if (html.includes(w)) bad(file, `残留旧文案/占位符 "${w}"`);
    if (html.includes('pages_237/')) bad(file, '书页图路径仍指向 pages_237');
  }
}

// 5) 首页链接可达
if (indexHtml) {
  const idx = fs.readFileSync(indexHtml, 'utf8');
  const m = idx.match(/var RR_DATA = (\{[\s\S]*?\});\s*\n/);
  if (!m) bad(indexHtml, '未找到 RR_DATA');
  else {
    try {
      const d = JSON.parse(m[1]);
      let miss = 0;
      for (const key of Object.keys(d.num2page || {})) {
        const v = d.num2page[key];
        const p = path.resolve(ROOT, 'RRR', v.dir, v.file);
        if (!fs.existsSync(p)) { miss++; if (miss <= 5) console.log(`[index] #${key} 链接目标不存在: ${v.file}`); }
      }
      if (miss) { problems += miss; console.log(`[index] 共 ${miss} 个 num2page 链接目标不存在`); }
    } catch (e) { bad(indexHtml, 'RR_DATA 解析失败: ' + e.message); }
  }
}

console.log(`总检完成：${files.length} 个页面，问题 ${problems} 个`);
process.exit(problems ? 1 : 0);
