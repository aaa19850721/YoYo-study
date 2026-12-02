# -*- coding: utf-8 -*-
"""批量验证 234~240 互动复习页已升级到 237 模板标准。"""
import glob, os
from urllib.parse import quote
from playwright.sync_api import sync_playwright

BASE = r'D:\YoYo\YoYo-study\YoYo-study\RRR\10 Early 3 非虚构（蓝色）'
NUMS = ['234', '235', '236', '237', '238', '239', '240']

with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True)
    for num in NUMS:
        f = glob.glob(os.path.join(BASE, num + '_*.html'))[0]
        url = 'file:///' + quote(f.replace('\\', '/'), safe='/:')
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(600)

        # 第一步：书页图（隐藏步骤也要能加载）
        pg.locator('.step[data-s="0"]').click(); pg.wait_for_timeout(300)
        p0 = pg.evaluate("""() => {
          const l=[...document.querySelectorAll('#listenTrack img')];
          return [l.length, l.filter(i=>i.complete && i.naturalWidth>0).length];
        }""")
        # 第二步：中文显示
        pg.locator('.step[data-s="1"]').click(); pg.wait_for_timeout(300)
        segcn = pg.locator('#segTrack .seg-cn').count()
        # 第三步：单词卡
        pg.locator('.step[data-s="2"]').click(); pg.wait_for_timeout(400)
        w = pg.evaluate("""() => {
          const cards=[...document.querySelectorAll('#wgrid .wcard')];
          return {
            n: cards.length,
            pic: cards.filter(c=>c.querySelector('.wpic')).length,
            picok: cards.filter(c=>{const i=c.querySelector('.wpic');return i&&i.complete&&i.naturalWidth>0;}).length,
            meta: cards.filter(c=>c.querySelector('.wmetarow .wplay')).length,
            hint: cards.filter(c=>c.querySelector('.wface.front .whint')).length,
            ring: cards.filter(c=>c.querySelector('.wface.front .wring')).length
          };
        }""")
        # 第四步：拼读卡未受影响
        pg.locator('.step[data-s="3"]').click(); pg.wait_for_timeout(250)
        phint = pg.locator('#pgrid .wface.front .whint').count()
        # 第七步：听整句在题干前
        pg.locator('.step[data-s="6"]').click(); pg.wait_for_timeout(250)
        fill = pg.evaluate("""() => {
          const c=document.querySelector('.fill-card');
          if(!c)return null;
          const h=c.querySelector('.fill-head');
          return {head:!!h, first:h&&h.firstElementChild&&h.firstElementChild.tagName,
                  read:document.querySelectorAll('.fill-head [data-read]').length};
        }""")
        # 第九步：中文保留、英文需点击才显示
        pg.locator('.step[data-s="8"]').click(); pg.wait_for_timeout(250)
        st = pg.evaluate("""() => [document.querySelectorAll('#storyTrack .story-cn').length,
                                   document.querySelectorAll('#storyTrack .story-en').length,
                                   document.querySelectorAll('#storyTrack .seg-card.revealed').length]""")
        # 第十步：打卡节点
        pg.locator('.step[data-s="9"]').click(); pg.wait_for_timeout(200)
        days = pg.locator('#spacedDays .day-chip').evaluate_all('els=>els.map(e=>e.dataset.day)')

        print('%s err=%s pages=%s/%s segcn=%s word=%s pic=%s/%s meta=%s hint=%s ring=%s phint=%s fill=%s story=%s days=%s' % (
            num, errs if errs else 'OK', p0[1], p0[0], segcn, w['n'], w['picok'], w['pic'], w['meta'],
            w['hint'], w['ring'], phint, fill, st, days))
        pg.close()
    b.close()
