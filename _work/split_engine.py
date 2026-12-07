# -*- coding: utf-8 -*-
"""跨页拆分引擎：切图 + 整本音频按单页重切 + 改 HTML + 同步 ocr_pagetypes.json。
用法：python split_engine.py "01 Pad, Pad, Pad!" segments.json [--dry]
segments.json: {"segs":[{"page":3,"start":97.0,"end":98.6,"text":"Dad in a cap."}, ...],
                "silent":[1,2,13]}  页码1基，page为新页码；segs只列有朗读的正文页。
"""
import os, re, json, sys, glob, subprocess, shutil
import imageio_ffmpeg
from PIL import Image
from rapidocr_onnxruntime import RapidOCR
from spread_common import ROOT, OCR_JSON, find_book_dir, pnum

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
OCR = RapidOCR()
NOISE_KW = ("外研", "丽声", "出版", "主编", "电话", "网址", "扫码", "http", "www", "fltrp",
            "press", "publishing", "beijing", "china english")

def norm(s):
    import re as _re
    s = s.lower().replace("'", "")
    s = _re.sub(r"[^a-z0-9 ]+", " ", s)
    return _re.sub(r"\s+", " ", s).strip()

def classify(lines):
    import re as _re
    joined = " ".join(lines); low = joined.lower()
    if _re.search(r"key\s*words|sight\s*words", low): return "keyword", norm(joined)
    if _re.search(r"retell|the\s*end", low): return "review", norm(joined)
    zh = len(_re.findall(r"[\u4e00-\u9fff]", joined))
    if zh > 12 or any(k in low for k in NOISE_KW[:14]) or len(lines) > 8: return "noise", norm(joined)
    for ln in lines:
        if len(_re.findall(r"[A-Za-z']+", ln)) >= 3 and not _re.search(r"[\u4e00-\u9fff]", ln):
            return "body", norm(joined)
    return ("noise" if low.strip() else "empty"), norm(joined)

def ocr_page(path):
    try:
        res, _ = OCR(path)
        lines = [it[1] for it in (res or [])]
        return classify(lines)
    except Exception as e:
        return 'error', str(e)[:60]

def cut_audio(src, dst, start, end):
    if end - start < 0.05:
        # 生成 0.4s 静音（用 anullsrc）
        cmd = [FFMPEG, '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono',
               '-t', '0.4', '-c:a', 'libmp3lame', '-q:a', '9', dst]
    else:
        cmd = [FFMPEG, '-y', '-ss', str(start), '-i', src, '-t', str(end-start),
               '-c:a', 'libmp3lame', '-q:a', '4', dst]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print('FFMPEG ERR', r.stderr[-400:]); raise SystemExit(1)

def run(nm, segfile, dry=False):
    bd = find_book_dir(nm)
    if not bd: print('MISS DIR', nm); return
    seg = json.load(open(segfile, encoding='utf-8'))
    spreads = seg['spreads']                 # 旧页号列表(1基)要切
    segs = seg['segs']                       # 新页->音频段
    htmlfile = glob.glob(os.path.join(bd, '*.html'))[0]
    pages_dir = os.path.join(bd, 'pages')
    audio_dir = os.path.join(bd, 'audio')
    files = sorted(glob.glob(pages_dir+'/p*.jpg'), key=pnum)
    n_old = len(files)
    spread_set = set(spreads)
    print('书:', nm, '旧页', n_old, '切页', spreads)

    # 1. 切图 + 记录映射 + 新页 OCR 文本
    newitems = []   # (src旧文件名, half, Image)
    for f in files:
        no = pnum(f)
        if no in spread_set:
            im = Image.open(f).convert('RGB'); w,h=im.size; mid=w//2
            newitems.append((os.path.basename(f),'L',im.crop((0,0,mid,h))))
            newitems.append((os.path.basename(f),'R',im.crop((mid,0,w,h))))
        else:
            newitems.append((os.path.basename(f),'F',Image.open(f).convert('RGB')))
    n_new = len(newitems)
    print('新页数:', n_new)

    # 先在临时目录写新图 + OCR
    tmpdir = os.path.join(pages_dir, '_split_tmp')
    os.makedirs(tmpdir, exist_ok=True)
    new_types=[]; new_texts=[]
    for i,(src,half,im) in enumerate(newitems,1):
        tp = os.path.join(tmpdir, 'p%02d.jpg'%i)
        im.save(tp, quality=92)
        t,x = ocr_page(tp)
        new_types.append(t); new_texts.append(x)
        print('  p%02d <- %s%s [%s] %s' % (i,src[:-4],half,t,x[:60]))
    if dry:
        shutil.rmtree(tmpdir)
        print('DRY RUN 完成，未改动'); return

    # 替换 pages
    for f in files: os.remove(f)
    for i in range(1,n_new+1):
        os.rename(os.path.join(tmpdir,'p%02d.jpg'%i), os.path.join(pages_dir,'p%02d.jpg'%i))
    os.rmdir(tmpdir)

    # 2. 音频重切：整本 audio.mp3 按 segs 切到新页；无朗读页静音
    src = os.path.join(audio_dir,'audio.mp3')
    for f in glob.glob(audio_dir+'/p*.mp3'): os.remove(f)
    segmap = {int(s['page']): s for s in segs}
    for i in range(1,n_new+1):
        s = segmap.get(i)
        if s:
            cut_audio(src, os.path.join(audio_dir,'p%02d.mp3'%i), float(s['start']), float(s['end']))
        else:
            cut_audio(src, os.path.join(audio_dir,'p%02d.mp3'%i), 0, 0)
    print('音频完成: %d 页，有朗读 %d 页' % (n_new, len(segs)))

    # 3. 改 HTML
    html=open(htmlfile,encoding='utf-8').read()
    PAGES='const PAGES=['+', '.join('"pages/p%02d.jpg"'%i for i in range(1,n_new+1))+'];'
    html=re.sub(r'const PAGES=\[[^\]]*\];', PAGES, html)
    segtexts=[]
    for i in range(1,n_new+1):
        g=segmap.get(i)
        segtexts.append(json.dumps(g.get('text','')) if g else json.dumps(''))
    SEG_TEXTS='const SEG_TEXTS=['+', '.join(segtexts)+'];'
    html=re.sub(r'const SEG_TEXTS=\[[^\]]*\];', SEG_TEXTS, html)
    html=re.sub(r'const SILENT_PAGES=new Set\(\[[^\]]*\]\);',
                'const SILENT_PAGES=new Set([%s]);'%','.join(str(i-1) for i in range(1,n_new+1) if i not in segmap), html)
    html=re.sub(r'<span class="chip-t">\d+ 页</span>',
                '<span class="chip-t">%d 页</span>'%n_new, html)
    open(htmlfile,'w',encoding='utf-8').write(html)
    print('HTML 完成')

    # 4. 同步 OCR 数据
    d=json.load(open(OCR_JSON,encoding='utf-8'))
    d[nm]={'pages':n_new,'types':new_types,'texts':new_texts}
    json.dump(d,open(OCR_JSON,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('OCR 数据同步完成')

    return {'name':nm,'old':n_old,'new':n_new,'spreads':spreads,
            'body_start':3,'body_end':(3+2*len(spreads)-1),
            'types':new_types,'texts':new_texts}

if __name__=='__main__':
    nm=sys.argv[1]; segfile=sys.argv[2]
    dry = '--dry' in sys.argv
    r=run(nm,segfile,dry)
    if r and not dry:
        json.dump(r,open(os.path.join(os.path.dirname(OCR_JSON),'split_result_%s.json'%re.sub(r'\W+','_',nm)),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
