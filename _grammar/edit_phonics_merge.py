# -*- coding: utf-8 -*-
"""phonics.html 合并重复卡片 + 熟悉度记忆迁移
- 合并：同 cat + 核心字母归一(大小写/连缀描述词) + IPA归一(非空) 的卡片合并为一张
  例词并集去重、notes并集、count=并集长度；主卡优先含大小写的 Aa 型
- 记忆迁移：localStorage rocket_phonics_memo 里被删卡片的记忆合并到主卡
- 幂等：检测迁移映射/卡片数已生效则跳过
"""
import io, json, re, sys

P = r'D:\YoYo\YoYo-study\YoYo-study\Phonics\phonics.html'
s = io.open(P, encoding='utf-8').read()

new_arr = json.load(open(r'D:\YoYo\YoYo-study\YoYo-study\_grammar\_phonics_merged.json', encoding='utf-8'))
migrate = json.load(open(r'D:\YoYo\YoYo-study\YoYo-study\_grammar\_phonics_migrate.json', encoding='utf-8'))

# 幂等：若 WORDS 已是 198 张则跳过
m = re.search(r'const\s+WORDS\s*=\s*(\[.*?\]);', s, re.S)
old_arr = json.loads(m.group(1))
if len(old_arr) == len(new_arr):
    print('ALREADY_MERGED', len(old_arr))
    sys.exit(0)

# 1) 替换 WORDS 数组
new_js = 'const WORDS = ' + json.dumps(new_arr, ensure_ascii=False) + ';'
s = s[:m.start()] + new_js + s[m.end():]

# 2) 注入记忆迁移：在 MEMO_KEY 初始化之后、applyMemo 定义之前
memo_anchor = 'try{ memo=JSON.parse(localStorage.getItem(MEMO_KEY)||"{}"); }catch(_){ memo={}; }'
MIGRATE_JS = """try{ memo=JSON.parse(localStorage.getItem(MEMO_KEY)||"{}"); }catch(_){ memo={}; }
/* 一次性迁移：合并掉的重复卡熟悉度 -> 保留卡（旧名若标记过且新名未标记，则继承） */
try{
  const MAP=%s;
  let changed=false;
  for(const oldName in MAP){
    const newName=MAP[oldName];
    if(memo[oldName]!==undefined){
      if(memo[newName]===undefined){memo[newName]=memo[oldName];changed=true;}
      delete memo[oldName];changed=true;
    }
  }
  if(changed){localStorage.setItem(MEMO_KEY,JSON.stringify(memo));}
}catch(_){}""" % json.dumps(migrate, ensure_ascii=False)
assert s.count(memo_anchor) == 1, ('memo anchor', s.count(memo_anchor))
s = s.replace(memo_anchor, MIGRATE_JS, 1)

io.open(P, 'w', encoding='utf-8').write(s)
print('MERGED ok: %d -> %d, migrate %d' % (len(old_arr), len(new_arr), len(migrate)))
