# -*- coding: utf-8 -*-
"""235页改造验证：语法默认展开、记忆度按钮、统计汇总、localStorage持久化。"""
from playwright.sync_api import sync_playwright

URL = "file:///D:/YoYo/YoYo-study/YoYo-study/RRR/235_Early%203_43_Good%20Things%20from%20Trees.html"

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    pg = b.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1000)

    print("== 页面错误 ==", errs if errs else "无")

    # 切到第6步（索引5）
    pg.locator('.step[data-s="5"]').click()
    pg.wait_for_timeout(400)
    print("== 第6步是否active ==", pg.locator('section.sp[data-s="5"]').get_attribute("class"))

    gx = pg.locator(".gx-acc")
    print("== 语法卡数量 ==", gx.count())
    print("== 默认展开(open)数 ==", pg.locator(".gx-acc.open").count())
    print("== 首条语法body可见 ==", pg.locator(".gx-acc .body").first.is_visible())
    print("== 语法记忆按钮数 ==", pg.locator(".gx-acc .wmemo .wm").count())

    # 点第1条「会」、第2条「半熟」
    pg.locator(".gx-acc").first.locator('.wm[data-m="know"]').click()
    pg.wait_for_timeout(200)
    print("== 第1条 on-know ==", pg.locator(".gx-acc").first.locator('.wm.on-know').count())
    pg.locator(".gx-acc").nth(1).locator('.wm[data-m="half"]').click()
    pg.wait_for_timeout(200)
    print("== 第2条 on-half ==", pg.locator(".gx-acc").nth(1).locator('.wm.on-half').count())

    # 切到复习记录步（索引9）看统计
    pg.locator('.step[data-s="9"]').click()
    pg.wait_for_timeout(400)
    print("== 语法统计 gxStat ==", pg.locator("#gxStat").inner_text())
    print("== 短语统计 pzStat ==", pg.locator("#pzStat").inner_text())
    print("== 语法统计列表条目 ==", pg.locator("#gxListStat .wrong-item").count())
    print("== 短语统计空状态 ==", pg.locator("#pzListStat .wrong-empty").count())

    # localStorage
    ls = pg.evaluate("localStorage.getItem('goodthings_trees_review_v1')")
    print("== localStorage 含 gxMemo ==", "gxMemo" in (ls or ""))
    print("== localStorage 含 pzMemo ==", "pzMemo" in (ls or ""))

    # 刷新保持
    pg.reload(wait_until="load")
    pg.wait_for_timeout(800)
    pg.locator('.step[data-s="5"]').click()
    pg.wait_for_timeout(300)
    print("== 刷新后第1条 on-know ==", pg.locator(".gx-acc").first.locator('.wm.on-know').count())
    print("== 刷新后第2条 on-half ==", pg.locator(".gx-acc").nth(1).locator('.wm.on-half').count())
    pg.locator('.step[data-s="9"]').click()
    pg.wait_for_timeout(300)
    print("== 刷新后 gxStat ==", pg.locator("#gxStat").inner_text())

    # 短语卡空状态（第5步）
    pg.locator('.step[data-s="4"]').click()
    pg.wait_for_timeout(300)
    print("== 短语卡空状态提示 ==", pg.locator("#pzList .wrong-empty").count())

    b.close()
