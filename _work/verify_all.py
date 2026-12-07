# -*- coding: utf-8 -*-
import json, glob, re, os, subprocess

plan=json.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/spread_plan2.json',encoding='utf-8'))
errs=[]
for nm,v in plan.items():
    h=glob.glob(v['dir']+'/*.html')[0]
    html=open(h,encoding='utf-8').read()
    js=re.findall(r'<script>(.*?)</script>',html,re.S)[0]
    tmp='C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/_chk.js'
    open(tmp,'w',encoding='utf-8').write(js)
    r=subprocess.run(['node','--check',tmp],capture_output=True,text=True,encoding='utf-8')
    if r.returncode!=0: errs.append((nm,'JS:'+r.stderr[:150]))
    np=len(glob.glob(v['dir']+'/pages/p*.jpg'))
    na=len(glob.glob(v['dir']+'/audio/p*.mp3'))
    m=re.search(r'const PAGES=\[([^\]]*)\]',html)
    nh=len(re.findall(r'pages/p\d+\.jpg',m.group(1)))
    if not(np==na==nh): errs.append((nm,'数量 图%d 音%d HTML%d'%(np,na,nh)))
    # SILENT_PAGES 合理
    sp=re.search(r'const SILENT_PAGES=new Set\(\[([^\]]*)\]\)',html)
    # 检查有音频页文本非空
    segs=json.loads('['+re.search(r'const SEG_TEXTS=\[([^\]]*)\]',html).group(1)+']')
    silent=set(int(x) for x in sp.group(1).split(',') if x.strip())
    for i,t in enumerate(segs):
        if i in silent and t.strip(): errs.append((nm,'p%d静音却有文本'%(i+1)))
        if i not in silent and not t.strip(): errs.append((nm,'p%d有声却无文本'%(i+1)))
print('=== 16本跨页书校验 ===')
print('结果:', '全部通过 ✓' if not errs else '发现%d个问题'%len(errs))
for e in errs: print('  ',e)

# Polaris.html 正文列校验
pol=open(r'D:\YoYo\YoYo-study\YoYo-study\Polaris.html',encoding='utf-8').read()
rng=json.load(open('C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/new_ranges.json',encoding='utf-8'))
def key(nm): return re.sub(r'\s+',' ',re.sub(r'^\d+\s*','',nm).strip().lower())
keymap={key(nm):v['range'] for nm,v in rng.items()}
miss=[]
for k,r in keymap.items():
    pat=re.compile(r'<td>'+re.escape(k.title())+r'</td>\s*<td>[^<]*</td>\s*<td class="bodyrange">第%d–%d页</td>'%(r[0],r[1]),re.I)
    if not pat.search(pol): miss.append(k)
print('\nPolaris.html正文列:', '16处正确 ✓' if not miss else '未匹配:'+str(miss))
