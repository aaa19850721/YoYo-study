# -*- coding: utf-8 -*-
"""phonics.html playwright 验证"""
from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 1400, 'height': 900})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file:///D:/YoYo/YoYo-study/YoYo-study/Phonics/phonics.html')
    pg.wait_for_timeout(800)

    # 1. 基础渲染
    r = pg.evaluate("""() => {
      const scenes=[...document.querySelectorAll('.scene')];
      const filled=[...document.querySelectorAll('.scene[data-filled]')];
      const card=filled[0].querySelector('.card');
      return {
        scenes: scenes.length,
        filled: filled.length,
        count: document.getElementById('count').textContent,
        firstCardLetter: card.querySelector('.letter').textContent,
        firstIpa: card.querySelector('.ipa-in').textContent,
        bg: getComputedStyle(document.body).backgroundColor,
        playBtn: !!card.querySelector('.play'),
        memoBtns: card.querySelectorAll('.m').length
      };
    }""")
    for k, v in r.items(): print(k, '=', v)

    # 2. 翻面看背面
    r2 = pg.evaluate("""() => {
      const card=document.querySelector('.scene[data-filled] .card');
      card.classList.add('flipped');
      const words=[...card.querySelectorAll('.ph-word')].map(e=>e.textContent);
      return {flipped: card.classList.contains('flipped'),
              backWords: words.slice(0,5), wordCount: words.length,
              hasCnt: card.textContent.includes('个例词')};
    }""")
    for k, v in r2.items(): print('back:', k, '=', v)

    # 3. 搜索
    pg.fill('#q', 'oo'); pg.wait_for_timeout(300)
    print('搜索oo:', pg.evaluate("() => document.getElementById('count').textContent"))
    pg.fill('#q', '/æ/'); pg.wait_for_timeout(300)
    print('搜索音标:', pg.evaluate("() => document.getElementById('count').textContent"))
    pg.fill('#q', 'moon'); pg.wait_for_timeout(300)
    print('搜索例词moon:', pg.evaluate("() => document.getElementById('count').textContent"))
    pg.click('#clear'); pg.wait_for_timeout(300)

    # 4. 字母排序
    pg.click('#btnAlpha'); pg.wait_for_timeout(300)
    r4 = pg.evaluate("""() => {
      const keys=[...document.querySelectorAll('.scene')].map(s=>s.dataset.key.split('|')[0]);
      return {first3: keys.slice(0,3), active: document.getElementById('btnAlpha').classList.contains('active')};
    }""")
    print('字母排序:', r4)
    pg.click('#btnAlpha'); pg.wait_for_timeout(300)  # 恢复原序

    # 5. 随机排序
    pg.click('#btnRandom'); pg.wait_for_timeout(300)
    r5 = pg.evaluate("""() => {
      const keys=[...document.querySelectorAll('.scene')].map(s=>s.dataset.key.split('|')[0]);
      return {active: document.getElementById('btnRandom').classList.contains('active'), first3: keys.slice(0,3)};
    }""")
    print('随机排序:', r5)

    # 6. 记忆度按钮 + localStorage
    pg.click('#btnAlpha')  # 回到字母序，第一张是稳定卡片
    pg.wait_for_timeout(300)
    pg.evaluate("""() => {
      const s=document.querySelector('.scene');
      s.scrollIntoView(); s.querySelector('.card').scrollIntoView({block:'center'});
    }""")
    pg.wait_for_timeout(400)
    pg.evaluate("""() => {
      const s=document.querySelector('.scene[data-filled]');
      s.querySelector('.m[data-m=\"know\"]').click();
    }""")
    pg.wait_for_timeout(300)
    r6 = pg.evaluate("""() => ({
      stored: localStorage.getItem('rocket_phonics_memo'),
      count: document.getElementById('count').textContent})""")
    print('记忆度:', r6)

    # 7. 例词点击发音（验证不翻面、无报错）
    pg.evaluate("""() => {
      const s=document.querySelector('.scene[data-filled] .card.flipped') ||
              document.querySelector('.scene[data-filled] .card');
      s.classList.add('flipped');
      s.querySelector('.ph-word').click();
    }""")
    pg.wait_for_timeout(2000)

    # 8. 滚动到底触发懒加载
    pg.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
    pg.wait_for_timeout(1200)
    r8 = pg.evaluate("() => document.querySelectorAll('.scene[data-filled]').length")
    print('滚动后已填充:', r8)

    pg.screenshot(path='_grammar/_phonics_view.png')
    print('JS errors:', errs)
    b.close()
