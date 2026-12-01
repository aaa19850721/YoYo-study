# -*- coding: utf-8 -*-
"""重跑误涂白的书（_rerun_books.txt 列出目录+书名），4 进程并行"""
import os, shutil, multiprocessing as mp
import batch_pages as B

HERE = os.path.dirname(__file__)
LIST = os.path.join(HERE, '_rerun_books.txt')


def task(args):
    folder, stem = args
    outdir = os.path.join(B.PDF_ROOT, folder, stem)
    if os.path.isdir(outdir):
        shutil.rmtree(outdir)
    try:
        B.process_pdf(folder, stem + '.pdf')
        return ('done', stem)
    except Exception as e:
        return ('error', f'{stem}: {e}')


def main():
    jobs = []
    for line in open(LIST, encoding='utf-8'):
        folder, stem = line.rstrip('\n').split('\t')
        jobs.append((folder, stem))
    print(f'重跑 {len(jobs)} 本', flush=True)
    done = err = 0
    with mp.Pool(4) as pool:
        for status, msg in pool.imap_unordered(task, jobs):
            done += status == 'done'
            err += status == 'error'
            print(f'[{done}/{len(jobs)}] {status} {msg}', flush=True)
    print(f'结束: 完成 {done}, 错误 {err}', flush=True)


if __name__ == '__main__':
    main()
