# -*- coding: utf-8 -*-
import asyncio, glob, os
from playwright.async_api import async_playwright

async def main():
    f = os.path.abspath(glob.glob('RRR/**/5_*.html', recursive=True)[0])
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel='msedge', headless=True)
        page = await browser.new_page(viewport={'width': 1280, 'height': 900}, device_scale_factor=2)
        await page.goto('file:///' + f.replace('\\', '/'))
        await page.wait_for_timeout(800)
        # 切到第四步（data-s=3）
        await page.evaluate("document.querySelector('.step[data-s=\"3\"]')?.click()")
        await page.wait_for_timeout(600)
        # 找到拼读卡的第一个 wplay
        el = page.locator('#pgrid .wplay').first
        if await el.count() == 0:
            print('NO WPLAY')
        else:
            box = await el.bounding_box()
            txt = await el.inner_text()
            print('wplay文本:', repr(txt), '尺寸:', box)
            # 截图整张卡片
            card = page.locator('#pgrid .wcard').first
            await card.screenshot(path='_work/phonics_before.png')
            print('截图已保存 _work/phonics_before.png')
        await browser.close()

asyncio.run(main())
