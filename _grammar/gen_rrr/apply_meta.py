# -*- coding: utf-8 -*-
"""对生成的html应用课程特定展示文案(meta.py)。
按 section data-s 定位,替换: 可见标题/徽章/步骤条计数/step-meta/keypoint/step-desc中的课程特定词。
"""
import re, sys, os
from meta import META

BASE = r"D:\YoYo\YoYo-study\YoYo-study"
RRR = os.path.join(BASE, "RRR")
FILES = {
 234:"234_Early 3_42_Caterpillar to Butterfly.html",
 236:"236_Early 3_44_Learn About Birds_review.html",
 237:"237_Early 3_45_Learning to Swim.html",
 238:"238_Early 3_46_Look in the Mirror.html",
 239:"239_Early 3_47_Ringing Bells.html",
 240:"240_Early 3_48_Water from Rain.html",
}

def esc(s):
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def repl_once(s, old, new, tag):
    n = s.count(old)
    if n != 1:
        print(f"  WARN [{tag}] count={n}")
        return s
    return s.replace(old, new, 1)

def get_section(s, idx):
    """定位 <section ... data-s="idx"> ... </section> 的span"""
    m = re.search(r'(<section\b[^>]*\bdata-s="' + str(idx) + r'"[^>]*>)(.*?)(</section>)', s, re.S)
    return m if m else None

def apply(num):
    meta = META[num]
    path = os.path.join(RRR, FILES[num])
    s = open(path, encoding="utf-8").read()

    # 1) 可见标题: <span ... class="title">...emoji 书名</span>
    s = re.sub(r'(class="title"[^>]*>)(?:<!--pnid:[^>]*-->)?[^<]*?' + re.escape("Good Things from Trees"),
               lambda m: m.group(1) + meta["icon"] + " " + meta["title"], s, count=1)
    # 若上面因结构没匹配到, 用更宽松的: title span 内整段
    if "Good Things from Trees" in s:
        s = re.sub(r'(<span[^>]*class="title"[^>]*>)(.*?)(</span>)',
                   lambda m: m.group(1) + "<!--pnid:WP8nBkVjnodF3XEIvNWmZi-->" + meta["icon"] + " " + meta["title"] + m.group(3),
                   s, count=1, flags=re.S)

    # 2) 书名发音按钮 speak()
    s = repl_once(s, 'speak("Good Things from Trees",this)', 'speak("' + meta["title"] + '",this)', "titleSpeak")
    # 3) 主题徽章
    s = repl_once(s, "树木给我们的馈赠", meta["topic"], "topic")

    # 3) 全书词数 badge: '<b ...><!--pnid:...-->122</b>' -> 新数(只替换badge里的122, 全局唯一)
    s = re.sub(r'(class="badge"[^>]*>全书\s*<b[^>]*>(?:<!--pnid:[^>]*-->)?)\d+',
               lambda m: m.group(1) + meta["total_words"], s, count=1)

    # 4) 步骤条计数 (.st)
    c = meta["counts"]
    st_map = {
        "6 词": f'{c["nw"]} 词',
        "本课 0 个": (f'本课 {c["ph"]} 个'),
        "本课 0 条": (f'本课 {c["pz"]} 条'),
        "4 条": f'{c["gx"]} 条',
        "15 题": f'{c["fill"]} 题',
    }
    # 只在步骤条区(data-s 的 .step)替换; 这些短串在文件里可能多处, 用带上下文
    s = repl_once(s, '<div class="st">6 词</div>', f'<div class="st">{c["nw"]} 词</div>', "st-nw")
    s = repl_once(s, '<div class="st">本课 0 个</div>', f'<div class="st">本课 {c["ph"]} 个</div>', "st-ph")
    s = repl_once(s, '<div class="st">本课 0 条</div>', f'<div class="st">本课 {c["pz"]} 条</div>', "st-pz")
    s = repl_once(s, '<div class="st">4 条</div>', f'<div class="st">{c["gx"]} 条</div>', "st-gx")
    s = repl_once(s, '<div class="st">15 题</div>', f'<div class="st">{c["fill"]} 题</div>', "st-fill")

    # 5) step-meta 词数 chip
    s = repl_once(s, "本课新单词 × 6", f'本课新单词 × {c["nw"]}', "meta-nw")
    s = repl_once(s, "15 道选词填空题", f'{c["fill"]} 道选词填空题', "meta-fill")

    # 6) keypoint 内容(按 section)
    kp = meta["keypoint"]
    for idx, text in kp.items():
        sec = get_section(s, idx)
        if not sec:
            print(f"  WARN section {idx} 未找到")
            continue
        sec_html = sec.group(2)
        # 找 keypoint div, 保留开头 <b...>标题：</b>, 替换其后文本到 </div>
        kp_m = re.search(r'(<div\b[^>]*class="keypoint"[^>]*>)(<b[^>]*>.*?</b>)(.*?)(</div>)', sec_html, re.S)
        if not kp_m:
            print(f"  WARN section {idx} keypoint未找到")
            continue
        new_kp = kp_m.group(1) + kp_m.group(2) + esc(text) + kp_m.group(4)
        new_sec = sec_html[:kp_m.start()] + new_kp + sec_html[kp_m.end():]
        s = s[:sec.start(2)] + new_sec + s[sec.end(2):]

    # 7) step3 自然拼读说明: 有拼读点时改写, 无拼读点保留原文
    if c["ph"] > 0:
        sec3 = get_section(s, 3)
        if sec3:
            sec_html = sec3.group(2)
            kp_m = re.search(r'(<div\b[^>]*class="keypoint"[^>]*>)(<b[^>]*>.*?</b>)(.*?)(</div>)', sec_html, re.S)
            if kp_m:
                txt = (f'本课新增 {c["ph"]} 个自然拼读点，点卡片翻面看分类和例词；'
                       f'点例词小卡片听发音，试着用拼读规则把例词读出来，再点「会 / 半熟 / 忘了」打标。')
                new_kp = kp_m.group(1) + kp_m.group(2) + txt + kp_m.group(4)
                new_sec = sec_html[:kp_m.start()] + new_kp + sec_html[kp_m.end():]
                s = s[:sec3.start(2)] + new_sec + s[sec3.end(2):]

    # 8) step-desc 里的课程特定数字(按 section) - 目前只处理通用化的"按主题分 3 段"
    s = repl_once(s, "按主题分 3 段连贯朗读", "按主题分段连贯朗读", "desc-seg")

    with open(path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(s)
    print("应用meta", FILES[num])
    left = "Good Things from Trees" in s
    print("  残留旧书名:", left)

if __name__ == "__main__":
    nums = [int(x) for x in sys.argv[1:]] or list(META.keys())
    for n in nums:
        apply(n)
