import unittest
from audit_reserve_lookahead import forecast, evaluate, observations


class LookaheadTests(unittest.TestCase):
    def test_linear(self):
        self.assertAlmostEqual(forecast([(0,3),(1,2),(2,1)],2),-1)

    def test_increase_is_not_credited(self):
        self.assertEqual(forecast([(0,1),(1,2),(2,3)],2),3)

    def test_invalid(self):
        for h in ([(0,1),(0,2),(2,3)],[(0,1),(1,float('nan')),(2,3)]):
            with self.assertRaises(ValueError): forecast(h,1)
        self.assertIsNone(forecast([(0,1),(.1,2),(.2,3)],1))

    def test_warning(self):
        rows=[(float(i),5.-i,'CONTINUE_MISSION' if i<5 else 'EMERGENCY_LAND') for i in range(6)]
        r=evaluate(rows)
        self.assertEqual(r['results'][0]['lead_to_recorded_emergency_s'],1)
        self.assertEqual(r['results'][0]['mae_wh']['trailing_slope'],0)

    def test_no_future_input(self):
        data=[dict(topic='state',receipt_s=0.,source='px4_sitl',armed=True,x=10.,y=0.),dict(topic='battery',receipt_s=0.,source='px4_battery_status',soc=.5),dict(topic='wind',receipt_s=0.,north_mps=0.,east_mps=0.),dict(topic='decision',receipt_s=.1,action='EMERGENCY_LAND')]
        self.assertEqual(observations(data),observations(data+[dict(topic='battery',receipt_s=.2,source='px4_battery_status',soc=1.)]))
        with self.assertRaises(ValueError): observations([*data[:-1],dict(topic='decision',receipt_s=1.,action='EMERGENCY_LAND')])


if __name__=='__main__': unittest.main()
