# -*- coding: utf-8 -*-
"""从 _w_summary_rows.json 生成《丽声北极星自然拼读正文汇总.xlsx》。"""
import json, os
try:
    import openpyxl
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "openpyxl>=3.1.0"])
    import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE = 'D:/YoYo/YoYo-study/YoYo-study'
OUT = BASE + '/丽声北极星自然拼读正文汇总.xlsx'
rows = json.load(open(BASE+'/_w_summary_final.json', encoding='utf-8'))

def xl_color(css_hex: str) -> str:
    value = css_hex.removeprefix('#').upper()
    if len(value) != 6:
        raise ValueError(f"Expected #RRGGBB, got: {css_hex}")
    return 'FF' + value

XL_HEAD   = xl_color('#4472C4')   # 商务蓝表头
XL_HEAD_F = xl_color('#FFFFFF')
XL_ALT    = xl_color('#F2F5FB')   # 交替浅底
XL_BORDER = xl_color('#BFBFBF')

wb = openpyxl.Workbook()
wb.properties.title = '丽声北极星自然拼读正文汇总'
ws = wb.active
ws.title = '正文汇总'

headers = ['级别', '文件名', '绘本名称', 'key words', 'Sight words', '正文']
thin = Side(style='thin', color=XL_BORDER)
border = Border(left=thin, right=thin, top=thin, bottom=thin)

# 表头（第1行）
for c, name in enumerate(headers, 1):
    cell = ws.cell(row=1, column=c, value=name)
    cell.font = Font(bold=True, color=XL_HEAD_F, size=11)
    cell.fill = PatternFill('solid', fgColor=XL_HEAD)
    cell.alignment = Alignment(horizontal='center', vertical='center')
    cell.border = border

# 数据区（第2行起）
for i, r in enumerate(rows):
    rr = 2 + i
    body_text = '\n'.join(f'{i+1}. {s}' for i, s in enumerate(r['body']))  # 每句一行，带序号
    values = [
        r['level'],
        r['pdf'],                              # 现为 HTML 文件名
        r['eng'],
        ', '.join(r['keys']),
        ', '.join(r['sights']),
        body_text,
    ]
    for c, val in enumerate(values, 1):
        cell = ws.cell(row=rr, column=c, value=val)
        cell.border = border
        cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
        if i % 2 == 1:
            cell.fill = PatternFill('solid', fgColor=XL_ALT)
    # 级别列居中加粗
    ws.cell(row=rr, column=1).alignment = Alignment(horizontal='center', vertical='top')
    ws.cell(row=rr, column=1).font = Font(bold=True)

# 列宽
widths = [10, 30, 26, 34, 22, 90]
for c, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(c)].width = w

# 冻结表头 + 筛选
ws.freeze_panes = 'A2'
ws.auto_filter.ref = f'A1:F{1+len(rows)}'

wb.save(OUT)
print('saved', OUT, 'rows', len(rows))
