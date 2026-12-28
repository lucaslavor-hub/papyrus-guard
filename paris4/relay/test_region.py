import unittest
import numpy as np
from select_region import select


class RegionTests(unittest.TestCase):
    def setUp(self):
        self.data = dict(row=np.array([2,3]), start=np.array([10,10]),
                         july_xy=np.arange(88, dtype=np.float32).reshape(2,22,2))

    def test_partial_stripe(self):
        x,y,uv = select(self.data, [11,2,15,4], [[12,2,14,3], [11,3,13,4]])
        np.testing.assert_array_equal(x, [11,14,13,14])
        np.testing.assert_array_equal(y, [2,2,3,3])
        np.testing.assert_array_equal(uv, self.data["july_xy"][y-2,x-10])

    def test_empty_or_invalid(self):
        for box in [[5,1,5,2], [0,0,10,4], [-1,0,40,4]]:
            with self.assertRaises(ValueError):
                select(self.data, box, [])

    def test_full_exclusion(self):
        with self.assertRaises(ValueError):
            select(self.data,[10,2,32,4],[[0,0,40,5]])
