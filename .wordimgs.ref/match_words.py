import os, re, json, glob

ROOT = r'D:/YoYo/YoYo-study/YoYo-study'
PDFBASE = r'D:/YoYo/蒙彼利埃小学/英语/红火箭/红火箭原书PDF'
VOCAB = os.path.join(ROOT, '.wordimgs.ref', 'vocabulary.html.bak')
ROWS = os.path.join(ROOT, '_grammar', 'gen_rrr', 'body_text_for_images.jsonl')

s = open(VOCAB, encoding='utf-8').read()
m = re.search(r'const WORDS\s*=\s*(\[.*?\]);\s*\n', s, re.S)
raw = m.group(1).strip()
data = json.loads(raw[:-1].rstrip().rstrip(',') + ']')

rows = [json.loads(l) for l in open(ROWS, encoding='utf-8') if l.strip()]

def norm(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())

# 预计算书与句子
prepared = []
for order, row in enumerate(rows):
    fn = row['file']
    stem = fn[:-4] if fn.lower().endswith('.pdf') else fn
    booktitle = re.sub(r'^\d+_[^_]+_\d+_', '', stem).replace('_', ' ')
    bnorm = norm(booktitle)
    lines = []
    for line in (row['body'] or '').split('\n'):
        mm = re.match(r'^\s*(\d+)\s*、\s*(.*)$', line)
        if not mm:
            continue
        rest = mm.group(2).strip()
        title = rest.split('：')[0] if '：' in rest else ''
        lines.append((int(mm.group(1)), rest, title, rest.lower(), norm(rest), norm(title)))
    prepared.append((order, stem, booktitle, bnorm, lines))

# 书目录索引
bookdirs = {}
for d in glob.glob(os.path.join(PDFBASE, '*')):
    if os.path.isdir(d):
        for sub in glob.glob(os.path.join(d, '*')):
            if os.path.isdir(sub):
                bookdirs[os.path.basename(sub)] = sub

def variants(w):
    w = w.lower().strip()
    out = [w]
    if w.endswith('y') and len(w) > 2:
        out += [w[:-1] + 'ies', w[:-1] + 'ied']
    out += [w + 's', w + 'es', w + 'ing', w + 'ed',
            w[:-1] + 'ing' if w.endswith('e') else w + 'ing',
            w[:-1] + 'ed' if w.endswith('e') else w + 'ed',
            w + 'er', w + 'est', w + 'ly']
    return list(dict.fromkeys(out))

results = []
unmatched = []
for idx, w in enumerate(data):
    word = w['word']
    vs = variants(word)
    nvs = [norm(v) for v in vs if norm(v)]
    lower_vs = [v.lower() for v in vs]
    best = None
    for order, stem, booktitle, bnorm, lines in prepared:
        bt_hit = any(re.search(r'\b' + re.escape(v) + r'\b', booktitle.lower()) for v in lower_vs) or (bnorm in nvs and len(bnorm) >= 3)
        for n, rest, title, rlow, rnorm, tnorm in lines:
            pos = min((rlow.find(v) for v in lower_vs if rlow.find(v) >= 0), default=-1)
            npos = min((rnorm.find(v) for v in nvs if rnorm.find(v) >= 0), default=-1)
            if pos < 0 and npos < 0:
                continue
            sc = 100 - (pos if pos >= 0 else npos)
            if title and any(re.search(r'\b' + re.escape(v) + r'\b', title.lower()) for v in lower_vs):
                sc += 60
            elif tnorm and any(v in tnorm for v in nvs):
                sc += 60
            if bt_hit:
                sc += 30
            sc -= min(len(rest), 300) / 20
            sc -= order / 3000
            if best is None or sc > best[0]:
                best = (sc, stem, n, rest)
    results.append(best)
    if best is None:
        unmatched.append((idx, word))

print('words', len(data), 'matched', len(data) - len(unmatched), 'unmatched', len(unmatched))
print('unmatched:', [w for _, w in unmatched])

missing_img = 0
fallback_cover = 0
for best in results:
    if best is None:
        continue
    _, stem, n, _ = best
    folder = bookdirs.get(stem)
    if not folder:
        missing_img += 1
        continue
    pages = [f'{stem}_p{2*n:02d}.jpg', f'{stem}_p{2*n+1:02d}.jpg', f'{stem}_cover.jpg']
    found = next((p for p in pages if os.path.exists(os.path.join(folder, p))), None)
    if found is None:
        missing_img += 1
    elif 'cover' in found:
        fallback_cover += 1
print('missing image folder/file:', missing_img, '| cover fallback:', fallback_cover)

for i in [0, 1, 5, 100, 500, 1000, 1437]:
    b = results[i]
    print(i, data[i]['word'], '->', (b[1], b[2], b[3][:70]) if b else 'NONE')
