import sys, glob, os
import numpy as np
from PIL import Image

def detect(f):
    a = np.asarray(Image.open(f).convert('L')).astype(float)
    h, w = a.shape
    x0, x1 = int(w * 0.36), int(w * 0.64)
    seg = a[int(h * 0.06):int(h * 0.94), x0:x1]
    std = seg.std(axis=0)
    mean = seg.mean(axis=0)
    # 中缝通常是低方差带（页边留白），也可能是暗线
    k = 9
    # 低方差滑动平均
    sma = np.convolve(std, np.ones(k)/k, mode='same')
    mma = np.convolve(mean, np.ones(k)/k, mode='same')
    best_std = int(np.argmin(sma)) + x0
    # 暗线候选：中间区域 mean 最低
    best_dark = int(np.argmin(mma)) + x0
    return w, h, best_std, float(sma[best_std-x0]), best_dark, float(mma[best_dark-x0])

if __name__ == '__main__':
    for f in sys.argv[1:]:
        w, h, bs, bsv, bd, bdm = detect(f)
        print('%-12s %dx%d | 低方差缝 x=%d(%.0f) | 暗线 x=%d(%.0f)' %
              (os.path.basename(f), w, h, bs, bsv, bd, bdm))
