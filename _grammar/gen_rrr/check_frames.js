#!/usr/bin/env node
/**
 * 校验红火箭互动页第七步「用词造句」FRAMES 填空题：
 *  1) knock 目标词必须原样（含大小写）出现在 sent 句中 —— 否则空格跑到句尾、听整句读不到空；
 *  2) 正确答案 knock 必须在 opts 选项里；
 *  3) opts 不得重复。
 * 用法: node check_frames.js <文件1.html|new_N.json> [文件2 ...]
 * 退出码: 0=全部通过, 1=发现问题, 2=用法/读取错误
 * 支持: 互动页 HTML(const FRAMES=[...];) 与 new_*.json(FRAMES 字段为转义 JS 串)。
 */
const fs = require('fs');
const path = require('path');

// 从 HTML 文本中用括号配平提取 const FRAMES=[...]; 的数组字面量字符串
function extractFromHtml(html) {
  const m = html.match(/const\s+FRAMES\s*=\s*\[/);
  if (!m) return null;
  const start = m.index + m[0].length - 1; // 指向 '['
  let depth = 0, inStr = null, esc = false;
  for (let i = start; i < html.length; i++) {
    const c = html[i];
    if (inStr) {
      if (esc) esc = false;
      else if (c === '\\') esc = true;
      else if (c === inStr) inStr = null;
    } else {
      if (c === '"' || c === "'" || c === '`') inStr = c;
      else if (c === '[') depth++;
      else if (c === ']') {
        depth--;
        if (depth === 0) return html.slice(start, i + 1);
      }
    }
  }
  return null;
}

function loadFrames(file) {
  const text = fs.readFileSync(file, 'utf8');
  if (file.toLowerCase().endsWith('.json')) {
    const j = JSON.parse(text);
    if (typeof j.FRAMES !== 'string') throw new Error('JSON 无字符串 FRAMES 字段');
    return Function('return ' + j.FRAMES)();
  }
  const arr = extractFromHtml(text);
  if (!arr) throw new Error('未找到 const FRAMES=[...]');
  return Function('return ' + arr)();
}

let problems = 0, total = 0;
const files = process.argv.slice(2);
if (!files.length) {
  console.error('用法: node check_frames.js <文件1.html|new_N.json> [文件2 ...]');
  process.exit(2);
}
for (const file of files) {
  const label = path.basename(file);
  let frames;
  try {
    frames = loadFrames(file);
    if (!Array.isArray(frames)) throw new Error('FRAMES 不是数组');
  } catch (e) {
    console.error(`[${label}] 解析失败: ${e.message}`);
    problems++;
    continue;
  }
  frames.forEach((f, i) => {
    total++;
    const sent = String(f.sent == null ? '' : f.sent);
    const knock = String(f.knock == null ? '' : f.knock);
    const opts = Array.isArray(f.opts) ? f.opts : [];
    const issues = [];
    // 与页面 sentWithBlank 完全一致的 split 判定
    if (knock === '' || sent.split(knock).length < 2)
      issues.push(`knock "${knock}" 不在句子 "${sent}" 中（空格会跑到句尾、听整句读不到空）`);
    if (!opts.includes(knock))
      issues.push(`正确答案 "${knock}" 不在选项 [${opts.join(',')}] 中`);
    if (new Set(opts).size !== opts.length)
      issues.push(`选项重复 [${opts.join(',')}]`);
    if (issues.length) {
      problems++;
      console.log(`[${label}] #${i} ${issues.join(' ; ')}`);
    }
  });
}
console.log(`已检查 ${files.length} 个文件 / ${total} 道题，问题 ${problems} 道`);
process.exit(problems ? 1 : 0);
