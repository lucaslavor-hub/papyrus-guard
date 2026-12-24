"""Evaluate fixed masks in both modes and write a separate provenance layer."""

import numpy as np, cv2, csv
from PIL import Image
from pathlib import Path


def valid_rows(y, x, p, real):
    rows = np.floor((y + 0.5) / 2.5).astype(int)
    cols = np.rint((x + 0.5) / 2.5).astype(int)
    ok = rows + 1 < len(p)
    rows = rows.clip(0, len(p) - 2)
    for v in (0, 1):
        for j in range(10):
            keep = p[rows + v, cols + j] > 0
            ok &= ~keep if real and 1 <= j <= 8 else keep
    return ok


def metrics(f, b):
    fg = f > 128
    bg = b > 128
    return [
        float(abs(f.astype(float) - b).mean()),
        float((fg & bg).sum() / max(1, (fg | bg).sum())),
    ]


def report(prefix):
    a = cv2.imread("20260623143441.jpg", 0)
    p = np.asarray(Image.open("20260623143441/x.tif"))
    with open(prefix + "comparison.csv", "w") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(
            "offset x eligible selected linear_mae linear_iou transfer_mae transfer_iou shifted_mae shifted_iou".split()
        )
        for s in [20, -20, 32, -32, -4400, 0]:
            d = np.load(f"map{s}.npz")
            y, x, f, g, w, l, r, h, k = [d[z] for z in "y x f p w l r d k".split()]
            ok = valid_rows(y, x, p, s == 0)
            sel = ok & k & (h - r > 15)
            if prefix:
                sel &= np.load(f"support{s}.npy")
            print(
                "offset",
                s,
                "eligible",
                ok.sum(),
                "selected",
                sel.sum(),
                "starts",
                len(np.unique(x[sel])),
            )
            if s:
                for i in [ok, sel]:
                    print("MAE / IoU", *[metrics(f[i], b[i]) for b in (l, g, w)])
                for c in np.unique(x):
                    i = sel & (x == c)
                    values = (
                        [v for b in (l, g, w) for v in metrics(f[i], b[i])]
                        if i.any()
                        else [""] * 6
                    )
                    out.writerow([s, c, int((ok & (x == c)).sum()), i.sum(), *values])
            else:
                for c in np.unique(x):
                    out.writerow(
                        [s, c, int((ok & (x == c)).sum()), int((sel & (x == c)).sum())]
                        + [""] * 6
                    )
                im = a.copy()
                mask = np.zeros_like(a)
                ind = (y[sel, None], x[sel, None] + np.arange(22))
                assert np.array_equal(f[sel], a[ind])
                im[ind] = g[sel]
                mask[ind] = 255
                assert np.count_nonzero(mask) == 22 * sel.sum() and np.array_equal(
                    a[mask == 0], im[mask == 0]
                )
                np.savez_compressed(
                    prefix + "provenance.npz",
                    row=y[sel],
                    start=x[sel],
                    july_xy=d["uv"][sel],
                    flank_mae=r[sel],
                    shift_mae=h[sel],
                )
                for name, img in [("overlay", im), ("mask", mask)]:
                    assert cv2.imwrite(
                        prefix + name + ".png", img, [cv2.IMWRITE_PNG_COMPRESSION, 1]
                    )


if __name__ == "__main__":
    report("")
    report("strict-")
