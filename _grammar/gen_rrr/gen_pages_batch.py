# -*- coding: utf-8 -*-
# 路径基于本文件位置推导，换设备/换会话可直接复用；PDF 根目录可用环境变量 PDFROOT 覆盖。
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
GEN = _HERE
WORK = os.path.join(GEN, "_work")
os.makedirs(WORK, exist_ok=True)
PDFROOT = os.environ.get("PDFROOT", r"D://YoYo//蒙彼利埃小学//英语//红火箭//红火箭原书PDF")

"""把 217-233 的去文字 jpg(p02~p16) 转成 pages_XXX/p01~p15.webp (750x1000)"""
import os, sys
from PIL import Image


# 建立书号->目录名
dirs = {}
for d in os.listdir(PDFDIR):
    p = os.path.join(PDFDIR, d)
    if os.path.isdir(p) and d[:3].isdigit():
        dirs[int(d[:3])] = d

for n in range(217, 234):
    if n not in dirs:
        print("MISSING dir", n); continue
    srcdir = os.path.join(PDFDIR, dirs[n])
    prefix = dirs[n]
    outdir = os.path.join(RRR, "pages_%d" % n)
    os.makedirs(outdir, exist_ok=True)
    cnt = 0
    for k in range(2, 17):
        src = os.path.join(srcdir, "%s_p%02d.jpg" % (prefix, k))
        if not os.path.exists(src):
            print("  MISSING", src); continue
        im = Image.open(src).convert("RGB")
        im.thumbnail((750, 1000), Image.LANCZOS)
        dst = os.path.join(outdir, "p%02d.webp" % (k - 1))
        im.save(dst, "WEBP", quality=82, method=6)
        cnt += 1
    print(n, dirs[n], "->", cnt, "pages")

PDFDIR = os.path.join(PDFROOT, "10 Early 3 非虚构（蓝色）")
RRR = os.path.join(BASE, "RRR", "10 Early 3 非虚构（蓝色）")
