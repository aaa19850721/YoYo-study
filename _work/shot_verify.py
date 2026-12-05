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
        await page.evaluate("document.querySelector('.step[data-s=\"3\"]')?.click()")
        await page.wait_for_timeout(600)
        el = page.locator('#pgrid .wplay').first
        box = await el.bounding_box()
        txt = await el.inner_text()
        print('第四步拼读卡 wplay:', repr(txt), '尺寸:', {k: round(v) for k,v in box.items()})
        card = page.locator('#pgrid .wcard').first
        await card.screenshot(path='_work/phonics_after.png')
        # 第三步单词卡按钮（切到 data-s=2）
        await page.evaluate("document.querySelector('.step[data-s=\"2\"]')?.click()")
        await page.wait_for_timeout(400)
        wel = page.locator('#wgrid .wplay').first
        if await wel.count():
            wb = await wel.bounding_box()
            print('第三步单词卡 wplay 尺寸:', {k: round(v) for k,v in wb.items()})
        await browser.close()

asyncio.run(main())
