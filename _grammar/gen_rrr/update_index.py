# -*- coding: utf-8 -*-
# 路径基于本文件位置推导，换设备/换会话可直接复用；PDF 根目录可用环境变量 PDFROOT 覆盖。
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
GEN = _HERE
DIRKEY = "10 Early 3 非虚构（蓝色）"
PDFDIR = os.path.join(PDFROOT, "10 Early 3 非虚构（蓝色）")
INDEX = os.path.join(BASE, "index.html")
WORK = os.path.join(GEN, "_work")
os.makedirs(WORK, exist_ok=True)
PDFROOT = os.environ.get("PDFROOT", r"D://YoYo//蒙彼利埃小学//英语//红火箭//红火箭原书PDF")

"""把 217-233 互动页加入 index.html 的 RR_DATA（dirs/num2page/num2cover）"""
import re, json, os

INDEX = os.path.join(BASE, "index.html")

# 目录名 -> 文件名
dirs_pdf = {}
for d in os.listdir(PDFDIR):
    p = os.path.join(PDFDIR, d)
    if os.path.isdir(p) and d[:3].isdigit():
        dirs_pdf[int(d[:3])] = d

s = open(INDEX, encoding="utf-8").read()
m = re.search(r"var RR_DATA = (\{.*?\});\s*\n", s, re.S)
raw = m.group(1)
d = json.loads(raw)

nums = list(range(217, 234))
# 1) dirs 列表：加入 17 个文件名（升序去重）
flist = d["dirs"].setdefault(DIRKEY, [])
for n in nums:
    fn = dirs_pdf[n] + ".html"
    if fn not in flist:
        flist.append(fn)
flist.sort(key=lambda x: int(x[:3]))
# 2) num2page / num2cover
for n in nums:
    fn = dirs_pdf[n] + ".html"
    d["num2page"][str(n)] = {"dir": DIRKEY, "file": fn}
    # 封面名：从书名取
    title = d["books"][str(n)]["t"]
    cover = "%d_%s.webp" % (n, re.sub(r"[^\w\s]", "", title).strip().replace(" ", "_"))
    d["num2cover"][str(n)] = cover

new_raw = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
s2 = s[:m.start(1)] + new_raw + s[m.end(1):]
with open(INDEX, "w", encoding="utf-8", newline="") as f:
    f.write(s2)
print("index.html 已更新：dirs", len(d["dirs"][DIRKEY]), "本；新增 num2page/num2cover", len(nums), "本")
print("封面示例:", d["num2cover"]["217"], d["num2cover"]["233"])
