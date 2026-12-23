import unittest
from papyrus_guard import repair
import numpy as np


class TestGuard(unittest.TestCase):
    def setUp(self):
        y, x = np.indices((44, 44))
        self.p = np.stack(
            [100 + x * 20, 100 + y * 20, 300 + 0.2 * (x - 20) ** 2], -1
        ).astype("f")
        self.p[16:21, 16:21] = -1

    def test_curve(self):
        q, k, r = repair(self.p)
        self.assertEqual(k.sum(), 25)
        np.testing.assert_array_equal(q[~k], self.p[~k])
        np.testing.assert_allclose(
            q[16:21, 16:21, 2], 300 + 0.2 * (np.indices((5, 5))[1] - 4) ** 2, atol=0.001
        )

    def test_nan(self):
        self.p[17, 20] = np.nan
        self.assertEqual(repair(self.p)[1].sum(), 25)

    def test_exclude(self):
        x = np.zeros((44, 44), bool)
        x[15, 15] = True
        self.assertFalse(repair(self.p, x)[1].any())

    def test_shape(self):
        with self.assertRaises(ValueError):
            repair(self.p, np.zeros((4, 4)))

    def test_padding(self):
        self.p[0:4, 0:4] = -1
        self.assertEqual(repair(self.p)[1].sum(), 25)

    def test_scale(self):
        k = self.p[..., 0] > 0
        self.p[k] *= 0.1
        self.assertFalse(repair(self.p)[1].any())

    def test_jump(self):
        self.p[15, 19, 2] += 200
        self.assertFalse(repair(self.p)[1].any())

    def test_big(self):
        self.p[4:39, 4:39] = -1
        self.assertFalse(repair(self.p)[1].any())

    def test_repeat(self):
        p = repair(self.p)[0]
        self.assertFalse(repair(p)[1].any())

    def test_isolation(self):
        self.p[16, 22] = -1
        self.assertFalse(repair(self.p)[1].any())


if __name__ == "__main__":
    unittest.main()
