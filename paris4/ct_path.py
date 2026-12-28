"""Use only the 207 pinned blocks downloaded by ct43.py."""
import csv
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from bridge import load, spans, target
from corroborate import verify

ROOT = Path(__file__).resolve().parent


def sample(points, blocks):
    lo = np.floor(points.min(axis=(0, 1, 2))).astype(int)
    hi = np.floor(points.max(axis=(0, 1, 2))).astype(int) + 2
    v = np.full(hi - lo, np.nan)
    for key, file in blocks.items():
        origin = np.array(key) * 128
        left, right = np.maximum(lo, origin), np.minimum(hi, origin + 128)
        if (left >= right).any():
            continue

        def box(o):
            return tuple(map(slice, left - o, right - o))

        v[box(lo)] = np.fromfile(file, 'u1').reshape((128,) * 3)[box(origin)]
    return map_coordinates(v, np.moveaxis(points - lo, -1, 0), order=1)


def main():
    blocks = {}
    for line in (ROOT / 'ct.sha256').read_text().splitlines():
        file = Path(line.split()[1])
        blocks[tuple(map(int, file.name.split('_')))] = file
    p = load(20260623143441)
    y, x = spans(p)
    j = x + 20
    a = np.load('safe20.npz')
    pr = np.load('pr20.npy')
    true = target(p, y, j)
    risk, pred = a['r'], a['o']
    ok = a['k'] & (pr > 0).all((1, 2)) & (true > 0).all((1, 2))
    ids = []
    for col in np.unique(x):
        b = np.flatnonzero((x == col) & ok)
        ids.extend(b[np.abs(y[b] - y[b[len(b) // 2]]) <= 12])
    ids = np.array(ids)
    keep = np.zeros(len(y), bool)
    keep[ids] = risk[ids] < 1
    _, path = verify(load(20260701183126), p, y, j, pred, keep)
    w = csv.writer(sys.stdout, lineterminator='\n')
    w.writerow(['row', 'start', 'risk', 'path', 'pr_mae', 'guard_mae'])
    for i in ids:
        r, c = y[i], j[i]
        def mid(row):
            return (p[row, c] + p[row, c + 9]) * 0.5
        n = np.cross(mid(r + 1) - mid(r - 1), p[r, c + 9] - p[r, c])
        n /= np.linalg.norm(n)
        points = np.stack([true[i], pr[i], pred[i]])[..., None, :] + n * np.arange(-18, 19)[:, None]
        values = sample(points[..., ::-1], blocks)
        if np.isfinite(values).all() and np.std(values[0]) > 0:
            errors = np.abs(values[1:] - values[0]).mean((1, 2))
            w.writerow([r, c + 1, round(risk[i], 8), int(path[i]), *errors])


if __name__ == '__main__':
    main()
