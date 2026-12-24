import numpy as np
from scipy.ndimage import uniform_filter1d


def support(f, p, ok):
    left = np.r_[0:18, 48:66]
    a = f[:, left].astype(float)
    b = p[:, left].astype(float)

    def pool(x):
        return uniform_filter1d(x, 101, mode="constant")

    n = pool(ok.astype(float))

    def err(d):
        return pool(ok * np.abs(a - np.roll(b, d, axis=0)).mean(1)) / np.maximum(
            n, 0.01
        )

    e = err(0)
    other = np.minimum.reduce([err(d) for d in [-12, -6, 6, 12]])
    return (n > 0.5) & (other > e * 1.20 + 1) & (e < 18)
