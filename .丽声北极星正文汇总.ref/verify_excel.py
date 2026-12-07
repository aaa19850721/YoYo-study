import json, os, re
import openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wb = openpyxl.load_workbook(os.path.join(ROOT, '丽声北极星自然拼读正文汇总.xlsx'))
ws = wb.active
d = json.load(open(os.path.join(ROOT, '_w_summary_final.json'), encoding='utf-8'))
by_eng = {r['eng']: r for r in d}

def clean(s):
    return re.sub(r'^\d+\.\s*', '', s).strip()

bad = []
for row in range(2, ws.max_row+1):
    fname = ws.cell(row,2).value
    eng = fname[:-5] if fname and fname.endswith('.html') else fname
    body = ws.cell(row,6).value or ''
    sents = [clean(x) for x in body.split('\n') if x.strip()]
    r = by_eng.get(eng)
    if not r:
        bad.append((eng,'NO JSON')); continue
    if sents != r['body']:
        bad.append((eng, f"excel={len(sents)} json={len(r['body'])}"))
print('rows', ws.max_row-1, 'mismatch', len(bad))
for b in bad[:20]: print(b)
