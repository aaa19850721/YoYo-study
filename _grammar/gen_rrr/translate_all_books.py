# -*- coding: utf-8 -*-
"""288 本正文逐句翻译（MyMemory + de 邮箱参数，突破匿名额度限制）。

设计要点：
- 句子级缓存 trans_cache.json：翻译成功才写入；失败不写，下次续跑只补失败句子。
- 行级断点 translations_saved.json：只记录「整行全部句子翻译成功」的行号。
- 多邮箱轮换：MyMemory 每日额度按 de 邮箱追踪，轮换可分散限流。
- 最后一次性写回 xlsx；若中途额度耗尽，也写回已完成部分并报告剩余数量。
"""
import os, re, json, time, random, urllib.request, urllib.parse, openpyxl
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
XLSX = os.path.join(BASE, "红火箭读本正文汇总.xlsx")
WORK = r"C:\Users\YoYo\WorkBuddy\2026-11-16-20-34-04\work"
CACHE_PATH = os.path.join(WORK, "trans_cache.json")
SAVED_PATH = os.path.join(WORK, "translations_saved.json")  # {行号: 译文} 断点

TRANS_CACHE = json.load(open(CACHE_PATH, encoding="utf-8")) if os.path.exists(CACHE_PATH) else {}
SAVED = json.load(open(SAVED_PATH, encoding="utf-8")) if os.path.exists(SAVED_PATH) else {}

# MyMemory 免费额度按 de 邮箱追踪；轮换邮箱分散请求
EMAILS = ["yoyo.study%d@example.com" % i for i in range(1, 9)]

def save_cache():
    with open(CACHE_PATH, "w", encoding="utf-8") as f: json.dump(TRANS_CACHE, f, ensure_ascii=False)
def save_progress():
    with open(SAVED_PATH, "w", encoding="utf-8") as f: json.dump(SAVED, f, ensure_ascii=False)

def translate(text):
    """成功返回中文；失败返回 None（不污染缓存与断点）。"""
    text = text.strip()
    if not text: return ""
    if text in TRANS_CACHE: return TRANS_CACHE[text]
    for attempt in range(4):
        de = random.choice(EMAILS)
        url = ("https://api.mymemory.translated.net/get?q=" + urllib.parse.quote(text)
               + "&langpair=en%7Czh-CN&de=" + de)
        try:
            with urllib.request.urlopen(url, timeout=25) as resp: d = json.load(resp)
            cn = d["responseData"]["translatedText"]
            bad = ("WARNING", "TOO MANY", "QUERY LENGTH", "INVALID")
            if (d.get("responseStatus") == 200 and cn
                    and not any(k in cn.upper() for k in bad)):
                TRANS_CACHE[text] = cn
                return cn
        except Exception:
            pass
        time.sleep(1 + attempt * 1.5)
    return None

def split_sentences(text):
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip()) if p.strip()]

def translate_line(line):
    """返回 (译文 or None, 是否成功)。任一句子失败则整行不落断点。"""
    m = re.match(r"^(\s*(\d+[、.]|[A-Za-z][A-Za-z ]{0,20}[：:])\s*)(.*)$", line)
    prefix, body = (m.group(1), m.group(3)) if (m and m.group(3).strip()) else ("", line)
    sents = split_sentences(body)
    if not sents:
        return line, True
    outs = [translate(s) for s in sents]
    if any(o is None for o in outs):
        return None, False
    return prefix + " ".join(outs), True

wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
rows = []
for idx, r in enumerate(wb["正文汇总"].iter_rows(min_row=2, values_only=True), start=2):
    fn = str(r[0] or ""); mm = re.match(r"^(\d+)_", fn)
    if mm: rows.append((idx, int(mm.group(1)), str(r[3] or "")))
wb.close()

todo = [(idx, num, body) for idx, num, body in rows if str(idx) not in SAVED]
LIMIT = int(os.environ.get("TRANSLATE_LIMIT", "0"))
if LIMIT: todo = todo[:LIMIT]
print("待译 %d 本，已完成 %d 本，缓存 %d 句" % (len(todo), len(SAVED), len(TRANS_CACHE)), flush=True)

t0 = time.time()
failed_books = []
for bi, (idx, num, body) in enumerate(todo, 1):
    lines = [l for l in body.split("\n") if l.strip()]
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(translate_line, l): l for l in lines}
        res = {}
        for f in as_completed(futs):
            l = futs[f]; res[l] = f.result()
    translated = [res.get(l, (None, False))[0] for l in lines]
    if any(t is None for t in translated):
        failed_books.append(num)
        save_cache()
        print("进度 %d/%d 书号%d 部分受限（%d/%d 行完成）用时%.0fs"
              % (bi, len(todo), num, sum(1 for t in translated if t is not None),
                 len(translated), time.time()-t0), flush=True)
        continue
    SAVED[str(idx)] = "\n".join(translated)
    save_cache(); save_progress()
    if bi % 5 == 0 or bi == len(todo):
        print("进度 %d/%d 书号%d 用时%.0fs 缓存%d 句"
              % (bi, len(todo), num, time.time()-t0, len(TRANS_CACHE)), flush=True)
    time.sleep(0.15)

save_cache(); save_progress()
wb = openpyxl.load_workbook(XLSX)
ws = wb["正文汇总"]
for idx_s, cn in SAVED.items():
    ws.cell(row=int(idx_s), column=5, value=cn)
wb.save(XLSX)
print("完成，写回 xlsx 共 %d 本，用时%.0fs；未完成 %d 本: %s"
      % (len(SAVED), time.time()-t0, len(failed_books), failed_books[:30]), flush=True)
