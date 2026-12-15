import unittest

from aether_aegis.voxel import VoxelMap
from aether_aegis.voxel_experiment import benchmark, run, world


class VoxelTests(unittest.TestCase):
    def test_ray_hit_and_unknown(self):
        grid = VoxelMap((5, 3, 3))
        grid.observe((0, 1, 1), [((1, 0, 0), 2)], 4)
        self.assertEqual(grid.free, {(0, 1, 1), (1, 1, 1)})
        self.assertEqual(grid.occupied, {(2, 1, 1)})
        self.assertIsNone(grid.path((0, 1, 1), (3, 1, 1)))

    def test_contradiction_is_atomic(self):
        grid = VoxelMap((5, 3, 3))
        grid.observe((0, 1, 1), [((1, 0, 0), 2)], 4)
        before = grid.free.copy(), grid.occupied.copy()
        with self.assertRaises(ValueError):
            grid.observe((0, 1, 1), [((1, 0, 0), None)], 4)
        self.assertEqual((grid.free, grid.occupied), before)

    def test_nominal_vertical_detour(self):
        result = run(world(7, "nominal"), True)
        self.assertEqual(result["status"], "mission_complete")
        self.assertIn((3, 2, 2), result["trajectory"])

    def test_pairing_and_geometry(self):
        rows = benchmark((7, 11, 23))
        self.assertEqual(len(rows), 18)
        self.assertEqual(rows, benchmark((7, 11, 23)))
        for a, b in zip(rows[::2], rows[1::2]):
            self.assertEqual(a["truth_sha256"], b["truth_sha256"])
        for row in rows:
            truth = world(row["seed"], row["scenario"])
            self.assertFalse(set(row["trajectory"]) & set(truth["occupied"]))
            self.assertFalse(set(row["free_voxels"]) & set(truth["occupied"]))

    def test_blocked_goal(self):
        for guarded in (False, True):
            result = run(world(7, "blocked"), guarded)
            self.assertFalse(result["goal_reached"])
