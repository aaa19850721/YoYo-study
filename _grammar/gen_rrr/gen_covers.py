# -*- coding: utf-8 -*-
# 路径基于本文件位置推导，换设备/换会话可直接复用；PDF 根目录可用环境变量 PDFROOT 覆盖。
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
GEN = _HERE
WORK = os.path.join(GEN, "_work")
os.makedirs(WORK, exist_ok=True)
PDFROOT = os.environ.get("PDFROOT", r"D://YoYo//蒙彼利埃小学//英语//红火箭//红火箭原书PDF")

"""从 PDF 目录 cover.jpg 生成 covers/{num}_{Title}.webp"""
import re, json
from PIL import Image


dirs = {}
for d in os.listdir(PDFDIR):
    p = os.path.join(PDFDIR, d)
    if os.path.isdir(p) and d[:3].isdigit():
        dirs[int(d[:3])] = d

for n in range(217, 234):
    d = dirs[n]
    src = os.path.join(PDFDIR, d, d + "_cover.jpg")
    if not os.path.exists(src):
        print("MISSING", src); continue
    # 标题：从目录名取 "217_Early 3_25_Animal Sizes" -> Animal Sizes（跳过级别内序号）
    title = d.split("_", 3)[3]
    title = re.sub(r'[^\w\s]', '', title).strip().replace(" ", "_")
    out = os.path.join(COVERS, "%d_%s.webp" % (n, title))
    im = Image.open(src).convert("RGB")
    im.thumbnail((400, 560), Image.LANCZOS)
    im.save(out, "WEBP", quality=82, method=6)
    print(n, os.path.basename(out))

PDFDIR = os.path.join(PDFROOT, "10 Early 3 非虚构（蓝色）")
COVERS = os.path.join(BASE, "covers")
