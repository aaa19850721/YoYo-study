# -*- coding: utf-8 -*-
"""图片/音频已切好后，单独补做 HTML + OCR 数据同步。
用法: python patch_after_split.py "01 Pad, Pad, Pad!" seg_pad.json
"""
import os, re, json, sys, glob
from spread_common import OCR_JSON, find_book_dir

def patch(nm, segfile, ocr_types=None, ocr_texts=None):
    bd=find_book_dir(nm)
    seg=json.load(open(segfile,encoding='utf-8'))
    segs=seg['segs']; segmap={int(s['page']):s for s in segs}
    pages=sorted(glob.glob(os.path.join(bd,'pages','p*.jpg')))
    n=len(pages)
    htmlfile=glob.glob(os.path.join(bd,'*.html'))[0]
    html=open(htmlfile,encoding='utf-8').read()
    PAGES='const PAGES=['+', '.join('"pages/p%02d.jpg"'%i for i in range(1,n+1))+'];'
    html=re.sub(r'const PAGES=\[[^\]]*\];', PAGES, html)
    segtexts=[]
    for i in range(1,n+1):
        g=segmap.get(i)
        segtexts.append(json.dumps(g.get('text','')) if g else json.dumps(''))
    SEG='const SEG_TEXTS=['+', '.join(segtexts)+'];'
    html=re.sub(r'const SEG_TEXTS=\[[^\]]*\];', SEG, html)
    silent=[i-1 for i in range(1,n+1) if i not in segmap]
    html=re.sub(r'const SILENT_PAGES=new Set\(\[[^\]]*\]\);',
                'const SILENT_PAGES=new Set([%s]);'%','.join(map(str,silent)), html)
    html=re.sub(r'<span class="chip-t">\d+ 页</span>',
                '<span class="chip-t">%d 页</span>'%n, html)
    open(htmlfile,'w',encoding='utf-8').write(html)
    print('HTML OK',n,'页 silent',silent)

    if ocr_types and ocr_texts:
        d=json.load(open(OCR_JSON,encoding='utf-8'))
        d[nm]={'pages':n,'types':ocr_types,'texts':ocr_texts}
        json.dump(d,open(OCR_JSON,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
        print('OCR OK',len(ocr_types))

if __name__=='__main__':
    import ast
    nm=sys.argv[1]; sf=sys.argv[2]
    types=ast.literal_eval(sys.argv[3]) if len(sys.argv)>3 else None
    texts=ast.literal_eval(sys.argv[4]) if len(sys.argv)>4 else None
    patch(nm,sf,types,texts)
