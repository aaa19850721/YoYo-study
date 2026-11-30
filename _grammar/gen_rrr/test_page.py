# -*- coding: utf-8 -*-
"""验证生成的复习页: JS无错、十步、各模块数据渲染、记忆度、统计。"""
import sys
from playwright.sync_api import sync_playwright
from urllib.parse import quote

num = sys.argv[1] if len(sys.argv) > 1 else "234"
import os, glob
f = glob.glob(os.path.join(r"D:\YoYo\YoYo-study\YoYo-study\RRR", num + "_*.html"))[0]
URL = "file:///" + f.replace("\\", "/")
# 文件名含空格需quote整体路径
URL = "file:///" + quote(f.replace("\\", "/"), safe="/:")

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    pg = b.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(1000)
    print("== 页面错误 ==", errs if errs else "无")
    print("== 步骤数 ==", pg.locator("section.sp").count())

    # 第三步单词
    pg.locator('.step[data-s="2"]').click(); pg.wait_for_timeout(300)
    print("== 单词卡数 ==", pg.locator("#wgrid .wcard").count(), "空状态", pg.locator("#wgrid .wrong-empty").count())
    # 第四步拼读
    pg.locator('.step[data-s="3"]').click(); pg.wait_for_timeout(300)
    print("== 拼读卡数 ==", pg.locator("#pgrid .wcard").count(), "空状态", pg.locator("#pgrid .wrong-empty").count())
    # 第五步短语
    pg.locator('.step[data-s="4"]').click(); pg.wait_for_timeout(300)
    print("== 短语卡数 ==", pg.locator("#pzList .pz-item").count(), "空状态", pg.locator("#pzList .wrong-empty").count())
    # 第六步语法
    pg.locator('.step[data-s="5"]').click(); pg.wait_for_timeout(300)
    print("== 语法卡数 ==", pg.locator(".gx-acc").count(), "默认展开", pg.locator(".gx-acc.open").count())
    # 第七步造句
    pg.locator('.step[data-s="6"]').click(); pg.wait_for_timeout(300)
    print("== 造句卡数 ==", pg.locator(".fill-card").count())
    # 第八步小测
    pg.locator('.step[data-s="7"]').click(); pg.wait_for_timeout(300)
    print("== 小测选项 ==", pg.locator("#qOpts .opt").count())
    # 第十步复习记录
    pg.locator('.step[data-s="9"]').click(); pg.wait_for_timeout(300)
    print("== 统计卡: 单词/拼读/短语/语法 ==",
          pg.locator("#wmStat").inner_text(), pg.locator("#phStat").inner_text(),
          pg.locator("#pzStat").inner_text(), pg.locator("#gxStat").inner_text())
    print("== 文件同步按钮 ==", pg.locator("#syncConnect").count())
    b.close()
