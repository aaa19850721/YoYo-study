# -*- coding: utf-8 -*-
"""生成所有绘本 p01 封面缩略拼图，标注书名与尺寸，便于视觉核对跨页。"""
import glob, os
from PIL import Image, ImageDraw
from PIL import ImageFont

ROOT = r'D:\YoYo\YoYo-study\YoYo-study\Polaris\Polaris_Phonics'
OUTDIR = r'D:\YoYo\YoYo-study\YoYo-study\_work'
books = []
for h in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
    d = os.path.dirname(h)
    p = os.path.join(d, 'pages', 'p01.jpg')
    if os.path.exists(p):
        im = Image.open(p)
        books.append((os.path.basename(d), p, im.size))

# 每页 12 本，4 列 x 3 行
COLS, ROWS = 3, 4
per = COLS * ROWS
CW, CH = 360, 250
for pg in range((len(books)+per-1)//per):
    chunk = books[pg*per:(pg+1)*per]
    sheet = Image.new('RGB', (COLS*CW, ROWS*CH), 'white')
    dr = ImageDraw.Draw(sheet)
    for i,(nm,p,size) in enumerate(chunk):
        x,y = (i%COLS)*CW, (i//COLS)*CH
        im=Image.open(p).convert('RGB'); im.thumbnail((CW-16,CH-46))
        sheet.paste(im,(x+8,y+34))
        dr.text((x+8,y+4),'%s %dx%d r=%.2f'%(nm[:30],size[0],size[1],size[0]/size[1]),fill='black')
    out=os.path.join(OUTDIR,'covers_%02d.png'%pg)
    sheet.save(out)
    print(out, len(chunk))
