# -*- coding: utf-8 -*-
"""为6课准备 NEWWORDS / PHONICS / PHRASE_CARDS / GRAMMAR 数据块(JS数组字符串)。
数据源: xlsx「本课新XX」列 + vocabulary词库 + phonics词库。
输出: _grammar/gen_rrr/blocks_<num>.json  (每个含4个JS数组字符串 + 文案数据)
"""
import re, json, os
import openpyxl

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
OUT = os.path.join(BASE, "_grammar", "gen_rrr")
os.makedirs(OUT, exist_ok=True)

def js(s):
    return json.dumps(s, ensure_ascii=False)

def load_vocab():
    s = open(os.path.join(BASE, "Vocabulary", "vocabulary.html"), encoding="utf-8").read()
    raw = re.search(r"const WORDS\s*=\s*(\[.*?\]);", s, re.S).group(1)
    raw = re.sub(r",\s*\]", "]", raw)
    return json.loads(raw)

def load_phonics():
    s = open(os.path.join(BASE, "Phonics", "phonics.html"), encoding="utf-8").read()
    raw = re.search(r"const WORDS\s*=\s*(\[.*?\]);", s, re.S).group(1)
    raw = re.sub(r",\s*\]", "]", raw)
    return json.loads(raw)

VOCAB = load_vocab()
VOCAB_IDX = {w["word"].lower(): w for w in VOCAB}
PHONICS_LIB = load_phonics()

# emoji 猜测表(新词->emoji)
EMOJI = {
    "chrysalis":"🌿","lay":"🥚","fat":"🐛","soon":"⏩",
    "peacock":"🦚","fan":"🪭","pelican":"🐦","owl":"🦉","albatross":"🐦",
    "name":"🏷️","hummingbird":"🐦","runner":"🏃","flier":"🕊️","swimmer":"🏊",
    "bright":"✨","biggest":"🐘","smallest":"🐭",
    "bubble":"🫧","board":"🏄","meet":"🤝","learn":"📚","breathe":"💨","next":"➡️",
    "mirror":"🪞","pet":"🐾","cage":"🪜","telescope":"🔭",
    "bell":"🔔","crossing":"🚂","town":"🏘️","clock":"🕐","rider":"🚴",
    "visitor":"👥","phone":"📱","ring":"🔔","hello":"👋",
    "puddle":"💧","steam":"♨️","hail":"🧊",
}

def parse_new_words(cell):
    """解析「本课新单词」列: 名词：a、b\n动词：c、d ..."""
    result = []
    if not cell:
        return result
    for line in str(cell).split("\n"):
        line = line.strip()
        if not line or "：" not in line and ":" not in line:
            continue
        part = re.split(r"[：:]", line, 1)[1]
        for w in re.split(r"[、,，]", part):
            w = w.strip()
            if not w:
                continue
            info = VOCAB_IDX.get(w.lower())
            if not info:
                # 尝试单数
                info = VOCAB_IDX.get(w.lower().rstrip("s"))
            if info:
                d = dict(info)
                d["emoji"] = EMOJI.get(w, "")
                result.append(d)
            else:
                # 词库没有: 造最小记录
                result.append({"word": w, "abbr": "", "ipa": "", "meaning": "",
                               "en": "", "morph": "", "exs": [], "emoji": EMOJI.get(w, "")})
    return result

def parse_col_items(cell):
    """解析 '1、xxx（yyy）' 或 '1、xxx：yyy' 格式, 返回[(主体,说明)]"""
    result = []
    if not cell:
        return result
    for line in str(cell).split("\n"):
        line = line.strip()
        m = re.match(r"^\d+[、.]\s*(.+)$", line)
        if not m:
            continue
        result.append(m.group(1).strip())
    return result

def parse_phrase_cards(cell, sents_text):
    """本课新短语 -> [{p,cn,full,e}]"""
    cards = []
    for item in parse_col_items(cell):
        m = re.match(r"^(.+?)（(.+?)）$", item)
        if m:
            p, cn = m.group(1).strip(), m.group(2).strip()
        else:
            p, cn = item, ""
        # 找含该短语的例句
        full = ""
        for line in str(sents_text or "").split("\n"):
            if p.lower() in line.lower() and "：" in line:
                full = line.split("：", 1)[1].strip()
                break
        cards.append({"p": p, "cn": cn, "full": full, "e": "🔗"})
    return cards

def parse_grammar(cell):
    """本课新语法 -> [{t,tag,body}]"""
    cards = []
    for item in parse_col_items(cell):
        # 形如 'will 将来时：The eggs will grow into caterpillars.'
        if "：" in item:
            t, body_src = item.split("：", 1)
        elif ":" in item:
            t, body_src = item.split(":", 1)
        else:
            t, body_src = item, ""
        t = t.strip()
        body_src = body_src.strip()
        # tag: 取知识点关键词
        tag = t.split()[0] if t else "语法点"
        body = "课文例句：<b>" + body_src.replace("<", "&lt;").replace(">", "&gt;") + "</b>" if body_src else "结合课文体会这个语法点的用法。"
        cards.append({"t": t, "tag": tag, "body": body})
    return cards

def parse_phonics(cell):
    """本课新自然拼读 -> 拼读卡片(仿235的PHONICS结构)"""
    cards = []
    for item in parse_col_items(cell):
        # 形如 'gr /ɡr/：grow、green（部分为常见词）' 或 '词尾 -s /s/ /z/：eggs、butterflies'
        name = item
        examples = []
        notes = []
        if "：" in item:
            name, rest = item.split("：", 1)
        elif ":" in item:
            name, rest = item.split(":", 1)
        else:
            rest = ""
        name = name.strip()
        # 去括号备注
        rest = re.sub(r"（[^）]*）", lambda m: (notes.append(m.group(0)[1:-1]) or ""), rest)
        examples = [w.strip() for w in re.split(r"[、,，]", rest) if w.strip()]
        # 从phonics库找匹配
        key = name.replace(" ", "")
        lib = None
        for w in PHONICS_LIB:
            if w["name"].replace(" ", "") == key or key in w["name"].replace(" ", ""):
                lib = w
                break
        if lib:
            letter = lib.get("letter", "")
            ipa = lib.get("ipa", "")
            cat = lib.get("cat", "")
            sub = lib.get("sub", "")
            if not examples:
                examples = lib.get("examples", [])
            if not notes:
                notes = lib.get("notes", [])
            count = len(examples)
        else:
            # 从 name 拆 letter/ipa
            mm = re.match(r"^(.+?)\s*(/.*?/)\s*$", name)
            if mm:
                letter, ipa = mm.group(1).strip(), mm.group(2).strip()
            else:
                letter, ipa = name, ""
            cat, sub = "拼读规则", ""
            count = len(examples)
        cards.append({"name": name, "letter": letter, "ipa": ipa, "cat": cat,
                      "sub": sub, "examples": examples, "notes": notes, "count": count})
    return cards

# ---- main ----
wb = openpyxl.load_workbook(os.path.join(BASE, "红火箭读本正文汇总.xlsx"), read_only=True, data_only=True)
rows = list(wb["正文汇总"].iter_rows(values_only=True))
wb.close()

NUMS = [234, 236, 237, 238, 239, 240]
for n in NUMS:
    r = rows[n]
    title = str(r[1])
    nw = parse_new_words(r[10])
    ph = parse_phonics(r[14])
    pc = parse_phrase_cards(r[11], r[3])
    gr = parse_grammar(r[13])
    # 生成 NEWWORDS JS(仿235的JSON数组,带emoji字段)
    nw_js = "const NEWWORDS=" + json.dumps(nw, ensure_ascii=False) + ";"
    ph_js = "const PHONICS=" + json.dumps(ph, ensure_ascii=False) + ";"
    pc_js = "const PHRASE_CARDS=" + json.dumps(pc, ensure_ascii=False) + ";"
    gr_js = "const GRAMMAR=" + json.dumps(gr, ensure_ascii=False) + ";"
    out = {"num": n, "title": title, "NEWWORDS": nw_js, "PHONICS": ph_js,
           "PHRASE_CARDS": pc_js, "GRAMMAR": gr_js,
           "new_word_names": [w["word"] for w in nw],
           "grammar_topics": [g["t"] for g in gr],
           "phrase_names": [p["p"] for p in pc]}
    with open(os.path.join(OUT, "blocks_%d.json" % n), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(n, title, "新词", len(nw), "拼读", len(ph), "短语", len(pc), "语法", len(gr))
