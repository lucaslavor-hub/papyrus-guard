import numpy as np, cv2
from pathlib import Path

a = cv2.imread("20260623143441.jpg", 0)
b = cv2.imread("20260701183126.jpg", 0)
for prefix, n in [("strict-", 33022), ("", 95450)]:
    d = np.load(prefix + "provenance.npz")
    y, x = d["row"], d["start"]
    im = cv2.imread(prefix + "overlay.png", 0)
    mask = cv2.imread(prefix + "mask.png", 0) > 0
    assert len(y) == n and len(np.unique(x)) == 43
    assert mask.sum() == 22 * n and np.array_equal(im[~mask], a[~mask])
    for i in range(0, n, 10000):
        s = slice(i, i + 10000)
        pix = cv2.remap(b, d["july_xy"][s], None, cv2.INTER_LINEAR)
        ix = (y[s, None], x[s, None] + np.arange(22))
        assert mask[ix].all() and np.array_equal(im[ix], pix)
    print(prefix, n * 22, "samples verified")
