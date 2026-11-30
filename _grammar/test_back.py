# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 1400, 'height': 900})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file:///D:/YoYo/YoYo-study/YoYo-study/Grammar/grammar.html')
    pg.wait_for_timeout(800)
    keys = pg.evaluate("() => [...document.querySelectorAll('.scene')].map(s=>s.dataset.key.split('|')[0])")
    print('场景数:', len(keys))
    print('前5个key:', keys[:5])
    tgt = [k for k in keys if '代词' in k]
    print('含代词的key:', tgt)
    # 用包含匹配定位人称代词
    ok = pg.evaluate("""() => {
      const scenes=[...document.querySelectorAll('.scene')];
      const s = scenes.find(x=>x.dataset.key.indexOf('人称代词')===0);
      if(!s) return {found:false};
      s.scrollIntoView({block:'center'});
      return {found:true};
    }""")
    print('定位:', ok)
    pg.wait_for_timeout(500)
    r2 = pg.evaluate("""() => {
      const s=[...document.querySelectorAll('.scene')].find(x=>x.dataset.key.indexOf('人称代词')===0);
      if(!s || !s.dataset.filled) return {filled: s?s.dataset.filled:null};
      const card=s.querySelector('.card');
      card.classList.add('flipped');
      const back=card.querySelector('.back-inner');
      const pts=[...card.querySelectorAll('.pt')];
      const front=card.querySelector('.gcount').textContent;
      const m=front.match(/涵盖 (\\d+) 个/);
      return {ptCount:pts.length, frontN:m?+m[1]:null, match: pts.length===+(m?m[1]:0),
              first:pts[0]?pts[0].textContent:null,
              last:pts[pts.length-1]?pts[pts.length-1].textContent:null,
              scrollable: back.scrollHeight>back.clientHeight,
              scrollH:back.scrollHeight, clientH:back.clientHeight,
              exCount:card.querySelectorAll('.ex').length,
              bsec:[...card.querySelectorAll('.bsec')].map(e=>e.textContent)};
    }""")
    for k, v in r2.items():
        print(k, '=', v)
    # 遍历所有已填充卡片校验 数量一致
    pg.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
    pg.wait_for_timeout(1000)
    r3 = pg.evaluate("""() => {
      const out=[];
      document.querySelectorAll('.scene').forEach(s=>{
        if(!s.dataset.filled) return;
        const card=s.querySelector('.card');
        const m=card.querySelector('.gcount').textContent.match(/涵盖 (\\d+) 个/);
        const n=card.querySelectorAll('.pt').length;
        out.push([s.dataset.key.split('|')[0], n, m?+m[1]:null, n===+m[1]]);
      });
      return {filledCount: out.length, rows: out};
    }""")
    print('已填充卡片数:', r3['filledCount'])
    bad = [r for r in r3['rows'] if not r[3]]
    print('数量不一致的卡片:', bad if bad else '无')
    print('JS errors:', errs)
    b.close()
