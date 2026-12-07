"""Final alignment: direct body-page mapping when counts match; DP over all pages otherwise."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work'
d = json.load(open(os.path.join(ROOT, '_w_summary_final.json'), encoding='utf-8'))
ocr = json.load(open(os.path.join(WORK, 'ocr_pagetypes.json'), encoding='utf-8'))
STOP = set('a an the and or but is am are was were be been being do does did have has had will would can could shall should may might must to of in on at for with from by it its this that these those i you he she we they me him her us them my your his our their not no so as too very just now then there here what who whom whose which when where why how all some any each every one two three'.split())
def toks(s): return set(w for w in re.findall(r'[a-z]+',(s or '').lower()) if w not in STOP and len(w)>1)
def score(a,b):
    x,y=toks(a),toks(b)
    return len(x&y)/max(1,len(x)) if x else 0

def dp_align(sents, texts, types):
    n,m=len(sents),len(texts);NEG=-1e9;GAP=0.15
    dp=[[NEG]*m for _ in range(n)];prev=[[-1]*m for _ in range(n)]
    def adj(j): return 0.18 if types[j]=='body' else (-0.7 if types[j] in ('keyword','review') else -0.2)
    for j in range(m): dp[0][j]=score(sents[0],texts[j])+adj(j)
    for i in range(1,n):
        best,bi=NEG,-1
        for j in range(m):
            if bi>=0:
                c=best-GAP*(j-bi-1)
                if c>dp[i][j]: dp[i][j]=c;prev[i][j]=bi
            dp[i][j]+=score(sents[i],texts[j])+adj(j)
            if dp[i-1][j]>best: best,bi=dp[i-1][j],j
    j=max(range(m),key=lambda j:dp[n-1][j]);path=[0]*n
    for i in range(n-1,-1,-1):
        path[i]=j
        if i>0: j=prev[i][j]
    return path

out={};methods={}
for r in d:
    eng=r['eng'];sents=r['body'];k=r.get('ocr_key')
    if k not in ocr: print('NO OCR',eng);continue
    o=ocr[k];types=o['types'];texts=o['texts']
    body_pages=[i for i,t in enumerate(types) if t=='body']
    if len(body_pages)==len(sents):
        path=body_pages;method='direct'
    else:
        path=dp_align(sents,texts,types);method='dp'
    out[eng]={'pages':path,'body':sents,'ocr_key':k}
    methods[eng]=method

nb=0
for eng,v in out.items():
    t=ocr[v['ocr_key']]['types']
    bad=[(i,p,t[p]) for i,p in enumerate(v['pages']) if p>=len(t) or t[p]!='body']
    if bad: nb+=1;print('NONBODY',eng,methods[eng],bad[:6])
print('total',len(out),'direct',sum(1 for x in methods.values() if x=='direct'),'dp',sum(1 for x in methods.values() if x=='dp'),'nonbody',nb)
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'alignment.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
