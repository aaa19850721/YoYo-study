# -*- coding: utf-8 -*-
"""提取分级阅读 12 列数据：书目表(前8列) + docx(核心词汇/句型) + 音频路径。"""
import os, re, json, html, zipfile, glob, subprocess
try:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = None

ROOT = r"D:\YoYo\蒙彼利埃小学\英语\Polaris_Graded"
GIT = r"D:\YoYo\YoYo-study\YoYo-study"
HTML = os.path.join(GIT, 'Polaris.html')

LEVEL_CN = {1:'第一级', 2:'第二级', 3:'第三级', 4:'第四级'}

def duration(path):
    if not FF: return 0
    try:
        r = subprocess.run([FF, '-i', path], capture_output=True, text=True)
        m = re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)', r.stderr)
        if m:
            return int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))
    except Exception:
        pass
    return 0

def docx_text(path):
    z = zipfile.ZipFile(path)
    x = z.read('word/document.xml').decode('utf-8', 'ignore')
    x = x.replace('</w:p>', '\n')
    parts = []
    for m in re.finditer(r'<w:t[^>]*>(.*?)</w:t>|(\n)', x):
        parts.append(html.unescape(m.group(1)) if m.group(1) is not None else '\n')
    return ''.join(parts)

def doc_text(path):
    """旧版 .doc：utf-16le 解码提取。"""
    b = open(path, 'rb').read()
    t = b.decode('utf-16le', 'ignore')
    return t

def field(text, names):
    """提取 '核心词汇：xxx' 形式的字段，取到行尾；截断 XML 残留。"""
    for name in names:
        m = re.search(name + r'[：:]\s*([^\n\r\x07]+)', text)
        if m:
            v = m.group(1)
            v = v.split('<')[0]  # 截断误入的 XML 标签
            return re.sub(r'\s+', ' ', v).strip()
    return ''

# ---------- 1. 解析 Polaris.html 书目表 ----------
s = open(HTML, encoding='utf-8').read()
tbl = re.search(r'<table class="graded-table">(.*?)</table>', s, re.S).group(1)
trs = re.findall(r'<tr>(.*?)</tr>', tbl, re.S)
catalog = []
cur_level = cur_part = ''
for tr in trs:
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    if not tds: continue
    vals = [html.unescape(re.sub(r'<[^>]+>', '', t)).strip() for t in tds]
    # 判断 rowspan 结构：第一列可能是级别，第二列可能是册别
    first = vals[0]
    has_level = first in ('第一级','第二级','第三级','第四级')
    idx = 0
    if has_level:
        cur_level = first; idx = 1
    # 下一列若是册别
    if len(vals) > idx and vals[idx].startswith('第') and '级' in vals[idx] and ('上' in vals[idx] or '下' in vals[idx]):
        cur_part = vals[idx]; idx += 1
    rest = vals[idx:]
    if len(rest) < 6: continue
    num, en, cn, theme, words, moral = rest[:6]
    catalog.append(dict(level=cur_level, part=cur_part, num=num, en=en, cn=cn,
                        theme=theme, reading=words, moral=moral))
print('catalog rows', len(catalog))

# ---------- 2. 匹配本地目录 + 音频 ----------
inv = json.load(open(os.path.join(os.path.dirname(__file__), 'inventory.json'), encoding='utf-8'))
# (level, part A/B, num) -> book info
partmap = {}
for r in inv:
    key = (r['level'], r['part'], r['bookdir'][:2].lstrip('0') or '0')
    num2 = re.match(r'(\d+)', r['bookdir'])
    key = (r['level'], r['part'], num2.group(1).zfill(2) if num2 else '')
    partmap[key] = r

lvl_num = {'第一级':1,'第二级':2,'第三级':3,'第四级':4}
rows = []
for c in catalog:
    ln = lvl_num[c['level']]
    pb = 'A' if c['part'].endswith('上') else 'B'
    info = partmap.get((ln, pb, c['num']))
    keywords = sentence = ''
    audio_rel = ''
    body_pages = ''
    whole_audio = ''
    if info:
        # 教学设计提取：优先 .docx，回退 .doc
        docs = glob.glob(os.path.join(info['path'], '**', '*教学设计*.docx'), recursive=True)
        docs += [d for d in glob.glob(os.path.join(info['path'], '**', '*.docx'), recursive=True) if d not in docs]
        if not docs:
            docs = glob.glob(os.path.join(info['path'], '**', '*教学设计*.doc'), recursive=True)
        if docs:
            try:
                d = docs[0]
                t = docx_text(d) if d.lower().endswith('.docx') else doc_text(d)
                keywords = field(t, ['核心词汇', '核心单词', '重点词汇', 'Key words', 'Key Words'])
                sentence = field(t, ['核心句型', '核心句式', '重点句型', 'Sentence structure', 'Sentence patterns'])
            except Exception as e:
                print('doc ERR', c['en'], e)
        # 音频：用 inventory 已识别的整本音频（体积最大），避免重复 ffmpeg 检测
        best = info.get('whole_audio_path', '')
        if best and os.path.isfile(best):
            whole_audio = os.path.basename(best)
            audio_rel = os.path.relpath(best, ROOT).replace('\\', '/')
        # 图片页数量
        n_img = info['n_img']
    rows.append(dict(level=c['level'], part=c['part'], num=c['num'], en=c['en'], cn=c['cn'],
                     theme=c['theme'], reading=c['reading'], moral=c['moral'],
                     keywords=keywords, sentence=sentence, body_pages=body_pages,
                     audio_path=audio_rel, whole_audio=whole_audio,
                     matched=bool(info)))

print('matched', sum(1 for r in rows if r['matched']), '/', len(rows))
print('keywords filled', sum(1 for r in rows if r['keywords']))
print('sentence filled', sum(1 for r in rows if r['sentence']))
print('audio filled', sum(1 for r in rows if r['audio_path']))
out = os.path.join(os.path.dirname(__file__), 'extracted.json')
json.dump(rows, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in rows:
    print(f"{r['level'][:3]}{r['part'][-1]} {r['num']} {r['en'][:32]:32s} | {r['keywords'][:55]:55s} | {r['sentence'][:40]}")
