from bridge import *
from scipy.spatial import cKDTree


def tree(q):
    a, b = np.where(q[::5, ::5, 0] > 0)
    a *= 5
    b *= 5
    return cKDTree(q[a, b]), np.stack([a, b], 1)


def interp(q, uv):
    i, j = np.moveaxis(np.floor(uv).astype(int), -1, 0)
    u, v = np.moveaxis(uv, -1, 0)
    u = (u - i)[..., None]
    v = (v - j)[..., None]
    i = i.clip(0, len(q) - 2)
    j = j.clip(0, q.shape[1] - 2)
    a, b, c, d = q[i, j], q[i + 1, j], q[i, j + 1], q[i + 1, j + 1]
    ok = np.minimum.reduce([t[..., 0] for t in [a, b, c, d]]) > 0
    du = (b - a) * (1 - v) + (d - c) * v
    dv = (c - a) * (1 - u) + (d - b) * u
    return a + du * u + v * (c - a), du, dv, ok


def inv(q, g, seed):
    uv = seed.astype(float)
    for _ in range(5):
        pt, a, b, valid = interp(q, uv)
        e = g - pt
        dot = lambda m, n: (m * n).sum(-1)
        u = dot(a, a)
        v = dot(b, b)
        w = dot(a, b)
        h = dot(a, e)
        k = dot(b, e)
        uv += np.clip(
            np.stack([v * h - w * k, u * k - w * h], -1)
            / np.maximum(u * v - w * w, 1)[..., None],
            -3,
            3,
        )
    pt, a, b, valid = interp(q, uv)
    return uv, g - pt, valid


def transfer(p, y, x, q, tr):
    # Only the known four edge columns are used to locate the matching July strip.
    rim = p[y[:, None], x[:, None] + [-1, 0, 9, 10]]
    uv, res, ok = inv(q, rim, tr[1][tr[0].query(rim)[1]])
    t = np.arange(1, 9)[:, None] / 9

    def herm(a):
        return (
            (1 - t) * a[:, 1, None]
            + t * a[:, 2, None]
            + t
            * (1 - t)
            * (
                (1 - t)
                * (
                    9 * (a[:, 1, None] - a[:, 0, None])
                    - (a[:, 2, None] - a[:, 1, None])
                )
                - t
                * (
                    9 * (a[:, 3, None] - a[:, 2, None])
                    - (a[:, 2, None] - a[:, 1, None])
                )
            )
        )

    pred = herm(uv)
    loc, a, b, valid = interp(q, pred)
    n = np.cross(a, b)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    r = np.linalg.norm(res, axis=-1).max(1)
    d = np.linalg.norm(uv[:, 2] - uv[:, 1], axis=1)
    keep = ok.all(1) & valid.all(1) & (d > 6) & (d < 12) & (r < 2)
    return loc, n, keep, r, loc + herm(res)
