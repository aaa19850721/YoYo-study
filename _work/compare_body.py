# -*- coding: utf-8 -*-
"""对比新提取正文(clean_body.json)与当前Excel正文(_w_summary_rows.json)。
输出每本书: 旧句数/新句数, 被剔除的内容, 供核查。
"""
import json, re, sys

rows = json.load(open('D:/YoYo/YoYo-study/YoYo-study/_w_summary_rows.json', encoding='utf-8'))
clean = json.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/clean_body.json', encoding='utf-8'))

def nw(s): return len(re.findall(r"[A-Za-z']+", s))

only = sys.argv[1] if len(sys.argv)>1 else None
print('%-3s %-26s %-5s %-5s %s' % ('idx','eng','旧','新','模式'))
flag_cnt = 0
for r in rows:
    if only and only not in r['eng']: continue
    ok = r['ocr_key']
    if ok not in clean:
        print('MISSING', ok); continue
    cb = clean[ok]
    mode = cb['mode']; new = cb['body']
    old_lines = r['body']
    old_n = len(old_lines); new_n = len(new)
    # 句数不等需关注
    flag = '' if old_n==new_n else '  <<< 句数差'
    if old_n!=new_n: flag_cnt+=1
    print('%-3d %-26s %-5d %-5d %-6s%s' % (r['idx'], r['eng'][:24], old_n, new_n, mode, flag))
    if only:
        print('  --- 旧正文 ---')
        for i,l in enumerate(old_lines,1): print('   old %d. %s'%(i,l))
        print('  --- 新正文 ---')
        for p in sorted(new,key=lambda x:int(x)): print('   p%s. %s'%(p,new[p]))
print('句数不等书数:', flag_cnt)
