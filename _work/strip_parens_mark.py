# -*- coding: utf-8 -*-
"""1) 去掉中文译文列里所有「纯英文括号」；2) 误译所在单元格标黄+批注（不改文字）。"""
import re, json, os
import openpyxl
from openpyxl.styles import PatternFill
from openpyxl.comments import Comment

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
XLSX = os.path.join(BASE, "红火箭读本正文汇总.xlsx")
OUT_JSON = os.path.join(BASE, "_work", "mis_translations.json")

# 人工逐句审计确认的误译：书号 -> [(段号, 英文原文, 当前译文关键词, 建议译文, 原因)]
MIS = {
 3:[(2,"Z is for zip.","邮政编码","拉链","Getting Ready 是穿衣主题，zip=拉链，不是 zip code 邮政编码")],
 7:[(2,"T is for troll.","挑衅者","巨魔（山妖）","《三只山羊格鲁夫》故事里的怪物 troll")],
 8:[(6,"B is for back.","背面","背部","X-Rays 是身体部位主题，back=背部")],
 13:[(2,"G is for gate.","gate（大门）","大门","gate 未译成中文，直接留在译文里")],
 16:[(2,"B is for builder.","Builder（建造者）","建造者","builder 未译成中文")],
 22:[(6,"G is for grasshopper.","grasshopper（蚂蚱）","蚂蚱","grasshopper 未译成中文")],
 29:[(1,"B is for bark.","树皮","狗叫（汪汪）","Noisy Animals 是动物叫声主题，bark=狗吠，不是树皮"),
     (2,"Q is for quack.","quack（江湖郎中）","嘎嘎叫","quack=鸭子叫声，机器翻译取了「江湖郎中」这个错义"),
     (3,"G is for grunt.","grunt（咕哝）","咕哝（哼哼声）","grunt 未译成中文"),
     (4,"H is for hoot.","欢呼（hoot）","猫头鹰叫（呼呼）","hoot=猫头鹰叫声，不是欢呼"),
     (5,"P is for purr.","喵喵叫","呼噜声","purr=猫的呼噜声；喵喵叫是 meow")],
 35:[(1,"P is for park.","停车","公园","Fun at the Park 主题，park=公园，不是停车")],
 37:[(1,"M is for mouse.","鼠标","老鼠","Looking at Bugs 是昆虫主题，mouse=老鼠")],
 43:[(4,"F is for fly.","飞行","苍蝇","Look After Pets 主题，fly=苍蝇（昆虫）"),
     (8,"G is for grasshopper.","grasshopper（蚂蚱）","蚂蚱","grasshopper 未译成中文")],
}

def strip_en_parens(text):
    """删除括号内只含英文字母/空格/连字符的括号；含中文的括号保留。"""
    def repl(m):
        inner = m.group(1)
        if not re.search(r"[A-Za-z]", inner):   # 无英文 -> 保留
            return m.group(0)
        if re.search(r"[\u4e00-\u9fff]", inner):# 含中文 -> 保留
            return m.group(0)
        return ""
    text = re.sub(r"（([^（）]*)）", repl, text)
    text = re.sub(r"\(([^()]*)\)", repl, text)
    return text

YELLOW = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

wb = openpyxl.load_workbook(XLSX)
ws = wb["正文汇总"]
removed = 0
marked_rows = []
for row in range(2, ws.max_row + 1):
    fn = ws.cell(row, 1).value or ""
    m = re.match(r"(\d+)_", fn)
    if not m:
        continue
    bookno = int(m.group(1))
    cell = ws.cell(row, 5)  # 中文译文列
    old = cell.value or ""
    new = strip_en_parens(old)
    if new != old:
        removed += old.count("（") - new.count("（")
        cell.value = new
    if bookno in MIS:
        items = MIS[bookno]
        note = "【误译待确认】\n" + "\n".join(
            f"第{s[0]}段 {s[1]}\n现译：{s[2]}  →  建议：{s[3]}\n原因：{s[4]}"
            for s in items
        )
        cell.fill = YELLOW
        cell.comment = Comment(note, "译文审阅")
        marked_rows.append((row, bookno, fn, len(items)))

wb.save(XLSX)

# 导出误译清单 JSON 供审阅表使用
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump({"mis": MIS, "marked_rows": marked_rows}, f, ensure_ascii=False, indent=2)

print("已删除纯英文括号数量:", removed)
print("标黄书籍数:", len(marked_rows))
for r in marked_rows:
    print("  row", r[0], "book", r[1], r[2], "误译", r[3], "条")
