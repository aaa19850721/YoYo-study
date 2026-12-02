import os, re, json, glob, io
from PIL import Image

ROOT = r'D:/YoYo/YoYo-study/YoYo-study'
PDFBASE = r'D:/YoYo/蒙彼利埃小学/英语/红火箭/红火箭原书PDF'
VOCAB = os.path.join(ROOT, 'Vocabulary', 'vocabulary.html')
ROWS = os.path.join(ROOT, '_grammar', 'gen_rrr', 'body_text_for_images.jsonl')
OUTDIR = os.path.join(ROOT, 'Vocabulary', 'wordimgs')
os.makedirs(OUTDIR, exist_ok=True)

# 复用预演脚本里的匹配结果
import importlib.util
spec = importlib.util.spec_from_file_location('mw', os.path.join(ROOT, '.wordimgs.ref', 'match_words.py'))
mw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mw)
data, results, bookdirs = mw.data, mw.results, mw.bookdirs

# 少数未匹配词：按主题指定书页（stem, 正文编号）
FALLBACK = {
    'morris': ('216_Early 3_24_Who Wins the Race？', 1),
    'stickybeak': ('55_Emergent_7_Stickybeak the Parrot', 1),
    'joy': ('59_Emergent_11_Jump for Joy', 8),
    'opposite': ('74_Emergent_26_Opposites', 1),
    'stuff': ('111_Early 1_15_The Junk Box', 1),
    'whose': ('136_Early 1_40_Whose Tail is This？', 1),
    'endangered': ('138_Early 1_42_Endangered Animals', 1),
    'report': ('151_Early 2_7_The Weather Report', 1),
    'miss': ('241_Early 4_1_All By Myself', 1),
    'fum': ('150_Early 2_6_Rainbow Balloons', 1),
    'twelve': ('45_Pre-Reading_45_Name the Numbers', 6),
    'twenty-five': ('45_Pre-Reading_45_Name the Numbers', 7),
    'knife': ('279_Early 4_39_Simple Technology', 1),
    'sixteen': ('45_Pre-Reading_45_Name the Numbers', 6),
}

def image_path(stem, n):
    folder = bookdirs.get(stem)
    if not folder:
        return None
    for name in (f'{stem}_p{2*n:02d}.jpg', f'{stem}_p{2*n+1:02d}.jpg', f'{stem}_cover.jpg'):
        p = os.path.join(folder, name)
        if os.path.exists(p):
            return p
    return None

def slug(word):
    x = re.sub(r'[^a-z0-9]+', '_', word.lower()).strip('_')
    return x[:40] or 'word'

pics = []
total_bytes = 0
for idx, w in enumerate(data):
    b = results[idx]
    if b is None:
        fb = FALLBACK.get(w['word'].lower())
        if fb:
            b = (0, fb[0], fb[1], '')
        else:
            b = (0, '1_Pre-Reading_1_Dress-up Day', 1, '')
    stem, n = b[1], b[2]
    src = image_path(stem, n)
    fname = f'{idx:04d}_{slug(w["word"])}.webp'
    dst = os.path.join(OUTDIR, fname)
    if src:
        im = Image.open(src).convert('RGB')
        W, H = im.size
        side = min(W, H)
        x = (W - side) // 2
        y = int((H - side) * 0.30)
        im = im.crop((x, y, x + side, y + side)).resize((140, 140), Image.LANCZOS)
    else:
        im = Image.new('RGB', (140, 140), '#eef5f0')
    im.save(dst, 'WEBP', quality=55, method=6)
    total_bytes += os.path.getsize(dst)
    pics.append('wordimgs/' + fname)

print('images:', len(pics), 'total MB:', round(total_bytes/1024/1024, 2))

# 把 pic 字段写回 WORDS 数组
for w, pic in zip(data, pics):
    w['pic'] = pic

new_array = json.dumps(data, ensure_ascii=False, separators=(',', ':'))

# 从干净备份重建，避免正则替换把 JSON 里的反斜杠当转义符
BAK = os.path.join(ROOT, '.wordimgs.ref', 'vocabulary.html.bak')
s = open(BAK, encoding='utf-8').read()
s2 = re.sub(r'const WORDS\s*=\s*\[.*?\];\s*\n',
            lambda _: 'const WORDS=' + new_array + ';\n', s, count=1, flags=re.S)
assert s2 != s and 'const WORDS=' in s2

# 卡片正面：缩小圆环，在单词下方插入配图
def sub_once(src, old, new):
    assert old in src, old[:60]
    return src.replace(old, new, 1)

s2 = sub_once(s2, """  .ring{
    width:150px;height:150px;border-radius:50%;
    border:2px dashed rgba(63,157,107,.45);
    display:flex;align-items:center;justify-content:center;
    margin-bottom:18px;
    background:#ffffff;
    box-shadow:0 6px 16px rgba(47,125,85,.16), inset 0 2px 6px rgba(255,255,255,.9);
  }
  .word{font-size:27px;font-weight:800;color:var(--ink);letter-spacing:.5px;text-align:center;max-width:170px;word-break:break-word}""",
"""  .ring{
    width:110px;height:110px;border-radius:50%;
    border:2px dashed rgba(63,157,107,.45);
    display:flex;align-items:center;justify-content:center;
    margin-bottom:8px;
    background:#ffffff;
    box-shadow:0 6px 16px rgba(47,125,85,.16), inset 0 2px 6px rgba(255,255,255,.9);
  }
  .word{font-size:22px;font-weight:800;color:var(--ink);letter-spacing:.5px;text-align:center;max-width:135px;word-break:break-word}
  .wordpic{
    width:104px;height:104px;object-fit:cover;border-radius:10px;
    border:2px solid #fff;background:#fff;margin-top:8px;
    box-shadow:0 3px 10px rgba(47,125,85,.18);
  }""")
s2 = sub_once(s2, '  .abbr{\n    margin-top:14px;padding:3px 14px;border-radius:12px;',
                  '  .abbr{\n    margin-top:8px;padding:3px 14px;border-radius:12px;')
s2 = sub_once(s2, '  .play{\n    margin-top:18px;', '  .play{\n    margin-top:10px;')
s2 = sub_once(s2, '  .memo{\n    margin-top:14px;display:flex;gap:10px;user-select:none;\n  }',
                  '  .memo{\n    margin-top:10px;display:flex;gap:10px;user-select:none;\n  }')
s2 = sub_once(s2,
  '        <div class="ring"><div class="word">${esc(w.word)}</div></div>\n        <div class="abbr">${esc(w.abbr)}</div>',
  '        <div class="ring"><div class="word">${esc(w.word)}</div></div>\n        <img class="wordpic" src="${esc(w.pic||\'\')}" alt="${esc(w.word)}" loading="lazy">\n        <div class="abbr">${esc(w.abbr)}</div>')

open(VOCAB, 'w', encoding='utf-8').write(s2)
print('HTML bytes:', os.path.getsize(VOCAB))
