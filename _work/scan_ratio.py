import glob, os
from PIL import Image

books = sorted(glob.glob('Polaris/Polaris_Phonics/*/*/'))
for b in books:
    fs = sorted(glob.glob(b + 'pages/p*.jpg'))
    if not fs:
        continue
    sizes = []
    for f in fs:
        w, h = Image.open(f).size
        sizes.append((os.path.basename(f), w, h, w / h))
    name = os.path.basename(os.path.normpath(b))
    parent = os.path.basename(os.path.normpath(os.path.dirname(b)))
    # 跨页：宽高比 >= 1.62 且宽 >= 1400
    spread = [nm for nm, w, h, r in sizes if r >= 1.62 and w >= 1400]
    horizontal = [nm for nm, w, h, r in sizes if 1.30 <= r < 1.62 and w >= 1400]
    print('%s | %s | 跨页%d 横单页%d 总%d | 跨页:%s' %
          (parent[:6], name[:26], len(spread), len(horizontal), len(sizes),
           ','.join(x[1:3] for x in spread)))
