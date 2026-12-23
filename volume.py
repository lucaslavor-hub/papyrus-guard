"""Screen an interpolated surface against a registered uint8 ZYX volume."""

import itertools
import json
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.ndimage import map_coordinates, label


class Volume:
    def __init__(self, path):
        import zarr

        self.root = Path(path)
        self.sep = None
        if (self.root / ".zarray").exists():
            self.sep = json.loads((self.root / ".zarray").read_text()).get(
                "dimension_separator", "."
            )
        self.vol = zarr.open_array(str(path), mode="r")
        if self.vol.ndim != 3 or self.vol.dtype != np.uint8:
            raise ValueError("Expected a 3-D uint8 Zarr array in ZYX order")
        axes = getattr(
            self.vol.metadata, "dimension_names", None
        ) or self.vol.attrs.get("_ARRAY_DIMENSIONS")
        if axes and tuple(axes) != ("z", "y", "x"):
            raise ValueError("Expected axes z,y,x")
        self.chunks = np.array(self.vol.chunks)
        n = int(np.prod(self.chunks))
        self.fetch = lru_cache(maxsize=max(1, min(96, (128 << 20) // n)))(self._read)

    def _read(self, key):
        if self.sep and not (self.root / self.sep.join(map(str, key))).is_file():
            raise FileNotFoundError(
                f"Missing Zarr v2 block {key}. Check local cache before screening."
            )
        return self.vol.blocks[key]

    def interpolate(self, coords):
        pts = coords.reshape(-1, 3)
        if (
            not np.isfinite(pts).all()
            or (pts < 0).any()
            or (pts >= np.array(self.vol.shape) - 1).any()
        ):
            raise ValueError("Sampling outside volume, check registration and scale")
        lo = np.floor(pts).astype(int)
        values = np.zeros(len(pts))
        grid = (np.array(self.vol.shape) + self.chunks - 1) // self.chunks
        for offset in itertools.product((0, 1), repeat=3):
            indices = lo + offset
            weights = np.prod(1 - np.abs(pts - indices), axis=1)
            codes = np.ravel_multi_index((indices // self.chunks).T, grid)
            order = np.argsort(codes, kind="stable")
            blocks = np.split(order, np.flatnonzero(np.diff(codes[order])) + 1)
            for group in blocks:
                chunk = self.fetch(tuple(map(int, indices[group[0]] // self.chunks)))
                values[group] += (
                    weights[group] * chunk[tuple((indices[group] % self.chunks).T)]
                )
        return np.floor(values.reshape(coords.shape[:-1]) + 0.5).astype("u1")

    def check(self, patch, mask, threshold):
        q = patch.astype(float)
        y, x = np.mgrid[1 : q.shape[0] - 2 : 0.125, 1 : q.shape[1] - 2 : 0.125]
        pos = np.stack(
            [map_coordinates(a, [y, x], order=1) for a in q.transpose(2, 0, 1)], -1
        )
        normal = np.cross(*np.gradient(pos, axis=(0, 1)))
        length = np.linalg.norm(normal, axis=-1, keepdims=True)
        if length.min() < 1e-8:
            raise ValueError("Degenerate surface normal")
        normal /= length
        inside = mask[np.rint(y).astype(int), np.rint(x).astype(int)]
        coords = (
            pos[:, :, None] + normal[:, :, None] * np.arange(-4, 5)[None, None, :, None]
        )[..., ::-1]
        v = self.interpolate(coords)
        dark = v.max(-1) < threshold
        blobs, _ = label(dark & inside, np.ones((3, 3)))
        largest = np.bincount(blobs.ravel())[1:].max(initial=0)
        frac = dark[inside].mean()
        state = "hold" if frac >= 0.02 or largest >= 64 else "review"
        return (
            state,
            [
                inside.sum(),
                dark[inside].sum(),
                round(100 * frac, 3),
                round(100 * dark[~inside].mean(), 3),
                largest,
            ],
            v,
            inside,
        )
