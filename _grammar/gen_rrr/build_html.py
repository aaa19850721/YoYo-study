# -*- coding: utf-8 -*-
"""以235十步页为模板，生成各课完整html。
替换: title/CORE/KEY/ANIMALS/PHRASES/SENTS/PAGE_IMGS/FRAMES/segTexts/NEWWORDS/PHONICS/PHRASE_CARDS/GRAMMAR/LS
+ step文案(词数、具体词句、keypoint)。
234/236/237: 课程数据取自各自旧文件(old_*.json); 238/239/240: 课程数据从xlsx构造(new_*.json)。
"""
import re, json, os, sys

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
RRR = os.path.join(BASE, "RRR")
GEN = os.path.join(BASE, "_grammar", "gen_rrr")
os.makedirs(GEN, exist_ok=True)

LESSON_FILES = {
    234: "234_Early 3_42_Caterpillar to Butterfly.html",
    236: "236_Early 3_44_Learn About Birds_review.html",
    237: "237_Early 3_45_Learning to Swim.html",
    238: "238_Early 3_46_Look in the Mirror.html",
    239: "239_Early 3_47_Ringing Bells.html",
    240: "240_Early 3_48_Water from Rain.html",
}

# 读取235模板
TPL = open(os.path.join(RRR, "235_Early 3_43_Good Things from Trees.html"), encoding="utf-8").read()

def find_block(s, name):
    """找 const NAME=[...]; 完整片段(含const前缀与结尾];)"""
    m = re.search(r"const\s+" + name + r"\s*=\s*\[", s)
    if not m:
        return None
    start = m.start()
    depth = 0; in_str = None; esc = False; end = None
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
                if depth == 0:
                    end = i + 1
                    break
    # 吞掉结尾的分号
    if end and end < len(s) and s[end] == ";":
        end += 1
    return (start, end, s[start:end]) if end else None

def replace_block(s, name, new_expr):
    b = find_block(s, name)
    if not b:
        raise RuntimeError("块未找到: " + name)
    return s[:b[0]] + new_expr + s[b[1]:]

def replace_segtexts(s, new_arr_js):
    m = re.search(r"(function segTexts\(\)\s*\{\s*return\s*)(\[.*?\])(\s*;?\s*\})", s, re.S)
    if not m:
        raise RuntimeError("segTexts未找到")
    return s[:m.start(2)] + new_arr_js + s[m.end(2):]

def load_json(p):
    return json.load(open(p, encoding="utf-8"))

def build(num):
    s = TPL
    blocks = load_json(os.path.join(GEN, "blocks_%d.json" % num))
    title = blocks["title"]

    # 课程基础数据
    src_kind = "old" if os.path.exists(os.path.join(GEN, "old_%d.json" % num)) else "new"
    if src_kind == "old":
        base = load_json(os.path.join(GEN, "old_%d.json" % num))
        for name in ["CORE", "KEY", "ANIMALS", "PHRASES", "SENTS", "PAGE_IMGS", "FRAMES"]:
            s = replace_block(s, name, "const " + name + "=" + base[name] + ";")
        s = replace_segtexts(s, base["SEGS"])
        LS = base["LS"]
    else:
        base = load_json(os.path.join(GEN, "new_%d.json" % num))
        for name in ["CORE", "KEY", "ANIMALS", "PHRASES", "SENTS", "PAGE_IMGS", "FRAMES"]:
            s = replace_block(s, name, "const " + name + "=" + base[name] + ";")
        s = replace_segtexts(s, base["SEGS"])
        LS = base["LS"]

    # 4个新模块
    s = replace_block(s, "NEWWORDS", blocks["NEWWORDS"])
    s = replace_block(s, "PHONICS", blocks["PHONICS"])
    s = replace_block(s, "PHRASE_CARDS", blocks["PHRASE_CARDS"])
    s = replace_block(s, "GRAMMAR", blocks["GRAMMAR"])

    # localStorage key
    s = re.sub(r'const LS\s*=\s*"[^"]+"', 'const LS="' + LS + '"', s, count=1)

    # title
    s = re.sub(r"<title[^>]*>.*?</title>",
               "<title>" + title + " · 复习版互动学习</title>", s, count=1, flags=re.S)

    # LESSON_KEY 由文件名自动取, 无需改

    out_path = os.path.join(RRR, LESSON_FILES[num])
    with open(out_path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(s)
    print("生成", LESSON_FILES[num], len(s), "chars", "src=" + src_kind)

    # 生成后立即校验第七步填空题：knock 必须真在 sent 中、答案在 opts、选项不重复。
    # 失败抛错阻止继续，避免把坏题发布出去。详见 check_frames.js / 技能 rrr-fill-blank-check。
    import subprocess
    checker = os.path.join(GEN, "check_frames.js")
    try:
        r = subprocess.run(["node", checker, out_path], capture_output=True, text=True)
    except FileNotFoundError:
        print("  ⚠️ 未找到 node，跳过 FRAMES 自动校验")
        return out_path
    if r.returncode != 0:
        raise RuntimeError("FRAMES 校验未通过：\n" + (r.stdout or "") + (r.stderr or ""))
    print("  ✅", (r.stdout or "").strip())
    return out_path

if __name__ == "__main__":
    nums = [int(x) for x in sys.argv[1:]] or [234, 236, 237, 238, 239, 240]
    for n in nums:
        build(n)
