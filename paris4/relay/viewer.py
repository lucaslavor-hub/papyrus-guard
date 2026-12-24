import base64, json, cv2, numpy as np
from pathlib import Path


def img(a):
    return (
        "data:image/png;base64,"
        + base64.b64encode(
            cv2.imencode(".png", a, [cv2.IMWRITE_PNG_COMPRESSION, 8])[1]
        ).decode()
    )


a = cv2.imread("20260623143441.jpg", 0)
b = cv2.imread("strict-overlay.png", 0)
d = np.load("strict-provenance.npz")
y, x, uv, r, h = [d[k] for k in ["row", "start", "july_xy", "flank_mae", "shift_mae"]]
crops = []
for c in np.unique(x):
    ix = np.flatnonzero(x == c)
    runs = np.split(ix, np.where(np.diff(y[ix]) > 1)[0] + 1)

    def score(ii):
        area = b[y[ii], c : c + 22]
        cross = (area.min(1) > 130).sum()
        return int(
            (np.diff((area.mean(1) > 130).astype(int)) != 0).sum() * 5
            + min(cross, 60)
            + min(len(ii) / 5, 50)
        )

    v = max(runs, key=score)
    z = int((y[v[0]] + y[v[-1]]) / 2)
    top = min(max(z - 120, 0), len(a) - 240)
    left = int(c) - 189
    sel = ix[(y[ix] >= top) & (y[ix] < top + 240)]
    cols = np.arange(c, c + 22)
    crops.append(
        dict(
            x=int(c),
            top=top,
            score=score(v),
            count=len(ix),
            im=img(a[top : top + 240, left : left + 400]),
            strip=img(b[top : top + 240, c : c + 22]),
            rows=(y[sel] - top).tolist(),
            src=uv[sel, 11].round(1).tolist(),
            error=r[sel].round(1).tolist(),
            shift=h[sel].round(1).tolist(),
        )
    )
crops.sort(key=lambda d: -d["score"])
print(len(crops), [(d["x"], d["top"]) for d in crops[:6]])
Path("Paris4-Ink-Review.html").write_text(
    Path("viewer.tpl")
    .read_text()
    .replace("@@DATA@@", json.dumps(crops, separators=(",", ":")))
)
