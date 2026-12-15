import struct
import unittest
import cv2
import numpy as np
from visual_track_audit import decode_image,corners,tracked,summarize


class TrackTests(unittest.TestCase):
    def test_decode(self):
        frame=b'aegis_robot/base_link/left\0'
        raw=b'\0\1\0\0'+struct.pack('<iII',1,5,len(frame))+frame
        raw+=bytes((-(len(raw)-4))%4)+struct.pack('<III',240,320,5)+b'rgb8\0'+b'\0'
        raw+=bytes((-(len(raw)-4))%4)+struct.pack('<II',960,230400)+bytes(230400)
        t,g=decode_image(raw)
        self.assertEqual(t,1000000005);self.assertEqual(g.shape,(240,320))
        with self.assertRaises(ValueError):decode_image(raw[:-1])

    def test_flat(self):
        g=np.zeros((100,100),np.uint8)
        self.assertIsNone(corners(g));self.assertEqual(tracked(g,g,None),0)

    def test_translation(self):
        g=cv2.GaussianBlur(np.random.default_rng(42).integers(0,256,(240,320),dtype=np.uint8),(7,7),1.)
        b=cv2.warpAffine(g,np.float32([[1,0,2],[0,1,1]]),(320,240),borderMode=cv2.BORDER_REFLECT)
        p=corners(g)
        # Interior tracks isolate translation from image-boundary effects.
        p=p[(p[:,0,0]>40)&(p[:,0,0]<280)&(p[:,0,1]>40)&(p[:,0,1]<200)]
        self.assertGreater(len(p),100)
        self.assertGreater(tracked(g,b,p),.85*len(p))

    def test_identical(self):
        g=np.random.default_rng(42).integers(0,256,(240,320),dtype=np.uint8)
        r=summarize([(0,g),(100_000_000,g)],0,200_000_000)
        self.assertEqual(r['identical_consecutive_gray'],1);self.assertEqual(r['pooled_fb_survival'],1.)

    def test_gap_and_interval(self):
        g=np.zeros((100,100),np.uint8)
        with self.assertRaises(ValueError):summarize([(0,g),(300_000_000,g)],0,400_000_000)
        with self.assertRaises(ValueError):summarize([(0,g)],1,0)

if __name__=='__main__':unittest.main()
