import unittest
import struct
from audit_px4_retry import layout, parse_ulog, cadence


def frame(kind, payload):
    return struct.pack('<HB', len(payload), ord(kind)) + payload


class TestAudit(unittest.TestCase):
    def test_layout(self):
        fields, size = layout('uint64_t timestamp;float[4] values;bool landed;uint8_t[3] _padding0;', ('timestamp', 'landed'))
        self.assertEqual(fields, {'timestamp': (0, 'Q'), 'landed': (24, '?')})
        self.assertEqual(size, 25)

    def test_ulog(self):
        header = b'ULog\x01\x12\x35\x01' + bytes(8)
        definition = frame('F', b'vehicle_land_detected:uint64_t timestamp;bool landed;uint8_t[7] _padding0;')
        sub = frame('A', struct.pack('<BH', 0, 7) + b'vehicle_land_detected')
        data = frame('D', struct.pack('<HQ?', 7, 1000000, True))
        rows = parse_ulog(header + definition + sub + data)
        self.assertEqual(rows[('vehicle_land_detected', 0)], [{'timestamp': 1000000, 'landed': True}])
        with self.assertRaises(ValueError):
            parse_ulog(header + definition + sub + data[:-1])

    def test_cadence(self):
        self.assertEqual(cadence([0, 1, 2, 5])['max_gap_s'], 3)
        with self.assertRaises(ValueError): cadence([2, 1])

if __name__ == '__main__': unittest.main()
