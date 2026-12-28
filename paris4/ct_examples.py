"""Recheck anchors and render three fixed quantiles of the extra CT controls."""
import numpy as np
import matplotlib.pyplot as plt
from bridge import spans, load, target
from ct_path import ROOT, Path, sample

old = np.loadtxt(ROOT / "evidence/ct43.csv", delimiter=",", skiprows=1)
data = np.loadtxt("ct_path.csv", delimiter=",", skiprows=1)
anchors = {(r, c): e for r, c, *e in old}
extra = []
for row in data:
    key = tuple(row[:2])
    if key in anchors:
        np.testing.assert_allclose(row[4:], anchors.pop(key), atol=1e-5)
    else:
        extra.append(row)
assert not anchors
a = np.array(extra)
groups = np.array([a[a[:, 1] == c, 4:].mean(0) for c in np.unique(a[:, 1])])
for b in (a[:, 4:], groups):
    print(len(b), b.mean(0), (b[:, 0] > b[:, 1]).sum())
p = load(20260623143441)
y, x = spans(p)
truth = target(p, y, x + 20)
pr = np.load("pr20.npy")
guard = np.load("safe20.npz")["o"]
blocks = {}
for line in (ROOT / "ct.sha256").read_text().splitlines():
    file = Path(line.split()[1])
    blocks[tuple(map(int, file.name.split("_")))] = file
fig = plt.figure(figsize=(11, 6.7), facecolor="#faf9f4")
fig.text(.04, .93, "PHercParis4   /   Sampling the same CT volume", fontsize=19, weight="bold")
fig.text(.04, .878, "Hidden June strips   •   XY slice at reference depth   •   Fourth node, projected XY positions", fontsize=11)
ranked = a[np.argsort(a[:, 4] - a[:, 5])]
for k, pct in enumerate((10, 50, 90)):
    r, c, risk, passed, e1, e2 = ranked[round((len(a)-1)*pct/100)]
    i, = np.flatnonzero((y == r) & (x + 21 == c))
    xyz = np.stack([truth[i], pr[i], guard[i]])[:, 3]
    cx, cy, z = np.rint(xyz[0]).astype(int)
    dy, dx = np.mgrid[-24:25, -24:25]
    coords = np.stack([np.full_like(dx, z), cy + dy, cx + dx], -1)[None].astype(float)
    img = sample(coords, blocks)[0]
    left = .04 + .318*k
    ax = fig.add_axes([left, .36, .284, .45])
    ax.imshow(img, cmap="gray", vmin=20, vmax=180, interpolation="nearest")
    ax.set_facecolor("#515a63")
    for pt, col, marker, size in zip(xyz, ["#ffdc54","#ff6478","#2affef"], ["o","+","x"], [14,11,8]):
        ax.plot(pt[0]-cx+24, pt[1]-cy+24, marker=marker, ms=size, mec=col, mfc="none", mew=1.7)
    ax.set(xlim=(-.5,48.5), ylim=(48.5,-.5))
    ax.axis("off")
    ax.set_title(f"P{pct}    row {int(r)}   /   start {int(c)}", fontsize=11)
    fig.text(left, .315, f"Z {z}    •    49 × 49 voxels", fontsize=10)
    fig.text(left, .256, f"Run MAE     {e1:.2f}   →   {e2:.2f}", weight="bold", fontsize=12)
    fig.text(left, .208, f"Node ΔZ     {xyz[1,2]-xyz[0,2]:+.2f}   /   {xyz[2,2]-xyz[0,2]:+.2f}", fontsize=10)
fig.text(.04,.131,"Yellow circle   Reference      /      Pink +   Hermite #3120      /      Cyan ×   Guard broad", fontsize=11, weight="bold")
fig.text(.04,.081,"Ranked by run MAE improvement over 133 additional controls. Blank margins lack block support. Projections omit depth.", fontsize=9)
fig.text(.04,.041,"Vesuvius Challenge data   •   PHercParis4, 2.4 µm   •   Lucas Lavor   •   CC BY-NC 4.0", fontsize=9)
fig.savefig("ct_examples.png", dpi=120)
