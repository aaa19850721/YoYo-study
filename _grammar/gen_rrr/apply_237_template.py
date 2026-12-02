# -*- coding: utf-8 -*-
"""把互动复习页模板升级到 237_Early 3_45_Learning to Swim.html 的标准。
仅改模板级内容（外置书页图/步骤显示/单词卡/打卡/权限），保留各课独有数据。

用法：python apply_237_template.py [课号 ...]   不带参数则处理 234 235 236 238 239 240
"""
import base64, glob, io, json, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))          # git 根目录
BASE = os.path.join(ROOT, 'RRR', '10 Early 3 非虚构（蓝色）')
REF = os.path.join(BASE, '237_Early 3_45_Learning to Swim.html')
WORDIMGS = os.path.join(ROOT, 'Vocabulary', 'wordimgs')
DEFAULT = ['234', '235', '236', '238', '239', '240']


def rep(s, old, new, n=1):
    c = s.count(old)
    if c != n:
        raise AssertionError('替换命中 %d 次（应为 %d）：%s' % (c, n, old[:90]))
    return s.replace(old, new)


def block(s, start, end):
    i = s.find(start)
    if i < 0:
        raise AssertionError('找不到起点：' + start[:80])
    j = s.find(end, i)
    if j < 0:
        raise AssertionError('找不到终点：' + end[:80])
    return i, j + len(end)


ref = open(REF, encoding='utf-8').read()

# ---- 从 237 提取模板块 ----
i0, j0 = block(ref, "document.getElementById('storyTrack').innerHTML=", "makeSlider('storyView','storyPrev','storyPos','storyNext',SEGS.length);\n")
STORY_NEW = ref[i0:j0]

i0, j0 = block(ref, "document.getElementById('frameList').innerHTML=", "document.querySelectorAll('[data-read]').forEach(b=>b.onclick=()=>speak(FRAMES[+b.dataset.read].sent));\n")
FRAME_NEW = ref[i0:j0]

i0, j0 = block(ref, '/* 权限判断只做 query', '</script>')
TAIL_NEW = ref[i0:j0]

i0, j0 = block(ref, '  <div class="wface front">', '    <div class="wmemo"')
CARD_FRONT_NEW = ref[i0:j0]

CHIPS_OLD = '''      <div data-page-node-id="dRPV2MTHg8h451IrvhSHjM" class="day-chip" data-day="3"><!--pnid:jbTfXL9WKP1NSFUFRqht9x-->第 3 天</div>
      <div data-page-node-id="cIY8UmPV85uV0mHWKoqwxL" class="day-chip" data-day="7"><!--pnid:qJZLjwrjZNxnJLipTFrkn6-->第 7 天</div>
      <div data-page-node-id="PJitYzXpMsgpHtrE1MyjOy" class="day-chip" data-day="14"><!--pnid:hmxBReZcn5a9ei5GHGAEMz-->第 14 天</div>'''
CHIPS_NEW = CHIPS_OLD.replace('data-day="3"', 'data-day="4"').replace('第 3 天', '第 4 天') \
                     .replace('data-day="7"', 'data-day="11"').replace('第 7 天', '第 11 天') \
                     .replace('      <div data-page-node-id="PJitYzXpMsgpHtrE1MyjOy" class="day-chip" data-day="14"><!--pnid:hmxBReZcn5a9ei5GHGAEMz-->第 11 天</div>\n', '')

# 打卡块（237 的原样，含 pnid 一致）
i0, j0 = block(ref, 'class="spaced-days" id="spacedDays">', '</div>\n    <div')
CHIPS_BLOCK_NEW = ref[i0:j0]

# 图片名 -> 文件
img_by_word = {}
for f in os.listdir(WORDIMGS):
    if f.lower().endswith('.webp'):
        w = f.split('_', 1)[-1][:-5]
        img_by_word.setdefault(w, f)


def externalize_pages(s, num):
    m = re.search(r'const PAGE_IMGS=\[(.*?)\];\n', s, re.S)
    if not m:
        raise AssertionError('找不到 PAGE_IMGS')
    data = re.findall(r'"(data:image/[^"]+)"', m.group(1))
    if len(data) != 15:
        raise AssertionError('书页图数量异常：%d' % len(data))
    outdir = os.path.join(BASE, 'pages_' + num)
    os.makedirs(outdir, exist_ok=True)
    urls = []
    for k, d in enumerate(data, 1):
        im = Image.open(io.BytesIO(base64.b64decode(d.split(',', 1)[1]))).convert('RGB')
        if im.size != (750, 1000):
            im = im.resize((750, 1000), Image.LANCZOS)
        name = 'p%02d.webp' % k
        im.save(os.path.join(outdir, name), 'WEBP', quality=80, method=6)
        urls.append('pages_%s/%s' % (num, name))
    return s[:m.start()] + 'const PAGE_IMGS=' + json.dumps(urls, ensure_ascii=False) + ';\n' + s[m.end():], len(data)


def add_pics(s, num):
    m = re.search(r'const NEWWORDS=(\[.*?\]);\n', s, re.S)
    if not m:
        raise AssertionError('找不到 NEWWORDS')
    arr = json.loads(m.group(1))
    missing = []
    for w in arr:
        f = img_by_word.get(w['word'])
        if f:
            w['pic'] = '../../Vocabulary/wordimgs/' + f
        else:
            missing.append(w['word'])
            w['pic'] = ''
    return s[:m.start()] + 'const NEWWORDS=' + json.dumps(arr, ensure_ascii=False) + ';\n' + s[m.end():], missing, len(arr)


def convert(path, num):
    s = open(path, encoding='utf-8').read()
    if '<img class="wpic"' in s:
        print(num, '已是新版，跳过')
        return
    orig_len = len(s)

    # 1. 书页图外置
    s, npages = externalize_pages(s, num)

    # 2. CSS
    s = rep(s,
        '.seg-card .seg-en{font-size:26px;font-weight:900;line-height:1.7}\n',
        '.seg-card .seg-en{font-size:26px;font-weight:900;line-height:1.7}\n'
        '.seg-card .seg-cn{font-size:12pt;color:var(--muted);font-weight:600;line-height:1.5;margin-top:4px}\n')
    s = rep(s,
        '.seg-card .story-reveal{display:none;font-size:12pt;font-weight:800;color:#b91c1c;text-align:center;line-height:1.35;word-break:break-word;margin-top:10px}\n'
        '.seg-card.revealed .story-reveal{display:block}\n',
        '.seg-card .story-cn{font-size:12pt;color:var(--muted);font-weight:700;text-align:center;line-height:1.5;margin-top:8px}\n'
        '.seg-card .story-reveal{display:none;margin-top:8px}\n'
        '.seg-card.revealed .story-reveal{display:block}\n'
        '.seg-card .story-en{font-size:12pt;font-weight:800;color:#b91c1c;text-align:center;line-height:1.35;word-break:break-word}\n')
    s = rep(s,
        '.fill-sent{font-size:19px;font-weight:800;line-height:1.7;margin-bottom:6px}\n',
        '.fill-head{display:flex;align-items:center;gap:10px;margin-bottom:6px}\n'
        '.fill-head .fill-sent{flex:1;margin-bottom:0}\n'
        '.fill-head [data-read]{flex:none;white-space:nowrap;padding:5px 10px;font-size:12px}\n'
        '.fill-sent{font-size:19px;font-weight:800;line-height:1.7;margin-bottom:6px}\n')
    s = rep(s,
        '.pgrid .wplay{border-color:#eeb9b6;background:#fdeeee;color:var(--red-d)}\n',
        '.pgrid .wplay{border-color:#eeb9b6;background:#fdeeee;color:var(--red-d)}\n'
        '/* 单词卡片：仿 vocabulary.html 去圆圈、大字配图（仅 STEP3 单词卡，拼读卡不变） */\n'
        '.wgrid .wscene{height:490px}\n'
        '.wgrid .wface{background:rgba(139,111,214,.10);border:2px solid #ddd0f5}\n'
        '.wgrid .wface.front{align-items:center;justify-content:center}\n'
        '.wgrid .wword{font-size:26px;font-weight:900;color:#5b3fa8;letter-spacing:.5px;text-align:center;max-width:220px;word-break:break-word;line-height:1.2}\n'
        '.wgrid .wword.ww-long{font-size:17px}\n'
        '.wgrid .wword.ww-mid{font-size:21px}\n'
        '.wgrid .wipa{margin-top:4px;font-size:13px;color:var(--purple);font-weight:700}\n'
        '.wgrid .wpic{width:190px;height:190px;object-fit:cover;border-radius:12px;border:2px solid #fff;background:#fff;margin-top:12px;\n'
        '  box-shadow:0 3px 10px rgba(90,60,140,.18)}\n'
        '.wgrid .wmetarow{display:flex;align-items:center;gap:10px;margin-top:14px}\n'
        '.wgrid .wabbr{margin-top:0}\n'
        '.wgrid .wplay{width:34px;height:34px;padding:0;border-radius:50%;justify-content:center;font-size:17px;margin-top:0;flex:none}\n')

    # 3. HTML 文案与打卡
    s = rep(s, '看图提示（点每张图显示句子文字，试着按顺序讲出来）',
               '看图提示（图下先看中文，点图片显示英文，试着按顺序讲出来）')
    s = rep(s, '按遗忘曲线安排：今天之后第 1、3、7、14 天各复习一次',
               '按遗忘曲线安排：今天之后第 1、4、11 天各学习一次')
    i0, j0 = block(s, 'class="spaced-days" id="spacedDays">', '</div>\n    <div')
    s = s[:i0] + CHIPS_BLOCK_NEW + s[j0:]

    # 4. JS：迁移函数
    s = rep(s,
        'let state=JSON.parse(localStorage.getItem(LS)||"{}");\n'
        'state.steps=state.steps||{};state.days=state.days||{};\n',
        'let state=JSON.parse(localStorage.getItem(LS)||"{}");\n'
        'state.steps=state.steps||{};state.days=state.days||{};\n'
        '/* v4 迁移：打卡节点由 1/3/7/14 天改为 1/4/11 天，保留已点亮的记录 */\n'
        'function migrateDays(){\n'
        ' if(!state.days||typeof state.days!==\'object\'){state.days={};return;}\n'
        ' if(state.days[3]){state.days[4]=true;delete state.days[3];}\n'
        ' if(state.days[7]){state.days[11]=true;delete state.days[7];}\n'
        ' delete state.days[14];\n'
        '}\n'
        'migrateDays();\n')

    # 5. JS：cnOf / 第一步去中文 / 第二步加中文
    s = rep(s, 'const SEGS=segTexts();\n',
               'const SEGS=segTexts();\n'
               'function cnOf(i){return SENTS.slice(2*i,2*i+2).filter(s=>s).map(s=>s.cn).join(\' \');}\n')
    s = rep(s, "function listenCnOf(i){return SENTS.slice(2*i,2*i+2).filter(s=>s).map(s=>s.cn).join(' ');}\n", '')
    s = rep(s, '   <div class="listen-cn">${listenCnOf(i)}</div>\n', '')
    s = rep(s, "document.querySelectorAll('#listenTrack .listen-text,#listenTrack .listen-cn')",
               "document.querySelectorAll('#listenTrack .listen-text')")
    s = rep(s,
        '   <div class="seg-en">${en.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}</div>\n',
        '   <div class="seg-en">${en.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}</div>\n'
        '   <div class="seg-cn">${cnOf(i)}</div>\n')

    # 6. JS：第九步合书复述、第七步听整句位置
    i0, j0 = block(s, "document.getElementById('storyTrack').innerHTML=", "makeSlider('storyView','storyPrev','storyPos','storyNext',SEGS.length);\n")
    s = s[:i0] + STORY_NEW + s[j0:]
    i0, j0 = block(s, "document.getElementById('frameList').innerHTML=", "document.querySelectorAll('[data-read]').forEach(b=>b.onclick=()=>speak(FRAMES[+b.dataset.read].sent));\n")
    s = s[:i0] + FRAME_NEW + s[j0:]

    # 7. JS：单词卡正面 + 配图数据
    i0, j0 = block(s, '  <div class="wface front">', '    <div class="wmemo"')
    s = s[:i0] + CARD_FRONT_NEW + s[j0:]
    # 只去掉单词卡的翻面提示，拼读卡保留（与 237 一致）
    i1, j1 = block(s, 'function vcard(w,i){', '/* ===== STEP4 自然拼读')
    vc = s[i1:j1]
    if '    <div class="whint">— 点击卡片翻面 —</div>\n' not in vc:
        raise AssertionError('单词卡中找不到翻面提示')
    vc = vc.replace('    <div class="whint">— 点击卡片翻面 —</div>\n', '', 1)
    s = s[:i1] + vc + s[j1:]
    s, missing, nw = add_pics(s, num)

    # 8. JS：小测四档文案 + 权限/同步尾部
    s = rep(s,
        "const msg=score>=n-1?'🏆 太棒了！几乎全对！':score>=n*0.7?'🎉 很不错，继续加油！':'💪 再多听几遍，下次更好！';",
        "const msg=score===n?'🏆 全部正确！':score>=8?'🏆 几乎全对！':score>=5?'🎉 继续加油！':'💪 还得加把劲啊！';")
    i0, j0 = block(s, 'async function permOK(h,mode){', '</script>')
    s = s[:i0] + TAIL_NEW + s[j0:]

    open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print('%s 完成：书页图 %d 张，单词卡 %d 张%s；大小 %d → %d KB' % (
        num, npages, nw, ('（无配图：%s）' % ','.join(missing)) if missing else '',
        orig_len // 1024, len(s) // 1024))


if __name__ == '__main__':
    nums = sys.argv[1:] or DEFAULT
    for num in nums:
        hits = glob.glob(os.path.join(BASE, num + '_*.html'))
        if len(hits) != 1:
            raise SystemExit('%s：匹配到 %d 个文件' % (num, len(hits)))
        convert(hits[0], num)
