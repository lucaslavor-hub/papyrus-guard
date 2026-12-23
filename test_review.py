"""Integration checks using the example.sh grid. All choices here are simulated."""

import unittest, tempfile
from pathlib import Path
import numpy as np
import tifffile
from papyrus_guard import reviewed_gaps, repair

src = Path("inputs/public.tifxyz")


@unittest.skipUnless(src.is_dir(), "download example.sh in inputs/ first")
class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = np.stack([tifffile.imread(src / (k + ".tif")) for k in "xyz"], -1)

    def decode(self, rows, p=None):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "test.csv"
            f.write_text("gap,z,A,B,choice,method,revealed,note\n" + rows)
            return reviewed_gaps(self.p if p is None else p, f)

    pick = "2,2301,Stock,Guard v2,B,Guard v2,true,simulated\n"

    def test_locked(self):
        s = self.decode(self.pick)
        self.assertEqual(s, {2})
        q, k, _ = repair(self.p, selected=s)
        self.assertEqual(k.sum(), 36)
        np.testing.assert_array_equal(q[~k], self.p[~k])
        self.assertFalse(repair(self.p, k, s)[1].any())
        self.assertEqual(self.decode("2,2301,Guard v2,Stock,A,Guard v2,true,\n"), s)

    def test_abstain(self):
        for r in [
            "",
            self.pick.replace("true", "false"),
            self.pick.replace("B,Guard v2", "A,Stock"),
        ] + [
            self.pick.replace("B,Guard v2", v + "," + v)
            for v in ("Similar", "Unclear", "Neither")
        ]:
            self.assertFalse(repair(self.p, selected=self.decode(r))[1].any())

    def test_reject(self):
        for r in [
            self.pick * 2,
            self.pick.replace("2301", "2302"),
            self.pick.replace("B,Guard v2", "A,Guard v2"),
            self.pick.replace("Stock", "Guard v2"),
        ]:
            with self.assertRaises(ValueError):
                self.decode(r)
        with self.assertRaises(ValueError):
            self.decode(self.pick, self.p[::-1])
