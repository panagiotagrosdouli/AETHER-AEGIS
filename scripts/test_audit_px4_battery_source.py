import unittest
from audit_px4_battery_source import summarize


class BatterySourceTests(unittest.TestCase):
    def test_unavailable_current_and_later_topic(self):
        rows = {('battery_status',0): [dict(timestamp=1_000_000, current_a=-1., voltage_v=16.),
                                        dict(timestamp=2_000_000, current_a=-1., voltage_v=15.)],
                ('vehicle_local_position',0): [dict(timestamp=3_000_000)]}
        r = summarize(rows)
        self.assertEqual(r['battery_invalid_minus_one_count'], 2)
        self.assertEqual(r['battery_valid_current_count'], 0)
        self.assertFalse(r['measured_energy_available'])
        self.assertEqual(r['other_topics_recorded_after_last_battery_s'], {'vehicle_local_position:0':1.})

    def test_missing_and_nonmonotonic(self):
        with self.assertRaises(ValueError):
            summarize({})
        with self.assertRaises(ValueError):
            summarize({('battery_status',0): [dict(timestamp=2),dict(timestamp=1)]})

    def test_invalid_non_sentinel(self):
        rows = {('battery_status',0): [dict(timestamp=1, current_a=float('nan'), voltage_v=0.),
                                       dict(timestamp=2, current_a=3., voltage_v=16.)]}
        r = summarize(rows)
        self.assertEqual(r['battery_invalid_minus_one_count'], 0)
        self.assertEqual(r['battery_invalid_current_count'], 1)
        self.assertEqual(r['voltage_range_v'], [16.,16.])
        self.assertFalse(r['measured_energy_available'])


if __name__ == '__main__':
    unittest.main()
