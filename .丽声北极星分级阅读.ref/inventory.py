# -*- coding: utf-8 -*-
"""盘点 Polaris_Graded 48 本书的目录、图片、音频、docx 情况。"""
import os, glob, json, re

ROOT = r"D:\YoYo\蒙彼利埃小学\英语\Polaris_Graded"

rows = []
for level in range(1, 5):
    for part in ['A', 'B']:
        base = os.path.join(ROOT, f"PG_level{level}", f"PG_level{level}_{part}")
        if not os.path.isdir(base):
            continue
        for book in sorted(os.listdir(base)):
            bp = os.path.join(base, book)
            if not os.path.isdir(bp):
                continue
            imgs = [f for f in glob.glob(os.path.join(bp, '**', '*'), recursive=True)
                    if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            audios = [f for f in glob.glob(os.path.join(bp, '**', '*'), recursive=True)
                      if f.lower().endswith(('.mp3', '.m4a', '.wav', '.aac', '.wma'))]
            docs = [f for f in glob.glob(os.path.join(bp, '**', '*'), recursive=True)
                    if f.lower().endswith('.docx')]
            # 整本音频 = 体积最大的音频
            biggest = max(audios, key=os.path.getsize) if audios else None
            rows.append({
                'level': level, 'part': part, 'bookdir': book,
                'path': bp,
                'n_img': len(imgs), 'n_audio': len(audios), 'n_docx': len(docs),
                'whole_audio': os.path.basename(biggest) if biggest else '',
                'whole_audio_size': os.path.getsize(biggest) if biggest else 0,
                'whole_audio_path': biggest or '',
                'img_dirs': sorted(set(os.path.basename(os.path.dirname(f)) for f in imgs)),
                'audio_dirs': sorted(set(os.path.basename(os.path.dirname(f)) for f in audios)),
            })

print('total books', len(rows))
out = os.path.join(os.path.dirname(__file__), 'inventory.json')
json.dump(rows, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in rows:
    print(f"L{r['level']}{r['part']} {r['bookdir'][:38]:38s} img={r['n_img']:3d} aud={r['n_audio']:3d} doc={r['n_docx']} whole={r['whole_audio'][:35]}")
