"""Paired grid-scale stress test. Run after building the four drivers."""

import csv, hashlib, sys, subprocess
from pathlib import Path
from collections import Counter
import numpy as np
import pyarrow.parquet as pq


def select(files):
    used = {r["atlas_id"] for r in csv.DictReader(open("bench/selection.csv"))}
    count = Counter()
    for file in files:
        for batch in pq.ParquetFile(file).iter_batches(
            batch_size=32, columns=["id", "scroll", "x", "y", "z"]
        ):
            for i, key in enumerate(batch.column("id").to_pylist()):
                scroll = batch.column("scroll")[i].as_py()
                if count[scroll] >= 24 or key in used:
                    continue
                p = np.stack(
                    [
                        np.stack(
                            batch.column(k)[i].values.to_numpy(zero_copy_only=False)
                        )
                        for k in "xyz"
                    ],
                    -1,
                ).astype("<f4")
                if min(p.shape[:2]) < 231:
                    continue
                tiles = []
                for step in (1, 8, 10):
                    y, x = (np.array(p.shape[:2]) - 23 * step - 1) // 2
                    a = p[y : y + 24 * step : step, x : x + 24 * step : step]
                    if not np.isfinite(a).all() or a.min() < 0:
                        break
                    tiles.append(a.copy())
                if len(tiles) == 3:
                    used.add(key)
                    yield scroll, key, count[scroll], tiles
                    count[scroll] += 1
    print(count, flush=True)


def stretch(t, r, m):
    # Every undirected horizontal or vertical edge touching the gap, counted once.
    values = []
    for axis in (0, 1):
        keep = np.diff(m.astype(int), axis=axis) != 0
        keep |= np.take(m, range(m.shape[axis] - 1), axis=axis)
        ref = np.linalg.norm(np.diff(t, axis=axis), axis=-1)[keep]
        pred = np.linalg.norm(np.diff(r, axis=axis), axis=-1)[keep]
        if np.any(ref == 0):
            raise ValueError("zero length edge")
        values.extend(abs(pred / ref - 1))
    return round(float(np.mean(values)), 8)


def run(rows):
    cases = [
        (s, k, (4, 6, 8)[i % 3], step, t)
        for s, k, i, tiles in rows
        for step, t in zip((1, 8, 10), tiles)
    ]
    p = np.stack([c[-1] for c in cases])
    q = p.copy()
    for a, (_, _, side, _, _) in zip(q, cases):
        a[12 - side // 2 : 12 + side // 2, 12 - side // 2 : 12 + side // 2] = -1
    mask = q[..., 0] < 0
    results = []
    for cmd in (
        ["up/solver", "24", "24"],
        ["work/solver", "24", "24"],
        ["next/solver", "24", "24"],
        ["assay/competing"],
    ):
        out = subprocess.run(cmd, input=q.tobytes(), stdout=subprocess.PIPE, check=True)
        r = np.frombuffer(out.stdout, dtype="<f4").reshape(p.shape)
        if not np.array_equal(r[~mask], p[~mask]):
            raise ValueError(cmd)
        results.append(r)
    coarse = np.array([c[3] > 1 for c in cases])
    np.savez(
        "atlas_predictions.npz",
        p=p[coarse],
        k=mask[coarse],
        stock=results[0][coarse],
        v2=results[2][coarse],
    )
    with open("atlas_scale.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "scroll id side stride tile_sha256 stock v1 v2 koiter edge_stock edge_v1 edge_v2 edge_koiter".split()
        )
        for j, (s, k, side, step, t) in enumerate(cases):
            scores, edges = [], []
            for r in results:
                a = r[j][mask[j]]
                good = np.isfinite(a).all() and a.min() >= 0
                edges.append(stretch(t, r[j], mask[j]) if good else "")
                scores.append(
                    round(float(np.linalg.norm(a - t[mask[j]], axis=-1).mean()), 7)
                    if good
                    else ""
                )
            if step == 1 and not np.array_equal(results[0][j], results[2][j]):
                raise ValueError(k)
            w.writerow(
                [
                    s,
                    k,
                    side,
                    step,
                    hashlib.sha256(t.tobytes()).hexdigest(),
                    *scores,
                    *edges,
                ]
            )


if __name__ == "__main__":
    run(list(select(sys.argv[1:])))
