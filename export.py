import sys, subprocess, os, shutil, json
from pathlib import Path
import tifffile as tf, numpy as np

src = Path("inputs/public.tifxyz")
p = np.stack([tf.imread(src / (s + ".tif")) for s in "xyz"], -1)
for t in ["up", "next"]:
    r = subprocess.run(
        [t + "/solver", *map(str, p.shape[:2])],
        input=p.tobytes(),
        capture_output=True,
        check=True,
    )
    q = np.frombuffer(r.stdout, "f").reshape(p.shape)
    k = p[..., 0] < 0
    assert np.array_equal(p[~k], q[~k])
    print(t, ((q[..., 0] >= 0) & k).sum())
    d = Path(t + ".tifxyz")
    d.mkdir(exist_ok=True)
    shutil.copy(src / "meta.json", d / "meta.json")
    for j, s in enumerate("xyz"):
        tf.imwrite(d / (s + ".tif"), q[..., j])
