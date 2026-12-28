import unittest
import numpy as np
from corroborate import check, inside, tree, verify


class PathTests(unittest.TestCase):
    def setUp(self):
        y, x = np.indices((21, 31))
        self.q = np.stack([20 * x + 1, 20 * y + 1, x * 0 + 100], -1).astype("f")
        self.rim = self.q[10, [9, 10, 19, 20]][None]
        self.o = self.q[10, 11:19][None].copy()

    def assert_path(self, expected):
        edges, path = check(self.q, tree(self.q), self.rim, self.o)
        self.assertTrue(edges[0])
        self.assertEqual(bool(path[0]), expected)

    def test_flat(self):
        self.assert_path(True)

    def test_spike(self):
        self.o[0, 3, 2] += 3
        self.assert_path(False)

    def test_reverse(self):
        self.o[0, 3, 0] += 12
        self.o[0, 4, 0] -= 12
        self.assert_path(False)

    def test_missing_support(self):
        self.q[10, 14] = -1
        self.assert_path(False)

    def test_bounds(self):
        uv = np.array([[[-0.1, 1]], [[20, 1]], [[1, 30]], [[19.9, 29.9]]])
        result = inside(self.q, uv, np.ones((4, 1), bool))
        np.testing.assert_array_equal(result, [False, False, False, True])

    def test_no_reactivation(self):
        for stage in verify(self.q, self.q, np.array([10]), np.array([10]),
                            self.o, np.array([False])):
            self.assertFalse(stage.any())
