from trial import *
import time
from scipy.ndimage import minimum_filter


def additional(r):
    rows = []
    tiles = []
    masks = []
    for s in sorted(set(x[1] for x in r) | {"w058"}):
        m = read("inputs/" + s if s != "w058" else s)
        ok = minimum_filter(
            np.isfinite(m).all(-1) & (m.min(-1) > 0), size=20, mode="constant"
        )

        def exclude(y, x, d):
            ok[max(y - d, 0) : y + d + 1, max(x - d, 0) : x + d + 1] = False

        for t, name, y, x, _ in r:
            if name == s:
                exclude(y, x, 12)
        rng = np.random.default_rng(int(s.strip("w")) + 43029)
        for i in range(36):
            c = np.argwhere(ok)
            if not len(c):
                break
            y, x = rng.choice(c)
            exclude(y, x, 19)
            yy, xx = np.indices((20, 20)) - 9.5
            a = rng.random() * np.pi
            u = xx * np.cos(a) + yy * np.sin(a)
            v = yy * np.cos(a) - xx * np.sin(a)
            k = (
                (u / [4, 6, 7][i % 3]) ** 2
                + ((v - 0.6 * np.sin(u)) / [2.5, 3, 5][i % 3]) ** 2
            ) < 1
            rows.append(["fresh", s, y, x, i])
            tiles.append(m[y - 10 : y + 10, x - 10 : x + 10])
            masks.append(k)
    return rows, np.stack(tiles), np.stack(masks)


def evaluate(R, P, K):
    q = P.copy()
    q[K] = -1
    out = []
    times = []
    for name in ("up", "work", "next"):
        start = time.perf_counter()
        b = batch(name, q)
        times.append(time.perf_counter() - start)
        assert (
            np.all(np.isfinite(b)) and (b >= 0).all() and np.array_equal(b[~K], P[~K])
        )
        out.append(b)
    print(len(R), times, flush=True)
    rows = []
    for j, r in enumerate(R):
        z, k = P[j], K[j]
        d = dict(zip("set segment row col shape".split(), r))
        d["nodes"] = k.sum()
        n = np.cross(*np.gradient(z.astype(float), axis=(0, 1)))
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        for name, b in zip(["stock", "v1", "v2"], out):
            e = b[j, k] - z[k]
            l = np.linalg.norm(e, axis=1)
            d[name] = l.mean()
            d[name + "_max"] = l.max()
            d[name + "_bad"] = (l > 4).sum()
            d[name + "_normal"] = abs((e * n[k]).sum(-1)).mean()
        rows.append(d)
    return pd.DataFrame(rows), out


if __name__ == "__main__":
    r, p, k = build()
    a, out = evaluate(r, p, k)
    np.savez("local.npz", p=p, k=k, stock=out[0], v1=out[1], v2=out[2])
    b, _ = evaluate(*additional(r))
    df = pd.concat([a, b], ignore_index=True)
    df.to_csv("scores.csv", index=False)
    df[df.v1 > df.stock].to_csv("losses.csv", index=False)
    for d in [a, b]:
        print(d.groupby("segment")[["stock", "v1", "v2"]].mean().round(3))
        for s in ("stock", "v1", "v2"):
            print(
                s,
                d[s].mean(),
                d[s + "_bad"].sum(),
                d[s + "_max"].max(),
                sum(d[s] < d.stock),
                sum(d[s] > d.stock),
                d[s + "_normal"].mean(),
            )
        print(
            "vs v1",
            sum(d.v2 < d.v1),
            sum(d.v2 > d.v1),
            "fixed",
            sum((d.v1 > d.stock) & (d.v2 < d.stock)),
        )
