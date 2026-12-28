import unittest
import numpy as np
from crossings import links
from review_links import extend


class Continuity(unittest.TestCase):
    def test_diagonal(self):
        a = np.eye(6)*129
        self.assertEqual(links(a,128), {(0,5)})
        a[3,3] = 128
        self.assertFalse(links(a,128))

    def test_parallel(self):
        a = np.zeros((16,28))
        a[1:4] = a[10:13] = 180
        self.assertEqual(links(a,128), {(1,1),(10,10)})
        a[:,8] = 180
        self.assertEqual(len(links(a,128)),4)

    def test_margin(self):
        a = np.arange(44,dtype='f').reshape(1,22,2)
        b = extend(a)
        np.testing.assert_array_equal(b[:,2:-2],a)
        np.testing.assert_array_equal(b[0,0],[-4,-3])
        np.testing.assert_array_equal(b[0,-1],[46,47])
