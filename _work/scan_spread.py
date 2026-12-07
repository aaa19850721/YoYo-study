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
        sizes.append((w, h))
    wide = sum(1 for w, h in sizes if w >= 1400)
    name = os.path.basename(os.path.normpath(b))
    parent = os.path.basename(os.path.normpath(os.path.dirname(b)))
    print('%2d/%2d wide | %-14s | %s' % (wide, len(sizes), parent, name))
