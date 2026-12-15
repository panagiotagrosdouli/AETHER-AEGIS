import unittest
import numpy as np
from voxel_rays import trace, integrate


class VoxelTests(unittest.TestCase):
    def test_axis(self):
        self.assertEqual(trace((0,0,.26),.1),({(0,0,0),(0,0,1)},(0,0,2)))

    def test_tied_crossing(self):
        self.assertEqual(trace((.25,.25,.25),.1),({(0,0,0),(1,1,1)},(2,2,2)))

    def test_negative_boundary(self):
        self.assertEqual(trace((-.25,0,.25),.1),({(-1,0,0),(-2,0,1)},(-3,0,2)))

    def test_hit_wins_and_no_duplicate(self):
        voxels,conflicts=integrate([[0,0,.15],[0,0,.25],[0,0,.25]],.1)
        self.assertEqual(conflicts,1)
        self.assertEqual({tuple(row) for row in voxels},{(0,0,0,30),(0,0,1,70),(0,0,2,70)})

    def test_invalid(self):
        for p,r in [((0,0,0),.1),((0,0,float('nan')),.1),((0,0,21),.1),((0,0,1),0)]:
            with self.assertRaises(ValueError):trace(p,r)
        with self.assertRaises(ValueError):integrate([])

    def test_order_invariance(self):
        p=[[.2,.1,.4],[-.3,.1,.5],[.1,0,.2]]
        np.testing.assert_array_equal(integrate(p)[0],integrate(p[::-1])[0])

if __name__=='__main__':unittest.main()
