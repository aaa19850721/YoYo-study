# -*- coding: utf-8 -*-
"""一键流水线：输入书号区间，自动完成
  读数据(data/books/XXX.json) -> 生成 HTML(纯净模板) -> 校验(frames+preflight) -> 封面 -> 关联首页
用法: python build_all.py 217 233        # 生成 217~233
      python build_all.py 217 233 --no-index   # 不更新首页
前置: prep_book_data.py 已生成每本 JSON；gen_all_assets.py 已生成页图/封面。
"""
import os, re, json, sys, subprocess

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
DATA = os.path.join(_HERE, "data")
BOOKS = os.path.join(DATA, "books")
TPL = os.path.join(_HERE, "base_template.html")
INDEX = os.path.join(BASE, "index.html")
BOOK_MAP = json.load(open(os.path.join(DATA, "book_map.json"), encoding="utf-8"))
WORD_INDEX = json.load(open(os.path.join(DATA, "word_index.json"), encoding="utf-8"))
CORR = json.load(open(os.path.join(DATA, "corrections.json"), encoding="utf-8"))
POS_MAP = json.load(open(os.path.join(DATA, "pos_map.json"), encoding="utf-8"))
DISTRACT = json.load(open(os.path.join(DATA, "distractors.json"), encoding="utf-8"))

TOPIC = json.load(open(os.path.join(DATA, "topics.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA,"topics.json")) else {}
ICON = {"🐘":"",}

def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))

def ipa_cn(w):
    wi = WORD_INDEX.get(w.lower()) or WORD_INDEX.get(w.lower().rstrip("s"))
    return (wi.get("ipa",""), wi.get("cn","")) if wi else ("", "")

def pos_of(w):
    return POS_MAP.get(w.lower(), "")

def pic_full(w):
    wi = WORD_INDEX.get(w.lower()) or WORD_INDEX.get(w.lower().rstrip("s"))
    if not wi: return ""
    p = wi.get("pic") or ""
    # word_index 的 pic 有两种历史格式：完整相对路径 / 仅文件名；统一成 HTML 可用的相对路径
    if p.startswith("../../"): return p
    if p: return "../../Vocabulary/" + p.lstrip("./")
    rel = wi.get("pic_rel") or ""
    return "../../Vocabulary/" + rel if rel else ""

def parse_new_words(cell):
    from collections import OrderedDict
    out = []
    for line in str(cell or "").split("\n"):
        line = line.strip()
        if "：" not in line: continue
        pos, rest = line.split("：", 1)
        for w in re.split(r"[、,，]", rest):
            w = w.strip()
            if not w or w == "—": continue
            wi = WORD_INDEX.get(w.lower()) or WORD_INDEX.get(w.lower().rstrip("s")) or {}
            out.append({"word": w, "abbr": wi.get("abbr",""), "ipa": wi.get("ipa",""),
                        "meaning": wi.get("cn","") or w, "en": wi.get("en",""),
                        "morph": wi.get("morph",""), "exs": wi.get("exs",[]),
                        "pic": pic_full(w), "emoji": ""})
    return out

def parse_phonics(cell):
    """解析拼读列为标准 PHONICS 卡片。兼容两种格式：
       ① 带音标：1、oy /ɔɪ/：pointing、boy、toy（部分为常见词）
       ② 无音标：1、词尾 -ing：fishing  /  1、短元音 a：cat、fast（部分为常见词）
    """
    cards = []
    for line in str(cell or "").split("\n"):
        line = line.strip()
        # 拆出「序号、规则名 [音标]：例词（备注）」
        m = re.match(r"^\d+[、.]\s*(.+?)\s*[：:]\s*(.+)$", line)
        if not m: continue
        head, rest = m.group(1).strip(), m.group(2).strip()
        # 从规则名里剥离音标（若有）
        ipa_m = re.search(r"(/[^/]+/)\s*$", head)
        ipa = ipa_m.group(1) if ipa_m else ""
        letter = head[:ipa_m.start()].strip() if ipa_m else head
        # 规则名内嵌括号备注（如「词尾 -s（三单）」）保留在 letter 展示，备注另记
        notes = []
        nm = re.search(r"（([^）]*)）\s*$", rest)
        if nm:
            notes = [x.strip() for x in nm.group(1).split("、") if x.strip()]
            rest = rest[:nm.start()].strip()
        examples = [w.strip() for w in re.split(r"[、,，]", rest) if w.strip() and w.strip() != "—"]
        if not examples: continue
        # 分类：有音标=字母组合与音标；否则按规则名归类
        if ipa:
            cat, sub = "音标", ""
        elif "短元音" in letter:
            cat, sub = "短元音", letter.replace("短元音", "").strip()
        elif "词尾" in letter or re.search(r"[-/]?\w+$", letter):
            cat, sub = "词尾变化", ""
        else:
            cat, sub = "拼读规则", ""
        name = (letter + " " + ipa).strip() if ipa else letter
        cards.append({"name": name, "letter": letter, "ipa": ipa,
                      "cat": cat, "sub": sub, "examples": examples,
                      "notes": notes, "count": len(examples)})
    return cards

def parse_grammar(cell):
    """兼容「1、标题：例句/说明」与「1、标题（例句）」两种格式。"""
    cards = []
    for line in str(cell or "").split("\n"):
        line = line.strip()
        m = re.match(r"^\d+[、.]\s*(.+)$", line)
        if not m: continue
        rest = m.group(1).strip()
        t, body = rest, ""
        if "：" in rest:
            t, body = rest.split("：", 1); t, body = t.strip(), body.strip()
        pm = re.search(r"（([^）]*)）\s*$", body)
        if pm:
            body = pm.group(1).strip()
        tag = t.split()[0] if t else "语法点"
        body_html = ("课文例句：<b>" + body.replace("<","&lt;").replace(">","&gt;") + "</b>") \
                    if body else "结合课文体会这个语法点的用法。"
        cards.append({"t":t,"tag":tag,"body":body_html})
    return cards

def parse_phrase_cards(cell, body_text):
    """解析「1、find out（查明；弄清楚）」，并在课文中定位原句。"""
    cards = []
    for line in str(cell or "").split("\n"):
        line = line.strip()
        m = re.match(r"^\d+[、.]\s*(.+?)（(.+?)）\s*$", line) or re.match(r"^\d+[、.]\s*(.+)$", line)
        if not m: continue
        p = m.group(1).strip()
        cn = (m.group(2).strip() if m.lastindex and m.lastindex >= 2 else "") or ipa_cn(p.split()[0])[1] or p
        full = ""
        for s in str(body_text or "").split("\n"):
            if p.lower() in s.lower(): full = s; break
        cards.append({"p": p, "cn": cn, "full": full, "e": "🔗"})
    return cards

def build_ndata(d):
    """从预拆 JSON 构造 HTML 各数据块（不再读 xlsx）。"""
    all_sents = d["all_sents"]
    keys = d["key_words"]
    # CORE
    CORE = []
    for w in keys:
        ipa, cn = ipa_cn(w)
        use = w
        for sdict in all_sents:
            s = sdict["en"]
            mm = re.search(r"\b" + re.escape(w) + r"\b", s, re.I)
            if mm:
                idx = mm.start(); tokens = s.split(); tpos = len(s[:idx].split())
                lo = max(0, tpos-1); hi = min(len(tokens), tpos+2)
                use = " ".join(tokens[lo:hi]).strip(" ,."); break
        CORE.append({"w":w, "ipa":ipa, "cn":cn or w, "use":use})
    # KEY 词汇表：兼容「单词：释义」与「每行一个单词」两种历史格式
    KEY = []
    for line in d["vocab_defs"].split("\n"):
        line = line.strip()
        if not line or line == "—": continue
        if "：" in line:
            w, en = line.split("：", 1); w = w.strip()
        else:
            w, en = line, ""
        if not w: continue
        ipa, cn = ipa_cn(w)
        KEY.append({"w":w,"ipa":ipa,"cn":cn or en.strip() or w,"e":"","use":en.strip()})
    # ANIMALS 词卡池：优先名词；字母书/动作书没有名词时按动词→形容词→其他实词兜底
    def clean_w(w):
        return re.sub(r"（\d+）\s*$", "", str(w)).strip()
    nouns = []
    for pos in ["名词", "动词", "形容词", "副词", "其他"]:
        cand = [clean_w(w) for w in d["words_by_pos"].get(pos, [])]
        cand = [w for w in cand if w and w not in nouns]
        if cand:
            nouns = cand[:12]
            break
    ANIMALS = []
    for w in nouns:
        ipa, cn = ipa_cn(w)
        ANIMALS.append({"w":w,"ipa":ipa,"cn":cn or w,"e":"","cs":cn or w})
    # SENTS 与 SEGS 都是每句一段（xlsx 正文一行一句，通常 8 段）
    # 模板默认 cnOf(i)=SENTS.slice(2i,2i+2) 是为 237 精修页（15句→8段）写的；
    # 新页每句一段，需在 build() 里把 cnOf 换成 SENTS[i].cn，否则后半段翻译为空
    SENTS = [{"en":s["en"],"cn":s["cn"],"e":""} for s in all_sents]
    SEGS = [s["en"] for s in all_sents]
    # PHRASES / GLOSS
    PHRASES = []
    for line in d["phrases_raw"].split("\n"):
        m = re.match(r"^\d+[、.]\s*(.+?)（\d+）(?:（(.+?)）)?$", line.strip())
        if m: PHRASES.append({"p":m.group(1).strip(),"cn":(m.group(2) or "").strip(),"full":"","e":"🔗"})
    # GLOSS：从正文实词 + 固定搭配构建，规范对齐 237 精修页（rrr-step2-gloss-card 技能）
    # 旧逻辑把 key_words（字母列表 Dd Ff Jj）当词条，生成 ipa 为空的垃圾数据，导致浮动卡片失效。
    from build_gloss import build_gloss as _build_gloss
    phrases_for_gloss = [(ph["p"], ph["cn"]) for ph in PHRASES]
    GLOSS = _build_gloss(SEGS, WORD_INDEX, POS_MAP, phrases_for_gloss)
    # QPIC
    QPIC = {}
    for w in keys + [x["w"] for x in KEY] + [x["w"] for x in ANIMALS]:
        p = pic_full(w)
        if p: QPIC[w] = p
    # FRAMES：从 key words / 词汇表 / 新词挑目标词，词边界匹配 + 同类干扰项
    candidates = [(w,"Key Words") for w in keys] + [(x["w"],"词汇表") for x in KEY]
    for pos, ws in d["new_words_by_pos"].items():
        for w in ws: candidates.append((w,"本课新单词"))
    FRAMES = []; seen = set()
    for w, src in candidates:
        if len(FRAMES) >= 12: break
        wl = w.lower()
        if wl in seen: continue
        hit = None
        for sdict in all_sents:
            m = re.search(r"\b" + re.escape(w) + r"\b", sdict["en"], re.I)
            if m: hit = (sdict["en"], m.group(0)); break
        if not hit: continue
        sent, real = hit
        others = [c[0] for c in candidates if c[0].lower()!=wl and c[0].lower() not in seen
                  and re.fullmatch(r"[A-Za-z]+", c[0]) and abs(len(c[0])-len(real))<=4]
        same = [c[0] for c in candidates if c[1]==src and c[0].lower()!=wl
                and re.fullmatch(r"[A-Za-z]+", c[0]) and abs(len(c[0])-len(real))<=4]
        pool = same + [o for o in others if o not in same]
        opts = [real]
        for o in pool:
            if o.lower() in [x.lower() for x in opts]: continue
            if re.search(r"\b"+re.escape(o)+r"\b", sent, re.I): continue
            opts.append(o)
            if len(opts)==3: break
        if len(opts)<3: continue
        cn = ipa_cn(w)[1] or w
        FRAMES.append({"sent":sent,"knock":real,"opts":opts,"cn":cn,"src":src})
        seen.add(wl)
    NEWWORDS = parse_new_words(d["new_words_raw"])
    PHONICS = parse_phonics(d["new_phonics_raw"])
    GRAMMAR = parse_grammar(d["new_grammar_raw"])
    PHRASE_CARDS = parse_phrase_cards(d["new_phrases_raw"], "\n".join(s["en"] for s in all_sents))
    counts = {"nw":len(NEWWORDS),"ph":len(PHONICS),"pz":len(PHRASE_CARDS),
              "gx":len(GRAMMAR),"fill":len(FRAMES)}
    return locals()

def build(num):
    bp = BOOK_MAP[str(num)]
    d = json.load(open(os.path.join(BOOKS, "%03d.json"%num), encoding="utf-8"))
    nd = build_ndata(d)
    s = open(TPL, encoding="utf-8").read()
    # 数据块
    blocks = {
        "CORE":nd["CORE"],"KEY":nd["KEY"],"ANIMALS":nd["ANIMALS"],"PHRASES":nd["PHRASES"],
        "SENTS":nd["SENTS"],"FRAMES":nd["FRAMES"],"NEWWORDS":nd["NEWWORDS"],
        "PHONICS":nd["PHONICS"],"PHRASE_CARDS":nd["PHRASE_CARDS"],"GRAMMAR":nd["GRAMMAR"],
    }
    for name, val in blocks.items():
        ph = "{{DATA_%s}}" % name
        if ph in s: s = s.replace(ph, js(val))
    s = s.replace("{{DATA_GLOSS}}", js(nd["GLOSS"]))
    s = s.replace("{{DATA_QPIC}}", js(nd["QPIC"]))
    s = s.replace("{{DATA_PAGE_IMGS}}", js(["pages_%d/p%02d.webp"%(num,k) for k in range(1,16)]))
    s = s.replace("{{SEG_TEXTS}}", js(nd["SEGS"]))
    # 新页每句一段，cnOf 应取第 i 句中文；模板默认按 2 句取段是 237 精修页专用
    s = s.replace("function cnOf(i){return SENTS.slice(2*i,2*i+2).filter(s=>s).map(s=>s.cn).join(' ');}",
                  "function cnOf(i){return SENTS[i]?SENTS[i].cn:'';}")
    # meta
    topic = TOPIC.get(str(num), d["title"])
    s = s.replace("{{TITLE}}", d["title"]).replace("{{ICON}}", "📘")
    s = s.replace("{{TOPIC}}", topic).replace("{{TOTAL_WORDS}}", str(d["total_words"]))
    s = s.replace("{{LS}}", d["LS"]).replace("{{BOOK_NO}}", str(num))
    cnt = nd["counts"]
    for k, v in [("NW",cnt["nw"]),("PH",cnt["ph"]),("PZ",cnt["pz"]),("GX",cnt["gx"]),("FILL",cnt["fill"])]:
        s = s.replace("{{CNT_%s}}" % k, str(v))
    # keypoint 占位符（8 个）
    kwstr = "、".join(x["w"] for x in nd["CORE"][:8])
    newstr = "、".join(x["word"] for x in nd["NEWWORDS"][:7])
    gramstr = "、".join(g["t"] for g in nd["GRAMMAR"][:3])
    # 模板里每段 keypoint 已带 <b>复习要点：</b>/<b>学习要点：</b> 标签，这里只写正文，避免标签重复
    kps = {
      0:"复习时故意遮住文字制造适度难度，逼大脑靠声音和图回忆。留意讲「%s」的重点句型。"%topic,
      1:"读出课文的顺序感和节奏，按主题一段一段连贯读，注意 Key Words（%s）在句中的连贯。"%kwstr,
      2:"本课新词围绕「%s」：%s。点卡片听发音、翻面看中文和例句，先读准再记牢。"%(topic,newstr or "见词卡"),
      3:"本课新增自然拼读内容，点卡片翻面看分类和例词，试着用拼读规则读出来。",
      4:"短语是现成的表达块，整块记整块用。展开例句看它们在课文里的真实用法。",
      5:"这一课重点看 %s 等语法点——结合课文例句体会用法。"%(gramstr or "本课语法"),
      6:"选词填空来自 Key Words（%s）和本课新单词，填对后跟读整句。"%kwstr,
      8:"用自己的话串起《%s》的主要内容，先敢说再说准，卡壳处回看词卡和例句。"%d["title"],
    }
    for k, v in kps.items():
        s = s.replace("{{KP_%d}}"%k, v)
    # 输出
    out = os.path.join(BASE, bp["html_path"].replace("/", os.sep))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out,"w",encoding="utf-8",newline="\r\n") as f: f.write(s)
    print("生成", bp["html"], len(s), "chars", nd["counts"], flush=True)
    return out

def check(files):
    r = subprocess.run(["node", os.path.join(_HERE,"check_frames.js")] + files, capture_output=True, text=True)
    print("  填空校验:", (r.stdout or r.stderr).strip()[:200], "rc=", r.returncode, flush=True)
    r2 = subprocess.run(["node", os.path.join(_HERE,"preflight.js")] + files,
                        capture_output=True, text=True)
    print("  发布前总检:", (r2.stdout or r2.stderr).strip()[:300], "rc=", r2.returncode, flush=True)
    return r.returncode, r2.returncode

def update_index():
    r = subprocess.run([sys.executable, os.path.join(_HERE,"update_index_all.py")], capture_output=True, text=True)
    print("  关联首页:", (r.stdout or r.stderr).strip()[:300], "rc=", r.returncode, flush=True)

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    no_index = "--no-index" in sys.argv
    if len(args) < 2:
        print("用法: python build_all.py <起始书号> <结束书号> [--no-index]"); sys.exit(2)
    lo, hi = int(args[0]), int(args[1])
    outs = []
    for n in range(lo, hi+1):
        try: outs.append(build(n))
        except Exception as e:
            print("FAIL", n, repr(e), flush=True)
    if outs:
        check(outs)
        if not no_index: update_index()
