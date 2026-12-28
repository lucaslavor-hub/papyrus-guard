"""Create separate review tiles for actual June gaps using strict relay provenance."""
import argparse
from pathlib import Path
import csv
import cv2
import numpy as np
from crossings import links


def extend(uv):
    step = (uv[:, -1:] - uv[:, :1]) / 21
    return np.concatenate([uv[:, :1] + step*np.array([-2,-1], 'f')[:,None],
                           uv, uv[:, -1:] + step*np.array([1,2], 'f')[:,None]], axis=1)


def review(folder, out):
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    june, july = [cv2.imread(str(folder / (s+'.jpg')), 0)
                  for s in ['20260623143441', '20260701183126']]
    with np.load(folder / 'strict-provenance.npz', allow_pickle=False) as d:
        x, y, uv = d['start'], d['row'], d['july_xy']
    if june is None or july is None or uv.shape != (len(x),22,2) or y.shape != x.shape:
        raise ValueError('Run the strict relay pipeline first')
    uv = extend(uv)
    if (not np.isfinite(uv).all() or (uv < 0).any() or
            (uv >= np.array(july.shape[::-1])-1).any() or
            (x < 3).any() or (x+24 >= june.shape[1]).any() or
            (y < 0).any() or (y >= len(june)).any()):
        raise ValueError('Invalid coordinates')
    order = np.lexsort((y, x))
    same = np.diff(x[order]) == 0
    step = np.diff(y[order])
    if np.any(same & (step == 0)):
        raise ValueError('Duplicate rows')
    runs = np.split(order, np.flatnonzero(~same | (step != 1))+1)
    rows, images, lookup = [], [], []
    for run in runs:
        for j in range(0, len(run)-15, 16):
            i = run[j:j+16]
            c, r = int(x[i[0]]), int(y[i[0]])
            raw = june[r:r+16, c-3:c+25]
            relay = raw.copy()
            relay[:, 1:-1] = cv2.remap(july, uv[i], None, cv2.INTER_LINEAR)
            t = np.arange(28)/27
            linear = raw[:, :1]*(1-t) + raw[:, -1:]*t
            agree = links(relay,128) == links(linear,128)
            choice = relay if agree else linear
            rows.append([len(rows), c-2, r, 'relay' if agree else 'linear'])
            images.append(np.stack([raw, linear, relay, choice]).astype('f'))
            lookup.append(uv[i])
    if not rows:
        raise ValueError('No complete tiles')
    out.mkdir()
    np.savez_compressed(out/'tiles.npz', images=images, july_xy=lookup)
    with (out/'index.csv').open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['index','start','row','choice'])
        w.writerows(rows)
    print(len(rows), 'tiles,', sum(v[-1] == 'linear' for v in rows), 'fallbacks')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    review(Path.cwd(), args.output)
