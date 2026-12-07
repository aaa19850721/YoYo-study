import json, os, re, glob, difflib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work'
d = json.load(open(os.path.join(ROOT, '_w_summary_final.json'), encoding='utf-8'))
segfiles = glob.glob(os.path.join(WORK, 'seg_*.json'))

def norm(s):
    s = s.replace('‘', "'").replace('’', "'").replace('？','?')
    s = re.sub(r"[^A-Za-z0-9]+", '_', s).strip('_').lower()
    return s

segmap = {}
for f in segfiles:
    key = norm(os.path.basename(f)[4:-5])
    segmap[key] = f

matched = 0
unmatched = []
for r in d:
    key = norm(r['eng'])
    f = segmap.get(key)
    if not f:
        # try fuzzy
        cand = difflib.get_close_matches(key, list(segmap), n=1, cutoff=0.7)
        f = segmap[cand[0]] if cand else None
    if not f:
        unmatched.append(r['eng']); continue
    seg = json.load(open(f, encoding='utf-8'))
    pages = [e['page'] for e in seg]
    print(f"{r['eng'][:32]:32s} seg={len(seg):2d} body={len(r['body']):2d} pages={pages[0] if pages else '-'}..{pages[-1] if pages else '-'}  file={os.path.basename(f)}")
    matched += 1
print('matched', matched, 'unmatched', unmatched)
