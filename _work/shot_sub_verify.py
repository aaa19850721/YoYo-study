# -*- coding: utf-8 -*-
import asyncio, glob, os, re, json
from playwright.async_api import async_playwright

async def main():
    # 找一本有 sub 的书
    target=None
    for f in glob.glob('RRR/**/*.html',recursive=True):
        s=open(f,encoding='utf-8').read()
        m=re.search(r'const PHONICS\s*=\s*(\[.*?\]);',s,re.S)
        if m and any(w.get('sub') for w in json.loads(m.group(1))):
            target=f;break
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='msedge',headless=True)
        pg=await b.new_page(viewport={'width':1280,'height':900})
        await pg.goto('file:///'+os.path.abspath(target).replace('\\','/'))
        await pg.wait_for_timeout(600)
        await pg.evaluate("document.querySelector('.step[data-s=\"3\"]')?.click()")
        await pg.wait_for_timeout(400)
        labels=await pg.locator('#pgrid .wabbr').all_inner_texts()
        print('有sub的书:',os.path.basename(target))
        print('标签:',labels[:6])
        await b.close()
asyncio.run(main())
