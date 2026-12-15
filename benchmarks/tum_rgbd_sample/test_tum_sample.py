import tempfile
from pathlib import Path
import unittest
import numpy as np
from tum_sample import project,write_ply,run,K

class Tests(unittest.TestCase):
    def test_scale_and_color(self):
        d=np.array([[5000,0],[10000,2500]],np.uint16)
        rgb=np.arange(12,dtype=np.uint8).reshape(2,2,3)
        p,c=project(d,rgb,1)
        np.testing.assert_array_equal(p[:,2],[1,2,.5])
        np.testing.assert_array_equal(c,rgb.reshape(-1,3)[[0,2,3]])
        self.assertAlmostEqual(p[0,0],-K[2]/K[0])
    def test_invalid(self):
        d=np.ones((2,2),np.uint8)
        with self.assertRaises(ValueError): project(d,np.zeros((2,2,3),np.uint8))
    def test_archive_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'bad.zip';p.write_bytes(b'wrong')
            with self.assertRaises(ValueError): run(p,Path(td))
    def test_binary_cloud(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'cloud.ply';h=write_ply(p,np.array([[1.,2.,3.]]),np.array([[10,20,30]],np.uint8))
            self.assertEqual(len(h),64);self.assertEqual(p.read_bytes()[-3:],bytes([10,20,30]))

if __name__=='__main__': unittest.main()
