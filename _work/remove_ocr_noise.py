# -*- coding: utf-8 -*-
"""删除 239/270/278 英文正文列中混入的图片 OCR 噪声文字。只改正文列(D)，译文列(E)不动。"""
import openpyxl

XLSX = "红火箭读本正文汇总.xlsx"
wb = openpyxl.load_workbook(XLSX)
ws = wb["正文汇总"]

# 精确整段替换映射：书号 -> {旧段: 新段}
FIX = {
    239: {
        "3、Town clock：1899 1999 SIR WALTER RALEIGH Bells ring on a big clock in town. They ring to tell people the time.":
        "3、Town clock：Bells ring on a big clock in town. They ring to tell people the time.",
    },
    270: {
        "5、Numbers：clock face are wisibie in the dark largewoodenclock dark brown wooden clock wall clock wall clock wallclock STEWART There are patterns in numbers. Look at a clock or a telephone. Can you see a pattern in the numbers? Do you know a counting pattern? 46810.. . wall clock wall cod wallclock ivy clock STEUR walldc wall clock.":
        "5、Numbers：There are patterns in numbers. Look at a clock or a telephone. Can you see a pattern in the numbers? Do you know a counting pattern?",
    },
    278: {
        "3、Flour mixture：First, you need to get the oven very hot TILEB 2172 Put two cups of flour and one teaspoon of baking powder into a big bowl. Add half a teaspoon of salt. 2L- flour mixture.":
        "3、Flour mixture：First, you need to get the oven very hot. Put two cups of flour and one teaspoon of baking powder into a big bowl. Add half a teaspoon of salt.",
        "4、Dough：Mix four tablespoons of oil into half a cup of milk. Put this mixture into the flour mixture. Then mix it with a spoon to make the dough. Use your hands to make it into a ball in the bowl ybnop.":
        "4、Dough：Mix four tablespoons of oil into half a cup of milk. Put this mixture into the flour mixture. Then mix it with a spoon to make the dough. Use your hands to make it into a ball in the bowl.",
    },
}

done = []
for row in range(2, ws.max_row + 1):
    fn = str(ws.cell(row, 1).value or "")
    m = __import__("re").match(r"(\d+)_", fn)
    if not m:
        continue
    b = int(m.group(1))
    if b not in FIX:
        continue
    cell = ws.cell(row, 4)
    en = cell.value or ""
    lines = en.split("\n")
    changed = False
    for i, line in enumerate(lines):
        s = line.strip()
        for old, new in FIX[b].items():
            if s == old:
                lines[i] = new
                changed = True
                done.append((b, i + 1, old[:50]))
    if changed:
        cell.value = "\n".join(lines)

wb.save(XLSX)
print("替换段数:", len(done))
for d in done:
    print("  书%d 第%d段: %s..." % d)
