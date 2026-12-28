"""Recompute paired estimates from anonymous scores, or derive scores from local logits."""
import argparse
import csv
from pathlib import Path
import numpy as np


def derive(path, output):
    names = ["blindcb128", "blindcs128s0", "blindcs128s1"]
    z = np.stack([np.load(path / (name + ".npy")) for name in names]).mean(0).astype(float)
    coords = np.load(path / "coords.npy")
    if z.shape != (len(coords), 4, 24) or not np.isfinite(z).all():
        raise ValueError("Expected four conditions and 24 classes")
    p = np.exp(z - np.logaddexp.reduce(z, axis=2, keepdims=True))
    tv = .5 * abs(p[:, :1] - p[:, 1:]).sum(2)
    labels = z.argmax(2)
    match = labels[:, :1] == labels[:, 1:]
    np.savetxt(output, np.column_stack([coords, tv, match]), delimiter=",",
               header="offset,track,x,y,linear_tv,relay_tv,displaced_tv,linear_same,relay_same,displaced_same",
               fmt=["%d"]*4 + ["%.9f"]*3 + ["%d"]*3)


def disjoint(xy, order):
    size = np.array([168, 240])
    keep = []
    for i in order:
        if not keep or not np.any((abs(xy[keep] - xy[i]) < size).all(1)):
            keep.append(i)
    points = xy[keep]
    overlaps = (abs(points[:, None] - points[None, :]) < size).all(2)
    if overlaps.sum() != len(keep):
        raise AssertionError("Selected windows overlap")
    return keep


def report(data, output):
    coords = data[:, :4].astype(int)
    xy = coords[:, 2:]
    vertical = np.lexsort((coords[:, 0], xy[:, 0], xy[:, 1]))
    horizontal = np.lexsort((xy[:, 1], xy[:, 0]))
    groups = {"all": data}
    for label, order in [("top_down", vertical), ("bottom_up", vertical[::-1]),
                         ("left_right", horizontal), ("right_left", horizontal[::-1])]:
        groups[label] = data[disjoint(xy, order)]
    for offset in np.unique(coords[:, 0]):
        groups[str(offset)] = data[coords[:, 0] == offset]
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow("set n linear_tv relay_tv reduction_pct displaced_tv linear_matches relay_matches displaced_matches gained lost".split())
    for label, rows in groups.items():
        a, b, c = rows[:, 4:7].mean(0)
        l, r, w = rows[:, 7:].astype(bool).T
        writer.writerow([label, len(rows), round(a, 6), round(b, 6), round(100*(1-b/a), 2),
                         round(c, 6), l.sum(), r.sum(), w.sum(), (~l & r).sum(), (l & ~r).sum()])


if __name__ == "__main__":
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--derive", type=Path, help="Folder of local model outputs")
    args = parser.parse_args()
    scores = Path(__file__).with_name("scores.csv")
    if args.derive:
        scores = Path("regenerated.csv")
        derive(args.derive, scores)
    report(np.loadtxt(scores, delimiter=","), sys.stdout)
