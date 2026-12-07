"""Align Excel clean body sentences to page images via OCR text overlap (DP)."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work'

d = json.load(open(os.path.join(ROOT, '_w_summary_final.json'), encoding='utf-8'))
ocr = json.load(open(os.path.join(WORK, 'ocr_pagetypes.json'), encoding='utf-8'))
out = {}

STOP = set('a an the and or but is am are was were be been being do does did have has had will would can could shall should may might must to of in on at for with from by it its this that these those i you he she we they me him her us them my your his our their not no so as too very just now then there here what who whom whose which when where why how all some any each every one two three'.split())

def toks(s):
    return set(w for w in re.findall(r"[a-z]+", (s or '').lower()) if w not in STOP and len(w) > 1)

def score(sent, page):
    a, b = toks(sent), toks(page)
    if not a: return 0
    return len(a & b) / max(1, len(a))

def align(sents, texts, types):
    n, m = len(sents), len(texts)
    if n == 0: return []
    GAP = 0.10
    # dp[i][j] = best score assigning first i sentences with sentence i-1 at page j
    NEG = -1e9
    dp = [[NEG] * m for _ in range(n)]
    prev = [[-1] * m for _ in range(n)]
    for j in range(m):
        sc = score(sents[0], texts[j])
        if types[j] == 'body': sc += 0.12
        elif types[j] == 'review' or types[j] == 'noise': sc -= 0.45
        dp[0][j] = sc
    for i in range(1, n):
        best_so_far, best_j = NEG, -1
        for j in range(m):
            if best_j >= 0:
                cand = best_so_far - GAP * (j - best_j - 1)
                if cand > dp[i][j]:
                    dp[i][j] = cand; prev[i][j] = best_j
            sc = score(sents[i], texts[j])
            if types[j] == 'body': sc += 0.12
            elif types[j] == 'review' or types[j] == 'noise': sc -= 0.45
            dp[i][j] += sc
            # update running best of previous row (without current sentence)
            if dp[i-1][j] > best_so_far:
                best_so_far, best_j = dp[i-1][j], j
    j = max(range(m), key=lambda j: dp[n-1][j])
    path = [0] * n
    for i in range(n-1, -1, -1):
        path[i] = j
        if i > 0: j = prev[i][j]
    return path

issues = []
for r in d:
    key = r.get('ocr_key')
    if key not in ocr:
        issues.append((r['eng'], 'NO OCR')); continue
    o = ocr[key]
    path = align(r['body'], o['texts'], o['types'])
    # sanity: strictly increasing and in range
    if len(path) != len(r['body']) or any(path[i] >= path[i+1] for i in range(len(path)-1)) or (path and (path[0] < 0 or path[-1] >= len(o['texts']))):
        issues.append((r['eng'], 'BAD PATH '+str(path)))
    out[r['eng']] = {'pages': path, 'body': r['body'], 'ocr_key': key}

out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alignment.json')
json.dump(out, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('books', len(out), 'issues', len(issues))
for x in issues: print(x)
# sample
for eng in ['Tess and the Swans','Adam and the Bear','Tim Is Ill','A New Hobby','Clare Comes to Play']:
    if eng in out: print(eng, out[eng]['pages'])
