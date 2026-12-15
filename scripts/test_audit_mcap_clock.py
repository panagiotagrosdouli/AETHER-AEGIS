import struct
import unittest
import zlib
from audit_mcap_clock import audit, MAGIC, records


def record(k,data): return struct.pack('<BQ',k,len(data))+data

def string(s): return struct.pack('<I',len(s))+s

def channel(cid,name): return record(4,struct.pack('<HH',cid,0)+string(name)+string(b'cdr')+struct.pack('<I',0))

def message(cid,t,payload): return record(5,struct.pack('<HIQQ',cid,0,t,t)+payload)


class TestMCAP(unittest.TestCase):
    def test_clock_and_battery(self):
        data=channel(1,b'/clock')+channel(2,b'/fmu/out/battery_status_v1')
        for t in (0,2):
            data+=message(1,t*10**9,b'\x00\x01\x00\x00'+struct.pack('<iI',t//2,0))
            data+=message(2,t*10**9,b'')
        payload=struct.pack('<QQQI',0,2*10**9,len(data),zlib.crc32(data))+string(b'')+struct.pack('<Q',len(data))+data
        result=audit(MAGIC+record(6,payload)+MAGIC)
        self.assertEqual(result['messages'],4)
        self.assertEqual(result['clock_sim_to_log_ratio'],0.5)
        self.assertEqual(result['battery_log_gap_s'],[2.0])
        self.assertEqual(result['crc_checked'],1)
        with self.assertRaises(ValueError): audit(MAGIC+record(6,payload[:-1]+b'x')+MAGIC)

    def test_truncation(self):
        with self.assertRaises(ValueError): list(records(record(5,b'abc')[:-1]))

if __name__=='__main__': unittest.main()
