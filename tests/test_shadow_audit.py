import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('shadow_audit',Path(__file__).resolve().parents[1]/'scripts/audit_shadow.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def fixture():
    return dict(sequence=1,mode='simulation_shadow_only',status='path_found',
                map_stamp_ns=1,plan_stamp_ns=2,clock_ns=3,path_points=4,
                frame='map',length_m=1.)


class ShadowTests(unittest.TestCase):
    def test_complete(self):
        self.assertTrue(module.check([fixture()],{'passed':True})['passed'])

    def test_failed_mission(self):
        self.assertFalse(module.check([fixture()],{'passed':False})['passed'])

    def test_future_map(self):
        row=fixture()
        row['map_stamp_ns']=3
        self.assertFalse(module.check([row],{'passed':True})['passed'])

    def test_no_path_and_stale(self):
        self.assertFalse(module.check([],{'passed':True})['passed'])
        row=fixture()
        row['clock_ns']=6_000_000_000
        self.assertFalse(module.check([row],{'passed':True})['passed'])

    def test_rejection_cannot_publish(self):
        row=fixture()
        row.update(sequence=2,status='invalid_plan_clock')
        self.assertFalse(module.check([fixture(),row],{'passed':True})['passed'])
