import struct
import unittest
from audit_ground_sync import header, records, summarize, SELECTED


def row(t, log=None):
    return (t,t if log is None else log,'frame')


def fixture():
    return {k:[row(0),row(100_000_000),row(200_000_000)] for k in SELECTED}


class SyncTests(unittest.TestCase):
    def test_header(self):
        raw=b'\x00\x01\x00\x00'+struct.pack('<iII',2,3,4)+b'imu\x00'
        self.assertEqual(header(raw),(2000000003,'imu'))
        for bad in (raw[:-1],raw[:-1]+b'x',raw[:8]+struct.pack('<I',10**9)+raw[12:]):
            with self.assertRaises(ValueError): header(bad)

    def test_exact_and_imu_intervals(self):
        f=fixture();f['/imu/data']=[row(i*10_000_000) for i in range(21)]
        r=summarize(f)
        self.assertEqual(r['stereo_exact_pairs'],3)
        self.assertEqual(r['imu_between_stereo_pairs']['histogram'],{10:2})

    def test_duplicate_and_unpaired(self):
        f=fixture();f[SELECTED[0]] += [row(100_000_000,300_000_000),row(400_000_000)]
        r=summarize(f)
        self.assertEqual(r['streams'][SELECTED[0]]['duplicates'],1)
        self.assertEqual(r['streams'][SELECTED[0]]['backwards_in_log_order'],1)
        self.assertEqual(r['unpaired_left'],1)

    def test_no_shared_pairs(self):
        f=fixture();f[SELECTED[0]]=[row(1),row(2)]
        with self.assertRaises(ValueError): summarize(f)

    def test_truncation(self):
        with self.assertRaises(ValueError): list(records(b'\x05'+struct.pack('<Q',4)+b'x'))


if __name__=='__main__': unittest.main()
