# -*- coding: utf-8 -*-
"""phonics.html v2 分类/筛选/排序 playwright 验证"""
from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 1400, 'height': 900})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file:///D:/YoYo/YoYo-study/YoYo-study/Phonics/phonics.html')
    pg.wait_for_timeout(800)

    # 1. 默认顺序：第一行应为字母音·元音
    r = pg.evaluate("""() => {
      const scenes=[...document.querySelectorAll('.scene')];
      const firstCols=[...document.querySelectorAll('.col')].map(c=>c.firstElementChild);
      return {
        total: scenes.length,
        firstKeys: firstCols.filter(Boolean).map(s=>s.dataset.key.split('|')[0]),
        firstCat: firstCols[0] ? firstCols[0].dataset.cat : null,
        count: document.getElementById('count').textContent,
        cbtnCount: document.querySelectorAll('.cbtn').length,
        fbtnCount: document.querySelectorAll('.fbtn').length
      };
    }""")
    for k, v in r.items(): print(k, '=', v)

    # 2. 翻面看背面分类行
    r2 = pg.evaluate("""() => {
      const s=document.querySelector('.scene[data-filled]');
      const card=s.querySelector('.card');
      card.classList.add('flipped');
      const rows=[...card.querySelectorAll('.row')].map(r=>r.textContent.trim().slice(0,20));
      const badge=card.querySelector('.kind').textContent;
      return {badge, rows};
    }""")
    print('正面徽章:', r2['badge'])
    print('背面行:', r2['rows'])

    # 3. 分类筛选：短元音
    pg.click('.cbtn[data-cat="短元音"]')
    pg.wait_for_timeout(300)
    print('筛选短元音:', pg.evaluate("() => document.getElementById('count').textContent"))
    r3 = pg.evaluate("""() => {
      const cats=[...document.querySelectorAll('.col .scene')].map(s=>s.dataset.cat);
      return {visible: cats.length, allShort: cats.every(c=>c==='短元音')};
    }""")
    print('  可见:', r3)
    # 加选"多音节"
    pg.click('.cbtn[data-cat="多音节词拼读与词缀"]')
    pg.wait_for_timeout(300)
    r4 = pg.evaluate("""() => {
      const cats=[...document.querySelectorAll('.col .scene')].map(s=>s.dataset.cat);
      return {visible: cats.length, cats: [...new Set(cats)]};
    }""")
    print('短元音+多音节:', r4)
    # 取消两个筛选
    pg.click('.cbtn[data-cat="短元音"]')
    pg.click('.cbtn[data-cat="多音节词拼读与词缀"]')
    pg.wait_for_timeout(300)
    print('取消后:', pg.evaluate("() => document.getElementById('count').textContent"))

    # 4. 熟悉度筛选：先给第一张可见卡设"会了"
    pg.evaluate("""() => {
      const s=document.querySelector('.col .scene');
      s.scrollIntoView({block:'center'});
    }""")
    pg.wait_for_timeout(500)
    firstName = pg.evaluate("""() => {
      const s=document.querySelector('.col .scene[data-filled]');
      s.querySelector('.m[data-m=\"know\"]').click();
      return s.dataset.key.split('|')[0];
    }""")
    print('已设置会了:', firstName)
    pg.click('.fbtn[data-mf="know"]')
    pg.wait_for_timeout(300)
    r5 = pg.evaluate("""() => {
      const vis=[...document.querySelectorAll('.col .scene')].map(s=>s.dataset.key.split('|')[0]);
      return {count: document.getElementById('count').textContent, visible: vis};
    }""")
    print('筛选会了:', r5)
    # 加选"忘了"（此时没有忘了的卡 → 应仍只显示 1 张）
    pg.click('.fbtn[data-mf="forget"]')
    pg.wait_for_timeout(300)
    print('会了+忘了:', pg.evaluate("() => document.getElementById('count').textContent"))
    pg.click('.fbtn[data-mf="know"]')
    pg.click('.fbtn[data-mf="forget"]')
    pg.wait_for_timeout(300)
    print('取消后:', pg.evaluate("() => document.getElementById('count').textContent"))

    # 5. 搜索与筛选叠加
    pg.click('.cbtn[data-cat="字母音"]')
    pg.fill('#q', 'a'); pg.wait_for_timeout(300)
    print('字母音+搜a:', pg.evaluate("() => document.getElementById('count').textContent"))
    pg.click('#clear')
    pg.click('.cbtn[data-cat="字母音"]')
    pg.wait_for_timeout(300)
    print('全部恢复:', pg.evaluate("() => document.getElementById('count').textContent"))

    # 6. 排序按钮
    pg.click('#btnAlpha'); pg.wait_for_timeout(300)
    print('字母排序激活:', pg.evaluate("() => document.getElementById('btnAlpha').classList.contains('active')"))
    pg.click('#btnAlpha'); pg.wait_for_timeout(300)
    r6 = pg.evaluate("""() => [...document.querySelectorAll('.col')].map(c=>c.firstElementChild ? c.firstElementChild.dataset.key.split('|')[0] : null)""")
    print('恢复分类序后第一行:', r6)

    print('JS errors:', errs)
    pg.screenshot(path='_grammar/_phonics_v2.png')
    b.close()
