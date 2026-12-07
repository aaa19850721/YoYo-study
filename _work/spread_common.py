# -*- coding: utf-8 -*-
"""跨页拆分通用工具：识别跨页书、切图、重命名、OCR 数据同步。"""
import os, json, re, glob, shutil
from PIL import Image

ROOT = r'D:\YoYo\YoYo-study\YoYo-study\Polaris\Polaris_Phonics'
OCR_JSON = r'C:\Users\YoYo\WorkBuddy\2026-12-05-09-30-44\_work\ocr_pagetypes.json'
WORK = r'C:\Users\YoYo\WorkBuddy\2026-12-05-09-30-44\_work'

# 16 本跨页书（二级8本 + 三级8本），按目录名匹配
SPREAD_BOOKS = [
    '01 Pad, Pad, Pad!', '02 Eggs for Ben', '03 Tim Is Ill', '04 Fox Hops',
    '05 Cub in the Sun', '06 My Mum, the Vet', "08 Zeb's Web", '12 Bugs! Bugs!',
    '01 A Brave Dog', '02 A Box for Me', '06  Gabe and Pete', '07 Jake Can Bake',
    '08 Be Quiet', '09  Planet Five', '11 June Sings', '12 The Tiger by the Lake',
]


def find_book_dir(name):
    hits = [os.path.dirname(h) for h in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)
            if os.path.basename(os.path.dirname(h)) == name]
    return hits[0] if hits else None


def pnum(f):
    m = re.search(r'p(\d+)', os.path.basename(f))
    return int(m.group(1)) if m else 0


def split_images(book_dir, spread_1based, dry=False):
    """把 spread_1based 列出的跨页图从中线切成左右两页，全序列重命名为 p01..pNN。
    返回 mapping: {新页码: (来源文件名, 'L'/'R'/'F')}"""
    pages_dir = os.path.join(book_dir, 'pages')
    files = sorted([f for f in glob.glob(pages_dir + '/p*.jpg')], key=pnum)
    n_old = len(files)
    spread_set = set(spread_1based)
    # 生成切分后的页：(来源文件名, 半边, 图像对象)
    newpages = []
    for f in files:
        no = pnum(f)
        if no in spread_set:
            im = Image.open(f).convert('RGB')
            w, h = im.size
            mid = w // 2
            newpages.append((f, 'L', im.crop((0, 0, mid, h))))
            newpages.append((f, 'R', im.crop((mid, 0, w, h))))
        else:
            newpages.append((f, 'F', Image.open(f).convert('RGB')))
    n_new = len(newpages)
    mapping = {}
    if not dry:
        # 先写到临时文件，避免重命名覆盖
        tmp = {}
        for i, (src, half, im) in enumerate(newpages, 1):
            t = os.path.join(pages_dir, '_new_%02d.jpg' % i)
            im.save(t, quality=92)
            tmp[i] = (t, src, half)
        # 删除旧文件
        for f in files:
            os.remove(f)
        # 正式命名
        for i, (t, src, half) in tmp.items():
            dst = os.path.join(pages_dir, 'p%02d.jpg' % i)
            os.rename(t, dst)
            mapping[i] = (os.path.basename(src), half)
    else:
        for i, (src, half, im) in enumerate(newpages, 1):
            mapping[i] = (os.path.basename(src), half)
    return n_old, n_new, mapping


if __name__ == '__main__':
    import sys
    nm = sys.argv[1]
    bd = find_book_dir(nm)
    print('book dir:', bd)
