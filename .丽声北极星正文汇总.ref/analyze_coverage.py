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
words = collections.Counter()
for r in d:
    for s in r['body']:
        for w in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", s):
            words[w.lower()] += 1

miss = [w for w in words if w not in expanded]
print('distinct', len(words), 'covered', len(words)-len(miss), 'missing', len(miss))
print('missing:', miss[:200])
