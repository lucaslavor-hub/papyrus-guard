"""Build a comparison for the first 33 eligible PHerc0009B components."""

from pathlib import Path
import numpy as np, sys, base64, json, csv
from scipy.ndimage import map_coordinates
import matplotlib.pyplot as plt
import zarr

root = Path(sys.argv[1])
ct = zarr.open_array(sys.argv[2], mode="r")
target = Path(sys.argv[3])
target.mkdir(exist_ok=True)
rows = list(csv.DictReader((root / "comparison.csv").open()))
results = []


def enc(a):
    return base64.b64encode(a.tobytes()).decode()


for row in rows:
    if row["method"] != "plate":
        continue
    idx = row["id"]
    orig = next(a for a in rows if a["id"] == idx and a["method"] == "vc")
    item = dict(row, baseline=orig["pct_dark"])
    for m in ["vc", "plate"]:
        data = np.load(root / f"{idx}_{m}.npz")
        a = data["ct"]
        mask = data["k"]
        item[m] = enc(a)
        item["k"] = enc(mask)
        item["h"], item["w"] = mask.shape
    results.append(item)
results.sort(key=lambda x: (x["decision"] != "hold", -int(x["largest"])))
fig, axs = plt.subplots(3, 4, figsize=(14, 8.7), facecolor="#101e29")
fig.subplots_adjust(
    left=0.032, right=0.97, bottom=0.12, top=0.81, hspace=0.3, wspace=0.07
)
fig.text(0.035, 0.919, "Real gaps in PHerc0009B", size=24, color="white", weight="bold")
fig.text(
    0.035,
    0.86,
    "Each row uses the same CT coordinates for both methods. Yellow lines show inferred geometry. Orange marks dark profiles.",
    size=13,
    color="#b2cbd6",
)
for i, num in enumerate([2, 6, 28]):
    a = np.load(root / f"{num}_plate.npz")
    region = a["ct"].max(-1) < 75
    j, l = np.unravel_index((region & a["k"]).sum(1).argmax(), (region.shape[0], 1))
    if num == 2:
        j = region.shape[0] // 2
    col = np.flatnonzero(a["k"][j])
    if not col.size:
        col = np.arange(region.shape[1])
    jj = int(np.median(col))
    pos = np.array(
        [
            map_coordinates(t, [[1 + j / 8], [1 + jj / 8]], order=1)[0]
            for t in a["points"].transpose(2, 0, 1)
        ]
    )
    x, y, z = map(int, np.rint(pos))
    img = ct[z, y - 62 : y + 63, x - 110 : x + 111]
    for m, name in enumerate(["vc", "plate"]):
        data = np.load(root / f"{num}_{name}.npz")
        q = data["points"]
        mask = data["k"]
        ax = axs[i, 2 * m]
        ax.imshow(
            img,
            cmap="gray",
            vmin=40,
            vmax=165,
            extent=(x - 110.5, x + 110.5, y + 62.5, y - 62.5),
        )
        import matplotlib.tri as tri

        h, w = q.shape[:2]
        rr, cc = np.indices((h, w))
        grid = np.arange(h * w).reshape(h, w)[:-1, :-1].ravel()
        triangles = np.r_[
            np.c_[grid, grid + 1, grid + w], np.c_[grid + 1, grid + w, grid + w + 1]
        ]
        xyz = q.reshape(-1, 3)
        for t in triangles:
            s = xyz[t]
            if s[:, 2].min() > z or s[:, 2].max() < z:
                continue
            hits = []
            for e in range(3):
                u, v = s[e - 1], s[e]
                if (u[2] <= z < v[2]) or (v[2] <= z < u[2]):
                    hits.append(u + (z - u[2]) / (v[2] - u[2]) * (v - u))
            if len(hits) == 2:
                ax.plot(*np.array(hits)[:, :2].T, c="#ffdf71", lw=1.4)
        ax.set_xlim(x - 110, x + 110)
        ax.set_ylim(y + 62, y - 62)
        ax.axis("off")
        ax.set_title(
            f"#{num}   {['VC', 'Papyrus Guard'][m]}   ·   z = {z}",
            color="white",
            fontsize=10,
        )
        ax = axs[i, 2 * m + 1]
        d = data["ct"].max(-1)
        ax.imshow(d, cmap="gray", vmin=40, vmax=165)
        ax.contour(mask, levels=[0.5], colors=["#40ebda"], linewidths=1)
        ax.imshow(
            np.where(((d < 75) & mask)[..., None], [1, 0.4, 0.12, 1], [0, 0, 0, 0]),
            interpolation="nearest",
        )
        ax.axis("off")
        ax.set_title(
            f"Dark profiles   {100 * (d[mask] < 75).mean():.2f}%",
            color="#b8d6de",
            fontsize=10,
        )
fig.text(
    0.035,
    0.056,
    "Example #2 passed screening. #6 and #28 were withheld. The correct surface is unknown inside these gaps.   /   Lucas Lavor",
    color="#bfd7df",
    size=12,
)
fig.savefig(target / "natural.png", dpi=135)
