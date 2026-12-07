import json, collections, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wi = json.load(open(os.path.join(ROOT,'_grammar/gen_rrr/data/word_index.json'), encoding='utf-8'))
base = set(wi.keys())
expanded = set(base)
for w in base:
    expanded.add(w+'s'); expanded.add(w+'es'); expanded.add(w+'ing'); expanded.add(w+'ed')
    if w.endswith('e'):
        expanded.add(w[:-1]+'ing'); expanded.add(w[:-1]+'ed')
    if w.endswith('y'):
        expanded.add(w[:-1]+'ies')

d = json.load(open(os.path.join(ROOT,'_w_summary_final.json'), encoding='utf-8'))
STOP = set('a an the and or but is am are was were be been being do does did have has had will would can could shall should may might must to of in on at for with from by it its this that these those i you he she we they me him her us them my your his our their not no so as too very just now then there here what who whom whose which when where why how all some any each every one two three'.split())
for r in d:
    words = set()
    for s in r['body']:
        for w in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", s):
            lw = w.lower()
            if lw in STOP or len(lw) < 2: continue
            words.add(lw)
    covered = words & expanded
    miss = words - expanded
    pct = len(covered)/len(words) if words else 1
    print(f"{pct:.0%} {len(words):3d} miss={len(miss):3d}  {r['eng'][:34]:34s} : {','.join(sorted(miss)[:12])}")
