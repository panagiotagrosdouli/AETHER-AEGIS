import unittest
from audit_headless_reserve import audit, margin


def fixture():
    return [dict(topic='state',receipt_s=0.9,source='px4_sitl',armed=True,x=200.,y=0.),
            dict(topic='battery',receipt_s=0.8,source='px4_battery_status',soc=0.6),
            dict(topic='wind',receipt_s=0.7,north_mps=0.,east_mps=0.),
            dict(topic='decision',receipt_s=1.,action='CONTINUE_MISSION',probability_safe_return=1.),
            dict(topic='decision',receipt_s=1.1,action='EMERGENCY_LAND',probability_safe_return=0.),
            dict(topic='battery',receipt_s=1.2,source='px4_battery_status',soc=1.)]


class ReserveAuditTests(unittest.TestCase):
    def test_margin(self):
        self.assertAlmostEqual(margin(200.,0.6),-0.3)
        for d,s in [(-1,.5),(1,1.1),(float('nan'),.5),(1,float('nan'))]:
            with self.assertRaises(ValueError): margin(d,s)

    def test_causal_receipt_association(self):
        r=audit(fixture())
        self.assertEqual(r['continue_below_nominal_reserve_count'],1)
        self.assertEqual(r['first_emergency']['soc'],0.6)
        self.assertEqual(r['armed_decisions'],2)

    def test_stale_input(self):
        rows=fixture(); rows[0]['receipt_s']=0.
        with self.assertRaises(ValueError): audit(rows)

    def test_out_of_order(self):
        rows=fixture();rows[-1]['receipt_s']=0.2
        with self.assertRaises(ValueError): audit(rows)

    def test_nonzero_wind(self):
        rows=fixture();rows[2]['north_mps']=1.
        with self.assertRaises(ValueError): audit(rows)


if __name__=='__main__': unittest.main()
