# -*- coding: utf-8 -*-
"""从旧四步html提取课程数据块，供套用235十步模板。
输出: _grammar/gen_rrr/data_234.json 等
"""
import re, json, os, sys

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
OUT = os.path.join(BASE, "_grammar", "gen_rrr")
os.makedirs(OUT, exist_ok=True)

FILES = {
    234: "RRR/234_Early 3_42_Caterpillar to Butterfly.html",
    236: "RRR/236_Early 3_44_Learn About Birds_review.html",
    237: "RRR/237_Early 3_45_Learning to Swim.html",
}

def grab_array(s, name):
    """提取 const NAME=[...]; 的原始JS片段(含[])，用括号配对找结尾"""
    m = re.search(r"const\s+" + name + r"\s*=\s*\[", s)
    if not m:
        return None
    start = m.end() - 1  # 指向 [
    depth = 0
    in_str = None
    esc = False
    for i in range(start, len(s)):
        c = s[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == in_str:
                in_str = None
        else:
            if c in ('"', "'", "`"):
                in_str = c
            elif c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    return s[start:i+1]
    return None

for num, rel in FILES.items():
    s = open(os.path.join(BASE, rel), encoding="utf-8").read()
    d = {"num": num}
    for name in ["CORE", "KEY", "ANIMALS", "PHRASES", "SENTS", "PAGE_IMGS", "FRAMES", "TOPICS"]:
        arr = grab_array(s, name)
        d[name] = arr
        print(num, name, "OK" if arr else "MISS", (len(arr) if arr else 0))
    # segTexts
    m = re.search(r"function segTexts\(\)\s*\{.*?return\s*(\[.*?\]);?\s*\}", s, re.S)
    d["SEGS"] = m.group(1) if m else None
    print(num, "SEGS", "OK" if m else "MISS")
    # title
    m = re.search(r"<title[^>]*>(.*?)</title>", s, re.S)
    d["title"] = m.group(1).strip() if m else ""
    # LS
    m = re.search(r'const LS\s*=\s*"([^"]+)"', s)
    d["LS"] = m.group(1) if m else ""
    with open(os.path.join(OUT, "old_%d.json" % num), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    print("saved old_%d.json\n" % num)
