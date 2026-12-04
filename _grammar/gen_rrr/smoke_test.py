# -*- coding: utf-8 -*-
"""固化冒烟测试：传书号或文件名，逐页点 10 步，检查 JS 报错/图片加载/关键数据块。
用法: python smoke_test.py 217 218 237
      python smoke_test.py all          # 所有已生成 HTML
      python smoke_test.py 217 --shot   # 截图
需先启动本地服务器: python -m http.server 8765 --bind 127.0.0.1
"""
import os, sys, glob
from urllib.parse import quote
from playwright.sync_api import sync_playwright

_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(_HERE))
BOOK_MAP = __import__("json").load(open(os.path.join(_HERE,"data","book_map.json"),encoding="utf-8"))
BASE_URL = "http://127.0.0.1:8765/"

args = [a for a in sys.argv[1:] if not a.startswith("--")]
shot = "--shot" in sys.argv
if not args:
    print("用法: python smoke_test.py <书号...>|all [--shot]"); sys.exit(2)

if args[0] == "all":
    # 书号是一到三位数字（如 1_xxx.html / 100_xxx.html），按首个下划线前的数字提取
    nums = []
    for p in glob.glob(os.path.join(BASE, "RRR", "*", "*.html")):
        head = os.path.basename(p).split("_", 1)[0]
        if head.isdigit(): nums.append(int(head))
    nums = sorted(set(nums))
else:
    nums = [int(a) for a in args]

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge", headless=True)
    c = b.new_context(viewport={"width":1280,"height":900}); page = c.new_page()
    total_bad = 0
    for n in nums:
        bp = BOOK_MAP.get(str(n))
        if not bp or not bp["html_path"]: 
            print("SKIP", n, "无映射"); continue
        full = os.path.join(BASE, bp["html_path"].replace("/", os.sep))
        if not os.path.exists(full):
            print("SKIP", n, "文件不存在"); continue
        url = BASE_URL + quote(bp["html_path"].replace(os.sep,"/"))
        errs = []
        h = lambda e: errs.append(str(e))
        page.on("pageerror", h)
        page.goto(url, wait_until="domcontentloaded")
        steps = page.locator(".step").count()
        for s in range(min(steps, 10)):
            if page.locator('.step[data-s="%d"]'%s).count():
                page.locator('.step[data-s="%d"]'%s).click()
        title = page.locator(".title").first.inner_text() if page.locator(".title").count() else "?"
        page.remove_listener("pageerror", h)
        # 图片检查（第二步书页图）
        page.locator('.step[data-s="0"]').click() if page.locator('.step[data-s="0"]').count() else None
        # 排除尚未赋 src 的懒加载占位图（e.src 会回退为当前文档 URL，造成误报）
        bad_imgs = page.locator("img").evaluate_all(
            "(els)=>els.filter(e=>{const s=e.getAttribute('src');return s&&e.complete&&e.naturalWidth===0;}).map(e=>e.getAttribute('src').split('/').pop())")
        status = "OK" if not errs and not bad_imgs else "BAD"
        if status == "BAD": total_bad += 1
        print("%s #%d steps=%d title=%s errs=%d broken_imgs=%s" %
              (status, n, steps, title[:22], len(errs), bad_imgs[:3]))
        if errs: print("   errors:", errs[:2])
        if shot and n == nums[0]:
            out = os.path.join(_HERE, "_work", "smoke_%d.png"%n)
            page.screenshot(path=out)
            print("   screenshot:", out)
    print("总计", len(nums), "页，异常", total_bad)
    b.close()
