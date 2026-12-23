from PIL import Image
from pathlib import Path
import csv, subprocess, sys
import numpy as np, pandas as pd
from scipy.ndimage import label, find_objects
from functools import lru_cache


def read(d):
    return np.stack([np.asarray(Image.open(Path(d) / (c + ".tif"))) for c in "xyz"], -1)


def batch(t, q):
    r = subprocess.run(
        [t + "/solver", *map(str, q.shape[1:3])],
        input=q.tobytes(),
        capture_output=True,
        check=True,
    )
    return np.frombuffer(r.stdout, "f").reshape(q.shape)


def build():
    l, _ = label(read("inputs/public.tifxyz")[..., 0] < 0, np.ones((3, 3)))
    objs = find_objects(l)
    R = []
    P = []
    K = []
    for tag in ("coarse", "extra"):
        df = pd.read_csv("evidence/" + tag + ".csv", dtype={"segment": str})
        for s, g in df.groupby("segment"):
            m = read("inputs/" + s)
            for r in g.itertuples():
                y, x = r.row, r.col
                i = int(r.gap) if tag == "coarse" else -int(r.side)
                v = l[objs[i - 1]] == i if i > 0 else np.ones((-i, -i), bool)
                k = np.zeros((20, 20), bool)
                h, w = v.shape
                a, b = (20 - h) // 2, (20 - w) // 2
                k[a : a + h, b : b + w] = v
                R.append([tag, s, y, x, i])
                K.append(k)
                P.append(m[y - 10 : y + 10, x - 10 : x + 10])
    return R, np.stack(P), np.stack(K)


