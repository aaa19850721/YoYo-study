# -*- coding: utf-8 -*-
"""分析所有body页的文本框分布, 找出正文行位置模式。
正文特征: 位于页面顶部(y_top<0.25)或底部(y_top>0.75)的边缘; 气泡在中间。
输出每页的"候选正文"(边缘最长文本)供人工规则校准。
"""
import json, sys, re

BOX = 'C:/Users/YoYo/WorkBuddy/2026-12-05-09-30-44/_work/ocr_body_boxes.json'
d = json.load(open(BOX, encoding='utf-8'))

def clean(t):
    return re.sub(r'\s+', ' ', t).strip()

# 统计: 正文行(y位置) 与 气泡行的分布
report = []
for key, pages in d.items():
    for pno, boxes in pages.items():
        if not boxes: continue
        # 按 y_top 排序
        bs = sorted(boxes, key=lambda b: b[0])
        tops = [(round(b[0],2), clean(b[2])) for b in bs]
        report.append((key, pno, tops))

# 只看指定书
only = sys.argv[1] if len(sys.argv)>1 else None
cnt_top=cnt_bot=cnt_mid=0
for key,pno,tops in report:
    if only and only not in key: continue
    first=tops[0]
    print('%-24s p%-3s | %s'%(key[:22],pno,' || '.join('%.2f:%s'%(y,t[:45]) for y,t in tops)))
print('总页数', len(report))
