import math
import struct
import unittest
import numpy as np
from lidar_icp import rigid_fit, icp, scan_message, trajectory


def rot(a):
    return np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])


class ICPTests(unittest.TestCase):
    def test_rigid_fit(self):
        x=np.array([[0,0],[1,0],[0,2],[2,1]],float)
        R,t=rigid_fit(x,x@rot(.3).T+[.1,-.2])
        np.testing.assert_allclose(R,rot(.3),atol=1e-12)
        np.testing.assert_allclose(t,[.1,-.2],atol=1e-12)

    def test_degenerate(self):
        x=np.array([[0,0],[1,0],[2,0]],float)
        with self.assertRaises(ValueError): rigid_fit(x,x)

    def test_icp_small_motion(self):
        x=np.random.default_rng(42).uniform(-3,3,(200,2))
        R,t,r,f=icp(x,x@rot(.007).T+[.012,-.009])
        np.testing.assert_allclose(R,rot(.007),atol=1e-8)
        np.testing.assert_allclose(t,[.012,-.009],atol=1e-8)
        self.assertLess(r,1e-8);self.assertEqual(f,1.)

    def test_no_correspondences(self):
        x=np.random.default_rng(42).uniform(-1,1,(100,2))
        with self.assertRaises(ValueError): icp(x,x+10)

    def test_scan_message(self):
        # CDR offsets relative to the encapsulation header.
        raw=b'\x00\x01\x00\x00'+struct.pack('<iII',1,5,10)+b'base_scan\0'+b'\0\0'
        raw+=struct.pack('<7fI',0,2,1,0,0,.1,8,3)+struct.pack('<3fI',1,8,float('inf'),0)
        t,f,p=scan_message(raw)
        self.assertEqual((t,f),(1000000005,'base_scan'))
        np.testing.assert_allclose(p,[[1.,0.]])
        with self.assertRaises(ValueError): scan_message(raw[:-1])

    def test_chain_failure_not_fabricated(self):
        x=np.random.default_rng(42).uniform(-1,1,(100,2))
        poses,report=trajectory([(0,'base_scan',x),(100000000,'base_scan',x+10),(200000000,'base_scan',x)])
        self.assertEqual(len(poses),1)
        self.assertEqual(report['successful_pairs'],0)
        self.assertEqual(len(report['failures']),1)

if __name__=='__main__': unittest.main()
