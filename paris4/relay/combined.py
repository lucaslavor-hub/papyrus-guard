from donor import *
from safe import fit, predict
import csv

p = load(20260623143441)
q = load(20260701183126)
tr = tree(q)
w, m = fit(p)
y, x = spans(p)


def gate(h):
    u, res, ok = inv(q, h, tr[1][tr[0].query(h)[1]])
    d = np.linalg.norm(u[:, 2] - u[:, 1] - [0, 9], axis=1)
    r = np.linalg.norm(res, axis=2).max(1)
    jump = np.linalg.norm(res[:, 2] - res[:, 1], axis=1)
    return ok.all(1) & (r < 8) & (d < 1.5) & (jump < 3)


a = np.load("safe0.npz")
rim = p[y[:, None], x[:, None] + np.array([-1, 0, 9, 10])]
new = gate(rim) & a["k"]
np.save("corroborated.npy", new & (a["r"] < 1))
print(
    "all, corroborated, both", len(y), new.sum(), (new & (a["r"] < 1)).sum(), flush=True
)
idx = np.random.default_rng(4242).choice(
    np.flatnonzero(a["k"] & (y >= 4) & (y < len(p) - 4)), 10000, replace=False
)
y, x = y[idx], x[idx]
base = np.stack([p[r - 4 : r + 5, c - 5 : c + 15] for r, c in zip(y, x)])
n = np.cross(p[y, x + 9] - p[y, x], p[y + 1, x] - p[y - 1, x])
n /= np.linalg.norm(n, axis=1, keepdims=True)
with open("safety.csv", "w") as f:
    csvout = csv.writer(f, lineterminator="\n")
    csvout.writerow(["offset", "broad", "selective", "corroborated", "both"])
    for delta in (0, 5, -5, 10, -10, 20, -20, 40, -40, 80, -80, 200, -200):
        b = base.copy()
        b[:, :, 14:] += delta * n[:, None, None]
        h = b[:, 4, [4, 5, 14, 15]]
        check = gate(h)
        o, r, k = predict(
            b.reshape(-1, 20, 3), np.arange(len(y)) * 9 + 4, np.full(len(y), 5), w, m
        )
        csvout.writerow(
            [
                delta,
                k.sum(),
                (k & (r < 1)).sum(),
                (k & check).sum(),
                (k & check & (r < 1)).sum(),
            ]
        )
