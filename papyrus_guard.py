"""Propose fills on coarse TIFXYZ grids. Lucas Lavor, MIT. Never overwrite inputs."""

from pathlib import Path
import argparse
import csv
import json
import numpy as np
import tifffile
from scipy import sparse
from scipy.ndimage import label, find_objects
from scipy.sparse.linalg import splu


def energy(h, w):
    """Quadratic form on a row-major rectangular grid, using complete stencils."""

    def differences(n, order):
        coefficients = ([1], [-1, 1], [1, -2, 1], [-1, 3, -3, 1])[order]
        return sparse.diags(
            coefficients, range(order + 1), shape=(n - order, n), dtype=float
        )

    terms = [
        (2, 0, 1),
        (0, 2, 1),
        (1, 1, 24),
        (3, 0, 2),
        (0, 3, 2),
        (2, 1, 12),
        (1, 2, 12),
    ]
    normal = 0
    for y, x, weight in terms:
        d = sparse.kron(differences(h, y), differences(w, x), format="csr")
        normal = normal + weight * (d.T @ d)
    return normal.tocsr()


def dot(a, b):
    return (a * b).sum(axis=-1)


def predict(p, mask):
    """Return coordinates only for a plausible local solution, otherwise a reason."""
    axes = []
    for axis in [0, 1]:
        touched = np.take(mask, range(1, mask.shape[axis]), axis) | np.take(
            mask, range(mask.shape[axis] - 1), axis
        )
        lengths = np.linalg.norm(np.diff(p.astype(float), axis=axis), axis=-1)
        axes.append((touched, np.sort(lengths[~touched])))
    known = np.sort(np.concatenate([a for _, a in axes]))
    if not 15 <= known[len(known) // 2] <= 25:
        return None, "spacing"
    for _, a in axes:
        scale = a[(len(a) - 1) // 2]
        if scale <= 0 or a[0] < 0.25 * scale or a[-1] > 2 * scale:
            return None, "rim discontinuity"
    i = mask.ravel()
    M = energy(*mask.shape)[i]
    rhs = -(M[:, ~i] @ p[~mask].astype(float))
    try:
        xyz = splu(M[:, i].tocsc()).solve(rhs).astype("f")
    except RuntimeError:
        return None, "factorization"
    if not np.isfinite(xyz).all() or xyz.min() < 0:
        return None, "coordinates"
    q = p.astype(float)
    q[mask] = xyz
    for axis, (touched, a) in enumerate(axes):
        ratio = (
            np.linalg.norm(np.diff(q, axis=axis), axis=-1)[touched]
            / a[(len(a) - 1) // 2]
        )
        if ratio.min() < 0.25 or ratio.max() > 2:
            return None, "stretch"
    a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, :-1], q[1:, 1:]
    t = mask[:-1, :-1] | mask[:-1, 1:] | mask[1:, :-1] | mask[1:, 1:]
    first, second = np.cross(b - a, c - a), np.cross(c - d, b - d)
    n = first + second
    if (
        (dot(first, second)[t] <= 0).any()
        or (dot(n[1:], n[:-1])[t[1:] | t[:-1]] <= 0).any()
        or (dot(n[:, 1:], n[:, :-1])[t[:, 1:] | t[:, :-1]] <= 0).any()
    ):
        return None, "fold"
    return xyz, "proposal"


def repair(p, exclude=None):
    if p.ndim != 3 or p.shape[-1] != 3 or p.dtype != np.float32:
        raise ValueError("Expected H x W x 3 float32 XYZ")
    if exclude is not None and exclude.shape != p.shape[:2]:
        raise ValueError("Exclusion shape mismatch")
    bad = (p[..., 0] == -1) | ~np.isfinite(p).all(axis=2)
    ids, n = label(bad, np.ones((3, 3)))
    counts = np.bincount(ids.ravel())
    result = p.copy()
    changed = np.zeros(bad.shape, bool)
    rows = []
    for j, (y, x) in enumerate(find_objects(ids), 1):

        def log(reason):
            rows.append((j, y.start, x.start, counts[j], reason))

        if y.start < 2 or x.start < 2 or y.stop + 2 > len(p) or x.stop + 2 > p.shape[1]:
            log("border")
            continue
        if counts[j] > 1024 or y.stop - y.start > 80 or x.stop - x.start > 80:
            log("size")
            continue
        s = np.s_[y.start - 2 : y.stop + 2, x.start - 2 : x.stop + 2]
        k = ids[s] == j
        if exclude is not None and np.any(exclude[s]):
            log("protected")
            continue
        if (bad[s] != k).any() or (p[s][~k] < 0).any():
            log("incomplete rim")
            continue
        xyz, reason = predict(p[s], k)
        log(reason)
        if xyz is not None:
            result[s][k] = xyz
            changed[s][k] = True
    return result, changed, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--exclude",
        type=Path,
        help="Aligned 2D TIFF. Nonzero pixels protect the whole local patch.",
    )
    args = parser.parse_args()
    src, dst = args.source, args.destination
    if dst.exists() or src.resolve() in dst.resolve().parents:
        parser.error("Use a fresh output directory outside the input")
    meta = json.loads((src / "meta.json").read_text())
    if meta.get("format") != "tifxyz":
        parser.error("Input must declare tifxyz format")
    for f in src.iterdir():
        if "mask" in f.name.lower() or "exclu" in f.name.lower():
            parser.error(
                "Input includes mask metadata. Export a plain grid and supply an aligned --exclude TIFF."
            )
    p = np.stack([tifffile.imread(src / (c + ".tif")) for c in "xyz"], -1)
    skip = tifffile.imread(args.exclude) if args.exclude else None
    q, k, rows = repair(p, skip)
    dst.mkdir()
    d = dst / "proposal.tifxyz"
    d.mkdir()
    for j, c in enumerate("xyz"):
        tifffile.imwrite(d / (c + ".tif"), q[..., j])
    meta["uuid"] = "proposal"
    if k.any():
        v = q[(q[..., 0] != -1) & np.isfinite(q).all(-1)]
        meta["bbox"] = [v.min(0).tolist(), v.max(0).tolist()]
    (d / "meta.json").write_text(json.dumps(meta, indent=2))
    tifffile.imwrite(dst / "changes.tif", k.astype("uint8") * 255)
    with open(dst / "review.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["component", "top", "left", "nodes", "decision"])
        w.writerows(rows)
    print(f"{k.sum()} proposed nodes. Inspect all changes before using the copy.")


if __name__ == "__main__":
    main()
