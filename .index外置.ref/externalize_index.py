import re, os, base64, io
from PIL import Image

ROOT = r'D:/YoYo/YoYo-study/YoYo-study'
SRC = os.path.join(ROOT, 'index.html')
OUTDIR = os.path.join(ROOT, 'covers')
os.makedirs(OUTDIR, exist_ok=True)

s = open(SRC, encoding='utf-8').read()

# 每张base64封面对应一个 <img> 标签，按出现顺序命名
names = [
    '240_Water_from_Rain',
    '239_Ringing_Bells',
    '238_Look_in_the_Mirror',
    '237_Learning_to_Swim',
    '236_Learn_About_Birds',
    '235_Good_Things_from_Trees',
    '234_Caterpillar_to_Butterfly',
    'vocabulary',
    'grammar',
    'phonics',
]

pat = re.compile(r'src="data:image/jpeg;base64,([A-Za-z0-9+/=]+)"')
matches = list(pat.finditer(s))
assert len(matches) == len(names), f'图片数量不符: {len(matches)} vs {len(names)}'

replacements = []
for i, m in enumerate(matches):
    raw = base64.b64decode(m.group(1))
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    im = im.resize((500, 667), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=70, method=6)
    fname = f'covers/{names[i]}.webp'
    with open(os.path.join(ROOT, fname.replace('/', os.sep)), 'wb') as f:
        f.write(buf.getvalue())
    replacements.append((m.group(0), f'src="{fname}"'))
    print(f'{fname}: {len(raw)//1024}KB -> {len(buf.getvalue())//1024}KB')

# 从后往前替换，避免位置偏移
for old, new in reversed(replacements):
    s = s.replace(old, new, 1)

assert 'data:image' not in s, '仍有 base64 残留'
open(SRC, 'w', encoding='utf-8').write(s)
print('HTML bytes:', os.path.getsize(SRC))
print('webp total KB:', sum(os.path.getsize(os.path.join(ROOT, f'covers/{n}.webp')) for n in names)//1024)
