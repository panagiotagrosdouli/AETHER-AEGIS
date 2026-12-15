import math
import unittest
import numpy as np
from clearance_replay import clearance,mask,metrics


class ClearanceTests(unittest.TestCase):
    def test_unknown_ambiguous_occupied(self):
        free,d=clearance(np.array([[0,-1,50,100,34,35]]),.05)
        np.testing.assert_array_equal(free,[[True,False,False,False,True,False]])
        self.assertTrue(np.all(d[~free]==0))

    def test_padding_blocks_outside(self):
        free,d=clearance(np.zeros((5,5),int),1.)
        self.assertAlmostEqual(d[0,0],1-1/math.sqrt(2))
        self.assertAlmostEqual(d[2,2],3-1/math.sqrt(2))

    def test_internal_block(self):
        g=np.zeros((9,9),int);g[4,4]=100
        f,d=clearance(g,1.)
        self.assertAlmostEqual(d[4,5],1-1/math.sqrt(2))
        self.assertFalse(mask(f,d,.5)[4,5]);self.assertFalse(mask(f,d,0)[4,4])

    def test_monotonic(self):
        f,d=clearance(np.zeros((10,10),int),.05)
        self.assertFalse(np.any(mask(f,d,.2)&~mask(f,d,.1)))

    def test_reject_invalid(self):
        for g,r in [(np.array([[101]]),1),(np.array([[-2]]),1),(np.array([[0.]]),1),(np.array([[0]]),0)]:
            with self.assertRaises(ValueError):clearance(g,r)
        with self.assertRaises(ValueError):mask(np.array([True]),np.array([1.]),float('nan'))

    def test_metrics_empty(self):
        self.assertEqual(metrics(np.array([False]),np.array([True])),dict(candidate_cells=0,inside_reference_cells=0,inside_reference_fraction=None))

if __name__=='__main__':unittest.main()
