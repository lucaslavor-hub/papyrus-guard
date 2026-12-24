from bridge import *
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import map_coordinates
import subprocess, itertools, csv

p = load(20260623143441)
y, x = spans(p)
j = x + 20
a = np.load("safe20.npz")
pr = np.load("pr20.npy")
true = target(p, y, j)
keep = a["k"] & (pr > 0).all((1, 2)) & (true > 0).all((1, 2))
ii = []
for c in np.unique(x):
    b = np.flatnonzero((x == c) & keep)
    ii.append(b[len(b) // 2])
i = np.array(ii)


def diff(rows):
    return (p[rows, j[i]] + p[rows, j[i] + 9]) * 0.5


n = np.cross(diff(y[i] + 1) - diff(y[i] - 1), p[y[i], j[i] + 9] - p[y[i], j[i]])
n /= np.linalg.norm(n, axis=-1, keepdims=True)
assert np.isfinite(n).all()
pts = (
    np.stack([true[i], pr[i], a["o"][i]], 1)[..., None, :]
    + n[:, None, None, None, :] * np.arange(-18, 19)[:, None]
)[..., ::-1]
keys = set()
for b in itertools.product((0, 1), repeat=3):
    keys.update(
        map(tuple, np.unique(((pts.astype(int) + b) // 128).reshape(-1, 3), axis=0))
    )


def fetch(key):
    f = Path("ct") / "_".join(map(str, key))
    if not f.exists() or f.stat().st_size != 128**3:
        url = (
            "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHercParis4/volumes/20260411134726-2.400um-0.2m-78keV-masked.zarr/0/"
            + "/".join(map(str, key))
        )
        subprocess.run(["curl", "--retry", "2", "-fsSL", url, "-o", str(f)], check=True)


print(len(keys), flush=True)
with ThreadPoolExecutor(10) as pool:
    list(pool.map(fetch, sorted(keys)))
with open("ct43.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["row", "start", "pr", "guard"])
    for index, h in zip(i, pts):
        lo = h.min((0, 1, 2)).astype(int)
        hi = h.max((0, 1, 2)).astype(int) + 2
        v = np.full(hi - lo, np.nan)
        for key in keys:
            origin = np.array(key) * 128
            left = np.maximum(lo, origin)
            right = np.minimum(hi, origin + 128)
            if (left >= right).any():
                continue

            def ix(o):
                return tuple(slice(u, v) for u, v in zip(left - o, right - o))

            v[ix(lo)] = np.fromfile(Path("ct") / "_".join(map(str, key)), "u1").reshape(
                (128,) * 3
            )[ix(origin)]
        values = map_coordinates(v, np.moveaxis(h - lo, -1, 0), order=1)
        assert np.isfinite(values).all() and np.std(values[0]) > 0
        w.writerow(
            [y[index], j[index] + 1, *np.abs(values[1:] - values[0]).mean((1, 2))]
        )
