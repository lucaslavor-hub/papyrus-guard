from bridge import *
from scipy.ndimage import map_coordinates
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess, itertools


def ct(grid):
    y, x = np.mgrid[1:21:0.05, 1:21:0.05]
    p = np.stack(
        [
            map_coordinates(c, [y, x], order=1)
            for c in grid.astype(float).transpose(2, 0, 1)
        ],
        -1,
    )
    n = np.cross(*np.gradient(p, axis=(0, 1)))
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    pts = (p[..., None, :] + n[..., None, :] * np.arange(-18, 19)[:, None])[..., ::-1]
    lo = pts.min((0, 1, 2)).astype(int)
    hi = pts.max((0, 1, 2)).astype(int) + 2
    v = np.zeros(hi - lo, "u1")

    def block(ijk):
        orig = np.array(ijk) * 128
        a = np.maximum(lo, orig)
        b = np.minimum(hi, orig + 128)

        def ix(o):
            return tuple(slice(i, j) for i, j in zip(a - o, b - o))

        f = Path("ct") / "_".join(map(str, ijk))
        if not f.exists():
            url = (
                "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHercParis4/volumes/20260411134726-2.400um-0.2m-78keV-masked.zarr/0/"
                + "/".join(map(str, ijk))
            )
            subprocess.run(
                ["curl", "--retry", "2", "-fsSL", url, "-o", str(f)], check=True
            )
        v[ix(lo)] = np.fromfile(f, "u1").reshape((128,) * 3)[ix(orig)]

    Path("ct").mkdir(exist_ok=True)
    points = pts[::3, ::3, ::3].reshape(-1, 3)
    tiles = set()
    for off in itertools.product((-10, 10), repeat=3):
        tiles.update(map(tuple, np.unique(((points + off) // 128).astype(int), axis=0)))
    keys = set(
        map(tuple, np.unique((pts.astype(int) // 128).reshape(-1, 3)[::6], axis=0))
    )
    tiles.update(keys)
    valid = [
        t
        for t in tiles
        if np.all((np.array(t) * 128 < hi) & ((np.array(t) + 1) * 128 > lo))
    ]
    print(len(valid), flush=True)
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(block, valid))
    for off in itertools.product((0, 1), repeat=3):
        a = ((pts.astype(int) + off) // 128).reshape(-1, 3) @ [1000000, 1000, 1]
        assert set(np.unique(a)) <= {i * 1000000 + j * 1000 + k for i, j, k in valid}
    return map_coordinates(v, np.moveaxis(pts - lo, -1, 0), order=1)


if __name__ == "__main__":
    p = load(20260623143441)
    w = np.load("w.npy")
    for x in [5001, 5021]:
        y = np.arange(1982, 2004)
        a = p[1982:2004, x - 6 : x + 16].copy()
        for name, q in zip(
            ["linear", "hermite", "learned", "intact"],
            [*compare(p, y, np.full_like(y, x), w), a[:, 7:15].copy()],
        ):
            if name == "intact" and x == 5001:
                continue
            a[:, 7:15] = q
            print(x, name, a.min(), flush=True)
            np.save(f"{x}-{name}", ct(a))
