"""Run from a prepared relay directory. Use --reader only for optical inference."""
import argparse
import json
from pathlib import Path
import sys
import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evaluate_maps import valid_rows


def cases():
    src = cv2.imread("20260623143441.jpg", 0)
    surface = np.asarray(Image.open("20260623143441/x.tif"))
    tracks = json.loads(Path("20260623143441-tracks.json").read_text())["tracks"]
    for offset in [-4400, 20, -20]:
        with np.load(f"map{offset}.npz") as d:
            y, x, f, g, w, linear, r, h, k = (d[name] for name in "y x f p w l r d k".split())
        selected = (np.load(f"support{offset}.npy") & valid_rows(y, x, surface, False)
                    & k & (h-r > 15))
        idx = (y[selected, None], x[selected, None] + np.arange(22))
        if not np.array_equal(f[selected], src[idx]):
            raise ValueError("Mismatched June data")
        mask = np.zeros_like(src)
        mask[idx] = 255
        starts = np.unique(x[selected])
        for i, t in enumerate(tracks):
            for u in starts:
                cx = int(u)+11
                if not t["u"][0]*4+86 < cx < t["u"][-1]*4-86:
                    continue
                cy = int(np.interp(cx, np.array(t["u"])*4+2, np.array(t["v"])*4+2))
                sl = np.s_[cy-120:cy+120, cx-84:cx+84]
                if src[sl].shape != (240, 168) or (mask[sl] > 0).sum() < 22*45:
                    continue
                if (src[sl] > 128).sum() < 1500:
                    continue
                use = selected & (x == u) & (abs(y-cy) < 120)
                out = []
                for variant in [f, linear, g, w]:
                    crop = src[sl].copy()
                    crop[y[use]-cy+120, 73:95] = variant[use]
                    out.append(255-crop)
                yield [offset, i, cx, cy], out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--reader", type=Path, help="ChaseHendrick/Scrolls scripts/letters directory")
    args = ap.parse_args()
    coords, crops = zip(*cases())
    expected = np.loadtxt(Path(__file__).with_name("scores.csv"), delimiter=",")[:, :4]
    if not np.array_equal(coords, expected):
        raise ValueError("Window coordinates differ from the recorded run")
    args.output.mkdir(exist_ok=False)
    np.save(args.output / "coords.npy", coords)
    print(len(coords), "windows verified")
    if args.reader:
        sys.path.insert(0, str(args.reader.resolve()))
        import reader_api as api
        import icdar_train as it
        if not api.released()[0]:
            raise ValueError("Fetch and verify letterclass-v1 first")
        for name in ["cs128s0", "cs128s1", "cb128"]:
            lp = it.predict_one(api.home()/name, np.concatenate(crops), 16)[0]
            np.save(args.output / ("blind"+name+".npy"), lp.reshape(len(coords), 4, 24))
