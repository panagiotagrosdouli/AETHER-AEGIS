import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('audit_native_aerial', Path(__file__).resolve().parents[1] / 'scripts/audit_native_aerial.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class NativeAerialTests(unittest.TestCase):
    def test_order_and_source(self):
        p = audit.OrderedReturn()
        p.state(0, 20, 0, 4, True, 'mock')
        p.decision('RETURN_HOME_DIRECT')
        p.mode(True)
        p.state(1, 0, 0, 0, False, 'px4_sitl')
        self.assertFalse(p.home)
        p.state(2, 20, 0, 4, True, 'px4_sitl')
        p.decision('RETURN_HOME_DIRECT')
        p.mode(True)
        p.state(3, 10, 0, 0, False, 'px4_sitl')
        self.assertFalse(p.home)
        p.state(4, 1, 0, 0, False, 'px4_sitl')
        self.assertTrue(p.home)

    def test_association(self):
        self.assertEqual(audit.associated_count([0, 1, 10], [2], 1), 1)
        self.assertEqual(audit.associated_count([0], []), 0)

    def test_gate_requires_concurrent_messages_and_logs(self):
        p = audit.OrderedReturn()
        p.home = True
        p.airborne_ns = [1_000_000_000]
        probe = dict(passed=True, max_cloud_points=120)
        status = dict(flight='0', perception='0')
        capture = dict(experiment_exit='0', capture_early='0', both_windows_seconds='5')
        odom = [1_000_000_000 + i for i in range(5)]
        self.assertEqual(audit.gate(p, odom, [1_000_000_000], probe, status, capture, True, ['log']), [])
        self.assertEqual(len(audit.gate(p, odom, [0], probe, status, capture, True, [])), 2)


if __name__ == '__main__':
    unittest.main()
