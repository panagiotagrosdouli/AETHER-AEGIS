import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "amovfly_energy", Path(__file__).resolve().parents[1] / "scripts/amovfly_energy.py"
)
energy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(energy)


class EnergyTests(unittest.TestCase):
    def test_trapezoid(self):
        result = energy.integrate_csv("time,battery_voltage,battery_current\n0,10,1\n3600,10,3\n")
        self.assertEqual(result["energy_wh"], 20)
        self.assertEqual(result["mean_power_w"], 20)

    def test_bad_rows(self):
        for row in ("-1,10,1", "1,0,1", "1,10,-1", "nan,10,1", "0,10,1"):
            with self.assertRaises(ValueError):
                energy.integrate_csv("time,battery_voltage,battery_current\n0,10,1\n" + row)

    def test_holdout_baseline(self):
        r = {s: {"duration_s": 3600, "energy_wh": e} for s, e in zip((2, 4, 6, 8), (1, 2, 3, 5))}
        report = energy.evaluate(r)
        self.assertEqual(report["predicted_wh"], 2)
        self.assertEqual(report["absolute_error_wh"], 3)
