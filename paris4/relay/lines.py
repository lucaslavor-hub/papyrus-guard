from export_pcl import bilinear, bridge_row_gaps
import numpy as np, json
from scan import load
from bridge import spans

p = load(20260623143441)
y, x = spans(p)


def report(name, q):
    v = q[..., 0] > 0
    res = []
    for t in json.load(open("20260623143441-tracks.json"))["tracks"]:
        r, c = [(np.array(t[z]) + 0.5) * 1.6 for z in "vu"]
        h, k = bilinear(q, v, r, c)
        jump = np.linalg.norm(np.diff(h, axis=0), axis=1) > 3 * 32
        count = 0
        hit = 0
        for b in np.unique(x):
            i = np.where((c >= b - 2) & (c <= b + 11))[0]
            if len(i) > 2 and c[i[0]] <= b and c[i[-1]] >= b + 9:
                count += 1
                if k[i].all() and not jump[i[:-1]].any():
                    hit += 1
        res.append([count, hit, k.sum(), len(k), int(k.all() and not jump.any())])
    res = np.array(res)
    print(
        name,
        res.sum(0),
        (res[:, 0] > 0).sum(),
        ((res[:, 0] > 0) & (res[:, 0] == res[:, 1])).sum(),
        flush=True,
    )


report("raw", p)
q = p.copy()
bridge_row_gaps(q, q[..., 0] > 0)
report("inkwind", q)
a = np.load("safe0.npz")
for name, sel, o in [
    ("PR", np.ones(len(y), bool), np.load("pr0.npy")),
    ("broad", a["k"], a["o"]),
    ("selective", a["k"] & (a["r"] < 1), a["o"]),
]:
    q = p.copy()
    q[y[sel, None], x[sel, None] + np.arange(1, 9)] = o[sel]
    report(name, q)
