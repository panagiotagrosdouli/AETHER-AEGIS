import unittest
from audit_fresh_ground_sync import gate, SELECTED


def fixture():
    return dict(clock_count=200,clock_backwards_in_log_order=0,clock_span_s=10,stereo_exact_pairs=100,unpaired_left=0,unpaired_right=0,streams={k:dict(duplicates=0,backwards_in_log_order=0,frames=['frame']) for k in SELECTED},imu_between_stereo_pairs=dict(empty=0),nearest_imu=dict(max_ms=2))


class GateTests(unittest.TestCase):
    def test_pass(self): self.assertEqual(gate(fixture(),dict(passed=True,scenario='dynamic')),[])
    def test_mission_failure(self): self.assertTrue(gate(fixture(),dict(passed=False,scenario='dynamic')))
    def test_pairing_failure(self):
        f=fixture();f['unpaired_left']=1;self.assertTrue(gate(f,dict(passed=True,scenario='dynamic')))
    def test_imu_failure(self):
        f=fixture();f['nearest_imu']['max_ms']=11;self.assertTrue(gate(f,dict(passed=True,scenario='dynamic')))
    def test_clock_failure(self):
        f=fixture();f['clock_backwards_in_log_order']=1;self.assertTrue(gate(f,dict(passed=True,scenario='dynamic')))
    def test_duplicate_failure(self):
        f=fixture();f['streams'][SELECTED[0]]['duplicates']=1;self.assertTrue(gate(f,dict(passed=True,scenario='dynamic')))

if __name__=='__main__': unittest.main()
