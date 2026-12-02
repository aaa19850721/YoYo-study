# -*- coding: utf-8 -*-
"""给仓库一级子目录下的页面加上 237 同款「返回主页」固定按钮。
用法：python add_home_btn.py <相对路径1> <相对路径2> ...
幂等：已包含 yyHomeBtn 的文件会跳过。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CSS = '''<style id="yyHomeStyle">
#yyHomeBtn{position:fixed;right:18px;top:16px;z-index:9999;display:inline-flex;align-items:center;gap:7px;
  padding:9px 15px;border-radius:999px;background:#fff;color:#6b4fc4;border:2px solid #ded0ff;
  box-shadow:0 6px 18px rgba(80,55,150,.18);font-size:12pt;font-weight:800;text-decoration:none;
  transition:transform .18s,box-shadow .18s,background .18s;-webkit-tap-highlight-color:transparent}
#yyHomeBtn:hover{transform:translateY(-2px);background:#f8f4ff;box-shadow:0 10px 24px rgba(80,55,150,.26)}
#yyHomeBtn:active{transform:translateY(0)}
#yyHomeBtn svg{width:16px;height:16px;flex:none}
@media(max-width:520px){#yyHomeBtn{right:10px;top:10px;padding:8px 11px;font-size:12pt}}
</style>
'''

BTN = '''<a id="yyHomeBtn" href="../index.html" title="返回主页"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2.6 2.5 11h2.8v9.4h5.3v-6h3v6h5.3V11h2.8L12 2.6z"/></svg>返回主页</a>
'''

for rel in sys.argv[1:]:
    path = os.path.join(ROOT, rel.replace('/', os.sep))
    s = open(path, encoding='utf-8').read()
    if 'yyHomeBtn' in s:
        print('%s: 已存在，跳过' % rel)
        continue
    if s.count('</head>') != 1 or s.count('<body>') != 1:
        raise SystemExit('%s: </head> 或 <body> 数量异常' % rel)
    s = s.replace('</head>', CSS + '</head>', 1)
    s = s.replace('<body>', '<body>\n' + BTN, 1)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(s)
    print('%s: 已加入返回主页按钮，%d → %d 字节' % (rel, len(s) - len(CSS) - len(BTN) - 1, len(s)))
