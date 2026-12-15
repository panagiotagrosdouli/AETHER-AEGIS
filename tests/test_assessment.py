from dataclasses import replace
import unittest

from aether_aegis.assessment import Assessment, Metadata, replay


def meta():
    return Metadata("a1", "estimator", "revision", "sim", 10, 11, "map",
                    "unverified", "a" * 64, True)


class AssessmentTests(unittest.TestCase):
    def test_roundtrip(self):
        value = Assessment(meta(), "recovery_probability", .97, "1",
                           "model_conditional_probability", "energy demand <= available",
                           "home", "b" * 64, (.95, .99), .95)
        value.validate(10.5, "sim", "map")
        self.assertEqual(value, Assessment.from_json(value.to_json()))
        for bad in (replace(value, interval=(.99, 1)), replace(value, event=None),
                    replace(value, interval_level=True), replace(value, route_sha256="bad")):
            with self.assertRaises(ValueError):
                bad.validate(10.5, "sim", "map")

    def test_replay_rejections(self):
        score = Assessment(meta(), "pose_health", .2, "1", "diagnostic_score")
        lines = [score.to_json(), score.to_json(), "bad json", "[]",
                 replace(score, metadata=replace(meta(), assessment_id="b", clock="wall")).to_json(),
                 replace(score, metadata=replace(meta(), assessment_id="c", valid_until_s=10)).to_json(),
                 replace(score, semantics="model_conditional_probability").to_json()]
        good, bad = replay(lines, now_s=10.5, clock="sim", frame="map")
        self.assertEqual(good, [score])
        self.assertEqual([x["line"] for x in bad], list(range(2, 8)))

    def test_energy_units_and_invalidity(self):
        energy = Assessment(meta(), "energy_remaining", 20, "Wh", "estimate")
        energy.validate(10, "sim", "map")
        for bad in (replace(energy, units="J"), replace(energy, value=-1),
                    replace(energy, value=float("nan")), replace(energy, value=True),
                    replace(energy, metadata=replace(meta(), valid=False))):
            with self.assertRaises(ValueError):
                bad.validate(10, "sim", "map")

    def test_time_and_frame(self):
        energy = Assessment(meta(), "energy_remaining", 20, "Wh", "estimate")
        for args in ((9, "sim", "map"), (12, "sim", "map"), (10, "wall", "map"),
                     (10, "sim", "ned"), (float("nan"), "sim", "map")):
            with self.assertRaises(ValueError):
                energy.validate(*args)
