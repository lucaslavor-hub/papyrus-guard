import numpy as np
from scan import load


def spans(p):
    v = p[..., 0] > 0
    y, x = np.where(v[:, :-9] & ~v[:, 1:-8] & v[:, 9:] & ~v[:, 8:-1])
    c = np.bincount(x)
    sel = (c[x] > 100) & (~v[y[:, None], x[:, None] + np.arange(1, 9)]).all(1)
    return y[sel], x[sel]


def feat(p, y, x):
    # chord-relative boundary residuals and cross-ribbon variation
    l = p[y, x].astype(float)
    r = p[y, x + 9].astype(float)
    d = (r - l) / 9
    off = np.r_[np.arange(-5, 1), np.arange(9, 15)]

    def get(i):
        return p[np.clip(y + i, 0, len(p) - 1)[:, None], x[:, None] + off].astype(float)

    b = get(0)
    X = [b - l[:, None] - d[:, None] * off[:, None]]
    for i in [1, 2, 4]:
        t, u = get(i), get(-i)
        X.append((u + t) * 0.5 - b)
    f = np.concatenate(X, axis=1)
    return f, l[:, None] + d[:, None] * np.arange(1, 9)[:, None]


def target(p, y, x):
    return p[y[:, None], x[:, None] + np.arange(1, 9)]


def train(p):
    rng = np.random.default_rng(24)
    y = rng.integers(5, len(p) - 5, 80000)
    x = rng.integers(6, p.shape[1] - 16, len(y))
    m = (
        np.minimum.reduce(
            [
                p[y + i, x + j, 0]
                for i in [0, 1, -1, 2, -2, 4, -4]
                for j in range(-5, 15)
            ]
        )
        > 0
    )
    y, x = y[m], x[m]
    f, z = feat(p, y, x)
    a = f.transpose(0, 2, 1).reshape(-1, f.shape[1])
    t = (target(p, y, x) - z).transpose(0, 2, 1).reshape(-1, 8)
    return np.linalg.solve(a.T @ a + np.eye(a.shape[1]) * 1, a.T @ t)


def compare(p, y, x, w):
    f, z = feat(p, y, x)
    tau = np.arange(1, 9)[:, None] / 9
    h = (
        z
        - 9 * (tau**3 - 2 * tau**2 + tau) * f[:, 4, None]
        + 9 * (tau**3 - tau**2) * f[:, 7, None]
    )
    return z, h, z + w.T @ f
