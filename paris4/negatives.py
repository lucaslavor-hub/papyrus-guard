from safe import *

p = load(20260623143441)
w, m = fit(p)
y, x = spans(p)
a = np.load("safe0.npz")
ids = np.random.default_rng(42).choice(np.flatnonzero(a["k"]), 1000, replace=False)
y, x = y[ids], x[ids]
base = np.stack([p[r - 4 : r + 5, c - 5 : c + 15] for r, c in zip(y, x)])
u = p[y, x + 9] - p[y, x]
v = p[y + 1, x] - p[y - 1, x]
n = np.cross(u, v)
n /= np.linalg.norm(n, axis=1, keepdims=True)
for delta in (0, 10, 20, 40, 80, 200):
    b = base.copy()
    b[:, :, 14:] += delta * n[:, None, None]
    out, r, k = predict(
        b.reshape(-1, 20, 3), np.arange(1000) * 9 + 4, np.full(1000, 5), w, m
    )
    print(delta, k.sum(), (k & (r < 1)).sum())
