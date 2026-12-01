# -*- coding: utf-8 -*-
"""batch_pages.py 的并行版本：4 进程处理 264 本 PDF，日志实时写入 _batch_parallel.log"""
import os, sys, glob, multiprocessing as mp
import batch_pages as B

LOG = os.path.join(os.path.dirname(__file__), '_batch_parallel.log')


def task(args):
    folder, fname = args
    stem = os.path.splitext(fname)[0]
    outdir = os.path.join(B.PDF_ROOT, folder, stem)
    if os.path.exists(os.path.join(outdir, f'{stem}_p02.jpg')):
        return ('skip', fname)
    try:
        B.process_pdf(folder, fname)
        return ('done', fname)
    except Exception as e:
        return ('error', f'{fname}: {e}')


def main():
    jobs = []
    folders = [d for d in sorted(os.listdir(B.PDF_ROOT))
               if os.path.isdir(os.path.join(B.PDF_ROOT, d))
               and not d.startswith(('00', '01'))]
    for folder in folders:
        for path in sorted(glob.glob(os.path.join(B.PDF_ROOT, folder, '*.pdf'))):
            jobs.append((folder, os.path.basename(path)))
    print(f'任务总数 {len(jobs)}', flush=True)
    done = err = 0
    with open(LOG, 'w', encoding='utf-8') as log, \
         mp.Pool(4) as pool:
        for status, msg in pool.imap_unordered(task, jobs):
            if status == 'done':
                done += 1
            elif status == 'error':
                err += 1
            log.write(f'{status} {msg}\n')
            log.flush()
            print(f'[{done}完成/{err}错误] {status} {msg}', flush=True)
    print(f'全部结束: 完成 {done}, 错误 {err}', flush=True)


if __name__ == '__main__':
    main()
