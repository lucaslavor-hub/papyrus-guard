"""Propose changes on a copy of the exact archived PHercParis4 June release."""

import argparse, csv, hashlib, json
from pathlib import Path
import tifffile
from safe import fit, predict
from bridge import load, spans, np


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument(
        "--require-july", action="store_true",
        help="Also require July agreement along each proposed path",
    )
    mode.add_argument(
        "--research-broad",
        action="store_true",
        help="Research only. Ignores risk cutoff. May bridge distinct layers.",
    )
    cli.add_argument(
        "--exclude", type=Path, help="Aligned protected pixels, nonzero means protected"
    )
    args = cli.parse_args()
    src = Path("20260623143441")
    july = Path("20260701183126")
    sources = [src, july] if args.require_july else [src]
    if args.dest.exists() or args.dest.is_symlink():
        cli.error("Use a fresh directory outside the meshes")
    manifest = Path(__file__).with_name("meshes.sha256").read_text().splitlines()
    for source in sources:
        if source.resolve() in args.dest.resolve().parents:
            cli.error("Output inside a source mesh")
        expected = {}
        for line in manifest:
            digest, path = line.split()
            if Path(path).parent == source:
                expected[Path(path)] = digest
        if not source.is_dir() or len(expected) != 4 or set(source.iterdir()) != set(expected):
            cli.error(f"Expected the four original files in {source}")
        for path, digest in expected.items():
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                cli.error("Unexpected source revision")
    if args.exclude and (args.exclude.is_symlink() or not args.exclude.is_file()):
        cli.error("Use a regular TIFF")
    p = load(src)
    y, x = spans(p)
    assert len(y) == 89442 and len(np.unique(x)) == 43
    if args.exclude:
        mask = tifffile.imread(args.exclude)
        if mask.shape != p.shape[:2]:
            cli.error("Check mask shape")
        if np.any(mask[:, :4400]):
            cli.error("Protected training region. Refusing to fit")
        from scipy.ndimage import maximum_filter

        blocked = maximum_filter((mask != 0).astype("u1"), size=(9, 21))[y, x + 4] > 0
    else:
        blocked = np.zeros(len(y), bool)
    o, r, k = predict(p, y, x, *fit(p))
    sel = k & ~blocked
    if not args.research_broad:
        sel &= r < 1
    if args.require_july:
        from corroborate import verify

        eligible = sel.copy()
        edges, sel = verify(load(july), p, y, x, o, eligible)
    cols = x[sel, None] + np.arange(1, 9)
    assert np.all(p[y[sel, None], cols, 0] == -1)
    q = p.copy()
    q[y[sel, None], cols] = o[sel]
    changed = np.zeros(p.shape[:2], "u1")
    changed[y[sel, None], cols] = 255
    assert np.array_equal(q[changed == 0], p[changed == 0])
    args.dest.mkdir()
    grid = args.dest / "proposal.tifxyz"
    grid.mkdir()
    for i, c in enumerate("xyz"):
        tifffile.imwrite(grid / (c + ".tif"), q[..., i])
    meta = json.loads((src / "meta.json").read_text())
    meta["uuid"] = "proposal"
    v = q[q[..., 0] >= 0]
    meta["bbox"] = [v.min(0).tolist(), v.max(0).tolist()]
    (grid / "meta.json").write_text(json.dumps(meta, indent=2))
    tifffile.imwrite(args.dest / "changes.tif", changed)
    with (args.dest / "rows.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(["row", "start", "risk", "geometry_pass", "protected", "proposed"])
        w.writerows(zip(y, x + 1, r, k, blocked, sel))
    if args.require_july:
        with (args.dest / "verification.csv").open("w") as f:
            w = csv.writer(f)
            w.writerow(["row", "start", "eligible", "rim_pass", "path_pass"])
            w.writerows(zip(y, x + 1, eligible, edges, sel))
    print(
        int(sel.sum()),
        "runs proposed,",
        int(sel.sum() * 8),
        "vertices. Inspect before use.",
    )


if __name__ == "__main__":
    main()
