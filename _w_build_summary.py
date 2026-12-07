# -*- coding: utf-8 -*-
"""整合4个数据源，生成正文汇总表结构化数据。"""
import json, os, re, glob

BASE = 'D:/YoYo/YoYo-study/YoYo-study'
OCR_PATH = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/ocr_pagetypes.json'

ks = json.load(open(BASE+'/_w_ks_names.json', encoding='utf-8'))   # [(级别, 英文书名)] x72
ocr = json.load(open(OCR_PATH, encoding='utf-8'))
okeys = list(ocr)                                                   # 按序 x72
segall = json.load(open(BASE+'/_w_seg_all.json', encoding='utf-8'))# {'PP_levelX|dir': [texts]}

# 级别顺序
LV_ORDER = ['第一级','第二级','第三级','第四级','第五级','第六级']

def numhead(s):
    m = re.match(r'\s*(\d+)', s)
    return int(m.group(1)) if m else 999

# git 目录: 每级按数字序的 HTML 文件名
git_root = BASE + '/Polaris/Polaris_Phonics'
html_by_lvdir = {}
for lvdir in sorted(os.listdir(git_root)):
    lp = os.path.join(git_root, lvdir)
    if not os.path.isdir(lp): continue
    books = sorted([b for b in os.listdir(lp) if os.path.isdir(os.path.join(lp, b))], key=numhead)
    names = []
    for b in books:
        hs = glob.glob(os.path.join(lp, b, '*.html'))
        names.append(os.path.basename(hs[0]) if hs else '')
    html_by_lvdir[lvdir] = names

lvdirs = sorted(html_by_lvdir)   # PP_level1..6

# OCR keys 按级别分组(每12个一组), 组内按数字前缀排序
ocr_by_lv = {}
for gi, lv in enumerate(LV_ORDER):
    grp = okeys[gi*12:(gi+1)*12]
    ocr_by_lv[lv] = sorted(grp, key=numhead)

# 构造按知识体系顺序对齐的列表: [(lv, eng, ok, html_name)]
aligned = []
for gi, lv in enumerate(LV_ORDER):
    lv_engs = [eng for l, eng in ks if l == lv]
    ocr_grp = ocr_by_lv[lv]
    html_grp = html_by_lvdir[lvdirs[gi]]
    assert len(lv_engs) == len(ocr_grp) == len(html_grp) == 12, (lv, len(lv_engs), len(ocr_grp), len(html_grp))
    for eng, ok, hname in zip(lv_engs, ocr_grp, html_grp):
        aligned.append((lv, eng, ok, hname))

assert len(aligned) == 72

# SEG key 按目录名(去数字前缀)索引 -> seg texts
def norm_dir(s):
    s = re.sub(r'^\d+\s*', '', s).strip()
    return s.lower().replace('‘', "'").replace('’', "'").replace('，', ',')

seg_by_dir = {}
for k, v in segall.items():
    if '|' in k:
        d = k.split('|', 1)[1]
        seg_by_dir[norm_dir(d)] = v

def parse_seg(segs):
    """从 SEG_TEXTS 解析 key/sight/body。返回 (keys, sights, body_list) 或 None。"""
    kw_i = None
    for i, t in enumerate(segs):
        if re.search(r'key\s*words', t, re.I):
            kw_i = i; break
    if kw_i is None:
        return None
    txt = segs[kw_i]
    # 以 Sight words 分隔
    m = re.split(r'sight\s*words', txt, flags=re.I)
    head = re.sub(r'^.*?key\s*words\s*:?\s*', '', m[0], flags=re.I)
    def toks(s):
        s = s.strip().lstrip(':').strip()
        parts = re.split(r'[,，.。]', s)
        return [w.strip(' .:') for w in parts if w.strip(' .:')]
    keys = toks(head)
    sights = toks(m[1]) if len(m) > 1 else []
    body = []
    for t in segs[kw_i+1:]:
        s = t.strip()
        if not s: continue
        if re.search(r'retell|the end|the story', s, re.I): continue
        body.append(s)
    return keys, sights, body

def clean_ocr_text(s):
    """OCR 正文清洗: 去尾部孤立页码, 首字母大写, 补句号。"""
    s = re.sub(r'\s+\d{1,2}$', '', s).strip()   # 去尾部页码
    if not s: return ''
    s = s[0].upper() + s[1:]
    if s[-1] not in '.!?':
        s += '.'
    return s

# 个别书 OCR 把关键词页误判为 body/类型缺失, 用人工核对值覆盖 (key=ocr_key)
OCR_OVERRIDE = {
    '03 Tim Is Ill': {
        'keys': ['Tim', 'Ill', 'Chill', 'Sit', 'Milk', 'Big', 'Sip', 'Pill'],
        'sights': ['A', 'Me'],
        'drop_body_prefix': 'Words ill chill sit milk',  # 该页实为关键词页, 从正文中剔除
    },
}

def parse_ocr(v):
    """从 OCR 记录解析 key/sight/body(原始)。"""
    types, texts = v['types'], v['texts']
    kw_i = next((i for i, t in enumerate(types) if t == 'keyword'), None)
    keys, sights = [], []
    def cap(ws):
        return [w[:1].upper()+w[1:] for w in ws if w]
    if kw_i is not None:
        t = texts[kw_i]
        m = re.split(r'sight\s*words', t, flags=re.I)
        head = re.sub(r'^.*?key\s*words\s*', '', m[0], flags=re.I).strip()
        keys = cap(head.split()) if head else []
        sights = cap(m[1].split()) if len(m) > 1 else []
    else:
        # fallback: 关键词页被误判类型, 扫描含 key/sight 的前几页文本
        head_txt, sight_txt = [], []
        for t in texts[:5]:
            if re.search(r'\bkey\b|\bwords\b', t, re.I):
                part = re.sub(r'^.*?\bkey\b\s*', '', t, flags=re.I)
                m = re.split(r'sight\s*words', part, flags=re.I)
                head_txt.append(m[0])
                if len(m) > 1: sight_txt.append(m[1])
        joined = ' '.join(head_txt)
        joined = re.sub(r'^.*?\bwords\b\s*', '', joined, flags=re.I) if 'word' not in texts[1].lower() else joined
        joined = re.sub(r'\bsight\s*words\b.*$', '', joined, flags=re.I)
        keys = cap([w for w in joined.split() if w])
        sights = cap([w for w in ' '.join(sight_txt).split() if w])
    body = [texts[i] for i, t in enumerate(types) if t == 'body' and texts[i].strip()]
    return keys, sights, body

rows = []
for i, (lv, eng, ok, html_name) in enumerate(aligned):
    pdf_cell = html_name   # 第2列: 绘本对应 HTML 文件名
    # SEG 匹配: 用 okey 目录名
    segs = seg_by_dir.get(norm_dir(ok))
    seg_parsed = parse_seg(segs) if segs else None
    ocr_keys, ocr_sights, ocr_body = parse_ocr(ocr[ok])
    # 应用人工核对覆盖
    if ok in OCR_OVERRIDE:
        ov = OCR_OVERRIDE[ok]
        ocr_keys = ov.get('keys', ocr_keys)
        ocr_sights = ov.get('sights', ocr_sights)
        dp = ov.get('drop_body_prefix')
        if dp:
            ocr_body = [b for b in ocr_body if not b.lower().startswith(dp.lower())]
    # key/sight: SEG 优先(大小写更准), 否则 OCR
    if seg_parsed:
        keys, sights = seg_parsed[0], seg_parsed[1]
    else:
        keys, sights = ocr_keys, ocr_sights
    # 正文: SEG 优先(有标点), 否则 OCR 清洗
    if seg_parsed and seg_parsed[2]:
        body = seg_parsed[2]
        src = 'seg'
    else:
        body = [clean_ocr_text(x) for x in ocr_body]
        src = 'ocr'
    rows.append({
        'idx': i+1, 'level': lv, 'eng': eng, 'pdf': pdf_cell,
        'keys': keys, 'sights': sights, 'body': body,
        'body_src': src, 'ocr_key': ok,
    })

json.dump(rows, open(BASE+'/_w_summary_rows.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 预览前12本与统计
from collections import Counter
print('总行数', len(rows))
print('正文来源', Counter(r['body_src'] for r in rows))
print('空正文', [r['idx'] for r in rows if not r['body']])
print('空key', [r['idx'] for r in rows if not r['keys']])
print('空sight', [r['idx'] for r in rows if not r['sights']])
print()
for r in rows[:12]:
    print('%2d %s | %s' % (r['idx'], r['eng'], r['pdf'].replace('\n',' / ')))
    print('   K:', ' '.join(r['keys']))
    print('   S:', ' '.join(r['sights']))
    print('   B[%s]: %s' % (r['body_src'], ' '.join(r['body'])[:150]))
