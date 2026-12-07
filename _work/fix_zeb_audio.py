# -*- coding: utf-8 -*-
from split_engine2 import align, parse_transcript, cut_audio
from spread_common import find_book_dir, OCR_JSON
import json, glob, os, re

nm="08 Zeb's Web"
bd=find_book_dir(nm)
d=json.load(open(OCR_JSON,encoding='utf-8'))
v=d[nm]
items=parse_transcript(open('transcript_zeb.txt',encoding='utf-8').read())
segs=align(v['types'],v['texts'],items)
print('对齐页:',sorted(segs))
audio_dir=os.path.join(bd,'audio')
src=os.path.join(audio_dir,'audio.mp3')
for f in glob.glob(audio_dir+'/p*.mp3'): os.remove(f)
n=v['pages']
for i in range(1,n+1):
    s=segs.get(i)
    cut_audio(src,os.path.join(audio_dir,'p%02d.mp3'%i),s[0],s[1]) if s else cut_audio(src,os.path.join(audio_dir,'p%02d.mp3'%i),0,0)
print('Zeb音频完成',n,'页')
