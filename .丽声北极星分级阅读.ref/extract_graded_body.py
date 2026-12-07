# -*- coding: utf-8 -*-
"""从带坐标OCR提取分级阅读正文: 只取正文叙述句, 排除气泡。

两级策略(基于用户验证案例 3.jpg 校准):
- 页面顶部/底部边缘(y<0.22 或 y>0.78): 正文候选; 短气泡对白剔除
- 插图内(中部): 只有"宽(>=0.15)且长(>=6词)的陈述句"才算正文
  (捞回跨页书中印在插图留白处的正文, 如 "Yu players from all over...";
   排除窄气泡 "How many players?" / "Have some juice")
"""
import json, os, re, sys

BASE = os.path.dirname(__file__)
BOX = os.path.join(BASE, 'graded_boxes.json')
OUT = os.path.join(BASE, 'graded_body.json')

TOP_MAX = 0.22
BOT_MIN = 0.78
INNER_W = 0.15   # 插图内正文最小文本块宽度

BUBBLE = re.compile(
    r'^(oh|ah|ooh|hm|hmph|wow|yes|no|ok|okay|yikes|ouch|bang|boom|meow|purr|yum|'
    r'achoo|argh|arrgh|hey|ugh|shh|sssh|pop|zap|boo|hooray|look|hello|bye|great|super|'
    r'mmm|er|erm|hmm|wheee|eek|oops|sorry|thanks|thank you|well done|finished|'
    r'let me|i am|i\'m|an alien|what\'s next|what is next|all right|come on|'
    r'thank goodness|goodbye|good night|help|uh |wow|oh )\b', re.I)

BUBBLE_SENT = re.compile(
    r'^(let ?me\w*|finished|what\'s next|what is next|an alien|look|listen|'
    r'oh |uh |ah |wow|well done|thank you|'
    r'here you are|of course|excuse me|no\.|yes|arrgh|argh|'
    r'what have you|got here|come here|wait|stop|hey|'
    r'what\'s that|what is that|how many|who\'s|who is)', re.I)

# 粘连修复词典: 常见绘本词(长词优先)
GLUE = [
    ('visitings', 'visiting s'), ('visiting', 'visiting'),
]
# 用正则在具体边界插空格(按出现的粘连模式)
GLUE_PATTERNS = [
    (r'\bIam\b', 'I am'), (r'\b1am\b', 'I am'), (r'\bIcan\b', 'I can'),
    (r'\bToonbrings\b', 'Toon brings'), (r'\bWeplayagain\b', 'We play again'),
    (r'\btheking\b', 'the king'), (r'\bWuziruns\b', 'Wuzi runs'),
    (r'\bsomejuice\b', 'some juice'), (r'\bsomebread\b', 'some bread'),
    (r'\bplayfor\b', 'play for'), (r'\bdontlook\b', "don't look"),
    (r'\bdoesnt\b', "doesn't"), (r'\bdont\b', "don't"), (r'\bisnt\b', "isn't"),
    (r'\bcant\b', "can't"), (r'\bthats\b', "that's"), (r'\bwhats\b', "what's"),
    (r'\blets\b', "let's"), (r'\bhes\b', "he's"), (r'\bshes\b', "she's"),
    (r'\bim\b', "I'm"), (r'\btheyre\b', "they're"), (r'\bweve\b', "we've"),
    (r'\bnewking\b', 'new king'), (r'\boldking\b', 'old king'),
    (r'\bWuziruns\b', 'Wuzi runs'), (r'\brunsaway\b', 'runs away'),
    (r'\bafterlunch\b', 'after lunch'),
]

def nwords(t):
    return len(re.findall(r"[A-Za-z']+", t))

def is_allcaps(t):
    letters = [c for c in t if c.isalpha()]
    return len(letters) >= 3 and all(c.isupper() for c in letters)

def is_noise(t):
    s = t.strip()
    if not s: return True
    if re.fullmatch(r'[\d\s+\-=.×xX%$,]+', s): return True
    if re.fullmatch(r'[A-Z\s\-\'\!]+', s) and is_allcaps(s): return True
    if nwords(s) == 0: return True
    if nwords(s) <= 1 and not re.search(r'[a-z]', s): return True
    if nwords(s) <= 2 and BUBBLE.match(s.strip(' .!?\'"')): return True
    core = s.strip(' .!?\'";:“”"')
    if nwords(core) <= 4 and BUBBLE_SENT.match(core) \
            and not re.search(r'\bsays?\b|\bsaid\b|\basks?\b', core, re.I):
        return True
    return False

def merge_lines(boxes):
    """boxes: [(yt,yb,xl,xr,txt),...] -> merged [(yt,yb,xl,xr,txt),...]"""
    boxes = sorted(boxes, key=lambda b: b[0])
    merged = []
    cur = []
    def flush():
        if cur:
            txt = ' '.join(b[4].strip() for b in cur)
            xl = min(b[2] for b in cur); xr = max(b[3] for b in cur)
            merged.append((cur[0][0], cur[-1][1], xl, xr, txt))
    for b in boxes:
        yt, yb, xl, xr, txt = b[0], b[1], b[2], b[3], b[4].strip()
        if is_noise(txt):
            flush(); cur = []; continue
        if cur:
            last = cur[-1]
            gap = yt - last[1]
            # x 范围需重叠(否则是左右页/不同气泡混排, 不合并)
            x_overlap = not (xr < last[2] - 0.02 or xl > last[3] + 0.02)
            if -0.02 <= gap <= 0.035 and x_overlap:
                cur.append(b); continue
            flush(); cur = [b]
        else:
            cur = [b]
    flush()
    return merged

def clean(t):
    t = re.sub(r'\s+', ' ', t).strip()
    # 修复粘连(小写后紧跟大写, 补空格; 保留缩写)
    t = re.sub(r'(?<=[a-z,;])(?=[A-Z][a-z])', ' ', t)
    t = re.sub(r'([.!?])(?=[A-Za-z])', r'\1 ', t)
    # 逗号/分号后补空格(粘连: thirty,forty -> thirty, forty)
    t = re.sub(r'([,;])(?=[a-zA-Z])', r'\1 ', t)
    for pat, rep in GLUE_PATTERNS:
        t = re.sub(pat, rep, t, flags=re.I)
    t = t.strip(' .!?\'";:“”"')
    if not t: return ''
    t = t[0].upper() + t[1:]
    if t[-1].isalpha() or t[-1] in ')]':
        t += '.'
    return t

# 祈使/对白气泡开头(无 says 转述时判为气泡)
IMPERATIVE_BUBBLE = re.compile(
    r'^(have|hello|come|open|give|take|try|put|sit|stand|wait|listen|look|'
    r'let\'?s|let me|please|don\'?t|do not|what|where|who|whose|how many|'
    r'can you|are you|is it|do you|thank|goodbye|well done)\b', re.I)

def looks_like_bubble(c):
    core = c.strip(' .!?\'";:“”" "' + '"')
    if re.search(r'\bsays?\b|\bsaid\b|\basks?\b|\breplied\b|\bshouted\b', core, re.I):
        return False  # 有转述动词 = 正文叙述
    # 疑问句(问号结尾)
    if re.search(r'\?', core): return True
    # 祈使/对白开头 且 较短(<=10词)
    if nwords(core) <= 10 and IMPERATIVE_BUBBLE.match(core):
        return True
    return False

def is_narration(c, width=1.0):
    """插图内的块是否正文: 宽(>=0.15)且长(>=6词)的陈述句。"""
    core = c.strip(' .!?\'";:“”"')
    n = nwords(core)
    if n < 6: return False
    if looks_like_bubble(c): return False
    if width < INNER_W: return False
    return True

def extract(book, data, debug=False):
    pages = data['pages']
    out = []
    for pno in sorted(pages, key=lambda x: int(x)):
        boxes = pages[pno]
        if not boxes: continue
        edge, inner = [], []
        for yt, yb, xl, xr, txt, score in boxes:
            t5 = (yt, yb, xl, xr, txt)
            if yt < TOP_MAX or yb > BOT_MIN:
                edge.append(t5)
            else:
                inner.append(t5)
        sents = []
        # 1) 边缘正文
        for yt, yb, xl, xr, txt in merge_lines(edge):
            c = clean(txt)
            if not c or nwords(c) < 2: continue
            core = c.strip(' .!?\'";:“”"')
            # 短气泡对白
            if nwords(core) <= 4 and (BUBBLE.match(core) or BUBBLE_SENT.match(core)) \
                    and not re.search(r'\bsays?\b|\bsaid\b|\basks?\b', core, re.I):
                continue
            # 祈使/对白气泡(无转述动词)
            if looks_like_bubble(c):
                continue
            sents.append((yt, c))
        # 2) 插图内正文(宽长陈述句)
        for yt, yb, xl, xr, txt in merge_lines(inner):
            c = clean(txt)
            if not c: continue
            if is_narration(c, xr - xl):
                sents.append((yt, c))
        sents.sort(key=lambda x: x[0])
        vals = [c for _, c in sents]
        if vals:
            out.append((int(pno), vals))
            if debug:
                print(f'  p{pno}:')
                for s in vals: print('    ', s)
    return out

if __name__ == '__main__':
    d = json.load(open(BOX, encoding='utf-8'))
    only = sys.argv[1] if len(sys.argv) > 1 else None
    debug = bool(only)
    result = {}
    for book, data in d.items():
        if only and only not in book: continue
        if debug: print('=====', book)
        result[book] = [{'page': p, 'sents': s} for p, s in extract(book, data, debug)]
    if not only:
        json.dump(result, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('saved', OUT, 'books', len(result))
