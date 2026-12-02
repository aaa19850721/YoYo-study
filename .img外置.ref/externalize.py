import re, base64, io, os
from PIL import Image

ROOT = r'D:/YoYo/YoYo-study/YoYo-study'
HTML = os.path.join(ROOT, 'RRR', '237_Early 3_45_Learning to Swim.html')
OUTDIR = os.path.join(ROOT, 'RRR', 'pages_237')
os.makedirs(OUTDIR, exist_ok=True)

s = open(HTML, encoding='utf-8').read()
pat = re.compile(r'const PAGE_IMGS=\[' + r'(?:"data:image/jpeg;base64,[A-Za-z0-9+/=]+"(?:,\s*)?)+' + r'\];')
m = pat.search(s)
assert m, 'PAGE_IMGS array not found'
data = re.findall(r'data:image/jpeg;base64,([A-Za-z0-9+/=]+)', m.group(0))
assert len(data) == 15, f'expected 15 images, got {len(data)}'

paths = []
for i, d in enumerate(data):
    im = Image.open(io.BytesIO(base64.b64decode(d))).convert('RGB')
    im = im.resize((750, 1000), Image.LANCZOS)
    name = f'p{i+1:02d}.webp'
    out = os.path.join(OUTDIR, name)
    im.save(out, 'WEBP', quality=80, method=6)
    paths.append('pages_237/' + name)

new_arr = 'const PAGE_IMGS=[' + ','.join('"' + p + '"' for p in paths) + '];'
s2 = s[:m.start()] + new_arr + s[m.end():]
assert len(s2) < len(s) / 10, 'html not shrink enough'
open(HTML, 'w', encoding='utf-8').write(s2)

print('images:', len(paths))
print('image dir:', OUTDIR)
print('total image bytes:', sum(os.path.getsize(os.path.join(OUTDIR, p.split('/')[-1])) for p in paths))
print('html bytes before/after:', os.path.getsize(HTML) and len(s.encode('utf-8')), len(s2.encode('utf-8')))
print('sample paths:', paths[:3])
