import os
import numpy as np, cv2
from scipy.ndimage import uniform_filter1d


def maps(s, a, b):
    t = np.load(f"uv{s}.npz")
    for x in np.unique(t["x"]):
        ix = t["x"] == x
        y, u, r, v = [t[n][ix] for n in ["y", "u", "r", "valid"]]
        d = u[:, 2] - u[:, 1]
        good = (
            v
            & (r < 8)
            & (np.linalg.norm(d - [0, 9], axis=1) < 1.5)
            & (np.linalg.norm(u[:, 2] - u[:, 1], axis=1) > 7.5)
        )
        ya = y[good]
        ua = u[good, 1:3]
        ra = r[good]
        if len(ya) < 2:
            continue
        rows = np.arange(a.shape[0])
        z = (rows + 0.5) / 2.5
        idx = np.searchsorted(ya, z).clip(1, len(ya) - 1)
        gap = ya[idx] - ya[idx - 1]
        m = ((z - ya[idx - 1]) / gap)[:, None, None]
        g = (1 - m) * ua[idx - 1] + m * ua[idx]
        diff = ua[idx] - ua[idx - 1] - np.stack([gap, gap * 0], axis=1)[:, None]
        ok = (
            (gap <= 20)
            & (z >= ya[0])
            & (z <= ya[-1])
            & (np.linalg.norm(diff, axis=-1).max(1) < 1.5)
        )
        start = int(np.ceil(x * 2.5 - 0.5))
        c = np.arange(start - 22, start + 44)
        h = (c + 0.5) / 2.5 - x
        uv = g[:, 1, None] * (h[None, :, None] / 9) + g[:, 0, None] * (
            1 - h[None, :, None] / 9
        )
        coord = (uv[..., ::-1] * 2.5 - 0.5).astype("f")
        remap = lambda off: cv2.remap(
            b, coord + np.float32([0, off]), None, cv2.INTER_LINEAR
        )
        f = a[:, c]
        p = remap(0)
        wrong = remap(125)

        def guard(g):
            left = np.abs(f[:, :18].astype(float) - g[:, :18]).mean(1)
            right = np.abs(f[:, -18:].astype(float) - g[:, -18:]).mean(1)
            return uniform_filter1d(np.maximum(left, right), 21)

        # Only observed flank intensities enter the check.
        score = guard(p)
        control = guard(wrong)
        accept = ok & (score < 30)
        yield x, start, f, p, wrong, ok, accept, score, control, coord


if __name__ == "__main__":
    a = cv2.imread("20260623143441.jpg", 0)
    b = cv2.imread("20260701183126.jpg", 0)
    for s in ((-3200,) if os.getenv("PG_EXTRA_CONTROL") == "1" else (0, 20, -20, 32, -32, -4400)):
        data = []
        for x, c, f, p, w, ok, accept, score, control, coord in maps(s, a, b):
            y = np.where(ok)[0]
            lin = (
                f[:, 21, None] * (1 - np.arange(1, 23) / 23)
                + f[:, 44, None] * np.arange(1, 23) / 23
            )
            data.append(
                [
                    y,
                    np.full(len(y), c),
                    accept[y],
                    score[y],
                    control[y],
                    *[g[y, 22:44] for g in (f, p, w)],
                    lin[y],
                    coord[y, 22:44],
                ]
            )
        y, x, k, r, d, f, p, w, l, uv = map(np.concatenate, zip(*data))
        np.savez(f"map{s}", y=y, x=x, k=k, r=r, d=d, f=f, p=p, w=w, l=l, uv=uv)
