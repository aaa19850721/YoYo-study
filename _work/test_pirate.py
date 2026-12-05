# -*- coding: utf-8 -*-
import asyncio, glob, os
from playwright.async_api import async_playwright

async def main():
    f = os.path.abspath(glob.glob('RRR/**/1_*.html', recursive=True)[0])
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='msedge', headless=True)
        pg = await b.new_page(viewport={'width':1280,'height':900}, device_scale_factor=2)
        errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file:///'+f.replace('\\','/'))
        await pg.wait_for_timeout(700)
        await pg.evaluate("document.querySelector('.step[data-s=\"1\"]')?.click()")
        await pg.wait_for_timeout(500)
        toks = pg.locator('#segTrack .gloss-tok')
        print('可点击词条数:', await toks.count())
        # 找第一段里的 pirate token
        first = pg.locator('#segTrack .seg-card').first
        pirate = first.locator('.gloss-tok', has_text='pirate')
        print('第一段pirate token数:', await pirate.count())
        if await pirate.count():
            await pirate.first.click()
            await pg.wait_for_timeout(300)
            card = first.locator('.gloss-card')
            print('卡片显示:', await card.evaluate('(e)=>getComputedStyle(e).display'))
            print('卡片内容:', repr(await card.inner_text()))
            # 验证浮层在词条上方
            tb=await pirate.first.bounding_box(); cb=await card.bounding_box()
            print('浮层在上方:', cb['y']+cb['height'] <= tb['y']+2, f"(card底{round(cb['y']+cb['height'])} vs tok顶{round(tb['y'])})")
            await first.screenshot(path='_work/pirate_card.png')
        print('JS错误:', errs)
        await b.close()
asyncio.run(main())
