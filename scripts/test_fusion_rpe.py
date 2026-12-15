import math
import unittest
from fusion_rpe import compose, fuse_window, evaluate, TOPICS


def track(poses, step=20_000_000):
    return ([i*step for i in range(len(poses))],poses,['a','b'])


class FusionTests(unittest.TestCase):
    def test_compose(self):
        x,y,a=compose((1,2,math.pi/2),(2,0,0))
        self.assertAlmostEqual(x,1);self.assertAlmostEqual(y,4)
        self.assertAlmostEqual(a,math.pi/2)

    def test_component_selection(self):
        vio=track([(0,0,0),(99,99,math.pi/2),(99,99,math.pi/2)])
        wheel=track([(0,0,0),(1,0,0),(2,0,0)])
        x,y,a=fuse_window(vio,wheel,0,40_000_000)
        self.assertAlmostEqual(x,1);self.assertAlmostEqual(y,1);self.assertAlmostEqual(a,math.pi/2)

    def test_gap(self):
        t=track([(0,0,0),(1,0,0)],200_000_000)
        self.assertIsNone(fuse_window(t,t,0,200_000_000))

    def test_invalid_window(self):
        with self.assertRaises(ValueError): fuse_window(None,None,1,1)

    def test_shared_windows(self):
        rows=[(i*20_000_000,(i*.01,0,0),('a','b')) for i in range(501)]
        r=evaluate({k:rows for k in TOPICS},[0,10_000_000_000])
        self.assertEqual([x['matched'] for x in r],[10,5,2])
        for item in r:
            for m in item['models'].values(): self.assertAlmostEqual(m['translation_rmse_m'],0)

if __name__=='__main__': unittest.main()
