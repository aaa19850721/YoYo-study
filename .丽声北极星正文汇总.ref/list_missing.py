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
cnt = collections.Counter()
for r in d:
    for s in r['body']:
        for w in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", s):
            lw = w.lower()
            if lw not in expanded:
                cnt[lw]+=1
out = [f"{w}\t{c}" for w,c in sorted(cnt.items(), key=lambda x:(-x[1],x[0]))]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'missing_words.txt'),'w',encoding='utf-8').write('\n'.join(out))
print('unique missing',len(out),'total occurrences',sum(cnt.values()))
