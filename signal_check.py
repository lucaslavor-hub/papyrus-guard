from trial import *
from scipy.ndimage import map_coordinates
import itertools


def key(k, v):
    return (Path("inputs") / k / "blocks" / "_".join(map(str, v)),)


def coords(a, mask):
    y, x = np.where(mask)
    yy, xx = np.mgrid[
        y.min() - 1 : y.max() + 1 : 0.125, x.min() - 1 : x.max() + 1 : 0.125
    ]
    inside = mask[np.floor(yy + 0.5).astype(int), np.floor(xx + 0.5).astype(int)]
    p = np.stack(
        [
            map_coordinates(c, [yy, xx], order=1)
            for c in a.astype(float).transpose(2, 0, 1)
        ],
        -1,
    )
    n = np.cross(*np.gradient(p, axis=(0, 1)))
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (p[inside, None] + n[inside, None] * np.arange(-8, 9)[:, None])[..., ::-1]


def blocks(c):
    a = np.floor(c.reshape(-1, 3)).astype(int)
    for d in itertools.product(range(2), repeat=3):
        for t in np.unique(((a + d) // 128) @ [1000000, 1000, 1]):
            yield (t // 1000000, t // 1000 % 1000, t % 1000)


def sample(c, k):
    lo = c.min((0, 1)).astype(int)
    hi = c.max((0, 1)).astype(int) + 2
    v = np.zeros(hi - lo, "u1")
    for t in set(blocks(c)):
        origin = np.array(t) * 128
        a = np.maximum(lo, origin)
        b = np.minimum(hi, origin + 128)

        def ix(o):
            return tuple(slice(i, j) for i, j in zip(a - o, b - o))

        v[ix(lo)] = np.fromfile(key(k, t)[0], "u1").reshape((128,) * 3)[ix(origin)]
    return map_coordinates(v, np.moveaxis(c - lo, -1, 0), order=1, output=float)


if __name__ == "__main__":
    d = np.load("local.npz")
    df = pd.read_csv("scores.csv", dtype={"segment": str})
    r = []
    for j, row in df[df["set"] == "coarse"].iterrows():
        s = row.segment
        m = d["k"][j]
        try:
            v = [sample(coords(d[a][j], m), s) for a in ["p", "stock", "v1", "v2"]]
            assert np.std(v[0]) > 0
            r.append([s, row.row, row.col, *[abs(a - v[0]).mean() for a in v[1:]]])
        except FileNotFoundError:
            r.append([s, row.row, row.col, None, None, None])
    df = pd.DataFrame(r, columns="segment row col stock v1 v2".split())
    df.to_csv("ct.csv", index=False)
    print(
        df.groupby("segment").agg(
            {"stock": ["count", "mean"], "v1": "mean", "v2": "mean"}
        ),
        df.mean(numeric_only=True),
    )
