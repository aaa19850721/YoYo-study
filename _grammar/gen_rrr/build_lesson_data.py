# -*- coding: utf-8 -*-
# 路径基于本文件位置推导，换设备/换会话可直接复用；PDF 根目录可用环境变量 PDFROOT 覆盖。
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
GEN = _HERE
WORK = os.path.join(GEN, "_work")
os.makedirs(WORK, exist_ok=True)
PDFROOT = os.environ.get("PDFROOT", r"D://YoYo//蒙彼利埃小学//英语//红火箭//红火箭原书PDF")

"""从 xlsx + 词库 + 在线翻译，为 217-233 生成互动页全套数据块。
输出 work/lesson_<num>.json，供注入模板使用。
"""
import openpyxl, urllib.request, urllib.parse, json, re, os, time, sys, io, threading

os.makedirs(WORK, exist_ok=True)

# ---------- 词库 ----------
vocab_s = open(os.path.join(BASE, "Vocabulary", "vocabulary.html"), encoding="utf-8").read()
raw = re.search(r"const WORDS\s*=\s*(\[.*?\]);", vocab_s, re.S).group(1)
raw = re.sub(r",\s*\]", "]", raw)
VOCAB = json.loads(raw)
VIDX = {}
for w in VOCAB:
    VIDX.setdefault(w["word"].lower(), w)

# emoji 猜测：按词义关键词
EMOJI_MAP = {
 'rabbit':'🐰','mouse':'🐭','kangaroo':'🦘','horse':'🐴','giraffe':'🦒','hippo':'🦛',
 'elephant':'🐘','whale':'🐋','animal':'🐾','ear':'👂','leg':'🦵','tail':'🐾','back':'🔙',
 'whisker':'🐱','trunk':'🐘','tusk':'🐘','horn':'🐄','neck':'🦒','head':'🧠','splash':'💦',
 'builder':'👷','artist':'🎨','doctor':'👨‍⚕️','nurse':'👩‍⚕️','farmer':'👨‍🌾','pilot':'✈️',
 'teacher':'👩‍🏫','author':'✍️','person':'🧑','story':'📖','idea':'💡','book':'📖',
 'puppy':'🐶','dog':'🐶','school':'🏫','friend':'👫','owner':'🧑','pat':'🖐️',
 'cart':'🛒','load':'📦','sled':'🛷','paddle':'🛶','bicycle':'🚲','brakes':'🛑',
 'tooth':'🦷','teeth':'🦷','sheep':'🐑','cow':'🐄','beaver':'🦫','rat':'🐀',
 'plant':'🌱','beak':'🐦','tortoise':'🐢','chocolate':'🍫','tree':'🌳','bean':'🫘',
 'pod':'🌱','box':'📦','sack':'🧳','factory':'🏭','machine':'⚙️','bone':'🦴',
 'dinosaur':'🦖','claw':'🐾','skin':'🦎','alligator':'🐊','giraffe':'🦒',
 'digger':'🚜','road':'🛣️','rock':'🪨','bridge':'🌉','bulldozer':'🚜','dirt':'🟤',
 'metal':'⚙️','roller':'🛞','truck':'🚚','dance':'💃','music':'🎵','band':'🎺',
 'ballet':'🩰','stage':'🎭','fan':'🪭','drum':'🥁','bagpipes':'🎶','world':'🌍',
 'seed':'🌰','wind':'💨','earth':'🌍','root':'🌱','shoot':'🌱','wool':'🧶','fur':'🐾',
 'mask':'😷','bee':'🐝','beekeeper':'🐝','diver':'🤿','germ':'🦠','astronaut':'👨‍🚀',
 'rule':'📋','street':'🛣️','side':'↔️','car':'🚗','walk':'🚶','wait':'⏳',
 'paper':'📄','wood':'🪵','tyre':'🛞','cotton':'☁️','cloth':'🧵','brick':'🧱','sand':'🏖️',
 'air':'💨','storm':'⛈️','tornado':'🌪️','kite':'🪁','leaf':'🍃','windmill':'🌬️',
 'pigeon':'🕊️','message':'✉️','letter':'✉️','coconut':'🥥','camel':'🐫','donkey':'🫏',
 'bark':'🐕','lighthouse':'🗼','tower':'🗼','stair':'🪜','fog':'🌫️','horn':'📯',
 'ship':'🚢','light':'💡','sea':'🌊','boat':'⛵','rock':'🪨',
}

# ---------- 翻译（带缓存） ----------
CACHE_PATH = os.path.join(WORK, "trans_cache.json")
TRANS_CACHE = json.load(open(CACHE_PATH, encoding="utf-8")) if os.path.exists(CACHE_PATH) else {}
cache_lock = threading.Lock()

def translate(text):
    text = text.strip()
    if not text:
        return ""
    if text in TRANS_CACHE:
        return TRANS_CACHE[text]
    url = "https://api.mymemory.translated.net/get?q=" + urllib.parse.quote(text) + "&langpair=en%7Czh-CN"
    last = ""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                d = json.load(resp)
            cn = d["responseData"]["translatedText"]
            if cn and "MYMEMORY WARNING" not in cn.upper():
                with cache_lock:
                    TRANS_CACHE[text] = cn
                    json.dump(TRANS_CACHE, open(CACHE_PATH, "w", encoding="utf-8"), ensure_ascii=False)
                return cn
            last = cn
        except Exception as e:
            last = str(e)
        time.sleep(1 + attempt)
    return text  # 失败保留英文

# ---------- xlsx ----------
wb = openpyxl.load_workbook(os.path.join(BASE, "红火箭读本正文汇总.xlsx"), read_only=True, data_only=True)
ROWS = {}
for r in wb["正文汇总"].iter_rows(min_row=2, values_only=True):
    fn = str(r[0] or "")
    m = re.match(r"^(\d+)_", fn)
    if m:
        ROWS[int(m.group(1))] = r
wb.close()

def split_sentences(text):
    """把一段文本拆成句子（按 . ! ? 后跟空格+大写，或句末标点）"""
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text.strip())
    return [p.strip() for p in parts if p.strip()]

def parse_body(body):
    """返回 [(主题, [句子...])]"""
    out = []
    for line in str(body).split("\n"):
        line = line.strip()
        if not line: continue
        if "：" in line:
            head, en = line.split("：", 1)
        else:
            head, en = "", line
        sents = split_sentences(en)
        out.append((head.strip(), sents))
    return out

def emoji_for(w):
    wl = w.lower()
    if wl in EMOJI_MAP: return EMOJI_MAP[wl]
    # 词库查找
    info = VIDX.get(wl) or VIDX.get(wl.rstrip("s"))
    return ""

def pic_for(w):
    info = VIDX.get(w.lower()) or VIDX.get(w.lower().rstrip("s"))
    if not info: return None
    pic = info.get("pic") or ""
    if not pic: return None
    return "../../Vocabulary/" + pic

def ipa_cn(w):
    info = VIDX.get(w.lower()) or VIDX.get(w.lower().rstrip("s"))
    if info:
        return info.get("ipa", ""), info.get("meaning", "")
    return "", ""

def parse_words_by_pos(cell):
    """名词：a、b\n动词：c → {pos:[words]}"""
    out = {}
    for line in str(cell or "").split("\n"):
        line = line.strip()
        if "：" not in line: continue
        pos, rest = line.split("：", 1)
        words = [w.strip() for w in re.split(r"[、,，]", rest) if w.strip() and w.strip() != "—"]
        out[pos] = words
    return out

def build(num):
    r = ROWS[num]
    title = str(r[1])
    body = r[3]
    keyw = str(r[2] or "")
    vocab_defs = str(r[4] or "")
    phrase_cell = str(r[6] or "")
    newwords_cell = str(r[10] or "")
    newphrase_cell = str(r[11] or "")
    newgrammar_cell = str(r[13] or "")

    blocks = parse_body(body)
    all_sents = [s for _, ss in blocks for s in ss]

    # ---- SENTS + SEGS（在线翻译）----
    SENTS = []
    for s in all_sents:
        cn = translate(s)
        SENTS.append({"en": s, "cn": cn, "e": emoji_for(s.split()[0]) if s.split() else ""})
    SEGS = []
    for head, ss in blocks:
        if ss:
            SEGS.append(" ".join(ss))
    # ---- 拆句太少时（每段多句），SEGS 用整段即可 ----

    # ---- CORE：Key Words ----
    keys = [w.strip() for w in keyw.split(",") if w.strip()]
    # 修正源数据拼写：以 s 结尾但词库无、单数形式存在的（如 longs -> long）
    fixed_keys = []
    for w in keys:
        wl = w.lower()
        if wl.endswith('s') and not wl.endswith('ss') and wl not in VIDX and wl[:-1] in VIDX:
            fixed_keys.append(w[:-1])
        else:
            fixed_keys.append(w)
    keys = fixed_keys
    CORE = []
    for w in keys:
        ipa, cn = ipa_cn(w)
        # 找含该词的句子做 use（词边界匹配，避免 as 命中 has）
        use = w
        for s in all_sents:
            m = re.search(r'\b' + re.escape(w) + r'\b', s, re.I)
            if m:
                idx, ln = m.start(), len(m.group(0))
                # 取词本身 + 前1词 + 后1词，组成搭配短语
                tokens = s.split()
                tpos = len(s[:idx].split())
                lo = max(0, tpos - 1); hi = min(len(tokens), tpos + 2)
                use = " ".join(tokens[lo:hi]).strip(' ,.')
                break
        CORE.append({"w": w, "ipa": ipa, "cn": cn or w, "use": use})

    # ---- KEY：词汇表词（主题词）----
    KEY = []
    for line in vocab_defs.split("\n"):
        line = line.strip()
        if "：" not in line: continue
        w, en = line.split("：", 1)
        w = w.strip()
        if not w: continue
        ipa, cn = ipa_cn(w)
        KEY.append({"w": w, "ipa": ipa, "cn": cn or translate(en), "e": emoji_for(w), "use": en.strip()})

    # ---- ANIMALS：从单词名词表取高频实词 ----
    poswords = parse_words_by_pos(r[5])
    nouns = poswords.get("名词", [])[:12]
    ANIMALS = []
    for w in nouns:
        ipa, cn = ipa_cn(w)
        ANIMALS.append({"w": w, "ipa": ipa, "cn": cn or w, "e": emoji_for(w), "cs": cn or w})

    # ---- PHRASES：从短语列 ----
    PHRASES = []
    for line in phrase_cell.split("\n"):
        line = line.strip()
        m = re.match(r"^\d+[、.]\s*(.+?)（\d+）(?:（(.+?)）)?$", line)
        if not m:
            m2 = re.match(r"^\d+[、.]\s*(.+?)（(.+?)）$", line)
            if m2:
                PHRASES.append({"p": m2.group(1).strip(), "cn": m2.group(2).strip(), "full": "", "e": "🔗"})
            continue
        p = m.group(1).strip()
        cn = m.group(2) or translate(p)
        full = ""
        for s in all_sents:
            if p.lower() in s.lower(): full = s; break
        PHRASES.append({"p": p, "cn": cn.strip(), "full": full, "e": "🔗"})

    # ---- GLOSS：短语 + Key Words ----
    GLOSS = {}
    for ph in PHRASES:
        p = ph["p"]
        GLOSS[p] = {"ipa": "", "pos": "phr. 短语", "mean": ph["cn"]}
    for w in keys:
        ipa, cn = ipa_cn(w)
        if w not in GLOSS:
            GLOSS[w] = {"ipa": ipa, "pos": "word 单词", "mean": cn or w}

    # ---- QPIC：CORE/KEY/ANIMALS 词 -> 图片 ----
    QPIC = {}
    for w in keys + [x["w"] for x in KEY] + [x["w"] for x in ANIMALS]:
        pic = pic_for(w)
        if pic: QPIC[w] = pic

    # ---- FRAMES：从 Key Words / 词汇表词 构造挖空题 ----
    # 选既能作为短语/单词、又真的出现在某句中的目标词
    candidates = []
    for w in keys: candidates.append((w, "Key Words"))
    for x in KEY: candidates.append((x["w"], "词汇表"))
    nw_by_pos = parse_words_by_pos(newwords_cell)
    for pos, ws in nw_by_pos.items():
        for w in ws: candidates.append((w, "本课新单词"))
    FRAMES = []
    seen = set()
    for w, src in candidates:
        if len(FRAMES) >= 12: break
        wl = w.lower()
        if wl in seen: continue
        # 找含该词的句子：必须词边界匹配，避免 as 命中 has、all 命中 small
        hit = None
        for s in all_sents:
            m = re.search(r'\b' + re.escape(w) + r'\b', s, re.I)
            if m:
                hit = (s, m.group(0)); break
        if not hit: continue
        sent, real = hit
        # 干扰项：优先同类（同来源）、长度接近，避免形近/歧义
        others = [c[0] for c in candidates
                  if c[0].lower() != wl and c[0].lower() not in seen
                  and re.match(r'^[A-Za-z]+$', c[0]) and abs(len(c[0]) - len(real)) <= 4]
        # 同来源优先
        same_src = [c[0] for c in candidates if c[1] == src and c[0].lower() != wl
                    and re.match(r'^[A-Za-z]+$', c[0]) and abs(len(c[0]) - len(real)) <= 4]
        pool = same_src + [o for o in others if o not in same_src]
        opts = [real]
        for o in pool:
            if o.lower() in [x.lower() for x in opts]: continue
            if re.search(r'\b' + re.escape(o) + r'\b', sent, re.I): continue
            if o.lower().startswith(real[:2].lower()) and real[:2].lower() == o[:2].lower(): continue
            opts.append(o)
            if len(opts) == 3: break
        if len(opts) < 3: continue
        cn = ipa_cn(w)[1] or (translate(w) if w.isalpha() else w)
        FRAMES.append({"sent": sent, "knock": real, "opts": opts, "cn": cn, "src": src})
        seen.add(wl)

    LS = re.sub(r'[^a-z0-9]+', '_', title.lower()).strip('_') + '_review_v1'

    out = {
        "num": num, "title": title, "LS": LS,
        "CORE": CORE, "KEY": KEY, "ANIMALS": ANIMALS, "PHRASES": PHRASES,
        "SENTS": SENTS, "SEGS": SEGS, "PAGE_IMGS": ["pages_%d/p%02d.webp" % (num, k) for k in range(1, 16)],
        "FRAMES": FRAMES, "GLOSS": GLOSS, "QPIC": QPIC,
        "counts": {"nw": len(nw_by_pos and [w for ws in nw_by_pos.values() for w in ws] or []),
                   "ph": 0, "pz": len(PHRASES), "gx": len([x for x in newgrammar_cell.split('\n') if x.strip()]),
                   "fill": len(FRAMES)},
        "total_words": len(all_sents),
        "topic": "",
    }
    path = os.path.join(WORK, "lesson_%d.json" % num)
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("生成", num, title, "句", len(SENTS), "FRAMES", len(FRAMES), "CORE", len(CORE), "KEY", len(KEY), "QPIC", len(QPIC))
    return out

if __name__ == "__main__":
    nums = [int(x) for x in sys.argv[1:]] or list(range(217, 234))
    for n in nums:
        build(n)
