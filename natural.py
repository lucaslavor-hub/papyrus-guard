import numpy as np, tifffile as tf, csv
from pathlib import Path
from scipy.ndimage import label, find_objects


def read(d):
    return np.stack([tf.imread(Path(d) / (c + ".tif")) for c in "xyz"], -1)


p, a, b = map(read, ["inputs/public.tifxyz", "up.tifxyz", "next.tifxyz"])
l, n = label(p[..., 0] < 0, np.ones((3, 3)))
assert np.array_equal(a[..., 0] < 0, b[..., 0] < 0)
assert np.array_equal(a[l == 0], p[l == 0]) and np.array_equal(b[l == 0], p[l == 0])
with open("real.csv", "w") as f:
    w = csv.writer(f)
    w.writerow("id nodes changed meanShift maxShift".split())
    for i, (y, x) in enumerate(find_objects(l), 1):
        k = l == i
        if (a[k, 0] < 0).any():
            continue
        d = np.linalg.norm(a[k] - b[k], axis=-1)
        w.writerow([i, len(d), sum(d > 0), d.mean(), d.max()])
print(
    "repaired",
    np.count_nonzero((l > 0) & (a[..., 0] >= 0)),
    "changed",
    np.any(a != b, -1).sum(),
)
if Path("example-ct").exists():
    from volume import Volume

    vol = Volume("example-ct")
    with open("comparison.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(
            "id nodes method decision samples dark pct_dark pct_rim largest".split()
        )
        for i, (y, x) in enumerate(find_objects(l), 1):
            if np.array_equal(a[l == i], b[l == i]):
                continue
            s = np.s_[y.start - 2 : y.stop + 2, x.start - 2 : x.stop + 2]
            for name, q in [("vc", a), ("plate", b)]:
                k = l[s] == i
                state, info, ct, mask = vol.check(q[s], k, 75)
                w.writerow([i, k.sum(), name, state, *info])
                np.savez_compressed(f"{i}_{name}.npz", points=q[s], ct=ct, k=mask)
