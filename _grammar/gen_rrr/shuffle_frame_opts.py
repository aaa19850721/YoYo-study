# -*- coding: utf-8 -*-
"""重排第七步「用词造句」FRAMES[].opts 的选项顺序，让正确答案不再总在第一个。
- 答案位置按 0/1/2 均衡分配后确定性洗牌（无 1,2,3 循环规律）
- 干扰项顺序也一并打乱
- 只改 opts 数组内容，保留其余格式与数据
用法：python shuffle_frame_opts.py [--dry] [文件...]
"""
import glob
import hashlib
import json
import os
import random
import re
import sys

DRY = '--dry' in sys.argv
args = [a for a in sys.argv[1:] if a != '--dry']
BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                    'RRR', '10 Early 3 非虚构（蓝色）')
files = [os.path.join(BASE, a) for a in args] if args else sorted(glob.glob(os.path.join(BASE, '*.html')))

OBJ_RE = re.compile(r'\{[^{}]*\}')
KNOCK_RE = re.compile(r'["\']?knock["\']?\s*:\s*["\']([^"\']+)["\']')
OPTS_RE = re.compile(r'(["\']?opts["\']?\s*:\s*)(\[[^\]]*\])')


def plan_positions(n, seed):
    """生成长度 n 的答案位置计划：0/1/2 尽量均衡，顺序由 seed 决定。"""
    pool = []
    for pos in range(3):
        pool += [pos] * (n // 3 + (1 if pos < n % 3 else 0))
    rnd = random.Random(seed)
    rnd.shuffle(pool)
    return pool[:n]


for path in files:
    s = open(path, encoding='utf-8').read()
    i = s.find('const FRAMES=')
    j = s.find('];', i)  # opts 数组以 ] 结尾后跟 , 或 }，只有 FRAMES 整体以 ]; 结束
    if i < 0 or j < 0:
        raise SystemExit('%s: 未找到 FRAMES 块' % os.path.basename(path))
    block = s[i:j + 2]
    seed = int(hashlib.md5(os.path.basename(path).encode()).hexdigest()[:8], 16)
    plan = plan_positions(len(OBJ_RE.findall(block)), seed)
    new_block = block
    k = 0
    changes = []
    for m in list(OBJ_RE.finditer(block))[::-1]:  # 逆序替换避免偏移
        obj = m.group(0)
        om = OPTS_RE.search(obj)
        km = KNOCK_RE.search(obj)
        if not om or not km:
            continue
        opts = json.loads(om.group(2))
        knock = km.group(1)
        if knock not in opts:
            raise SystemExit('%s: knock 不在 opts 中: %s' % (os.path.basename(path), knock))
        target = plan[k]
        k += 1
        rest = [o for o in opts if o != knock]
        random.Random(seed + k * 7919).shuffle(rest)
        new_opts = rest[:target] + [knock] + rest[target:]
        if new_opts == opts:
            continue
        new_obj = obj[:om.start(2)] + json.dumps(new_opts, ensure_ascii=False) + obj[om.end(2):]
        new_block = new_block[:m.start()] + new_obj + new_block[m.end():]
        changes.append((k, opts.index(knock), target, new_opts))
    print('%s  %d 题，改动 %d 题，答案位置(1起) %s' % (
        os.path.basename(path)[:3], k, len(changes),
        '→'.join(str(p + 1) for p in reversed(plan))))
    if not DRY and new_block != block:
        open(path, 'w', encoding='utf-8', newline='').write(s[:i] + new_block + s[j + 2:])
