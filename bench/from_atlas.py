"""Recreate the frozen input batch from local ATLAS-15k parquet files."""

import csv, sys, hashlib, numpy as np
from pathlib import Path
import pyarrow.parquet as pq

rows = list(csv.DictReader(open(Path(__file__).with_name("selection.csv"))))
want = {x["atlas_id"]: x for x in rows}
v = np.empty((len(rows), 48, 48, 3), dtype="<f4")
for file in sys.argv[1:]:
    for a in pq.ParquetFile(file).iter_batches(
        batch_size=24, columns=["id", "x", "y", "z"]
    ):
        for i, key in enumerate(a.column("id").to_pylist()):
            if key not in want:
                continue
            item = want.pop(key)
            p = np.stack(
                [
                    np.stack(a.column(k)[i].values.to_numpy(zero_copy_only=False))
                    for k in "xyz"
                ],
                -1,
            )
            y, x = np.array(p.shape[:2]) // 2
            t = p[y - 24 : y + 24, x - 24 : x + 24].astype("<f4")
            if hashlib.sha256(t.tobytes()).hexdigest() != item["tile_sha256"]:
                raise ValueError(key)
            v[int(item["index"])] = t
if want:
    raise ValueError(f"Missing {len(want)} patches")
np.savez("fresh.npz", p=v, ids=[item["atlas_id"] for item in rows])
y, x = np.indices((48, 48)) - 23.5
for i, p in enumerate(v):
    s, t = np.cos(i * 0.7), np.sin(i * 0.7)
    u = x * s + y * t
    w = y * s - x * t
    p[(u / 14) ** 2 + ((w - 2 * np.sin(0.6 * u)) / (7 + i % 5)) ** 2 < 1] = -1
v.tofile("fresh.in")
