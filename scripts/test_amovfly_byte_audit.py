import hashlib
import unittest
from amovfly_byte_audit import audit


def fixture(body):
    raw = ('time,battery_voltage,battery_current\n' + body).encode()
    return raw, dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                     git_blob_sha1=hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest())


class ByteAuditTests(unittest.TestCase):
    def test_constant_power(self):
        result = audit(*fixture('0,10,2\n1,10,2\n2,10,2\n'))
        self.assertAlmostEqual(result['energy_wh'], 40/3600)
        self.assertEqual(result['rows'], 3)
        self.assertEqual(result['median_interval_s'], 1)

    def test_gap(self):
        result = audit(*fixture('0,10,2\n1,10,2\n2,10,2\n7,10,2\n'))
        self.assertEqual(result['intervals_over_twice_median'], 1)

    def test_corruption(self):
        raw, expected = fixture('0,10,2\n1,10,2\n')
        with self.assertRaises(ValueError):
            audit(raw.replace(b',2', b',3'), expected)

    def test_invalid_inputs(self):
        for body in ('0,10,2\n0,10,2\n', '0,10,2\n-1,10,2\n',
                     '0,10,2\n1,nan,2\n', '0,10,2\n1,10,-1\n',
                     '0,10,2\n1,10\n', '0,10,2\n'):
            with self.subTest(body=body), self.assertRaises(ValueError):
                audit(*fixture(body))


if __name__ == '__main__':
    unittest.main()
