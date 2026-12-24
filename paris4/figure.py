import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


def stack(x, name):
    return np.load(f"{x}-{name}.npy").astype(float)


def slab(a):
    return a[:, :, 14:23].mean(-1)


fig, axs = plt.subplots(2, 3, figsize=(12, 9))
fig.subplots_adjust(
    left=0.038, right=0.962, bottom=0.09, top=0.84, wspace=0.062, hspace=0.35
)
fig.patch.set_facecolor("#f6f4ed")
fig.text(
    0.039,
    0.949,
    "PHercParis4     /     A missing stripe in the June surface",
    size=21,
    weight="bold",
    color="#172d35",
)
fig.text(
    0.04,
    0.904,
    "Vesuvius Challenge    •    2.4 µm CT    /    rows 1983–2002    /    source grid 20260623143441    /    Lucas Lavor",
    size=12,
    color="#355760",
)
fig.text(
    0.04,
    0.858,
    "01    REAL GAP     /     Columns 5002–5009     •     nine-depth mean intensity, same window",
    size=11,
    weight="bold",
    color="#007967",
)
fig.text(
    0.04,
    0.48,
    "02    CONTROL     /     Columns 5022–5029 hidden for evaluation     •     brighter error means worse",
    size=11,
    weight="bold",
    color="#007967",
)
for ax in axs.flat:
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
for i, title in enumerate(
    ["Input with missing strip", "Linear interpolation", "Guard · broad proposal"]
):
    ax = axs[0, i]
    a = slab(stack(5001, ["learned", "linear", "learned"][i]))
    ax.imshow(a, cmap="gray", vmin=30, vmax=170)
    if not i:
        ax.add_patch(Rectangle((100, 0), 180, 400, color="#172d35"))
    for j in (100, 280):
        ax.axvline(j, color="#47d2c3", lw=1)
    ax.set_xlabel(title, size=12, color="#172d35")
b = stack(5021, "intact")
axs[1, 0].imshow(slab(b), cmap="gray", vmin=30, vmax=170)
axs[1, 0].set_xlabel("Intact CT reference", size=12)
for i, (m, name) in enumerate([("hermite", "Hermite"), ("learned", "Guard")], 1):
    a = abs(stack(5021, m) - b).mean(-1)
    axs[1, i].imshow(a, cmap="magma", vmin=0, vmax=6)
    axs[1, i].set_xlabel(f"{name}   /   MAE {a[:,110:270].mean():.3f}", size=12)
fig.text(
    0.04,
    0.026,
    "Error maps average 37 depths, clipped at 6. Scores use the central 160 pixels across the gap. Geometry determines where CT is sampled.",
    size=10,
)
fig.savefig("paris.png", dpi=125)
