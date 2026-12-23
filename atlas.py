from pathlib import Path
from PIL import Image
import io, base64, json, sys, csv
import numpy as np
from volume import Volume
from scipy.ndimage import binary_erosion, map_coordinates


def png(img):
    b = io.BytesIO()
    Image.fromarray(img).save(b, format="PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def gray(a):
    return np.clip((a.astype(float) - 40) * 255 / 125, 0, 255).astype("uint8")


def traces(q, z, x, y):
    h, w, _ = q.shape
    ids = np.arange(h * w).reshape(h, w)[:-1, :-1].ravel()
    tri = np.r_[np.c_[ids, ids + 1, ids + w], np.c_[ids + 1, ids + w, ids + w + 1]]
    v = q.reshape(-1, 3)[tri].astype(float)
    cross = []
    for t in v[(v[:, :, 2].min(1) <= z) & (v[:, :, 2].max(1) > z)]:
        hit = []
        for u, b in zip(t, np.roll(t, -1, axis=0)):
            if min(u[2], b[2]) <= z < max(u[2], b[2]):
                hit.extend(
                    np.round(
                        (u + (b - u) * (z - u[2]) / (b[2] - u[2]))[:2]
                        - [x - 110.5, y - 62.5],
                        3,
                    ).tolist()
                )
        if len(hit) == 4:
            cross.append(hit)
    return cross


root = Path(sys.argv[1])
vol = Volume(sys.argv[2])
cards = []
for r in csv.DictReader(open(root / "comparison.csv")):
    if r["method"] != "vc":
        continue
    i = int(r["id"])
    m = [np.load(root / f"{i}_{n}.npz") for n in ("vc", "plate")]
    k = m[0]["k"]
    ij = np.argwhere(k)
    j, l = ij[np.argmin(((ij - ij.mean(0)) ** 2).sum(1))]
    q = (m[0]["points"].astype(float) + m[1]["points"]) / 2
    x, y, z = np.rint(
        [
            map_coordinates(t, [[1 + j / 8], [1 + l / 8]], order=1)[0]
            for t in q.transpose(2, 0, 1)
        ]
    ).astype(int)
    views = []
    for a in m:
        b = gray(a["ct"].max(-1))
        rgb = np.repeat(b[..., None], 3, axis=-1)
        rgb[k & ~binary_erosion(k)] = [95, 234, 202]
        views.append(png(rgb))
    slices = []
    for dz in (0, -6, 6, -12, 12):
        t = int(z + dz)
        for w, h in [(110, 62), (80, 45), (55, 31), (32, 18), (16, 9)]:
            try:
                for iy in range((y - h) // 128, (y + h) // 128 + 1):
                    for ix in range((x - w) // 128, (x + w) // 128 + 1):
                        vol.fetch((t // 128, iy, ix))
                img = vol.vol[t, y - h : y + h + 1, x - w : x + w + 1]
                assert img.shape == (h * 2 + 1, w * 2 + 1)
            except FileNotFoundError:
                continue
            slices.append(
                [
                    t,
                    png(gray(img)),
                    *[traces(a["points"], t, x, y) for a in m],
                    int(w),
                    int(h),
                ]
            )
            break
    if slices:
        cards.append(
            dict(
                id=i,
                xy=[int(x), int(y)],
                nodes=int(r["nodes"]),
                views=views,
                slices=slices,
            )
        )
print(len(cards), sum(len(c["slices"]) for c in cards))
Path("cards.json").write_text(json.dumps(cards, separators=(",", ":")))
Path("Papyrus-Review.html").write_text(
    Path("review.tpl").read_text().replace("CARDS", Path("cards.json").read_text())
)
