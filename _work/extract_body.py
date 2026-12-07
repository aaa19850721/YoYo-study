# -*- coding: utf-8 -*-
"""从带坐标OCR结果中提取纯正文, 剔除气泡/标签/对话。

逐页判定: 正文位于页面顶部(y_top<0.28)或底部(y_bot>0.78)的边缘区域。
同页若顶部/底部都有候选, 用"正文得分"选: 句子完整性(句末标点/非全大写/词数)优先。
一页若正文被OCR拆成多个相邻框(同区域、连续行), 合并。
"""
import json, re, sys

BOX = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/ocr_body_boxes.json'
out_path = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/clean_body.json'
d = json.load(open(BOX, encoding='utf-8'))

def nwords(t):
    return len(re.findall(r"[A-Za-z']+", t))

def is_allcaps(t):
    letters = [c for c in t if c.isalpha()]
    return len(letters) >= 2 and all(c.isupper() for c in letters)

def sent_score(txt, yt, yb):
    """正文得分: 越高越像正文句子。"""
    s = 0.0
    n = nwords(txt)
    s += min(n, 12) * 1.2                       # 词数(权重提高)
    if n <= 2: s -= 8                           # 极短框多为气泡对话
    elif n == 3: s -= 2
    if re.search(r'[.!?]["\'”]?\s*$', txt): s += 2   # 句末标点
    if not is_allcaps(txt): s += 2              # 非全大写
    if re.match(r'^[A-Z]', txt): s += 1          # 句首大写
    # 边缘位置加分(越靠边越像正文)
    edge = min(yt, 1-yb)
    s += max(0, (0.3-edge)) * 6
    # 明显气泡词惩罚
    if re.match(r'^(oh|ah|ooh|hm|hmph|wow|yes|no|ok|yikes|ouch|bang|boom|meow|purr|yum|achoo|argh)\b', txt, re.I):
        s -= 8
    return s

def clean_text(t):
    t = re.sub(r'\s+', ' ', t).strip()
    t = t.strip(' .!?.,;:').strip()
    if not t: return ''
    t = re.sub(r'([.!?])(?=[A-Za-z])', r'\1 ', t)  # 标点后补空格
    t = t[0].upper() + t[1:]
    if t[-1].isalpha():
        t += '.'
    return t

BUBBLE_WORDS = re.compile(r'^(oh|ah|ooh|hm|hmph|wow|yes|no|ok|yikes|ouch|bang|boom|meow|purr|yum|achoo|argh|hey|whey|ugh|shh|sssh|tss|pop|zap|boo|hooray)\b', re.I)

def is_bubble_only(txt):
    """纯感叹词/气泡短词(整句只有这个词)。"""
    t = txt.strip(' .!?"\'')
    return bool(BUBBLE_WORDS.match(t)) and nwords(t) <= 2

def merge_nearby(boxes, gap=0.015):
    bs = sorted(boxes, key=lambda b: b[0])
    merged = []
    cur = []
    def flush():
        if cur:
            txt = ' '.join(b[2].strip() for b in cur)
            merged.append((cur[0][0], cur[-1][1], txt))
    for b in bs:
        t = b[2].strip()
        standalone = is_bubble_only(t) or re.fullmatch(r'\d{1,3}', t)
        if standalone:
            flush(); cur = []
            merged.append((b[0], b[1], t))
            continue
        if cur:
            last = cur[-1]
            if -0.01 <= b[0] - last[1] < gap and abs((b[1]-b[0])-(last[1]-last[0])) < 0.02:
                cur.append(b); continue
            flush(); cur = [b]
        else:
            cur = [b]
    flush()
    return merged

def extract(key, pages, debug=False):
    result = {}
    for pno in sorted(pages, key=lambda x:int(x)):
        boxes = pages[pno]
        if not boxes: continue
        # 先合并相邻行
        merged = merge_nearby(boxes)
        # 候选: 顶部(yt<0.45) 或 底部(yb>0.7) 的合并框; 若无则全部
        top = [b for b in merged if b[0] < 0.45]
        bot = [b for b in merged if b[1] > 0.70]
        cands = top + bot
        if not cands:
            cands = merged
        # 去重(同一框可能同时在top和bot)
        seen=set(); uniq=[]
        for b in cands:
            k=(round(b[0],2),round(b[1],2),b[2])
            if k not in seen: seen.add(k); uniq.append(b)
        best = max(uniq, key=lambda b: sent_score(b[2], b[0], b[1]))
        txt = clean_text(best[2])
        result[int(pno)] = txt
        if debug:
            print('  p%-3s => %s' % (pno, txt))
    return result

if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv)>1 else None
    out = {}
    for key, pages in d.items():
        if only and only not in key: continue
        res = extract(key, pages, debug=bool(only))
        if only: print('===', key)
        out[key] = {'body': {str(k):v for k,v in res.items()}}
    if not only:
        json.dump(out, open(out_path,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
        print('saved', out_path, 'books', len(out))
