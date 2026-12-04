# -*- coding: utf-8 -*-
"""把 xlsx 288 本的全部字段预拆成每本一个 JSON（data/books/XXX.json）。
生成 HTML 时只读这些 JSON，不再读 Excel。需先跑完 translate_all_books.py 写回中文译文。
"""
import os, re, json, openpyxl

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
DATA = os.path.join(_HERE, "data")
BOOKS = os.path.join(DATA, "books")
os.makedirs(BOOKS, exist_ok=True)
XLSX = os.path.join(BASE, "红火箭读本正文汇总.xlsx")
WORD_INDEX = json.load(open(os.path.join(DATA, "word_index.json"), encoding="utf-8"))
CORR = json.load(open(os.path.join(DATA, "corrections.json"), encoding="utf-8"))

def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())
    return [p.strip() for p in parts if p.strip()]

def parse_body(body, body_cn):
    """正文按行拆成 [(主题, [英文句...], [中文句...])]，中英按行对齐。"""
    en_lines = [l for l in str(body or "").split("\n") if l.strip()]
    cn_lines = [l for l in str(body_cn or "").split("\n") if l.strip()]
    out = []
    for i, line in enumerate(en_lines):
        m = re.match(r"^\s*(\d+[、.]|[A-Za-z][A-Za-z ]{0,20}[：:])\s*(.*)$", line)
        if m: head, en_part = m.group(1), m.group(2)
        else: head, en_part = "", line
        en_sents = split_sentences(en_part)
        # 对应中文行：去掉相同前缀后拆句
        cn_line = cn_lines[i] if i < len(cn_lines) else ""
        cn_part = cn_line[len(m.group(1)):].strip() if (m and cn_line.startswith(m.group(1))) else cn_line
        cn_sents = [s for s in re.split(r"(?<=[。！？!?])\s*", cn_part) if s.strip()] if cn_part else []
        out.append({"head": head.strip(), "en": en_sents, "cn": cn_sents})
    return out

def parse_words_by_pos(cell):
    out = {}
    for line in str(cell or "").split("\n"):
        line = line.strip()
        if "：" not in line: continue
        pos, rest = line.split("：", 1)
        words = [w.strip() for w in re.split(r"[、,，]", rest) if w.strip() and w.strip() != "—"]
        out[pos] = words
    return out

def ipa_cn(w):
    wi = WORD_INDEX.get(w.lower()) or WORD_INDEX.get(w.lower().rstrip("s"))
    return (wi.get("ipa",""), wi.get("cn","")) if wi else ("", "")

def fix(w):
    return CORR.get(w.lower(), w)

wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
ws = wb["正文汇总"]
rows = list(ws.iter_rows(min_row=2, values_only=True))
wb.close()

made = 0
no_cn = []
for r in rows:
    fn = str(r[0] or "")
    m = re.match(r"^(\d+)_", fn)
    if not m: continue
    num = int(m.group(1))
    title = str(r[1] or "")
    body, body_cn = r[3], r[4]
    if not body_cn or not str(body_cn).strip():
        no_cn.append(num)
    blocks = parse_body(body, body_cn)

    # 全局句子表（供 FRAMES 用）
    all_sents = []
    for b in blocks:
        for i, en in enumerate(b["en"]):
            # 译文可能把多个英文句合并成一句，导致中文句数少于英文句数；
            # 越界时用本行最后一句中文兜底，保证每个英文句都有对照中文。
            if i < len(b["cn"]):
                cn = b["cn"][i]
            elif b["cn"]:
                cn = b["cn"][-1]
            else:
                cn = ipa_cn(en.split()[0])[1] if en.split() else ""
            all_sents.append({"en": en, "cn": cn})

    keys = [fix(w.strip()) for w in str(r[2] or "").split(",") if w.strip()]
    vocab_defs = str(r[5] or "")

    data = {
        "num": num, "title": title, "filename": fn,
        "LS": re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_") + "_review_v1",
        "body_blocks": blocks,
        "all_sents": all_sents,
        "key_words": keys,
        "vocab_defs": vocab_defs,
        "vocab_by_pos": parse_words_by_pos(vocab_defs),
        "words_by_pos": parse_words_by_pos(r[6]),
        "phrases_raw": str(r[7] or ""),
        "sentence_patterns_raw": str(r[8] or ""),
        "grammar_raw": str(r[9] or ""),
        "phonics_raw": str(r[10] or ""),
        "new_words_raw": str(r[11] or ""),
        "new_words_by_pos": parse_words_by_pos(r[11]),
        "new_phrases_raw": str(r[12] or ""),
        "new_patterns_raw": str(r[13] or ""),
        "new_grammar_raw": str(r[14] or ""),
        "new_phonics_raw": str(r[15] or ""),
        "total_words": len(all_sents),
    }
    with open(os.path.join(BOOKS, "%03d.json" % num), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    made += 1

print("已生成", made, "本书数据 JSON ->", BOOKS)
if no_cn:
    print("⚠️ 缺中文译文的书:", len(no_cn), no_cn[:30], "（请先跑完翻译）")
else:
    print("✅ 288 本全部有中文译文")
