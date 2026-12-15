import unittest
from audit_shadow_failures import inspect_inputs, replay


def inputs(t=0.,soc=.9):
    return [dict(topic='state',receipt_s=t,source='px4_sitl',armed=True,x=10.,y=0.),dict(topic='battery',receipt_s=t,source='px4_battery_status',soc=soc),dict(topic='wind',receipt_s=t,north_mps=0.,east_mps=0.)]


def decision(t,action='CONTINUE_MISSION'):
    return dict(topic='decision',receipt_s=t,action=action)


class ShadowTests(unittest.TestCase):
    def test_expired_battery(self):
        rows=inputs()+[decision(.1), *[r for r in inputs(3.1) if r['topic']!='battery'],decision(3.1,'ABORT_MISSION')]
        result=replay(rows)
        self.assertEqual(result['terminal']['shadow_status'],'STALE_BATTERY')
        self.assertIsNone(result['terminal']['predicted_margin_wh'])

    def test_energy_boundary(self):
        r=replay(inputs(soc=.2)+[decision(.1,'EMERGENCY_LAND')])
        self.assertEqual(r['terminal']['shadow_status'],'RESERVE_EXHAUSTED')

    def test_causal(self):
        rows=inputs()+[decision(.1,'ABORT_MISSION')]
        self.assertEqual(replay(rows),replay(rows+inputs(.2,soc=.2)))

    def test_invalid_source_and_wind(self):
        d={r['topic']:r for r in inputs()}
        d['battery']['source']='mock'
        self.assertEqual(inspect_inputs(d,.1)[0],'INVALID_SOURCE')
        d['battery']['source']='px4_battery_status';d['wind']['east_mps']=1.
        self.assertEqual(inspect_inputs(d,.1)[0],'UNSUPPORTED_WIND')

    def test_invalid_soc(self):
        d={r['topic']:r for r in inputs(soc=float('nan'))}
        self.assertEqual(inspect_inputs(d,.1)[0],'INVALID_MEASUREMENT')

    def test_nonmonotonic(self):
        with self.assertRaises(ValueError): replay(inputs(1.)+[decision(.1)])

    def test_missing(self):
        self.assertEqual(inspect_inputs({},.1)[0],'MISSING_STATE')

if __name__=='__main__': unittest.main()
