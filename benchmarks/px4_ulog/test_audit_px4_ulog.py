import struct
import unittest
from audit_px4_ulog import MAGIC, TOPICS, coverage


def msg(kind,payload):
    return struct.pack('<Hc',len(payload),kind)+payload


def fixture():
    raw=MAGIC+bytes(8)+msg(b'B',bytes(40))
    for i,name in enumerate(sorted(TOPICS)):
        raw+=msg(b'F',(name+':uint64_t timestamp;').encode())
        raw+=msg(b'A',struct.pack('<BH',0,i)+name.encode())
        for t in (1,2 if name=='battery_status' else 5):
            raw+=msg(b'D',struct.pack('<HQ',i,t))
    return raw


class ULogTests(unittest.TestCase):
    def test_coverage(self):
        r=coverage(fixture())
        self.assertEqual(r['position_after_last_battery_us'],3)
        self.assertEqual(r['topics']['battery_status:0']['samples'],2)

    def test_truncation(self):
        with self.assertRaises(ValueError):
            coverage(fixture()[:-1])

    def test_unsupported_header(self):
        with self.assertRaises(ValueError):
            coverage(b'bad'+fixture())
