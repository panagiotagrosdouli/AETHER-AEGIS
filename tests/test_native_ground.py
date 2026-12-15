import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('audit_native_ground', Path(__file__).resolve().parents[1] / 'scripts/audit_native_ground.py')
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


def fixture():
    # Synthetic test fixture only, never native mission evidence.
    report = dict(passed=True, error=None, evidence='native_nav2_planner_controller_gazebo_lidar',
                  require_vio=True, odometry_source='vio', localization_source='slam_toolbox_vio',
                  amcl_seen=False, action_status=4, navigation_action='NavigateToPose', map_seen=True,
                  accepted_visual_updates=10, ground_truth_samples=30, nonzero_commands=10,
                  goal_error_m=.2, sampled_box_clearance_m=.1, planned_box_clearance_m=.1,
                  dynamic_obstacle=dict(association_fraction=.99, obstacle_y_span_m=2.1,
                                        obstacle_crossed_y_zero=True, min_sampled_clearance_m=.1))
    trajectory = dict(evidence='native_mcap_planar_navigation_odometry', unique_estimator_samples=100,
                      paired_associations=99, estimator_absolute={'rmse_m': .2},
                      paired_displacement={'ground_truth_path_m': 2.})
    topics = {name: {'type': kind, 'count': 10} for name, kind in audit_module.REQUIRED.items()}
    topics['/cmd_vel'] = {'count': 10}
    native = dict(clock_samples=10, clock_monotonic=True, clock_span_s=3,
                  map_samples=1, nontrivial_map=True, health_samples=10, max_visual_updates=10)
    status = {k: '0' for k in ('mission', 'trajectory', 'recovery', 'gui', 'video')}
    video = dict(poster_present=True, bytes=100, valid_video_stream=True)
    return [report, trajectory, topics, native, status, video, 'dynamic']


class EvidenceGateTests(unittest.TestCase):
    def test_complete_fixture(self):
        self.assertEqual(audit_module.audit(*fixture()), [])

    def test_failure_not_hidden(self):
        args = fixture()
        args[0]['passed'] = False
        args[0]['goal_error_m'] = .31
        args[0]['dynamic_obstacle']['min_sampled_clearance_m'] = -.1
        self.assertEqual(len(audit_module.audit(*args)), 3)

    def test_missing_sensor_and_map(self):
        args = fixture()
        del args[2]['/imu/data']
        args[3]['nontrivial_map'] = False
        self.assertEqual(len(audit_module.audit(*args)), 2)

    def test_reject_wheel_or_missing_reference(self):
        args = fixture()
        args[0]['odometry_source'] = 'wheel'
        args[1]['paired_associations'] = 40
        self.assertEqual(len(audit_module.audit(*args)), 2)

    def test_reject_no_gui_or_invalid_clock(self):
        args = fixture()
        args[4]['gui'] = '1'
        args[5]['poster_present'] = False
        args[3]['clock_monotonic'] = False
        self.assertEqual(len(audit_module.audit(*args)), 3)


if __name__ == '__main__':
    unittest.main()
