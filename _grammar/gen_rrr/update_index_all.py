# -*- coding: utf-8 -*-
"""按 book_map.json 把已生成 HTML 的书加入 index.html 的 RR_DATA（dirs/num2page/num2cover）。
幂等：只补不存在或路径不对的。可通过环境变量 BOOKS 指定书号范围（如 BOOKS=1-288）。
"""
import os, re, json

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
INDEX = os.path.join(BASE, "index.html")
DATA = os.path.join(_HERE, "data")
BOOK_MAP = json.load(open(os.path.join(DATA, "book_map.json"), encoding="utf-8"))

rng = os.environ.get("BOOKS", "")
if "-" in rng:
    a, b = rng.split("-", 1); lo, hi = int(a), int(b)
else:
    lo, hi = 1, 288

s = open(INDEX, encoding="utf-8").read()
m = re.search(r"var RR_DATA = (\{[\s\S]*?\});\s*\n", s)
d = json.loads(m.group(1))
added = []
for n in range(lo, hi+1):
    bp = BOOK_MAP[str(n)]
    html_path = bp["html_path"]
    if not html_path or not os.path.exists(os.path.join(BASE, html_path.replace("/", os.sep))):
        continue  # HTML 还没生成
    dirkey = bp["dir"]
    flist = d["dirs"].setdefault(dirkey, [])
    if bp["html"] not in flist: flist.append(bp["html"])
    d["num2page"][str(n)] = {"dir": dirkey, "file": bp["html"]}
    d["num2cover"][str(n)] = bp["cover"]
    added.append(n)
# dirs 按书号升序
for k in d["dirs"]:
    d["dirs"][k] = sorted(set(d["dirs"][k]), key=lambda x:int(x[:3]) if x[:3].isdigit() else 999)

new_raw = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
s2 = s[:m.start(1)] + new_raw + s[m.end(1):]
with open(INDEX, "w", encoding="utf-8", newline="") as f: f.write(s2)
print("index.html 已更新：本次关联", len(added), "本（%s~%s）" % (added[0] if added else '-', added[-1] if added else '-'))
print("dirs 各目录本数:", {k:len(v) for k,v in d["dirs"].items() if v})
