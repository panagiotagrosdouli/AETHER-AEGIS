import math
import unittest
import numpy as np
from occupancy_replay import transform,cell_ids,update,metrics,SHAPE,ORIGIN,RES,HIT


class MapTests(unittest.TestCase):
    def test_transform(self):
        np.testing.assert_allclose(transform([[1,0]],(2,3,math.pi/2)),[[2,4]])

    def test_outside(self):
        self.assertEqual(len(cell_ids([[-100,0],[100,0]])),0)

    def test_hit_free_unknown(self):
        l=np.zeros(np.prod(SHAPE));s=np.zeros(len(l),bool)
        update(l,s,[[1.,0.]],(.01,.01,0))
        hit=cell_ids([[1.01,.01]])[0];free=cell_ids([[.51,.01]])[0];unknown=cell_ids([[1.51,.01]])[0]
        self.assertAlmostEqual(l[hit],HIT);self.assertLess(l[free],0);self.assertFalse(s[unknown])

    def test_duplicate_and_saturation(self):
        l=np.zeros(np.prod(SHAPE));s=np.zeros(len(l),bool)
        update(l,s,[[1.,0.],[1.,0.]],(.01,.01,0));self.assertAlmostEqual(l.max(),HIT)
        for _ in range(10):update(l,s,[[1.,0.]],(.01,.01,0))
        self.assertEqual(l.max(),4);self.assertEqual(l.min(),-4)

    def test_invalid(self):
        l=np.zeros(np.prod(SHAPE));s=np.zeros(len(l),bool)
        with self.assertRaises(ValueError):update(l,s,[[float('nan'),0]],(0,0,0))
        self.assertFalse(s.any())

    def test_reference(self):
        l=np.zeros(np.prod(SHAPE));s=np.zeros(len(l),bool)
        i=cell_ids([[.525,.025]])[0];s[i]=True;l[i]=4
        r=metrics(l,s,{'box':([0,0],[1,1])})
        self.assertEqual(r['occupied_static_agreement'],1.);self.assertEqual(r['unobserved_cells'],len(l)-1)

if __name__=='__main__':unittest.main()
