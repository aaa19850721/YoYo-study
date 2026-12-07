# -*- coding: utf-8 -*-
"""Pad, Pad, Pad! 样本：切图 + 整本音频重切 + 改 HTML + 同步 OCR 数据。"""
import os, re, json, shutil, subprocess
import imageio_ffmpeg
from spread_common import find_book_dir, pnum, OCR_JSON, WORK

NM = '01 Pad, Pad, Pad!'
BD = find_book_dir(NM)
HTML = os.path.join(BD, 'Pad, Pad, Pad!.html')
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

# 正文单页 -> 整本音频句子时间戳（秒，取自 AudioTranscribe 全文转写）
# 10 个正文单页对应书页 3-12
SEGS = [
    (97.00, 98.60, 'Dad in a cap.'),          # 书页3
    (101.20, 102.90, 'A bat in hand.'),       # 书页4
    (105.55, 106.80, 'Go on, Dad!'),          # 书页4(气泡，合并进上页音频另给)
    (109.10, 111.10, 'Pad, Pad, Pad.'),       # 书页5
    (113.35, 114.60, 'Hit it, Dad!'),         # 书页6
    (117.15, 118.90, 'Go and get it, Dad!'),  # 书页7
    (121.38, 123.20, 'Pad, Pad, Pad.'),       # 书页8
    (125.80, 127.55, 'Can Dad get the ball?'),# 书页9
    (129.95, 131.90, 'Pad, Pad, Pad.'),       # 书页10
    (134.15, 135.70, 'A pan in hand.'),       # 书页11
    (138.45, 140.20, 'Run, Dad! Run!'),       # 书页12
]
# 注意：书页4 有两句（A bat in hand / Go on Dad），合并为一段给书页4
# 重新组织为 10 段，按单页顺序
PAGE_SEGS = [
    (97.00, 98.60, 'Dad in a cap.'),
    (101.20, 106.80, 'A bat in hand. Go on, Dad!'),
    (109.10, 111.10, 'Pad, Pad, Pad.'),
    (113.35, 114.60, 'Hit it, Dad!'),
    (117.15, 118.90, 'Go and get it, Dad!'),
    (121.38, 123.20, 'Pad, Pad, Pad.'),
    (125.80, 127.55, 'Can Dad get the ball?'),
    (129.95, 131.90, 'Pad, Pad, Pad.'),
    (134.15, 135.70, 'A pan in hand.'),
    (138.45, 140.20, 'Run, Dad! Run!'),
]

def cut_audio(src, dst, start, end):
    cmd = [FFMPEG, '-y', '-ss', str(start), '-i', src, '-t', str(end-start),
           '-c:a', 'libmp3lame', '-q:a', '4', dst]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print('FFMPEG ERR', r.stderr[-300:]); raise SystemExit(1)

def main():
    pages_dir = os.path.join(BD, 'pages')
    files = sorted([f for f in __import__('glob').glob(pages_dir+'/p*.jpg')], key=pnum)
    # 1. 切图：p03-p07 中线切开
    new = []
    for f in files:
        no = pnum(f)
        if 3 <= no <= 7:
            im = __import__('PIL.Image', fromlist=['Image']).open(f).convert('RGB')
            w,h = im.size; mid=w//2
            new.append(im.crop((0,0,mid,h))); new.append(im.crop((mid,0,w,h)))
        else:
            new.append(__import__('PIL.Image', fromlist=['Image']).open(f).convert('RGB'))
    # 写临时后替换
    tmp=[]
    for i,im in enumerate(new,1):
        t=os.path.join(pages_dir,'_n%02d.jpg'%i); im.save(t,quality=92); tmp.append(t)
    for f in files: os.remove(f)
    for i,t in enumerate(tmp,1): os.rename(t, os.path.join(pages_dir,'p%02d.jpg'%i))
    print('图片拆分完成:', len(files),'->',len(new))

    # 2. 音频：新页 p03-p12 用整本重切，p01/p02/p13 静音占位
    audio_dir=os.path.join(BD,'audio')
    src=os.path.join(audio_dir,'audio.mp3')
    # 清理旧 pNN.mp3
    import glob as g
    for f in g.glob(audio_dir+'/p*.mp3'): os.remove(f)
    def silence(dst): cut_audio(src,dst,0,0.4)  # 极短静音
    silence(os.path.join(audio_dir,'p01.mp3'))
    silence(os.path.join(audio_dir,'p02.mp3'))
    for k,(s,e,txt) in enumerate(PAGE_SEGS):
        cut_audio(src, os.path.join(audio_dir,'p%02d.mp3'%(k+3)), s, e)
    silence(os.path.join(audio_dir,'p13.mp3'))
    print('音频重切完成: 10 正文页 + 3 静音页')

    # 3. 改 HTML
    html=open(HTML,encoding='utf-8').read()
    PAGES='const PAGES=['+', '.join('"pages/p%02d.jpg"'%i for i in range(1,14))+'];'
    html=re.sub(r'const PAGES=\[[^\]]*\];', PAGES, html)
    SEG="const SEG_TEXTS=["+', '.join(json.dumps('') for _ in range(13))+'];'
    html=re.sub(r'const SEG_TEXTS=\[[^\]]*\];', SEG, html)
    html=html.replace('const SILENT_PAGES=new Set([0, 7]);','const SILENT_PAGES=new Set([0, 1, 12]);')
    html=html.replace('<span class="chip-t">8 页</span>','<span class="chip-t">13 页</span>')
    open(HTML,'w',encoding='utf-8').write(html)
    print('HTML 更新完成')

    # 4. 同步 OCR 数据：types/texts 展开为新 13 页
    d=json.load(open(OCR_JSON,encoding='utf-8'))
    v=d[NM]
    # 新页: 1->旧1, 2->旧2, 3..12<-旧3..7 各拆2, 13->旧8(无)
    # 文本用对应旧页文本(L/R 同), type 用 body, 封面/词汇/review 保持
    ntypes=[v['types'][0], v['types'][1]]
    ntexts=[v['texts'][0], v['texts'][1]]
    # 旧3-7 body 拆成两半，文本粗略按句子前半/后半分（供后续复用，页类型均为 body）
    for idx in range(2,7):
        ntypes += ['body','body']
        t=v['texts'][idx]
        ntexts += [t, '']
    ntypes.append('review'); ntexts.append(v['texts'][7] if len(v['texts'])>7 else '')
    v['pages']=13; v['types']=ntypes[:13]; v['texts']=ntexts[:13]
    json.dump(d,open(OCR_JSON,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('OCR 数据同步完成:', len(v['types']),'页')

if __name__=='__main__': main()
