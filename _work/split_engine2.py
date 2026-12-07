# -*- coding: utf-8 -*-
"""跨页拆分引擎 v2（除封面外所有宽图拆分 + 整本原声逐页精切）。
流程：拆图 -> OCR新页 -> 转写对齐 -> 切音频 -> 改HTML -> 同步ocr_pagetypes.json
用法：python split_engine2.py "01 Pad, Pad, Pad!" transcript.txt [--dry]
"""
import os, re, json, sys, glob, shutil, subprocess
import imageio_ffmpeg
from PIL import Image
from rapidocr_onnxruntime import RapidOCR
from spread_common import OCR_JSON, find_book_dir, pnum
import plan_spreads2  # 会重新生成 plan（无副作用打印）

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
OCR = RapidOCR()

NOISE_KW = ("外研","丽声","出版","主编","电话","网址","扫码","http","www","fltrp",
            "press","publishing","beijing","china english","自然拼读","分级阅读")
def norm(s):
    s=s.lower().replace("'",""); s=re.sub(r"[^a-z0-9 ]+"," ",s)
    return re.sub(r"\s+"," ",s).strip()
def classify(lines):
    j=" ".join(lines); low=j.lower()
    if re.search(r"key\s*words|sight\s*words",low): return "keyword",norm(j)
    if re.search(r"retell|the\s*end",low): return "review",norm(j)
    zh=len(re.findall(r"[\u4e00-\u9fff]",j))
    if zh>12 or any(k in low for k in NOISE_KW[:12]) or len(lines)>8: return "noise",norm(j)
    for ln in lines:
        if len(re.findall(r"[A-Za-z']+",ln))>=3 and not re.search(r"[\u4e00-\u9fff]",ln):
            return "body",norm(j)
    return ("noise" if low.strip() else "empty"),norm(j)
def ocr_page(path):
    try:
        r,_=OCR(path); return classify([it[1] for it in (r or [])])
    except Exception as e: return "error",str(e)[:50]

def parse_transcript(raw):
    pat=re.compile(r"\[(\d+):(\d+\.?\d*),(\d+):(\d+\.?\d*),\d+\]\s*(.+)")
    out=[]
    for ln in raw.splitlines():
        m=pat.match(ln.strip())
        if not m: continue
        out.append({"start":int(m.group(1))*60+float(m.group(2)),
                    "end":int(m.group(3))*60+float(m.group(4)),"text":m.group(5).strip()})
    return out

def align(pages_types, pages_texts, items):
    """返回 {页码1基: (start,end,text)}；关键词页/body页有音频。"""
    segs={}
    kw_idx=[i for i,x in enumerate(items) if ("keyword" in x["text"].lower() or "sight word" in x["text"].lower())]
    after_kw=kw_idx[-1]+1 if kw_idx else 0
    first_body=after_kw
    # 正文第一句：关键词后第一个"含>=2个英文词"的完整句（跳过单个关键词/中文书名）
    while first_body<len(items):
        w=len(re.findall(r"[A-Za-z]+",items[first_body]["text"]))
        if w>=2: break
        first_body+=1
    # 关键词段
    if kw_idx and first_body-1>=kw_idx[0]:
        ks=items[kw_idx[0]]["start"]; ke=items[first_body-1]["end"]
        kt=" ".join(x["text"] for x in items[kw_idx[0]:first_body])
        kp=next((i for i,t in enumerate(pages_types) if t=="keyword"),None)
        if kp is not None:
            segs[kp+1]=(round(ks-0.2,2),round(ke+0.2,2),kt)
    body_sents=items[first_body:]
    body_pages=[i for i,t in enumerate(pages_types) if t=="body"]
    def overlap(sn,pn):
        sw=set(sn.split()); pw=set(pn.split()); return len(sw&pw)/len(sw) if sw else 0
    B,S=len(body_pages),len(body_sents)
    if B and S:
        NEG=-1e9
        dp=[[NEG]*(S+1) for _ in range(B+1)]; ch=[[0]*(S+1) for _ in range(B+1)]
        dp[0][0]=0
        for k in range(1,B+1):
            pn=pages_texts[body_pages[k-1]]
            for m in range(1,S+1):
                best=NEG;bt=0
                for t in range(1,5):
                    if m-t<0 or dp[k-1][m-t]==NEG: continue
                    sg=" ".join(norm(body_sents[x]["text"]) for x in range(m-t,m))
                    sc=overlap(sg,pn)-0.03*(t-1)
                    if dp[k-1][m-t]+sc>best: best=dp[k-1][m-t]+sc;bt=t
                dp[k][m]=best;ch[k][m]=bt
        if dp[B][S]!=NEG:
            assign=[];m=S
            for k in range(B,0,-1):
                t=ch[k][m];assign.append(list(range(m-t,m)));m-=t
            assign.reverse()
        else:
            assign=[];base=S//B;rem=S%B;idx=0
            for k in range(B):
                c=base+(1 if k<rem else 0);assign.append(list(range(idx,idx+c)));idx+=c
        for k,bp in enumerate(body_pages):
            idxs=assign[k]
            if not idxs: continue
            st=body_sents[idxs[0]]["start"]; en=body_sents[idxs[-1]]["end"]
            txt=" ".join(body_sents[x]["text"] for x in idxs)
            segs[bp+1]=(round(st-0.2,2),round(en+0.2,2),txt)
    return segs

def cut_audio(src,dst,start,end):
    if end-start<0.05:
        cmd=[FFMPEG,'-y','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t','0.4','-c:a','libmp3lame','-q:a','9',dst]
    else:
        cmd=[FFMPEG,'-y','-ss',str(start),'-i',src,'-t',str(end-start),'-c:a','libmp3lame','-q:a','4',dst]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode!=0: print('FFMPEG ERR',r.stderr[-300:]);raise SystemExit(1)

def run(nm,transcript,dry=False,resume=False):
    bd=find_book_dir(nm)
    plan=json.load(open(os.path.join(os.path.dirname(OCR_JSON),'spread_plan2.json'),encoding='utf-8'))
    spreads=plan[nm]['spreads']
    pages_dir=os.path.join(bd,'pages');audio_dir=os.path.join(bd,'audio')
    htmlfile=glob.glob(os.path.join(bd,'*.html'))[0]
    files=sorted(glob.glob(pages_dir+'/p*.jpg'),key=pnum)
    n_old=len(files); ss=set(spreads)
    print('书',nm,'旧',n_old,'切',spreads)
    if resume and n_old==plan[nm]['new']:
        # 已切好图，跳过切图/切音频，仅重OCR+HTML+数据
        types=[];texts=[]
        for f in files:
            t,x=ocr_page(f);types.append(t);texts.append(x)
        n_new=len(files)
        items=parse_transcript(open(transcript,encoding='utf-8').read())
        segs=align(types,texts,items)
        html=open(htmlfile,encoding='utf-8').read()
        PAGES='const PAGES=['+', '.join('"pages/p%02d.jpg"'%i for i in range(1,n_new+1))+'];'
        html=re.sub(r'const PAGES=\[[^\]]*\];',PAGES,html)
        st=[json.dumps(segs[i][2]) if i in segs else json.dumps('') for i in range(1,n_new+1)]
        html=re.sub(r'const SEG_TEXTS=\[[^\]]*\];',lambda m:'const SEG_TEXTS=['+', '.join(st)+'];',html)
        silent=[i-1 for i in range(1,n_new+1) if i not in segs]
        html=re.sub(r'const SILENT_PAGES=new Set\(\[[^\]]*\]\);','const SILENT_PAGES=new Set([%s]);'%','.join(map(str,silent)),html)
        html=re.sub(r'<span class="chip-t">\d+ 页</span>','<span class="chip-t">%d 页</span>'%n_new,html)
        open(htmlfile,'w',encoding='utf-8').write(html)
        d=json.load(open(OCR_JSON,encoding='utf-8'));d[nm]={'pages':n_new,'types':types,'texts':texts}
        json.dump(d,open(OCR_JSON,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
        print('RESUME完成',n_new,'页')
        return {'name':nm,'new':n_new,'types':types,'texts':texts,'segs':segs}
    # 1. 拆图（副本到临时）
    items=[]
    for f in files:
        no=pnum(f)
        if no in ss:
            im=Image.open(f).convert('RGB');w,h=im.size;mid=w//2
            items.append(im.crop((0,0,mid,h)));items.append(im.crop((mid,0,w,h)))
        else:
            items.append(Image.open(f).convert('RGB'))
    n_new=len(items);print('新页',n_new)
    tmpdir=os.path.join(pages_dir,'_sp2');os.makedirs(tmpdir,exist_ok=True)
    types=[];texts=[]
    for i,im in enumerate(items,1):
        tp=os.path.join(tmpdir,'p%02d.jpg'%i);im.save(tp,quality=92)
        t,x=ocr_page(tp);types.append(t);texts.append(x)
    print('类型:',' '.join(t[:1] for t in types))
    if dry:
        shutil.rmtree(tmpdir);return
    for f in files: os.remove(f)
    for i in range(1,n_new+1): os.rename(os.path.join(tmpdir,'p%02d.jpg'%i),os.path.join(pages_dir,'p%02d.jpg'%i))
    os.rmdir(tmpdir)
    # 2. 对齐
    items_tr=parse_transcript(open(transcript,encoding='utf-8').read())
    segs=align(types,texts,items_tr)
    print('对齐音频页:',sorted(segs))
    for p in sorted(segs): print('  p%02d %s'%(p,segs[p][2][:70]))
    # 3. 切音频
    src=os.path.join(audio_dir,'audio.mp3')
    for f in glob.glob(audio_dir+'/p*.mp3'): os.remove(f)
    for i in range(1,n_new+1):
        s=segs.get(i)
        cut_audio(src,os.path.join(audio_dir,'p%02d.mp3'%i),s[0],s[1]) if s else cut_audio(src,os.path.join(audio_dir,'p%02d.mp3'%i),0,0)
    # 4. HTML
    html=open(htmlfile,encoding='utf-8').read()
    PAGES='const PAGES=['+', '.join('"pages/p%02d.jpg"'%i for i in range(1,n_new+1))+'];'
    html=re.sub(r'const PAGES=\[[^\]]*\];',PAGES,html)
    st=[]
    for i in range(1,n_new+1):
        s=segs.get(i); st.append(json.dumps(s[2]) if s else json.dumps(''))
    html=re.sub(r'const SEG_TEXTS=\[[^\]]*\];',lambda m:'const SEG_TEXTS=['+', '.join(st)+'];',html)
    silent=[i-1 for i in range(1,n_new+1) if i not in segs]
    html=re.sub(r'const SILENT_PAGES=new Set\(\[[^\]]*\]\);','const SILENT_PAGES=new Set([%s]);'%','.join(map(str,silent)),html)
    html=re.sub(r'<span class="chip-t">\d+ 页</span>','<span class="chip-t">%d 页</span>'%n_new,html)
    open(htmlfile,'w',encoding='utf-8').write(html)
    # 5. OCR 数据
    d=json.load(open(OCR_JSON,encoding='utf-8'))
    d[nm]={'pages':n_new,'types':types,'texts':texts}
    json.dump(d,open(OCR_JSON,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('完成 HTML+OCR')
    return {'name':nm,'new':n_new,'types':types,'texts':texts,'segs':segs}

if __name__=='__main__':
    nm=sys.argv[1];tr=sys.argv[2];dry='--dry' in sys.argv
    r=run(nm,tr,dry)
    if r and not dry:
        key=re.sub(r'\W+','_',nm)
        json.dump(r,open(os.path.join(os.path.dirname(OCR_JSON),'sp2result_%s.json'%key),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
