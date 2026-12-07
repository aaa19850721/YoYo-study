# -*- coding: utf-8 -*-
"""生成丽声北极星分级阅读正文汇总.xlsx (13列)。"""
import json, os, re, openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(__file__)
GIT = r"D:\YoYo\YoYo-study\YoYo-study"
OUT = os.path.join(GIT, '丽声北极星分级阅读正文汇总.xlsx')

rows = json.load(open(os.path.join(BASE, 'extracted.json'), encoding='utf-8'))
body = json.load(open(os.path.join(BASE, 'graded_body.json'), encoding='utf-8'))
rng = json.load(open(os.path.join(BASE, 'body_range.json'), encoding='utf-8'))

# 拼写差异别名(书目表正确拼写 -> 资料目录拼写)
ALIAS = {'The Angry Dragon': 'The Angry Dargon'}

# 书名匹配: extracted en -> graded_body key (模糊)
def match_book(en):
    en = ALIAS.get(en, en)
    e = re.sub(r'[^a-z0-9]', '', en.lower())
    best, score = None, 0
    for k in body:
        kk = re.sub(r'[^a-z0-9]', '', k.lower())
        # 去前导序号
        kk2 = re.sub(r'^\d+', '', kk)
        if e == kk2 or e == kk:
            return k
        if e and (e in kk2 or kk2 in e):
            s = min(len(e), len(kk2))
            if s > score: best, score = k, s
    return best

wb = openpyxl.Workbook()
ws = wb.active
ws.title = '分级阅读正文汇总'
headers = ['级别', '册别', '序号', '英文书名', '中文书名', '课标主题', '阅读量',
           '德育主题', 'Key words', 'Sentence structure', '正文页码', '音频文件路径', '正文']
ws.append(headers)

missing_body = []
for r in rows:
    bk = match_book(r['en'])
    bdata = body.get(bk, []) if bk else []
    # 正文: 每页句子加连续序号
    sents = []
    for pg in bdata:
        for s in pg['sents']:
            sents.append(s)
    body_text = '\n'.join(f'{i+1}. {s}' for i, s in enumerate(sents))
    if not sents:
        missing_body.append(r['en'])

    # 正文页码: 正文起止图序号(印刷页=图序号 for 逐页; 一级跨页按图序号)
    rk = bk  # body_range 用同名 key
    if rk and rk in rng:
        rs = rng[rk]
        start, end = rs['body_start'], rs['body_end']
        page_range = f'第{start}–{end}页' if start != end else f'第{start}页'
    else:
        page_range = ''

    # 音频路径: 转相对 git? 用户要"音频文件路径" - 用原始资料相对路径
    audio = r['audio_path']

    ws.append([r['level'], r['part'], r['num'], r['en'], r['cn'], r['theme'],
               r['reading'], r['moral'], r['keywords'], r['sentence'],
               page_range, audio, body_text])

# 样式
header_fill = PatternFill('solid', fgColor='4472C4')
header_font = Font(bold=True, color='FFFFFF', size=11)
thin = Side(style='thin', color='D9D9D9')
border = Border(left=thin, right=thin, top=thin, bottom=thin)
for c in range(1, len(headers) + 1):
    cell = ws.cell(1, c)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = border

widths = [9, 12, 7, 26, 18, 12, 9, 12, 42, 30, 12, 46, 70]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w

for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
    for cell in row:
        cell.alignment = Alignment(vertical='top', wrap_text=True)
        cell.border = border
    ws.row_dimensions[row[0].row].height = 90

ws.freeze_panes = 'A2'
ws.auto_filter.ref = f'A1:{get_column_letter(len(headers))}{ws.max_row}'

wb.save(OUT)
print('saved', OUT)
print('rows', ws.max_row - 1, 'cols', ws.max_column)
print('missing body', len(missing_body), missing_body[:10])
# 统计正文
nb = sum(1 for r in rows if match_book(r['en']) and body.get(match_book(r['en'])))
print('books with body', nb)
