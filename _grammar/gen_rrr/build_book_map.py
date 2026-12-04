# -*- coding: utf-8 -*-
"""生成 288 本书号 -> 目录/文件/封面/数据JSON 映射总表（data/book_map.json）。
彻底告别文件名猜测和封面命名返工。
"""
import os, re, json, openpyxl

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
DATA = os.path.join(_HERE, "data")
PDFROOT = os.environ.get("PDFROOT", r"D:\YoYo\蒙彼利埃小学\英语\红火箭\红火箭原书PDF")
RRR = os.path.join(BASE, "RRR")
COVERS = os.path.join(BASE, "covers")

# xlsx 书名
wb = openpyxl.load_workbook(os.path.join(BASE, "红火箭读本正文汇总.xlsx"), read_only=True, data_only=True)
TITLES = {}
for r in wb["正文汇总"].iter_rows(min_row=2, values_only=True):
    m = re.match(r"^(\d+)_", str(r[0] or ""))
    if m: TITLES[int(m.group(1))] = str(r[1] or "")
wb.close()

# 扫描 PDF 目录 -> 书号到 (级别, 目录名)
loc = {}
for lev in sorted(os.listdir(PDFROOT)):
    lp = os.path.join(PDFROOT, lev)
    if not os.path.isdir(lp): continue
    for d in sorted(os.listdir(lp)):
        m = re.match(r"^(\d+)_", d)
        if not os.path.isdir(os.path.join(lp, d)) or not m: continue
        n = int(m.group(1))
        if 1 <= n <= 288: loc[n] = (lev, d)

def cover_name(n, title):
    return "%d_%s.webp" % (n, re.sub(r"[^\w\s]", "", title).strip().replace(" ", "_"))

def html_name(n, lev, dname):
    """优先与 PDF 目录同名的 HTML；若不存在则取 RRR/<lev> 下以书号开头的实际文件。"""
    if not lev: return ""
    guess = dname + ".html" if dname else ""
    if guess and os.path.exists(os.path.join(RRR, lev, guess)): return guess
    folder = os.path.join(RRR, lev)
    if os.path.isdir(folder):
        cand = [f for f in sorted(os.listdir(folder))
                if f.endswith(".html") and f[:3].isdigit() and int(f[:3]) == n]
        if cand: return cand[0]
    return guess

m = {}
for n in range(1, 289):
    lev, dname = loc.get(n, ("", ""))
    title = TITLES.get(n, "")
    hname = html_name(n, lev, dname)
    m[str(n)] = {
        "title": title,
        "dir": lev,
        "pdf_dir": dname,
        "html": hname,
        "html_path": ("RRR/" + lev + "/" + hname) if hname else "",
        "pages_dir": ("RRR/" + lev + "/pages_%d/" % n) if lev else "",
        "cover": cover_name(n, title),
        "cover_path": "covers/" + cover_name(n, title),
        "data_json": "_grammar/gen_rrr/data/books/%03d.json" % n,
    }

out = os.path.join(DATA, "book_map.json")
json.dump(m, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("book_map.json", len(m), "本 ->", out)
# 校验覆盖
miss = [n for n in range(1,289) if not m[str(n)]["dir"]]
print("缺 PDF 目录的书:", miss)
# 样本
for n in [1, 96, 217, 240, 288]:
    print(n, json.dumps(m[str(n)], ensure_ascii=False)[:200])
