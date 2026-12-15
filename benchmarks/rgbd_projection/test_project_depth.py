import struct
import unittest
import cv2
import numpy as np
from project_depth import calibration, compare, depth_image, project, ply


class ProjectionTests(unittest.TestCase):
    def test_float_png_roundtrip(self):
        a = np.array([[.25, 2.], [1., 0.]], dtype='<f4')
        ok, b = cv2.imencode('.png', a.view(np.uint8).reshape(2, 2, 4))
        self.assertTrue(ok)
        np.testing.assert_array_equal(depth_image(b.tobytes()), a)

    def test_calibration(self):
        K = [2,0,1,0,2,1,0,0,1]
        P = [2,0,1,0,0,2,1,0,0,0,1,0]
        blob = struct.pack('<11i35d12f',0,23,14,0,2,2,9,5,9,12,12,*(K+[0]*5+[1,0,0,0,1,0,0,0,1]+P),*([0]*12))
        w,h,k = calibration(blob)
        self.assertEqual((w,h),(2,2))
        np.testing.assert_array_equal(k, np.array(K).reshape(3,3))
        with self.assertRaises(ValueError): calibration(blob[:-1])

    def test_project(self):
        d = np.array([[2.,0.],[float('nan'),2.]])
        K = np.array([[2,0,1],[0,2,1],[0,0,1]])
        np.testing.assert_array_equal(project(d,K,1), [[-1,-1,2],[0,0,2]])

    def test_ply(self):
        b = ply([[1,2,3]])
        self.assertIn(b'element vertex 1\n',b)
        self.assertEqual(struct.unpack('<3f',b[-12:]),(1.,2.,3.))

    def test_compare(self):
        a = np.array([[1.,2.,0.]])
        b = np.array([[1.,2.002,3.]])
        r = compare(a,b)
        self.assertEqual(r['common_valid_pixels'],2)
        self.assertEqual(r['pixels_changed_over_1mm'],1)

    def test_reject_color_png(self):
        _, b = cv2.imencode('.png',np.zeros((2,2,3),np.uint8))
        with self.assertRaises(ValueError): depth_image(b.tobytes())


if __name__ == '__main__': unittest.main()
