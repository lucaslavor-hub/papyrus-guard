"""Generate paired error maps without using predictions for mask selection."""

import sys, subprocess
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from atlas_scale import select

a = pd.read_csv("atlas_scale.csv")
b = a[a.stride == 10].copy()
b["gain"] = b.stock - b.v2
b = b.sort_values("gain").iloc[[0, len(b) // 2, -1]]
tiles = {k: t[-1] for s, k, i, t in select(sys.argv[1:]) if k in set(b.id)}
p = np.stack([tiles[k] for k in b.id])
q = p.copy()
for x, n in zip(q, b.side):
    x[12 - n // 2 : 12 + n // 2, 12 - n // 2 : 12 + n // 2] = -1
fig, axes = plt.subplots(2, 3, figsize=(10, 6.3), layout="constrained")
for row, (cmd, name) in enumerate([("up", "Stock"), ("next", "Guard v2")]):
    r = subprocess.check_output([cmd + "/solver", "24", "24"], input=q.tobytes())
    err = np.linalg.norm(np.frombuffer(r, "<f4").reshape(q.shape) - p, axis=-1)
    for j, (ax, e, n, score, title, k) in enumerate(
        zip(
            axes[row],
            err,
            b.side,
            b.stock if row == 0 else b.v2,
            ["Largest loss", "Median gain", "Largest gain"],
            b.id,
        )
    ):
        v = e[12 - n // 2 : 12 + n // 2, 12 - n // 2 : 12 + n // 2]
        assert abs(v.mean() - score) < 1e-5
        im = ax.imshow(v, vmin=0, vmax=8, cmap="magma", interpolation="nearest")
        ax.set(xticks=[], yticks=[], xlabel=f"{name}   {score:.3f} voxels")
        if row == 0:
            ax.set_title(title + "\n" + k, fontsize=10)
fig.colorbar(im, ax=axes, shrink=0.8, extend="max", label="Position error (voxels)")
fig.suptitle("ATLAS-15k   /   Hidden nodes at stride 10", fontsize=16)
fig.savefig("atlas.png", dpi=145)
