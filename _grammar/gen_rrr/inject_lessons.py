# -*- coding: utf-8 -*-
# 路径基于本文件位置推导，换设备/换会话可直接复用；PDF 根目录可用环境变量 PDFROOT 覆盖。
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
GEN = _HERE
RRR = os.path.join(BASE, "RRR", "10 Early 3 非虚构（蓝色）")
TPL_PATH = os.path.join(RRR, "237_Early 3_45_Learning to Swim.html")
WORK = os.path.join(GEN, "_work")
os.makedirs(WORK, exist_ok=True)
PDFROOT = os.environ.get("PDFROOT", r"D://YoYo//蒙彼利埃小学//英语//红火箭//红火箭原书PDF")

"""把 lesson_<num>.json 的数据块注入 237 模板，生成 217-233 互动页 HTML。
复用 gen_rrr 的块替换逻辑 + prepare_data 的 NEW/PH/PC/GRAMMAR 解析。
"""
import re, json, os, sys, subprocess, openpyxl

RRR = os.path.join(BASE, "RRR", "10 Early 3 非虚构（蓝色）")

TPL_PATH = os.path.join(RRR, "237_Early 3_45_Learning to Swim.html")
TPL = open(TPL_PATH, encoding="utf-8").read()

# ---------- 词库 & 拼读库 ----------
def load_words(path):
    s = open(path, encoding="utf-8").read()
    raw = re.search(r"const WORDS\s*=\s*(\[.*?\]);", s, re.S).group(1)
    raw = re.sub(r",\s*\]", "]", raw)
    return json.loads(raw)
VOCAB = load_words(os.path.join(BASE, "Vocabulary", "vocabulary.html"))
VIDX = {w["word"].lower(): w for w in VOCAB}
PHONICS_LIB = load_words(os.path.join(BASE, "Phonics", "phonics.html"))

EMOJI = {
 'rabbit':'🐰','mouse':'🐭','kangaroo':'🦘','horse':'🐴','giraffe':'🦒','hippo':'🦛',
 'elephant':'🐘','whale':'🐋','animal':'🐾','whisker':'🐱','trunk':'🐘','tusk':'🐘',
 'builder':'👷','artist':'🎨','doctor':'👨‍⚕️','nurse':'👩‍⚕️','farmer':'👨‍🌾','pilot':'✈️',
 'author':'✍️','puppy':'🐶','dog':'🐶','owner':'🧑','sled':'🛷','bicycle':'🚲','brakes':'🛑',
 'tooth':'🦷','sheep':'🐑','cow':'🐄','beaver':'🦫','rat':'🐀','beak':'🐦','tortoise':'🐢',
 'chocolate':'🍫','tree':'🌳','bean':'🫘','pod':'🌱','box':'📦','sack':'🧳','factory':'🏭',
 'bone':'🦴','dinosaur':'🦖','claw':'🐾','alligator':'🐊','digger':'🚜','road':'🛣️',
 'bridge':'🌉','bulldozer':'🚜','dirt':'🟤','metal':'⚙️','roller':'🛞','truck':'🚚',
 'music':'🎵','band':'🎺','ballet':'🩰','stage':'🎭','fan':'🪭','drum':'🥁','world':'🌍',
 'seed':'🌰','wind':'💨','earth':'🌍','root':'🌱','shoot':'🌱','wool':'🧶','fur':'🐾',
 'mask':'😷','bee':'🐝','beekeeper':'🐝','diver':'🤿','germ':'🦠','astronaut':'👨‍🚀',
 'rule':'📋','street':'🛣️','car':'🚗','paper':'📄','wood':'🪵','tyre':'🛞','cotton':'☁️',
 'cloth':'🧵','sand':'🏖️','air':'💨','storm':'⛈️','tornado':'🌪️','kite':'🪁','leaf':'🍃',
 'pigeon':'🕊️','message':'✉️','letter':'✉️','coconut':'🥥','camel':'🐫','donkey':'🫏',
 'lighthouse':'🗼','tower':'🗼','stair':'🪜','fog':'🌫️','horn':'📯','ship':'🚢','sea':'🌊',
}

# ---------- xlsx ----------
wb = openpyxl.load_workbook(os.path.join(BASE, "红火箭读本正文汇总.xlsx"), read_only=True, data_only=True)
ROWS = {}
for r in wb["正文汇总"].iter_rows(min_row=2, values_only=True):
    m = re.match(r"^(\d+)_", str(r[0] or ""))
    if m: ROWS[int(m.group(1))] = r
wb.close()

# ---------- 块替换（来自 build_html.py） ----------
def find_block(s, name):
    m = re.search(r"const\s+" + name + r"\s*=\s*\[", s)
    if not m: return None
    start = m.start(); depth = 0; in_str = None; esc = False; end = None
    for i in range(m.end() - 1, len(s)):
        c = s[i]
        if in_str:
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == in_str: in_str = None
        else:
            if c in ('"', "'", "`"): in_str = c
            elif c == "[": depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0: end = i + 1; break
    if end and end < len(s) and s[end] == ";": end += 1
    return (start, end, s[start:end]) if end else None

def replace_block(s, name, expr):
    b = find_block(s, name)
    if not b: raise RuntimeError("块未找到:" + name)
    return s[:b[0]] + expr + s[b[1]:]

def replace_segtexts(s, arr_js):
    m = re.search(r"(function segTexts\(\)\s*\{\s*return\s*)(\[.*?\])(\s*;?\s*\})", s, re.S)
    if not m: raise RuntimeError("segTexts 未找到")
    return s[:m.start(2)] + arr_js + s[m.end(2):]

def js(s): return json.dumps(s, ensure_ascii=False)

def parse_items(cell):
    out = []
    for line in str(cell or "").split("\n"):
        line = line.strip()
        m = re.match(r"^\d+[、.]\s*(.+)$", line)
        if m: out.append(m.group(1).strip())
    return out

def parse_new_words(cell):
    out = []
    for line in str(cell or "").split("\n"):
        line = line.strip()
        if "：" not in line: continue
        pos, rest = line.split("：", 1)
        for w in re.split(r"[、,，]", rest):
            w = w.strip()
            if not w or w == "—": continue
            info = VIDX.get(w.lower()) or VIDX.get(w.lower().rstrip("s"))
            d = dict(info) if info else {"word": w, "abbr": "", "ipa": "", "meaning": "", "en": "", "morph": "", "exs": [], "pic": ""}
            # pic 路径：词库存相对 Vocabulary 的路径，页面在 RRR 子目录需加前缀
            if d.get("pic") and not d["pic"].startswith("../"):
                d["pic"] = "../../Vocabulary/" + d["pic"]
            d["emoji"] = EMOJI.get(w, "")
            out.append(d)
    return out

def parse_phonics(cell):
    cards = []
    for item in parse_items(cell):
        name = item; examples = []; notes = []
        if "：" in item: name, rest = item.split("：", 1)
        elif ":" in item: name, rest = item.split(":", 1)
        else: rest = ""
        name = name.strip()
        rest = re.sub(r"（([^）]*)）", lambda m: (notes.append(m.group(1)) or ""), rest)
        examples = [w.strip() for w in re.split(r"[、,，]", rest) if w.strip()]
        key = name.replace(" ", "")
        lib = next((w for w in PHONICS_LIB if w["name"].replace(" ", "") == key or key in w["name"].replace(" ", "")), None)
        if lib:
            letter, ipa, cat, sub = lib.get("letter",""), lib.get("ipa",""), lib.get("cat",""), lib.get("sub","")
            if not examples: examples = lib.get("examples", [])
            if not notes: notes = lib.get("notes", [])
        else:
            mm = re.match(r"^(.+?)\s*(/.*?/)\s*$", name)
            letter, ipa = (mm.group(1).strip(), mm.group(2).strip()) if mm else (name, "")
            cat, sub = "拼读规则", ""
        cards.append({"name":name,"letter":letter,"ipa":ipa,"cat":cat,"sub":sub,
                      "examples":examples,"notes":notes,"count":len(examples)})
    return cards

def parse_phrase_cards(cell, sents_text):
    cards = []
    for item in parse_items(cell):
        m = re.match(r"^(.+?)（(.+?)）$", item)
        p, cn = (m.group(1).strip(), m.group(2).strip()) if m else (item, "")
        full = ""
        for line in str(sents_text or "").split("\n"):
            if p.lower() in line.lower() and "：" in line:
                full = line.split("：", 1)[1].strip(); break
        cards.append({"p":p,"cn":cn,"full":full,"e":"🔗"})
    return cards

def parse_grammar(cell):
    cards = []
    for item in parse_items(cell):
        if "：" in item: t, body = item.split("：", 1)
        elif ":" in item: t, body = item.split(":", 1)
        else: t, body = item, ""
        t = t.strip(); body = body.strip()
        tag = t.split()[0] if t else "语法点"
        body_html = "课文例句：<b>" + body.replace("<","&lt;").replace(">","&gt;") + "</b>" if body else "结合课文体会这个语法点的用法。"
        cards.append({"t":t,"tag":tag,"body":body_html})
    return cards

# ---------- 主题中文（人工映射） ----------
TOPIC = {
 217:"动物的大小",218:"人们的工作",219:"一本书是怎么做的",220:"小狗上学",221:"推和拉",
 222:"牙齿",223:"巧克力从哪里来",224:"霸王龙",225:"修路",226:"跳舞吧",
 227:"植物的生命周期",228:"面具",229:"交通规则",230:"这些东西用什么做的",231:"风",
 232:"工作动物",233:"灯塔",
}
ICON = {
 217:"🐘",218:"👷",219:"📖",220:"🐶",221:"💪",222:"🦷",223:"🍫",224:"🦖",225:"🚜",
 226:"💃",227:"🌱",228:"😷",229:"🚦",230:"🧱",231:"💨",232:"🐫",233:"🗼",
}

def get_section(s, idx):
    m = re.search(r'(<section\b[^>]*\bdata-s="' + str(idx) + r'"[^>]*>)(.*?)(</section>)', s, re.S)
    return m

def set_keypoint(s, idx, text):
    """替换 section idx 里 keypoint div 的正文（保留 <b>标题：</b>）"""
    m = get_section(s, idx)
    if not m: return s
    sec = m.group(2)
    kp = re.search(r'(<div\b[^>]*class="keypoint"[^>]*>)(<b[^>]*>.*?</b>)(.*?)(</div>)', sec, re.S)
    if not kp: return s
    txt = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # 去掉正文里重复的"复习要点：/学习要点："前缀（<b>标题：</b>已带）
    txt = re.sub(r'^(复习要点：|学习要点：|说明：)', '', txt)
    new_sec = sec[:kp.start()] + kp.group(1) + kp.group(2) + txt + kp.group(4) + sec[kp.end():]
    return s[:m.start(2)] + new_sec + s[m.end(2):]

def apply_meta(s, num, d, counts, r):
    title = d["title"]
    topic = TOPIC.get(num, title)
    keyw = [x["w"] for x in d["CORE"]]
    keys = [x["w"] for x in d["KEY"]]
    nws = [x["word"] for x in parse_new_words(r[10])]
    gram = [g["t"] for g in parse_grammar(r[13])]
    # 书名标题（237 是 Learning to Swim）
    s = re.sub(r'(class="title"[^>]*>)(?:<!--pnid:[^>]*-->)?[^<]*?Learning to Swim',
               lambda m: m.group(1) + ICON.get(num,"📘") + " " + title, s, count=1)
    s = s.replace('speak("Learning to Swim",this)', 'speak("%s",this)' % title)
    # 主题徽章
    s = re.sub(r'(主题\s*<b[^>]*>(?:<!--pnid:[^>]*-->)?)[^<]*(</b>)',
               lambda m: m.group(1) + topic + m.group(2), s, count=1)
    # 全书词数 badge
    s = re.sub(r'(class="badge"[^>]*>全书\s*<b[^>]*>(?:<!--pnid:[^>]*-->)?)\d+',
               lambda m: m.group(1) + str(d["total_words"]), s, count=1)
    # 步骤条计数
    for old, new in [
        ('<div class="st">6 词</div>', '<div class="st">%d 词</div>' % counts["nw"]),
        ('<div class="st">本课 0 个</div>', '<div class="st">本课 %d 个</div>' % counts["ph"]),
        ('<div class="st">本课 0 条</div>', '<div class="st">本课 %d 条</div>' % counts["pz"]),
        ('<div class="st">4 条</div>', '<div class="st">%d 条</div>' % counts["gx"]),
        ('<div class="st">15 题</div>', '<div class="st">%d 题</div>' % counts["fill"]),
        ("本课新单词 × 6", "本课新单词 × %d" % counts["nw"]),
        ("15 道选词填空题", "%d 道选词填空题" % counts["fill"]),
    ]:
        s = s.replace(old, new)
    s = s.replace("按主题分 3 段连贯朗读", "按主题分段连贯朗读")
    # 逐 section 替换 keypoint 文案（本书相关）
    kwstr = "、".join(keyw[:8])
    newstr = "、".join(nws[:7])
    gramstr = "、".join(gram[:3])
    kps = {
      0: "复习要点：复习时故意\"遮住文字\"制造适度难度，逼大脑靠声音和图回忆。注意听本课反复出现的重点句型，读出讲「%s」的语气。" % topic,
      1: "复习要点：读出课文的顺序感和节奏，按主题一段一段连贯读，不要一句一停。留意 Key Words（%s）在句子里的连贯。" % kwstr,
      2: "学习要点：本课新词围绕「%s」：%s。点卡片听发音、翻面看中文和例句，先读准再记牢。" % (topic, newstr or "见词卡"),
      4: "学习要点：短语是「现成的表达块」，整块记整块用。展开例句看它们在课文里的真实用法，再跟读两遍。",
      5: "学习要点：这一课重点看 %s 等语法点——结合课文例句体会用法，读出准确的语气。" % (gramstr or "本课语法"),
      6: "复习要点：选词填空来自 Key Words（%s）和本课新单词。填对后跟读整句，把课文句子说顺。" % kwstr,
      8: "复习要点：用自己的话串起《%s》的主要内容，先敢说、再说准；遇到卡壳的地方回看词卡和例句。" % title,
    }
    for idx, txt in kps.items():
        s = set_keypoint(s, idx, txt)
    # 全局清理 keypoint 里 <b>标题：</b>后重复的相同前缀
    for label in ["复习要点：", "学习要点：", "说明："]:
        s = s.replace("</b>" + label, "</b>")
    return s

def build(num):
    d = json.load(open(os.path.join(WORK, "lesson_%d.json" % num), encoding="utf-8"))
    r = ROWS[num]
    s = TPL
    # 数据块
    for name in ["CORE","KEY","ANIMALS","PHRASES","SENTS","PAGE_IMGS","FRAMES"]:
        s = replace_block(s, name, "const " + name + "=" + js(d[name]) + ";")
    s = replace_segtexts(s, js(d["SEGS"]))
    # NEWWORDS/PHONICS/PHRASE_CARDS/GRAMMAR
    nw = parse_new_words(r[10]); ph = parse_phonics(r[14])
    pc = parse_phrase_cards(r[11], r[3]); gr = parse_grammar(r[13])
    s = replace_block(s, "NEWWORDS", "const NEWWORDS=" + js(nw) + ";")
    s = replace_block(s, "PHONICS", "const PHONICS=" + js(ph) + ";")
    s = replace_block(s, "PHRASE_CARDS", "const PHRASE_CARDS=" + js(pc) + ";")
    s = replace_block(s, "GRAMMAR", "const GRAMMAR=" + js(gr) + ";")
    # GLOSS（对象块，非数组）
    s = re.sub(r"const GLOSS\s*=\s*\{.*?\n\};", "const GLOSS=" + js(d["GLOSS"]) + ";", s, count=1, flags=re.S)
    # QPIC（对象块）
    s = re.sub(r"const QPIC\s*=\s*\{.*?\n\};", "const QPIC=" + js(d["QPIC"]) + ";", s, count=1, flags=re.S)
    # LS / BOOK_NO
    s = re.sub(r'const LS\s*=\s*"[^"]+"', 'const LS="' + d["LS"] + '"', s, count=1)
    s = re.sub(r'const BOOK_NO\s*=\s*\d+', 'const BOOK_NO = ' + str(num), s, count=1)
    # title
    s = re.sub(r"<title[^>]*>.*?</title>", "<title>" + d["title"] + " · 复习版互动学习</title>", s, count=1, flags=re.S)
    # 文案
    counts = {"nw":len(nw),"ph":len(ph),"pz":len(pc),"gx":len(gr),"fill":len(d["FRAMES"])}
    s = apply_meta(s, num, d, counts, r)

    # 输出文件名：沿用现有命名规范
    fname = "%d_Early 3_%d_%s.html" % (num, num - 192, re.sub(r'[^\w ]', '', d["title"]).replace(" ", "_"))
    # 从总表目录名取准确标题
    for dd in os.listdir(os.path.join(BASE, "RRR")):
        pass
    dirs = os.listdir(r"D:\YoYo\蒙彼利埃小学\英语\红火箭\红火箭原书PDF\10 Early 3 非虚构（蓝色）")
    srcdir = next((x for x in dirs if x.startswith("%d_" % num)), None)
    if srcdir:
        fname = srcdir + ".html"
    out = os.path.join(RRR, fname)
    with open(out, "w", encoding="utf-8", newline="\r\n") as f: f.write(s)
    print("生成", fname, len(s), "chars", "counts", counts)
    # FRAMES 校验
    checker = os.path.join(GEN, "check_frames.js")
    rr = subprocess.run(["node", checker, out], capture_output=True, text=True)
    print("  校验:", (rr.stdout or rr.stderr or "").strip()[:300], "rc=", rr.returncode)
    return out

if __name__ == "__main__":
    nums = [int(x) for x in sys.argv[1:]] or list(range(217, 234))
    for n in nums:
        try: build(n)
        except Exception as e:
            print("FAIL", n, repr(e)); raise
