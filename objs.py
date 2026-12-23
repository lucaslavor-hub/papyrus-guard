import numpy as np, csv, sys
from pathlib import Path


def vertices(f):
    lines = f.read_text().splitlines()
    return np.array(
        [list(map(float, r.split()[1:4])) for r in lines if r.startswith("v ")]
    ), [r for r in lines if r.startswith("f ")]


root = Path(sys.argv[1])
w = csv.writer(sys.stdout)
w.writerow(["sample", "vertices", "faces", "changed", "max_shift"])
for f in sorted(root.glob("next*.obj")):
    b, F = vertices(f)
    a, G = vertices(root / f.name.replace("next", "up"))
    assert F == G and a.shape == b.shape
    d = np.linalg.norm(a - b, axis=1)
    w.writerow([f.stem[4:] or "0009B", len(a), len(F), sum(d > 0), d.max()])
