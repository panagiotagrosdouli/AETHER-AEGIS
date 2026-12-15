import importlib.util
from math import pi
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('replay',Path(__file__).resolve().parents[1]/'scripts/replay_slam_map.py')
replay=importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class ReplayTests(unittest.TestCase):
    def test_map_path(self):
        m=replay.map_model(3,2,[0,100,0,0,0,0])
        r=replay.replay_plan(m,(0,0,0),1,(.5,.5),(2.5,.5))
        self.assertEqual(r['status'],'path_found')
        self.assertEqual(r['length_m'],4)
        self.assertTrue(all(c in m.free for c in r['cells']))

    def test_unknown_and_confidence(self):
        m=replay.map_model(4,1,[0,-1,50,0])
        self.assertEqual(replay.replay_plan(m,(0,0,0),1,(.5,.5),(3.5,.5))['status'],'no_known_free_path')
        self.assertEqual(replay.replay_plan(m,(0,0,0),1,(.5,.5),(1.5,.5))['status'],'endpoint_not_observed_free')

    def test_rotated_origin(self):
        self.assertEqual(replay.world_cell(9.5,20.5,(10,20,pi/2),1),(0,0,0))
        self.assertEqual(replay.world_cell(9.5,21.5,(10,20,pi/2),1),(1,0,0))

    def test_bad_map_and_time(self):
        for data in ([0], [0,101]):
            with self.assertRaises(ValueError):
                replay.map_model(2,1,data)
        self.assertTrue(replay.compatible('map',1,'map',2))
        self.assertFalse(replay.compatible('map',2,'map',1))
        self.assertFalse(replay.compatible('map',1,'odom',2))
        self.assertFalse(replay.compatible('map',1,'map',6_000_000_000))
