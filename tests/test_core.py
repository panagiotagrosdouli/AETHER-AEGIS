from dataclasses import replace
import unittest

from aether_aegis.contracts import Energy, Pose, Snapshot
from aether_aegis.experiment import benchmark, run, scenarios
from aether_aegis.planning import route
from aether_aegis.supervisor import Policy, decide


def sample():
    return Snapshot(Pose(0, "grid_xy", (0, 0), (0.01, 0, 0.01), 0.1),
                    Energy(0, 20, 1, 2), frozenset({(0, 0), (1, 0), (2, 0)}),
                    frozenset(), 3, 2)


class CoreTests(unittest.TestCase):
    def test_unknown_is_blocked(self):
        s = sample()
        self.assertIsNone(route(s, (0, 0), (0, 1)))
        self.assertEqual(route(s, (0, 0), (2, 0)), ((0, 0), (1, 0), (2, 0)))

    def test_clearance_rejects_narrow_path(self):
        self.assertIsNone(route(sample(), (0, 0), (2, 0), 1.0))

    def test_invalid_inputs_hold(self):
        s = sample()
        for p in (replace(s.pose, tick=1), replace(s.pose, frame="ned"),
                  replace(s.pose, covariance_cell2=(1, 2, 1)),
                  replace(s.pose, health_risk=float("nan"))):
            self.assertEqual(decide(replace(s, pose=p), 0, (0, 0), (2, 0),
                                    False, Policy.JOINT).mode, "HOLD")

    def test_health_and_energy_ablation(self):
        s = sample()
        self.assertEqual(decide(s, 0, (0, 0), (2, 0), False, Policy.JOINT).mode, "CONTINUE")
        degraded = replace(s, pose=replace(s.pose, health_risk=0.9))
        self.assertEqual(decide(degraded, 0, (0, 0), (2, 0), False, Policy.POSE).mode, "HOLD")
        low = replace(s, energy=replace(s.energy, remaining_wh=3))
        self.assertEqual(decide(low, 0, (0, 0), (2, 0), False, Policy.ENERGY).mode, "RETURN")
        self.assertEqual(decide(low, 0, (0, 0), (2, 0), False, Policy.BASELINE).mode, "CONTINUE")

    def test_return_latch(self):
        self.assertEqual(decide(sample(), 0, (0, 0), (2, 0), True, Policy.JOINT).mode, "RETURN")

    def test_pairing_and_determinism(self):
        rows = benchmark((7, 11))
        self.assertEqual(len(rows), 40)
        self.assertEqual(rows, benchmark((7, 11)))
        for seed in (7, 11):
            for s in scenarios(seed):
                paired = [r for r in rows if r["seed"] == seed and r["scenario"] == s.name]
                self.assertEqual(len(paired), 4)
                self.assertEqual({r["truth_sha256"] for r in paired}, {s.digest()})

    def test_nominal_and_unknown(self):
        nominal, *_, unknown = scenarios(7)
        self.assertEqual(run(nominal, Policy.JOINT)["status"], "mission_complete")
        self.assertEqual(run(unknown, Policy.JOINT)["status"], "not_dispatched")


if __name__ == "__main__":
    unittest.main()
