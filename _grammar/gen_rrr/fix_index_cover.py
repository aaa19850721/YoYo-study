# -*- coding: utf-8 -*-
"""把 index.html 中 238/239/240 三张卡片的封面图换成各书 PDF 封面"""
import base64, glob, re
from urllib.parse import quote

HTML = r'D:\YoYo\YoYo-study\YoYo-study\index.html'
s = open(HTML, encoding='utf-8', newline='').read()
orig = s
for n in [238, 239, 240]:
    f = glob.glob(rf'D:\YoYo\YoYo-study\YoYo-study\RRR\{n}_*.html')[0]
    fname = f.split('\\')[-1]
    href = 'RRR/' + quote(fname)          # 空格 -> %20
    cover = base64.b64encode(open(f'cover_{n}.jpg', 'rb').read()).decode()
    pat = re.compile(
        r'(<a class="card" href="' + re.escape(href) + r'"[^>]*><img src=")data:image/jpeg;base64,[A-Za-z0-9+/=]+(")')
    s, cnt = pat.subn(lambda m: m.group(1) + 'data:image/jpeg;base64,' + cover + m.group(2), s)
    print(n, '替换封面 count=', cnt)
assert s != orig, '没有任何替换'
open(HTML, 'w', encoding='utf-8', newline='').write(s)
print('index.html 已更新')
