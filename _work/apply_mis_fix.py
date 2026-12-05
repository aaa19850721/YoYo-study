# -*- coding: utf-8 -*-
"""把用户确认的 15 条误译建议写回中文译文列，并清除对应标黄/批注。"""
import re, os
import openpyxl
from openpyxl.styles import PatternFill

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
XLSX = os.path.join(BASE, "红火箭读本正文汇总.xlsx")

# 书号 -> {段号: (旧片段, 新片段)}
FIX = {
 3:{2:("邮政编码","拉链")},
 7:{2:("“挑衅者”","巨魔（山妖）")},
 8:{6:("背面","背部")},
 13:{2:("“gate”（大门）","大门")},
 16:{2:("Builder（建造者）","建造者")},
 22:{6:("“grasshopper”（蚂蚱）","蚂蚱")},
 29:{1:("树皮","狗叫（汪汪）"),
     2:("“quack”（江湖郎中）","嘎嘎叫"),
     3:("“grunt”（咕哝）","咕哝（哼哼声）"),
     4:("“欢呼”","猫头鹰叫（呼呼）"),
     5:("“喵喵叫”","呼噜声")},
 35:{1:("停车","公园")},
 37:{1:("鼠标","老鼠")},
 43:{4:("飞行","苍蝇"),
     8:("“grasshopper”（蚂蚱）","蚂蚱")},
}

wb = openpyxl.load_workbook(XLSX)
ws = wb["正文汇总"]
done = 0
for row in range(2, ws.max_row + 1):
    fn = ws.cell(row, 1).value or ""
    m = re.match(r"(\d+)_", fn)
    if not m:
        continue
    b = int(m.group(1))
    if b not in FIX:
        continue
    cell = ws.cell(row, 5)
    lines = (cell.value or "").split("\n")
    for seg, (old, new) in FIX[b].items():
        hit = 0
        for i, line in enumerate(lines):
            mm = re.match(r"^\s*(\d+)[、.]", line)
            if not mm or int(mm.group(1)) != seg:
                continue
            assert old in line, f"book {b} seg {seg}: 未找到旧片段 {old!r} in {line!r}"
            lines[i] = line.replace(old, new, 1)
            hit += 1
        assert hit == 1, f"book {b} seg {seg}: 命中 {hit} 次，应为 1"
        done += 1
    cell.value = "\n".join(lines)
    cell.fill = PatternFill(fill_type=None)   # 清除标黄
    cell.comment = None                        # 清除批注
    print("已修正", b, fn)

wb.save(XLSX)
print("共修正", done, "条")
