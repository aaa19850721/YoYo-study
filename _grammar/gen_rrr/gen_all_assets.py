# -*- coding: utf-8 -*-
"""全 288 本：PDF 去文字 jpg -> RRR/pages_XXX/pNN.webp + covers/{书号}_{标题}.webp。
幂等：已存在且尺寸正确的跳过。可用环境变量 PDFROOT 覆盖 PDF 根目录。
"""
import os, re, sys, openpyxl
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
PDFROOT = os.environ.get("PDFROOT", r"D:\YoYo\蒙彼利埃小学\英语\红火箭\红火箭原书PDF")
RRR = os.path.join(BASE, "RRR")
COVERS = os.path.join(BASE, "covers")
os.makedirs(COVERS, exist_ok=True)

# 书名（xlsx）
wb = openpyxl.load_workbook(os.path.join(BASE, "红火箭读本正文汇总.xlsx"), read_only=True, data_only=True)
BOOKS = {}
for r in wb["正文汇总"].iter_rows(min_row=2, values_only=True):
    m = re.match(r"^(\d+)_", str(r[0] or ""))
    if m: BOOKS[int(m.group(1))] = str(r[1] or "")
wb.close()

# 扫描全部 PDF 子目录 -> (书号, 级别目录, 子目录名)
JOBS = {}
for lev in sorted(os.listdir(PDFROOT)):
    lp = os.path.join(PDFROOT, lev)
    if not os.path.isdir(lp): continue
    for d in sorted(os.listdir(lp)):
        dp = os.path.join(lp, d)
        m = re.match(r"^(\d+)_", d)
        if not os.path.isdir(dp) or not m: continue
        n = int(m.group(1))
        if 1 <= n <= 288: JOBS[n] = (lev, d, dp)

print("PDF 子目录书数:", len(JOBS), "缺号:", [n for n in range(1,289) if n not in JOBS][:20], flush=True)

def to_webp(src, dst, size=(750,1000)):
    if os.path.exists(dst):
        try:
            im = Image.open(dst)
            if im.size == size: return "skip"
        except Exception: pass
    im = Image.open(src).convert("RGB")
    im.thumbnail(size, Image.LANCZOS)
    # 不足则补白边到目标尺寸（保持比例，不拉伸）
    if im.size != size:
        canvas = Image.new("RGB", size, (255,255,255))
        canvas.paste(im, ((size[0]-im.width)//2, (size[1]-im.height)//2))
        im = canvas
    tmp = dst + ".tmp"
    im.save(tmp, "WEBP", quality=82, method=5)
    os.replace(tmp, dst)
    return "new"

def build_book(n):
    lev, dname, dp = JOBS[n]
    outdir = os.path.join(RRR, lev, "pages_%d" % n)
    os.makedirs(outdir, exist_ok=True)
    made = 0
    # 正文页 p02..p16 -> p01..p15
    for k in range(2, 17):
        src = os.path.join(dp, "%s_p%02d.jpg" % (dname, k))
        dst = os.path.join(outdir, "p%02d.webp" % (k-1))
        if not os.path.exists(src): continue
        if to_webp(src, dst) == "new": made += 1
    # 封面
    title = BOOKS.get(n, "")
    cover_name = "%d_%s.webp" % (n, re.sub(r"[^\w\s]", "", title).strip().replace(" ", "_"))
    csrc = os.path.join(dp, dname + "_cover.jpg")
    cdst = os.path.join(COVERS, cover_name)
    if os.path.exists(csrc):
        to_webp(csrc, cdst, (750,1000))
    return n, made, cover_name

done = 0
newpages = 0
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(build_book, n): n for n in sorted(JOBS)}
    for f in as_completed(futs):
        n = futs[f]
        try:
            nn, made, cover = f.result()
            newpages += made
            done += 1
            if done % 50 == 0: print("进度 %d/%d  新页图 %d" % (done, len(JOBS), newpages), flush=True)
        except Exception as e:
            print("ERROR book", n, str(e)[:100], flush=True)
print("完成：%d 本，新增页图 %d 张" % (done, newpages), flush=True)

# 校验：每本 15 张
bad = []
for n in sorted(JOBS):
    lev, dname, dp = JOBS[n]
    outdir = os.path.join(RRR, lev, "pages_%d" % n)
    cnt = len([f for f in os.listdir(outdir) if f.endswith(".webp")]) if os.path.isdir(outdir) else 0
    if cnt != 15: bad.append((n, cnt))
print("页图不足15张的书:", bad[:30], "共", len(bad), flush=True)
