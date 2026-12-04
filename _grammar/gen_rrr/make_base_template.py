# -*- coding: utf-8 -*-
"""以 237 为源生成纯净 base 模板：把游泳课专属文案/数据换成占位符。
输出：base_template.html + template_placeholders.json
生成新页时填空即可，杜绝残留「游泳/bubble/board」等旧文案。
"""
import os, re, json

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
RRR = os.path.join(BASE, "RRR", "10 Early 3 非虚构（蓝色）")
TPL = os.path.join(RRR, "237_Early 3_45_Learning to Swim.html")
OUT = os.path.join(_HERE, "base_template.html")
PH = os.path.join(_HERE, "template_placeholders.json")

s = open(TPL, encoding="utf-8").read()
ph = {}

# 1) 书名/标题/朗读（3 处）
s, n = re.subn(r'(<title>)[^<]*(</title>)', lambda m: m.group(1)+'{{TITLE}} · 复习'+m.group(2), s, count=1); ph['title']=n
s, n = re.subn(r'(class="title"[^>]*>)(?:<!--pnid:[^>]*-->)?[^<]*?Learning to Swim',
               lambda m: m.group(1)+'{{ICON}} {{TITLE}}', s, count=1); ph['h1']=n
s, n = re.subn(r'speak\("Learning to Swim",this\)', 'speak("{{TITLE}}",this)', s); ph['speak']=n
# 2) 主题徽章
s, n = re.subn(r'(主题\s*<b[^>]*>(?:<!--pnid:[^>]*-->)?)[^<]*(</b>)',
               lambda m: m.group(1)+'{{TOPIC}}'+m.group(2), s, count=1); ph['topic']=n
# 全书词数 badge
s, n = re.subn(r'(全书\s*<b[^>]*>(?:<!--pnid:[^>]*-->)?)\d+', lambda m: m.group(1)+'{{TOTAL_WORDS}}', s, count=1); ph['total_words']=n

# 3) keypoint：按 section 顺序，把 <b>标题：</b> 之后的正文整体换成占位符
sections = list(re.finditer(r'(<section\b[^>]*\bdata-s="(\d+)"[^>]*>)(.*?)(</section>)', s, re.S))
kp_count = 0
new_s = s
for sec in reversed(sections):
    sec_no = int(sec.group(2))
    body = sec.group(3)
    def kp_repl(m):
        global kp_count
        kp_count += 1
        return m.group(1) + m.group(2) + '{{KP_%d}}' % sec_no + m.group(4)
    nb = re.sub(r'(<div\b[^>]*class="keypoint"[^>]*>)(<b[^>]*>.*?</b>)(.*?)(</div>)', kp_repl, body, flags=re.S)
    new_s = new_s[:sec.start(3)] + nb + new_s[sec.end(3):]
s = new_s
ph['keypoints'] = kp_count

# 3b) segTexts() 第2步跟读正文 -> 占位符
s, n = re.subn(r'(function\s+segTexts\(\)\s*\{\s*return\s*)\[.*?\](\s*;\s*\})',
               lambda m: m.group(1)+'{{SEG_TEXTS}}'+m.group(2), s, flags=re.S); ph['seg_texts']=n
# 3c) LS / BOOK_NO 常量 -> 占位符
s, n = re.subn(r'(const\s+LS\s*=\s*)"[^"]*"', lambda m: m.group(1)+'"{{LS}}"', s); ph['LS']=n
s, n = re.subn(r'(const\s+BOOK_NO\s*=\s*)\d+', lambda m: m.group(1)+'{{BOOK_NO}}', s); ph['BOOK_NO']=n

# 3d) PAGE_IMGS -> 占位符；sync-desc 泛化
s, n = re.subn(r'(const\s+PAGE_IMGS\s*=\s*)\[.*?\](\s*;)', lambda m: m.group(1)+'{{DATA_PAGE_IMGS}}'+m.group(2), s, flags=re.S); ph['page_imgs']=n
s, n = re.subn(r'与 237 等课共用同一文件', '与本书各课共用同一文件', s); ph['sync_desc']=n

# 4) 数据块 -> 整体占位符
for name in ["CORE","KEY","ANIMALS","PHRASES","SENTS","FRAMES","GLOSS","QPIC","SEGS","NEWWORDS","PHONICS","PHRASE_CARDS","GRAMMAR"]:
    pat = r'(const\s+' + name + r'\s*=\s*)(\[.*?\]|\{.*?\})(\s*;)'
    s, n = re.subn(pat, lambda m, nm=name: m.group(1)+'{{DATA_'+nm+'}}'+m.group(3), s, flags=re.S)
    ph['data_'+name] = n

# 5) 步骤条计数（实际是 7 词 / 本课 1 个 / 6 条 / 10 题 等）
count_map = {
    r'(<div class="st">)\d+ 词(</div>)': ('{{CNT_NW}}', 'nw'),
    r'(<div class="st">)本课 \d+ 个(</div>)': ('{{CNT_PH}}', 'ph'),
    r'(<div class="st">)本课 \d+ 条(</div>)': ('{{CNT_PZ}}', 'pz'),
    r'(<div class="st">)\d+ 条(</div>)': ('{{CNT_GX}}', 'gx'),
    r'(<div class="st">)\d+ 题(</div>)': ('{{CNT_FILL}}', 'fill'),
}
for pat, (rep, key) in count_map.items():
    s, n = re.subn(pat, lambda m, r=rep: m.group(1)+r+m.group(2), s)
    ph['cnt_'+key] = n

with open(OUT,"w",encoding="utf-8",newline="\r\n") as f: f.write(s)
json.dump(ph, open(PH,"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("已生成:", OUT)
print("替换统计:", json.dumps(ph, ensure_ascii=False))
left = [w for w in ["Learning to Swim","学游泳","swim","bubble","board","find out how"] if w in s]
print("残留游泳专属词:", left)
