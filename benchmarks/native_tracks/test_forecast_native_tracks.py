import unittest
from forecast_native_tracks import parse_track, predict, evaluate, summarize


class ForecastTests(unittest.TestCase):
    def test_constant_velocity(self):
        rows=[(i*100_000_000,i*.1,0.) for i in range(100)]
        report=summarize(evaluate(rows))
        for horizon,group in report.items():
            self.assertAlmostEqual(group['methods']['stationary']['mean_endpoint_error_m'],float(horizon))
            self.assertAlmostEqual(group['methods']['constant_velocity']['mean_endpoint_error_m'],0.)

    def test_future_invariance(self):
        rows=[(i*100_000_000,i*.1,0.) for i in range(40)]
        times=[r[0] for r in rows]
        altered=[r if i<=10 else (r[0],99.,99.) for i,r in enumerate(rows)]
        self.assertEqual(predict(rows,times,10,500_000_000),predict(altered,times,10,500_000_000))

    def test_invalid_track(self):
        for raw in (b'timestamp_ns,x,y\n0,0,0\n0,1,1',b'timestamp_ns,x,y\n0,nan,0\n1,0,0',b'timestamp_ns,x,y\n0,0,0'):
            with self.assertRaises(ValueError):
                parse_track(raw)

    def test_short_track(self):
        with self.assertRaises(ValueError):
            evaluate([(0,0.,0.),(1,1.,1.)])
