import math
import unittest
from audit_ground_rpe import delta,error,interp,prepare,summarize,TOPICS


class RPETests(unittest.TestCase):
    def test_rigid_offset_invariance(self):
        self.assertAlmostEqual(error((0,0,0),(1,0,0),(5,3,math.pi/2),(5,4,math.pi/2))[0],0)

    def test_known_error(self):
        t,y=error((0,0,0),(2,0,.1),(0,0,0),(1,0,0))
        self.assertAlmostEqual(t,1);self.assertAlmostEqual(y,math.degrees(.1))

    def test_yaw_wrap(self):
        self.assertAlmostEqual(delta((0,0,math.radians(179)),(0,0,math.radians(-179)))[2],math.radians(2))

    def test_interp(self):
        t=([0,100_000_000],[(0,0,math.radians(179)),(2,0,math.radians(-179))],['a','b'])
        self.assertAlmostEqual(interp(t,50_000_000)[0],1)
        self.assertAlmostEqual(abs(interp(t,50_000_000)[2]),math.pi)
        self.assertIsNone(interp(t,-1))
        self.assertIsNone(interp(([0,200_000_000],t[1],t[2]),100_000_000))

    def test_duplicate_conflict(self):
        with self.assertRaises(ValueError): prepare([(1,(0,0,0),('a','b')),(1,(1,0,0),('a','b'))])

    def test_shared_windows(self):
        rows=[(i*100_000_000,(i*.1,0,0),('a','b')) for i in range(101)]
        r=summarize({k:rows for k in TOPICS},[0,10_000_000_000])
        self.assertEqual([x['matched'] for x in r['results']],[10,5,2])
        self.assertEqual(r['results'][0]['models'][TOPICS[0]]['translation_rmse_m'],0)

if __name__=='__main__': unittest.main()
