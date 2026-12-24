from bridge import *
import csv


def report(name, x, d, e, g, k, r):
    for mode, mask in [("broad", g & k), ("selective", g & k & (r < 1))]:
        a, b = d[mask], e[mask]
        rows = []
        for c in np.unique(x[mask]):
            i = mask & (x == c)
            rows.append(
                [
                    name,
                    mode,
                    c,
                    i.sum(),
                    d[i].mean(),
                    e[i].mean(),
                    (d[i] > 5).sum(),
                    (e[i] > 5).sum(),
                ]
            )
        w.writerows(rows)
        print(
            name,
            mode,
            len(a),
            round(a.mean(), 5),
            round(b.mean(), 5),
            (a > 5).sum(),
            (b > 5).sum(),
            sum(row[4] > row[5] for row in rows),
            len(rows),
        )


with open("results.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        "set mode left_column paired_rows pr_mean guard_mean pr_gt5 guard_gt5".split()
    )
    p = load(20260623143441)
    y, x = spans(p)
    for s in (0, 20, -20):
        a = np.load(f"safe{s}.npz")
        pr = np.load(f"pr{s}.npy")
        g = (pr > 0).all((1, 2))
        if s:
            t = target(p, y, x + s)
            g &= (t > 0).all((1, 2))
            d, e = [np.linalg.norm(b - t, axis=-1) for b in [pr, a["o"]]]
        else:
            z = np.load("reg.npz")
            g &= z["k"]
            d, e = [abs(((b - z["loc"]) * z["n"]).sum(-1)) for b in [pr, a["o"]]]
        report("real" if not s else str(s), x + s, d, e, g, a["k"], a["r"])
    z = np.load("jul.npz")
    d, e = [np.linalg.norm(z[b] - z["true"], axis=-1) for b in ("pr", "o")]
    report("july", z["x"], d, e, (z["pr"] > 0).all((1, 2)), z["k"], z["r"])
