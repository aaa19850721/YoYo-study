"""Align clean body sentences to page images: seg_*.json (audio-validated) primary, OCR DP fallback."""
import json, os, re, glob, difflib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work'
d = json.load(open(os.path.join(ROOT, '_w_summary_final.json'), encoding='utf-8'))
ocr = json.load(open(os.path.join(WORK, 'ocr_pagetypes.json'), encoding='utf-8'))

def norm(s):
    s = s.replace('‘', "'").replace('’', "'").replace('？','?')
    s = re.sub(r"[^A-Za-z0-9]+", '_', s).strip('_').lower()
    return s
segfiles = {}
for f in glob.glob(os.path.join(WORK, 'seg_*.json')):
    segfiles[norm(os.path.basename(f)[4:-5])] = f
STOP = set('a an the and or but is am are was were be been being do does did have has had will would can could shall should may might must to of in on at for with from by it its this that these those i you he she we they me him her us them my your his our their not no so as too very just now then there here what who whom whose which when where why how all some any each every one two three'.split())
def toks(s): return set(w for w in re.findall(r'[a-z]+',(s or '').lower()) if w not in STOP and len(w)>1)
def score(a,b):
    x,y=toks(a),toks(b)
    return len(x&y)/max(1,len(x)) if x else 0

def dp_align(sents, cands, gap=0.12, bonus=None):
    """cands: list of (page_index, text). returns list of page_index, strictly increasing."""
    n,m=len(sents),len(cands)
    if n==0: return []
    NEG=-1e9
    dp=[[NEG]*m for _ in range(n)]; prev=[[-1]*m for _ in range(n)]
    for j in range(m):
        sc=score(sents[0],cands[j][1])
        if bonus: sc+=bonus(j)
        dp[0][j]=sc
    for i in range(1,n):
        best,bi=NEG,-1
        for j in range(m):
            if bi>=0:
                cand=best-gap*(j-bi-1)
                if cand>dp[i][j]: dp[i][j]=cand;prev[i][j]=bi
            sc=score(sents[i],cands[j][1])
            if bonus: sc+=bonus(j)
            dp[i][j]+=sc
            if dp[i-1][j]>best: best,bi=dp[i-1][j],j
    j=max(range(m),key=lambda j:dp[n-1][j])
    path=[0]*n
    for i in range(n-1,-1,-1):
        path[i]=cands[j][0]
        if i>0: j=prev[i][j]
    return path

out={}; methods={}
for r in d:
    eng=r['eng']; sents=r['body']
    key=norm(eng); f=segfiles.get(key)
    if not f:
        cand=difflib.get_close_matches(key,list(segfiles),n=1,cutoff=0.72)
        if cand: f=segfiles[cand[0]]
    used='ocr'
    path=None
    if f:
        seg=json.load(open(f,encoding='utf-8'))
        # seg page is 1-based; convert to 0-based page index
        cands=[(e['page']-1, e['text']) for e in seg]
        cands=[c for c in cands if c[0]>=0]
        if len(cands)>=len(sents):
            path=dp_align(sents,cands,gap=0.16)
            # validate: should map into body pages of OCR types mostly
            used='seg'
    if path is None:
        o=ocr.get(r.get('ocr_key'))
        if not o:
            print('NO OCR',eng); continue
        cands=list(enumerate(o['texts']))
        def bonus(j,t=o['types']):
            return 0.14 if t[j]=='body' else (-0.6 if t[j] in ('keyword','review') else -0.3)
        path=dp_align(sents,cands,gap=0.14,bonus=bonus)
    out[eng]={'pages':path,'body':sents,'ocr_key':r.get('ocr_key')}
    methods[eng]=used

# report non-body mappings
ocrbad=0
for eng,v in out.items():
    k=v['ocr_key']
    if k in ocr:
        t=ocr[k]['types']
        nb=[(i,p,t[p]) for i,p in enumerate(v['pages']) if p<len(t) and t[p]!='body']
        if nb:
            ocrbad+=1
            print('NONBODY',eng,methods[eng],nb[:6])
print('total',len(out),'seg',sum(1 for x in methods.values() if x=='seg'),'ocr',sum(1 for x in methods.values() if x=='ocr'),'nonbody books',ocrbad)
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'alignment.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for eng in ['Tess and the Swans','Ted\'s Cat','Fat Cat','My Mum, the Vet','Tim Is Ill','A New Hobby','Clare Comes to Play','Team Work','A Voice in the Dark']:
    if eng in out: print(eng,methods.get(eng),out[eng]['pages'])
