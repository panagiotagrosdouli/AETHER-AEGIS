import unittest
from aether_aegis.belief_map import BeliefMap


class BeliefTests(unittest.TestCase):
    def test_unknown_and_hit(self):
        m = BeliefMap((5, 1, 1))
        m.observe((0,0,0), [((1,0,0), 2)], 4)
        self.assertAlmostEqual(m.probability((1,0,0)), .3)
        self.assertAlmostEqual(m.probability((2,0,0)), .7)
        self.assertIsNone(m.probability((3,0,0)))
        self.assertIsNone(m.route((0,0,0), (3,0,0)))

    def test_conflict_blocks_route(self):
        m = BeliefMap((4,1,1))
        m.observe((0,0,0), [((1,0,0), None)], 3)
        self.assertEqual(len(m.route((0,0,0), (3,0,0))), 4)
        m.observe((0,0,0), [((1,0,0), 2)], 3)
        self.assertAlmostEqual(m.probability((2,0,0)), .5)
        self.assertIsNone(m.route((0,0,0), (3,0,0)))

    def test_atomic_and_saturation(self):
        m = BeliefMap((4,1,1))
        with self.assertRaises(ValueError):
            m.observe((0,0,0), [((1,0,0), 5)], 5)
        self.assertEqual(m.log_odds, {})
        for _ in range(30):
            m.observe((0,0,0), [((1,0,0), 2)], 3)
        self.assertEqual(m.log_odds[(2,0,0)], 4.)
        self.assertEqual(m.log_odds[(1,0,0)], -4.)

    def test_invalid_thresholds(self):
        m = BeliefMap((2,1,1))
        for threshold in (.5, 0, float('nan')):
            with self.assertRaises(ValueError):
                m.route((0,0,0), (1,0,0), max_occupancy=threshold)
