from trial import *


@lru_cache(None)
def mats(h, l):
    a = np.eye(h * l).reshape(h, l, -1)
    M = []
    for x, y in [(2, 0), (1, 1), (1, 0), (3, 0), (2, 1)]:
        v = np.diff(np.diff(a, x, 0), y, 1).reshape(-1, h * l)
        w = v.T @ v
        if x != y:
            v = np.diff(np.diff(a, y, 0), x, 1).reshape(-1, h * l)
            w += v.T @ v
        M.append(w)
    return M


R, P, K = build()
a = np.load("local.npz")["stock"]
b = np.load("local.npz")["v1"]


def stats(out):
    e = [np.linalg.norm(z[k] - v[k], axis=1) for z, k, v in zip(P, K, out)]
    return np.array([t.mean() for t in e]), np.concatenate(e)


ref, _ = stats(a)
old, oo = stats(b)
print("old", old.mean(), sum(oo > 4), sum(old > ref))
for pad in [2, 3]:
    best = []
    for mix in [4, 12, 24, 48]:
        for third, cross in [
            (0, 0),
            (0.5, 2),
            (1, 6),
            (2, 6),
            (2, 12),
            (5, 20),
            (10, 30),
            (10, 100),
            (50, 100),
            (100, 600),
        ]:
            out = P.copy()
            for j, (z, k) in enumerate(zip(P, K)):
                y, x = np.where(k)
                s = np.s_[
                    max(y.min() - pad, 0) : y.max() + pad + 1,
                    max(x.min() - pad, 0) : x.max() + pad + 1,
                ]
                w, u = z[s], k[s]
                h, l = u.shape
                n = max(h, l)

                def solve():
                    W = mats(h, l)
                    A = sum(v * t for v, t in zip([1, mix, 0, third, cross], W))
                    i = u.ravel()
                    return np.linalg.solve(A[i][:, i], -A[i][:, ~i] @ w[~u])

                out[j, k] = solve() if not np.array_equal(a[j], b[j]) else a[j, k]
            e, ee = stats(out)
            best.append(
                tuple(
                    round(float(v), 4)
                    for v in [
                        e.mean(),
                        sum(ee > 4),
                        ee.max(),
                        sum(e > ref),
                        sum(e < old),
                        mix,
                        third,
                        cross,
                    ]
                )
            )
    print(pad, sorted(best)[:6], sorted(best, key=lambda x: x[1])[:3])
