"""Run on both pinned meshes. Writes CSV to stdout."""
import csv
import sys
import numpy as np
from bridge import load, spans, target
from safe import fit, predict
from corroborate import tree, verify


def main():
    p, q = load(20260623143441), load(20260701183126)
    index = tree(q)
    model = fit(p)
    y, x = spans(p)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["case", "method", "evaluated", "kept", "mean_vertex_error",
                     "runs_peak_gt_2", "p95_run_peak"])

    def evaluate(label, grid, rows, cols, truth=None):
        o, r, k = predict(grid, rows, cols, *model)
        sel = k & (r < 1)
        edges, path = verify(q, grid, rows, cols, o, sel, index)
        masks = {"selective": sel, "rim": edges, "path": path}
        if truth is not None:
            for key, pool in [("risk_same_count", sel), ("rim_same_count", edges)]:
                ids = np.flatnonzero(pool)
                ranked = ids[np.argsort(r[ids], kind="stable")]
                matched = np.zeros_like(sel)
                matched[ranked[:path.sum()]] = True
                masks[key] = matched
        for name, mask in masks.items():
            metrics = [""] * 3
            if truth is not None and mask.any():
                err = np.linalg.norm(o[mask].astype(float) - truth[mask], axis=2)
                peak = err.max(1)
                metrics = [round(err.mean(), 6), (peak > 2).sum(),
                           round(np.percentile(peak, 95), 6)]
            writer.writerow([label, name, len(rows), mask.sum(), *metrics])
        sys.stdout.flush()
        return k

    broad = evaluate("original", p, y, x)
    for shift in (-20, 20, 40):
        truth = target(p, y, x + shift)
        good = (truth > 0).all((1, 2))
        evaluate(f"hidden{shift:+}", p, y[good], x[good] + shift, truth[good])

    eligible = np.flatnonzero(broad & (y >= 4) & (y < len(p) - 4))
    idx = np.random.default_rng(4242).choice(eligible, 10000, replace=False)
    y, x = y[idx], x[idx]
    base = np.stack([p[r-4:r+5, c-5:c+15] for r, c in zip(y, x)])
    n = np.cross(p[y, x + 9] - p[y, x], p[y + 1, x] - p[y - 1, x])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    for delta in (0, 5, -5, 10, -10, 20, -20, 40, -40):
        b = base.copy()
        b[:, :, 14:] += delta * n[:, None, None]
        evaluate(f"stress{delta:+}", b.reshape(-1, 20, 3),
                 np.arange(len(y)) * 9 + 4, np.full(len(y), 5))


if __name__ == "__main__":
    main()
