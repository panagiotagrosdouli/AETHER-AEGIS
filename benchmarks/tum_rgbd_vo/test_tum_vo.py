import unittest
import cv2
import numpy as np
from tum_vo import listing,pair,pose,relative_pnp,reference,evaluate,K

class VOTests(unittest.TestCase):
    def test_pair_no_reuse(self):
        self.assertEqual(len(pair([(0,['a']),(.01,['b']),(.05,['c'])],[(.005,['x']),(.05,['y'])])),2)

    def test_index_order(self):
        with self.assertRaises(ValueError):listing('1 a\n1 b',2)

    def test_metric_pnp(self):
        rng=np.random.default_rng(42);xyz=rng.uniform([-1,-1,2],[1,1,5],(100,3));r=np.array([.03,-.02,.01]);t=np.array([.06,-.02,.03]);uv,_=cv2.projectPoints(xyz,r,t,K,None)
        T,n,e=relative_pnp(xyz,uv.reshape(-1,2));np.testing.assert_allclose(T,pose(cv2.Rodrigues(r)[0],t),atol=1e-6);self.assertEqual(n,100);self.assertLess(e,1e-5)

    def test_pnp_reject(self):
        with self.assertRaises(ValueError):relative_pnp(np.ones((10,3)),np.zeros((10,2)))

    def test_reference_and_alignment(self):
        rows=[(0,['2','0','0','0','0','0','1']),(.02,['2.02','0','0','0','0','0','1']),(.04,['2.04','0','0','0','0','0','1'])]
        ref=reference(rows,[.01,.03]);est=[pose(np.eye(3),[0,0,0]),pose(np.eye(3),[.02,0,0])];r=evaluate(est,ref);self.assertEqual(r['matched'],2);self.assertAlmostEqual(r['ate_rmse_m'],0);self.assertAlmostEqual(r['rpe_translation_rmse_m'],0)

if __name__=='__main__':unittest.main()
