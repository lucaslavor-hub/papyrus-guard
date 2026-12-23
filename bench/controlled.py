"""Create a CT comparison from complete controlled profiles."""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from signal_check import coords, sample

d = np.load("local.npz")
import pandas as pd

df = pd.read_csv("scores.csv")
ct = pd.read_csv("ct.csv", dtype={"segment": str})
a = ct.dropna().copy()
a["delta"] = a.stock - a.v2
# Pick the median case per segment by paired improvement and the worst regression.
rows = [(g.sort_values("delta").index[len(g) // 2], s) for s, g in a.groupby("segment")]
rows.append((a.delta.idxmin(), "worst"))
fig, ax = plt.subplots(4, 8, figsize=(15, 10), facecolor="white")
for ii, (j, s) in enumerate(rows):
    k = d["k"][j]
    y, x = np.where(k)
    yy, xx = np.mgrid[
        y.min() - 1 : y.max() + 1 : 0.125, x.min() - 1 : x.max() + 1 : 0.125
    ]
    m = k[np.floor(yy + 0.5).astype(int), np.floor(xx + 0.5).astype(int)]
    row, col = divmod(ii, 2)
    v = [sample(coords(d[name][j], k), ct.segment[j]) for name in ["p", "stock", "v2"]]
    scale = np.percentile(v[0][:, 8], [1, 99])
    delta = abs(v[1] - v[0]).mean(1) - abs(v[2] - v[0]).mean(1)
    for n, t in enumerate([v[0][:, 8], v[1][:, 8], v[2][:, 8], delta]):
        grid = np.full(m.shape, np.nan)
        grid[m] = t
        pane = ax[row, 4 * col + n]
        pane.imshow(
            grid,
            cmap="gray" if n < 3 else "BrBG",
            vmin=scale[0] if n < 3 else -20,
            vmax=scale[1] if n < 3 else 20,
            interpolation="nearest",
        )
        pane.axis("off")
        pane.set_title(
            [
                ct.segment[j] + " · #" + str(int(df.loc[j, "shape"])),
                "Stock",
                "Revised",
                "Δ " + format(delta.mean(), "+.1f"),
            ][n],
            fontsize=10,
            color="#153f4c",
            weight="bold",
        )
fig.subplots_adjust(left=0.025, right=0.975, hspace=0.4, top=0.86, bottom=0.1)
fig.text(
    0.035,
    0.947,
    "Sampling the same CT volume through three surfaces",
    size=22,
    weight="bold",
    color="#153f4c",
)
fig.text(
    0.035,
    0.905,
    "Each group shows the intact reference, stock fill, revised fill and change in profile error. Teal indicates improvement. Brown indicates regression.",
    size=12,
)
fig.text(
    0.035,
    0.052,
    "Seven segment medians by change in error, followed by the worst regression. Images show the central layer. Error averages 17 layers. Δ is in CT intensity units.",
    size=11,
)
fig.text(
    0.035,
    0.022,
    "Vesuvius Challenge · Derived CT views by Lucas Lavor · CC BY-NC 4.0 where applicable · 044 and 045 are PHerc0139. 0306 is PHerc0306B.",
    size=10,
)
fig.savefig("controlled.png", dpi=130)
