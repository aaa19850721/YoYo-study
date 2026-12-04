# -*- coding: utf-8 -*-
"""从正文 SEGS + 词库构建高质量 GLOSS 词条表（供 build_all.py 调用）。

规范对齐 237 精修页（rrr-step2-gloss-card 技能）：
- 收录：名词/动词/形容词/副词/数词/限定词 + 正文中的固定搭配短语
- 排除：代词、介词、连词、不定式 to、单字母（X is for X）、be 动词孤立形式
- 词性文案：n. 名词 / v. 动词 / adj. 形容词 / adv. 副词 / det. 限定词 / num. 数词
  短语：phr. v. 动词短语 / phr. 名词短语 / phr. 介词短语 / phr. 副词短语 / phr. 动词短语
- IPA/中文来自词库 WORD_INDEX；词形变化回查词干；功能词用默认表兜底
"""
import re

# 词库 abbr -> 规范词性文案；None=排除
POS_LABEL = {
    'n.': 'n. 名词', 'v.': 'v. 动词', 'adj.': 'adj. 形容词', 'adv.': 'adv. 副词',
    'num.': 'num. 数词', 'det.': 'det. 限定词', 'art.': 'det. 限定词',
    'v./n.': 'v./n. 动词/名词', 'n./v.': 'v./n. 动词/名词',
    'pron.': None, 'prep.': None, 'conj.': None, 'int.': None,
    'aux.': None, 'modal.': None, 'v.aux.': None,
}
# POS_MAP 中文单字 -> 规范词性（词库缺 abbr 时用）
POS_CN = {
    '名': 'n. 名词', '动': 'v. 动词', '形': 'adj. 形容词', '副': 'adv. 副词',
    '数': 'num. 数词', '限定': 'det. 限定词', '冠': 'det. 限定词',
    '代': None, '介': None, '连': None, '叹': None, '助动': None, '情态': None,
}
# 正文高频功能词兜底（技能默认表）
DEFAULT = {
    'will': ('/wɪl/', 'v. 动词', '将；会（助动词）'),
    'have': ('/hæv/', 'v. 动词', '有；拥有'),
    'good': ('/ɡʊd/', 'adj. 形容词', '好的'),
    'little': ('/ˈlɪtl/', 'adj. 形容词', '小的；一点'),
    'big': ('/bɪɡ/', 'adj. 形容词', '大的'),
    'a': ('/ə/', 'det. 限定词', '一个；某一'),
    'an': ('/ən/', 'det. 限定词', '一个；某一'),
    'the': ('/ðə/', 'det. 限定词', '这个；那个'),
    'your': ('/jɔː(r)/', 'det. 限定词', '你的；你们的'),
    'some': ('/sʌm/', 'det. 限定词', '一些；某个'),
    'then': ('/ðen/', 'adv. 副词', '然后'),
    'too': ('/tuː/', 'adv. 副词', '也；太'),
    'not': ('/nɒt/', 'adv. 副词', '不（表示否定）'),
    'very': ('/ˈveri/', 'adv. 副词', '非常；很'),
    'now': ('/naʊ/', 'adv. 副词', '现在'),
    'here': ('/hɪə(r)/', 'adv. 副词', '这里；在这里'),
    'there': ('/ðeə(r)/', 'adv. 副词', '那里；在那里'),
    'up': ('/ʌp/', 'adv. 副词', '向上'),
    'down': ('/daʊn/', 'adv. 副词', '向下'),
    'out': ('/aʊt/', 'adv. 副词', '出去；在外面'),
    'back': ('/bæk/', 'adv. 副词', '回来；向后'),
    'again': ('/əˈɡen/', 'adv. 副词', '再一次'),
    'fast': ('/fɑːst/', 'adj. 形容词', '快的；快速地'),
    'slow': ('/sləʊ/', 'adj. 形容词', '慢的'),
    'hot': ('/hɒt/', 'adj. 形容词', '热的'),
    'cold': ('/kəʊld/', 'adj. 形容词', '冷的'),
    'new': ('/njuː/', 'adj. 形容词', '新的'),
    'old': ('/əʊld/', 'adj. 形容词', '旧的；老的'),
}
# 明确排除的虚词/功能词（即使词库有）
EXCLUDE = {
    'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them',
    'my', 'his', 'its', 'our', 'their', 'this', 'that', 'these', 'those',
    'who', 'what', 'where', 'when', 'why', 'how', 'which',
    'in', 'on', 'at', 'for', 'of', 'to', 'with', 'from', 'by', 'into', 'over', 'under',
    'and', 'or', 'but', 'so', 'because', 'if', 'than',
    'is', 'am', 'are', 'was', 'were', 'be', 'been', 'being', 'has', 'do', 'does', 'did',
    'can', 'could', 'will', 'would', 'shall', 'should', 'may', 'might', 'must',
    "can't", "don't", "doesn't", "isn't", "aren't", "it's", "i'm", "let's",
    'a', 'an', 'the',  # 限定词在技能中可收，但正文里过密，交给 DEFAULT 单独控制
}
# 单字母（X is for X 句型）
SINGLE = re.compile(r'^[a-z]$')


# 常见不规则动词/be动词词形 -> 原形（词库多只收原形）
IRREGULAR = {
    'has': 'have', 'had': 'have', 'was': 'be', 'were': 'be', 'is': 'be', 'are': 'be',
    'sent': 'send', 'made': 'make', 'took': 'take', 'gave': 'give', 'came': 'come',
    'went': 'go', 'gone': 'go', 'saw': 'see', 'seen': 'see', 'ate': 'eat', 'eaten': 'eat',
    'got': 'get', 'said': 'say', 'told': 'tell', 'found': 'find', 'bought': 'buy',
    'brought': 'bring', 'thought': 'think', 'ran': 'run', 'fell': 'fall', 'felt': 'feel',
    'kept': 'keep', 'left': 'leave', 'put': 'put', 'read': 'read', 'wrote': 'write',
    'children': 'child', 'men': 'man', 'women': 'woman', 'feet': 'foot', 'teeth': 'tooth',
}

def _stem(w):
    """词形还原候选：原词 + 不规则映射 + 去 s/es/ed/ing + 去双写尾。"""
    c = [w]
    if w in IRREGULAR:
        c.append(IRREGULAR[w])
    if w.endswith('ies') and len(w) > 4:
        c.append(w[:-3] + 'y')
    if w.endswith('es') and len(w) > 3:
        c.append(w[:-2]); c.append(w[:-1])
    if w.endswith('s') and len(w) > 3 and not w.endswith('ss'):
        c.append(w[:-1])
    if w.endswith('ed') and len(w) > 4:
        c.append(w[:-2]); c.append(w[:-1])
    if w.endswith('ing') and len(w) > 5:
        c.append(w[:-3]); c.append(w[:-3] + 'e')
        # 双写尾 running->run, swimming->swim
        if len(w) >= 5 and w[-4] == w[-5]:
            c.append(w[:-4])
    return [x for x in dict.fromkeys(c) if x]


def _lookup(w, WI, PM):
    """返回 (ipa, cn, 规范词性)；找不到或该排除的词性返回 None。"""
    for stem in _stem(w):
        wi = WI.get(stem)
        if not wi:
            continue
        abbr = (wi.get('abbr') or '').strip()
        label = POS_LABEL.get(abbr, '?')
        if label == '?':
            label = POS_CN.get((wi.get('pos') or '').strip(), '?')
        if label is None:  # 代词/介词/连词等明确排除
            return None
        if label == '?' and stem not in DEFAULT:
            continue
        ipa = wi.get('ipa') or ''
        cn = wi.get('cn') or ''
        if not ipa and stem in DEFAULT:
            ipa = DEFAULT[stem][0]
        if not cn and stem in DEFAULT:
            cn = DEFAULT[stem][2]
        if label == '?' and stem in DEFAULT:
            label = DEFAULT[stem][1]
        if not cn:
            cn = stem
        return (ipa, cn, label, stem)
    if w in DEFAULT:
        ipa, pos, mean = DEFAULT[w]
        return (ipa, mean, pos, w)
    return None


def _phrase_pos(p, cn):
    """按短语首词/结构推断词性文案，对齐 237 规范。"""
    first = p.split()[0].lower()
    if first in ('look', 'find', 'go', 'come', 'get', 'blow', 'use', 'be', 'have', 'make', 'take', 'give', 'talk', 'walk', 'run', 'play', 'put', 'turn'):
        return 'phr. v. 动词短语'
    if first in ('in', 'on', 'at', 'under', 'over', 'by', 'with', 'from', 'into'):
        return 'phr. 介词短语'
    if first in ('a', 'an', 'the', 'some'):
        return 'phr. 名词短语'
    if 'how' in p or 'what' in p:
        return 'phr. 疑问短语'
    return 'phr. 短语'


def _phrase_ipa(p, WI):
    """逐词拼接词库 IPA，对齐 237 金标准（短语也带音标）。"""
    out = []
    for w in re.findall(r"[a-z][a-z'-]*", p.lower()):
        wi = WI.get(w) or WI.get(w.rstrip('s'))
        out.append((wi.get('ipa') or '') if wi else '')
    return ' '.join(x for x in out if x)


def build_gloss(segs, WI, PM, phrases=None):
    """构建 GLOSS dict。segs: 英文段落列表；phrases: [(短语, 中文)] 可选。"""
    gloss = {}
    # 1) 固定搭配短语（中文用页面已有短语表，IPA 逐词拼接，词性按结构推断）
    for p, cn in (phrases or []):
        p = p.strip().lower()
        if not p or len(p.split()) < 2:
            continue
        gloss[p] = {'ipa': _phrase_ipa(p, WI), 'pos': _phrase_pos(p, cn), 'mean': cn or p}
    # 2) 正文实词
    text = ' '.join(segs).lower()
    words = set(re.findall(r"[a-z][a-z'-]*", text))
    for w in sorted(words):
        if w in EXCLUDE or SINGLE.match(w):
            continue
        if w in gloss:
            continue
        r = _lookup(w, WI, PM)
        if not r:
            continue
        ipa, cn, label, stem = r
        # 词形变化时 IPA 用词干的，中文保留词干释义
        gloss[w] = {'ipa': ipa, 'pos': label, 'mean': cn}
    return gloss
