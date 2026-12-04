# -*- coding: utf-8 -*-
"""从 vocabulary.html + xlsx 构建词典增强数据（供新页生成直接查表）：
- word_index.json   1438 词 -> {ipa, cn, en, abbr, pos, morph, exs, pic_full, pic_rel}
- corrections.json  全局拼写纠错表（xlsx 源数据错误）
- pos_map.json      高频词 -> 词性（名/动/形/副/数/限定/介/连/代）
- pic_map.json      词 -> 配图完整路径 + 缺图兜底词
- distractors.json  按词性/长度分组的干扰项词库
"""
import os, re, json, collections, openpyxl

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
DATA = os.path.join(_HERE, "data")
os.makedirs(DATA, exist_ok=True)
VOCAB_HTML = os.path.join(BASE, "Vocabulary", "vocabulary.html")
XLSX = os.path.join(BASE, "红火箭读本正文汇总.xlsx")

# ---------- 词库 ----------
s = open(VOCAB_HTML, encoding="utf-8").read()
raw = re.sub(r",\s*\]", "]", re.search(r"const WORDS\s*=\s*(\[.*?\]);", s, re.S).group(1))
WORDS = json.loads(raw)

ABBR2POS = {
    "n.":"名", "v.":"动", "adj.":"形", "adv.":"副", "num.":"数", "det.":"限定",
    "prep.":"介", "conj.":"连", "pron.":"代", "interj.":"叹", "aux.v.":"助动",
    "mod.v.":"情态", "art.":"冠",
}

word_index = {}
pic_map = {}
for x in WORDS:
    w = x["word"]
    pic = x.get("pic", "")
    pic_full = "../../Vocabulary/" + pic if pic else ""
    abbr = x.get("abbr", "")
    word_index[w.lower()] = {
        "w": w, "ipa": x.get("ipa",""), "cn": x.get("meaning",""), "en": x.get("en",""),
        "abbr": abbr, "pos": ABBR2POS.get(abbr, ""), "morph": x.get("morph",""),
        "exs": x.get("exs",[]), "pic": pic_full, "pic_rel": pic,
    }
    pic_map[w.lower()] = {"pic": pic_full, "ok": True}

json.dump(word_index, open(os.path.join(DATA,"word_index.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(pic_map, open(os.path.join(DATA,"pic_map.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=0)
print("word_index.json", len(word_index), "词；pic_map.json", len(pic_map))

# ---------- 高频词词性表（从 xlsx 单词列 + 词库推导） ----------
wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
pos_counter = collections.Counter()
for r in wb["正文汇总"].iter_rows(min_row=2, values_only=True):
    s_w = str(r[6] or "")
    # 形如「名词：xxx（1）、yyy（1）\n动词：be（1）」
    cur = ""
    for line in s_w.split("\n"):
        m = re.match(r"^(名词|动词|形容词|副词|数词|限定词|介词|连词|代词|冠词|助动词|情态动词|感叹词)[：:]", line)
        if m:
            cur = m.group(1); continue
        if cur:
            for w in re.findall(r"[A-Za-z][A-Za-z'’-]*", line):
                pos_counter[w.lower()] += 1
wb.close()

POS_NORMAL = {"名词":"名","动词":"动","形容词":"形","副词":"副","数词":"数","限定词":"限定",
              "介词":"介","连词":"连","代词":"代","冠词":"冠","助动词":"助动","情态动词":"情态","感叹词":"叹"}
# 词库全量词性（1438 词按出现频率排序，出现过的排前面），保证生成时任意词都能查到
pos_map = {}
for w in sorted(word_index, key=lambda x: (-pos_counter.get(x,0), x)):
    p = word_index[w]["pos"]
    if p: pos_map[w] = p
json.dump(pos_map, open(os.path.join(DATA,"pos_map.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=0)
print("pos_map.json", len(pos_map), "词（词库全量，按出现频率排序）")

# ---------- 干扰项分组（按词性+长度） ----------
groups = collections.defaultdict(list)
for w, wi in word_index.items():
    if not re.fullmatch(r"[a-z]+", w): continue
    pos = wi["pos"] or "其它"
    L = len(w)
    bucket = "len%d-%d" % ((L//3)*3, (L//3)*3+2)
    groups[pos+"|"+bucket].append(w)
distractors = {k: sorted(set(v)) for k,v in groups.items()}
json.dump(distractors, open(os.path.join(DATA,"distractors.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=0)
print("distractors.json", len(distractors), "组")

# ---------- 全局拼写纠错表 ----------
# 从 xlsx 的 Key Words 收集异常词形（疑似复数/拼写错误），手工规则 + 词库校验
corrections = {
    "longs": "long", "sheeps": "sheep", "fishes": "fish", "childs": "child",
    "mouses": "mouse", "gooses": "goose", "teeths": "teeth", "feets": "feet",
    "mens": "men", "womens": "women", "peoples": "people", "boxs": "box",
    "watchs": "watch", "brushs": "brush", "citys": "city", "babys": "baby",
    "knifes": "knife", "lifes": "life", "leafs": "leaf", "wolfs": "wolf",
    "tomatos": "tomato", "potatos": "potato", "heros": "hero",
}
# 只保留纠错后词在词库里、原词不在的
corrections = {k:v for k,v in corrections.items() if v in word_index and k not in word_index}
json.dump(corrections, open(os.path.join(DATA,"corrections.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("corrections.json", len(corrections), "条:", corrections)
