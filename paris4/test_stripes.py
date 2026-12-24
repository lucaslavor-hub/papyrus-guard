"""Run from paris4/ after fetching the June mesh."""

import unittest
import numpy as np
from bridge import load, spans, feat, target
from safe import fit, predict


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = load(20260623143441)
        cls.y, cls.x = spans(cls.p)
        cls.model = fit(cls.p)

    def test_training_separation(self):
        self.assertGreater(self.x.min() - 20 - 5, 4400)
        self.assertEqual(len(np.unique(self.x)), 43)
        self.assertEqual(len(self.x), 89442)
        self.assertTrue((target(self.p, self.y, self.x) == -1).all())

    def test_no_target_leakage(self):
        y, x = self.y[:500], self.x[:500] + 20
        q = self.p.copy()
        q[y[:, None], x[:, None] + np.arange(1, 9)] = -1
        for a, b in zip(feat(q, y, x), feat(self.p, y, x)):
            np.testing.assert_array_equal(a, b)

    def test_large_jump(self):
        r, c = self.y[len(self.y) // 2], self.x[len(self.x) // 2]
        grid = self.p[r - 4 : r + 5, c - 5 : c + 15].copy()
        grid[:, 14:, 2] += 500
        _, _, ok = predict(grid, np.array([4]), np.array([5]), *self.model)
        self.assertFalse(ok[0])

    def test_coverage(self):
        _, risk, k = predict(self.p, self.y, self.x, *self.model)
        self.assertEqual(int(k.sum()), 88880)
        self.assertEqual(int((k & (risk < 1)).sum()), 39406)
