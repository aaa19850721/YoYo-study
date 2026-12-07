import sys, glob, os
from PIL import Image, ImageDraw

d = sys.argv[1]
out = sys.argv[2]
fs = sorted(glob.glob(os.path.join(d, 'pages', 'p*.jpg')))
thumbs = []
for f in fs:
    im = Image.open(f).convert('RGB')
    w, h = im.size
    im.thumbnail((400, 300))
    thumbs.append((os.path.basename(f), im.copy(), (w, h)))
cols = 2
rows = (len(thumbs) + cols - 1) // cols
cw, ch = 420, 330
sheet = Image.new('RGB', (cols * cw, rows * ch), 'white')
dr = ImageDraw.Draw(sheet)
for i, (name, im, size) in enumerate(thumbs):
    x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(im, (x + 10, y + 25))
    dr.text((x + 10, y + 5), '%s  %dx%d' % (name, size[0], size[1]), fill='black')
sheet.save(out)
print(out, sheet.size)
