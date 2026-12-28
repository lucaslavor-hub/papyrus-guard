"""Evaluate connections across 22 withheld map pixels after run.sh."""
import csv
import os
import cv2
import numpy as np
from PIL import Image
from evaluate_maps import valid_rows


def links(tile, threshold):
    mask = tile > threshold
    _, labels = cv2.connectedComponents(mask.astype('uint8'), connectivity=8)
    ends = []
    for edge in (0, -1):
        a = mask[:, edge]
        starts = np.flatnonzero(a & ~np.r_[False, a[:-1]])
        ends.append([(i, labels[i, edge]) for i in starts])
    return {(i, j) for i, u in ends[0] for j, v in ends[1] if u == v}


def tiles(s, june, mesh):
    with np.load(f'map{s}.npz') as d:
        y, x, f, l, g, w, k, h, r = [d[z] for z in 'yxflpwkdr']
    valid = valid_rows(y, x, mesh, False) & k & (h-r > 15) & np.load(f'support{s}.npy')

    ids = np.flatnonzero(valid)
    breaks = np.where((np.diff(y[ids]) != 1) | (np.diff(x[ids]) != 0))[0]+1
    for run in np.split(ids, breaks):
        for start in range(0, len(run)-15, 16):
            i = run[start:start+16]
            c, t = x[i[0]], y[i[0]]
            assert np.array_equal(june[t:t+16, c:c+22], f[i])
            images = [np.c_[june[y[i], c-1], a[i], june[y[i], c+22]]
                         for a in (f, l, g, w)]
            images.append((images[1] + images[2])/2)
            # Exploratory fallback. Decide once at 128 without seeing reference pixels.
            images.append(images[2] if links(images[1], 128) == links(images[2], 128) else images[1])
            yield c, t, images


def main():
    june = cv2.imread('20260623143441.jpg', 0)
    mesh = np.asarray(Image.open('20260623143441/x.tif'))
    with open('extra.csv' if os.getenv('PG_EXTRA_CONTROL') == '1' else 'crossings.csv', 'w', newline='') as file:
        out = csv.writer(file, lineterminator='\n')
        out.writerow(['offset', 'threshold', 'tiles', 'reference', 'method',
                      'matched', 'extra', 'missed', 'f1', 'exact', 'active', 'intensity_mae', 'gradient_mae'])
        for s in ((-3200,) if os.getenv("PG_EXTRA_CONTROL") == "1" else (-4400, 20, -20, 32, -32)):
            batch = list(tiles(s, june, mesh))
            stack = np.array([z for c, t, z in batch], float)
            diff = stack[:, 1:] - stack[:, :1]
            mae = np.abs(diff[:, :, :, 1:-1]).mean((0,2,3))
            grad = np.abs(np.diff(diff, axis=-1)).mean((0,2,3))
            for threshold in (96, 128, 160):
                counts = np.zeros((5, 5), int)
                for c, t, images in batch:
                    a, *others = [links(im, threshold) for im in images]
                    for i, b in enumerate(others):
                        counts[i] += [len(a & b), len(b-a), len(a-b), a == b, bool(a)]
                for j, (name, (tp, fp, fn, eq, active)) in enumerate(zip(('linear','relay','shift125','half','fallback'), counts)):
                    out.writerow([s, threshold, len(batch), tp+fn, name, tp, fp, fn,
                                  round(2*tp/max(1, 2*tp+fp+fn), 5), eq, active, round(mae[j],4), round(grad[j],4)])


if __name__ == '__main__':
    main()
