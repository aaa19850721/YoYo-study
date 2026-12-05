# -*- coding: utf-8 -*-
import asyncio, glob, os, re, json
from playwright.async_api import async_playwright

async def main():
    f = os.path.abspath(glob.glob('RRR/**/5_*.html', recursive=True)[0])
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel='msedge', headless=True)
        page = await browser.new_page(viewport={'width': 1280, 'height': 900}, device_scale_factor=2)
        await page.goto('file:///' + f.replace('\\', '/'))
        await page.wait_for_timeout(700)
        await page.evaluate("document.querySelector('.step[data-s=\"3\"]')?.click()")
        await page.wait_for_timeout(500)
        fronts = await page.locator('#pgrid .wabbr').all_inner_texts()
        print('正面标签(书5):', fronts[:4])
        card = page.locator('#pgrid .wcard').first
        await card.screenshot(path='_work/cat_front.png')
        # 翻面看分类
        await card.click()
        await page.wait_for_timeout(800)
        back = await page.locator('#pgrid .wcard').first.locator('.wlab').first.evaluate('(e)=>e.parentElement.innerText')
        print('背面分类行:', repr(back))
        await browser.close()

asyncio.run(main())
