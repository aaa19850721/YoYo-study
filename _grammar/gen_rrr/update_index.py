# -*- coding: utf-8 -*-
"""把238/239/240三张卡片加到index.html的「今天读哪一本？」bookGrid开头(倒序)。
封面用各书PDF渲染的第一张图。幂等: 已存在则跳过。
"""
import json, os, re

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
GEN = os.path.join(BASE, "_grammar", "gen_rrr")
INDEX = os.path.join(BASE, "index.html")

CARDS = [
 (240, "240_Early%203_48_Water%20from%20Rain.html", "Water from Rain"),
 (239, "239_Early%203_47_Ringing%20Bells.html", "Ringing Bells"),
 (238, "238_Early%203_46_Look%20in%20the%20Mirror.html", "Look in the Mirror"),
]

with open(INDEX, "r", encoding="utf-8") as f:
    s = f.read()

new_cards = []
for num, href, title in CARDS:
    if title in s and ("RRR/" + href) in s:
        print("跳过(已存在)", title)
        continue
    d = json.load(open(os.path.join(GEN, "new_%d.json" % num), encoding="utf-8"))
    imgs = json.loads(d["PAGE_IMGS"])
    cover = imgs[0]
    card = ('<a class="card" href="RRR/' + href + '" aria-label="打开 ' + title + '">'
            '<img src="' + cover + '" alt="' + title + ' 封面">'
            '<span class="card-tag">开始阅读 →</span></a>')
    new_cards.append(card)
    print("准备卡片", title, "封面", len(cover), "chars")

if new_cards:
    # 插到 bookGrid 内第一张卡片(237)之前
    anchor = '<div class="book-grid" id="bookGrid">'
    idx = s.find(anchor)
    if idx < 0:
        raise SystemExit("bookGrid 未找到")
    insert_at = idx + len(anchor)
    # 保留原换行缩进
    s = s[:insert_at] + "\n        " + "\n        ".join(new_cards) + s[insert_at:]

with open(INDEX, "w", encoding="utf-8", newline="\r\n") as f:
    f.write(s)
print("index.html 已更新, 新增", len(new_cards), "张卡片")

# 校验卡片数
print("bookGrid内card数:", s[s.find(anchor):s.find("</div>", s.find(anchor))].count('class="card"'))
