import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('audit_native_aerial', Path(__file__).resolve().parents[1] / 'scripts/audit_native_aerial.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class NativeAerialTests(unittest.TestCase):
    def start(self):
        p = audit.OrderedReturn()
        p.mode(False, 0)
        p.state(1, 20, 0, 4, True, 'px4_sitl')
        p.decision('RETURN_HOME_DIRECT', 2)
        p.mode(True, 3)
        return p

    def test_order_and_source(self):
        p = audit.OrderedReturn()
        p.mode(False, 0)
        p.state(1, 20, 0, 4, True, 'mock')
        p.decision('RETURN_HOME_DIRECT', 2)
        p.mode(True, 3)
        p.state(4, 0, 0, 0, False, 'px4_sitl')
        self.assertFalse(p.home)
        p = self.start()
        p.state(4, 10, 0, 0, True, 'px4_sitl')
        self.assertFalse(p.home)
        p.state(5, 1, 0, 0, False, 'px4_sitl')
        self.assertTrue(p.home)

    def test_disjoint_flights_rejected(self):
        p = self.start()
        p.state(4, 10, 0, 0, False, 'px4_sitl')
        p.state(5, 1, 0, 0, False, 'px4_sitl')
        p.state(6, 1, 0, 0, True, 'px4_sitl')
        p.state(7, 1, 0, 0, False, 'px4_sitl')
        self.assertFalse(p.home)
        self.assertEqual(p.airborne_ns, [])

    def test_abort_rejected(self):
        p = self.start()
        p.decision('ABORT_MISSION', 4)
        p.state(5, 20, 0, 4, True, 'px4_sitl')
        p.decision('RETURN_HOME_DIRECT', 6)
        p.mode(False, 7)
        p.mode(True, 8)
        p.state(9, 1, 0, 0, False, 'px4_sitl')
        self.assertFalse(p.home)

    def test_stale_rtl_rejected(self):
        p = audit.OrderedReturn()
        p.mode(True, 0)
        p.state(1, 20, 0, 4, True, 'px4_sitl')
        p.decision('RETURN_HOME_DIRECT', 2)
        p.mode(True, 3)
        p.state(4, 1, 0, 0, False, 'px4_sitl')
        self.assertFalse(p.home)

    def test_nonmonotonic_receipt_rejected(self):
        p = self.start()
        with self.assertRaises(ValueError):
            p.state(1, 1, 0, 0, False, 'px4_sitl')

    def test_association(self):
        self.assertEqual(audit.associated_count([0, 1, 10], [2], 1), 1)
        self.assertEqual(audit.associated_count([0], []), 0)
        self.assertEqual(audit.associated_count([1]*5, [1]), 1)

    def test_gate_requires_concurrent_messages_and_logs(self):
        p = self.start()
        p.state(4, 1, 0, 0, False, 'px4_sitl')
        p.airborne_ns = [1_000_000_000]
        probe = dict(passed=True, max_cloud_points=120)
        status = dict(flight='0', perception='0')
        capture = dict(experiment_exit='0', capture_early='0', both_windows_seconds='5')
        odom = [1_000_000_000 + i for i in range(5)]
        self.assertEqual(audit.gate(p, odom, [1_000_000_000], probe, status, capture, True, ['log']), [])
        self.assertEqual(len(audit.gate(p, odom, [0], probe, status, capture, True, [])), 2)
        for bad in (float('nan'), float('inf'), True, '120', 99):
            with self.subTest(bad=bad):
                self.assertIn('upstream RGB-D perception gate failed', audit.gate(p, odom, [1_000_000_000], dict(passed=True, max_cloud_points=bad), status, capture, True, ['log']))

    def test_ulog_header(self):
        with tempfile.TemporaryDirectory() as root:
            f = Path(root) / 'test.ulg'
            for raw in (b'not a ULog file', b'ULog\x01\x12\x35\x01' + bytes(8)):
                f.write_bytes(raw)
                self.assertFalse(audit.valid_ulog(f))
            f.write_bytes(b'ULog\x01\x12\x35\x01' + bytes(9))
            self.assertTrue(audit.valid_ulog(f))


if __name__ == '__main__':
    unittest.main()
