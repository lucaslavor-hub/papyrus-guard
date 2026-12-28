"""Export strict relay samples inside one June rectangle, with optional exclusions."""
import argparse
from pathlib import Path
import numpy as np


def inside(x, y, box):
    left, top, right, bottom = box
    if left < 0 or top < 0 or right <= left or bottom <= top:
        raise ValueError("Expected a nonempty half-open rectangle with nonnegative coordinates")
    return (x >= left) & (x < right) & (y >= top) & (y < bottom)


def select(data, box, exclusions):
    rows, starts, xy = data["row"], data["start"], data["july_xy"]
    if rows.ndim != 1 or starts.shape != rows.shape or xy.shape != (len(rows), 22, 2):
        raise ValueError("Inconsistent provenance dimensions")
    if rows.dtype.kind != "i" or starts.dtype.kind != "i":
        raise ValueError("Expected signed integer grid coordinates")
    x = starts[:, None] + np.arange(22)
    y = rows[:, None]
    keep = inside(x, y, box)
    for skip in exclusions:
        keep &= ~inside(x, y, skip)
    i, j = np.nonzero(keep)
    if not len(i):
        raise ValueError("No strict samples in this selection")
    return x[i, j], rows[i], xy[i, j]


def export(folder, dest, box, exclusions):
    import cv2
    june = cv2.imread(str(folder / "20260623143441.jpg"), 0)
    july = cv2.imread(str(folder / "20260701183126.jpg"), 0)
    if june is None or july is None:
        raise ValueError("Run fetch.sh in the relay directory first")
    left, top, right, bottom = box
    if right > june.shape[1] or bottom > june.shape[0]:
        raise ValueError("Rectangle exceeds June map")
    with np.load(folder / "strict-provenance.npz", allow_pickle=False) as data:
        x, y, xy = select(data, box, exclusions)
    if (xy.dtype != np.float32 or not np.isfinite(xy).all() or (xy < 0).any()
            or (xy >= np.array(july.shape[::-1])-1).any()):
        raise ValueError("Invalid July bilinear coordinates")
    original = june[top:bottom, left:right]
    updated = original.copy()
    mask = np.zeros_like(updated)
    for k in range(0, len(x), 16000):
        s = slice(k, k+16000)
        values = cv2.remap(july, xy[s, None, :], None, cv2.INTER_LINEAR)
        index = y[s]-top, x[s]-left
        updated[index] = values[:, 0]
        mask[index] = 255
    if np.count_nonzero(mask) != len(x):
        raise ValueError("Duplicate June samples")
    dest.mkdir(exist_ok=False)
    for name, image in [("original", original), ("review", updated), ("mask", mask)]:
        if not cv2.imwrite(str(dest / (name+".png")), image):
            raise OSError(name)
    np.savez_compressed(dest / "source.npz", june_x=x, june_y=y, july_xy=xy,
                        box=box, exclusions=np.asarray(exclusions, dtype=int).reshape(-1,4))
    print(len(x), "selected samples")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--box", nargs=4, type=int, required=True)
    parser.add_argument("--exclude", nargs=4, type=int, action="append", default=[])
    args = parser.parse_args()
    export(Path.cwd(), args.destination, args.box, args.exclude)
