# -*- coding: utf-8 -*-
"""288 本正文逐句翻译。翻译结果存独立 JSON（断点），最后一次性写回 xlsx。
避免高频重写 xlsx 导致文件读写冲突。"""
import os, re, json, time, urllib.request, urllib.parse, openpyxl
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
XLSX = os.path.join(BASE, "红火箭读本正文汇总.xlsx")
WORK = r"C:\Users\YoYo\WorkBuddy\2026-11-16-20-34-04\work"
CACHE_PATH = os.path.join(WORK, "trans_cache.json")
SAVED_PATH = os.path.join(WORK, "translations_saved.json")  # {行号: 译文} 断点
TRANS_CACHE = json.load(open(CACHE_PATH, encoding="utf-8")) if os.path.exists(CACHE_PATH) else {}
SAVED = json.load(open(SAVED_PATH, encoding="utf-8")) if os.path.exists(SAVED_PATH) else {}

def save_cache():
    with open(CACHE_PATH, "w", encoding="utf-8") as f: json.dump(TRANS_CACHE, f, ensure_ascii=False)
def save_progress():
    with open(SAVED_PATH, "w", encoding="utf-8") as f: json.dump(SAVED, f, ensure_ascii=False)

def translate(text):
    text = text.strip()
    if not text: return ""
    if text in TRANS_CACHE: return TRANS_CACHE[text]
    url = "https://api.mymemory.translated.net/get?q=" + urllib.parse.quote(text) + "&langpair=en%7Czh-CN"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as resp: d = json.load(resp)
            cn = d["responseData"]["translatedText"]
            if cn and "MYMEMORY WARNING" not in cn.upper() and "TOO MANY REQUEST" not in cn.upper():
                TRANS_CACHE[text] = cn
                return cn
        except Exception:
            pass
        time.sleep(1 + attempt)
    return text

def split_sentences(text):
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip()) if p.strip()]

def translate_line(line):
    m = re.match(r"^(\s*(\d+[、.]|[A-Za-z][A-Za-z ]{0,20}[：:])\s*)(.*)$", line)
    prefix, body = (m.group(1), m.group(3)) if (m and m.group(3).strip()) else ("", line)
    sents = split_sentences(body)
    return prefix + " ".join(translate(s) for s in sents) if sents else line

wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
rows = []
for idx, r in enumerate(wb["正文汇总"].iter_rows(min_row=2, values_only=True), start=2):
    fn = str(r[0] or ""); mm = re.match(r"^(\d+)_", fn)
    if mm: rows.append((idx, int(mm.group(1)), str(r[3] or "")))
wb.close()

todo = [(idx, num, body) for idx, num, body in rows if str(idx) not in SAVED]
LIMIT = int(os.environ.get("TRANSLATE_LIMIT", "0"))
if LIMIT: todo = todo[:LIMIT]
print("待译", len(todo), "已完成", len(SAVED), "缓存", len(TRANS_CACHE), flush=True)

t0 = time.time()
for bi, (idx, num, body) in enumerate(todo, 1):
    lines = [l for l in body.split("\n") if l.strip()]
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(translate_line, l): l for l in lines}
        res = {}
        for f in as_completed(futs): res[futs[f]] = f.result()
    SAVED[str(idx)] = "\n".join(res.get(l, l) for l in lines)
    if bi % 5 == 0 or bi == len(todo):
        save_cache(); save_progress()
        print("进度 %d/%d 书号%d 用时%.0fs 缓存%d" % (bi, len(todo), num, time.time()-t0, len(TRANS_CACHE)), flush=True)
    time.sleep(0.2)

save_cache(); save_progress()
wb = openpyxl.load_workbook(XLSX)
ws = wb["正文汇总"]
for idx_s, cn in SAVED.items():
    ws.cell(row=int(idx_s), column=5, value=cn)
wb.save(XLSX)
print("全部完成并写回 xlsx，用时%.0fs，共%d本" % (time.time()-t0, len(SAVED)), flush=True)
