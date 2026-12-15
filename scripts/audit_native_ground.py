"""Audit actual native ground-robot evidence; no commands are published."""
import argparse
import json
from math import isfinite
from pathlib import Path

REQUIRED = {
    '/clock': 'rosgraph_msgs/msg/Clock',
    '/scan': 'sensor_msgs/msg/LaserScan',
    '/imu/data': 'sensor_msgs/msg/Imu',
    '/camera/left/image_raw': 'sensor_msgs/msg/Image',
    '/camera/right/image_raw': 'sensor_msgs/msg/Image',
    '/aegis/odom': 'nav_msgs/msg/Odometry',
    '/nav/odom': 'nav_msgs/msg/Odometry',
    '/ground_truth/odom': 'nav_msgs/msg/Odometry',
    '/map': 'nav_msgs/msg/OccupancyGrid',
    '/tf': 'tf2_msgs/msg/TFMessage',
    '/tf_static': 'tf2_msgs/msg/TFMessage',
    '/plan': 'nav_msgs/msg/Path',
    '/aegis/visual_health': 'std_msgs/msg/String',
}


def number(value):
    return type(value) in (float, int) and isfinite(value)


def at_least(value, lower):
    return number(value) and value >= lower


def audit(report, trajectory, topics, native, status, video, scenario):
    """Evidence gates, not a proof of physical safety or estimator calibration."""
    errors = []

    def require(condition, reason):
        if not condition:
            errors.append(reason)

    require(scenario in ('dynamic', 'recovery'), 'unknown scenario')
    require(report.get('passed') is True and report.get('error') is None, 'mission failed')
    require(report.get('evidence') == 'native_nav2_planner_controller_gazebo_lidar', 'wrong mission evidence')
    require(report.get('require_vio') is True and report.get('odometry_source') == 'vio'
            and report.get('localization_source') == 'slam_toolbox_vio'
            and report.get('amcl_seen') is False, 'VIO-only localization not established by report')
    require(report.get('action_status') == 4 and report.get('navigation_action') == 'NavigateToPose', 'Nav2 action failed')
    require(report.get('map_seen') is True and at_least(report.get('accepted_visual_updates'), 1), 'no map or accepted visual updates')
    require(at_least(report.get('ground_truth_samples'), 30) and at_least(report.get('nonzero_commands'), 1), 'missing motion evidence')
    goal = report.get('goal_error_m')
    require(number(goal) and 0 <= goal <= .30, 'goal error outside 0.30 m gate')
    for key in ('sampled_box_clearance_m', 'planned_box_clearance_m'):
        require(at_least(report.get(key), 0), 'negative or missing ' + key)
    if scenario == 'dynamic':
        dynamic = report.get('dynamic_obstacle') or {}
        require(at_least(dynamic.get('association_fraction'), .95)
                and at_least(dynamic.get('obstacle_y_span_m'), 2)
                and dynamic.get('obstacle_crossed_y_zero') is True
                and at_least(dynamic.get('min_sampled_clearance_m'), 0), 'dynamic obstacle evidence failed')
    require(trajectory.get('evidence') == 'native_mcap_planar_navigation_odometry', 'missing native trajectory evaluation')
    samples, paired = trajectory.get('unique_estimator_samples'), trajectory.get('paired_associations')
    require(at_least(samples, 10) and at_least(paired, .95 * samples if number(samples) else float('inf')),
            'insufficient matched odometry')
    require(at_least((trajectory.get('estimator_absolute') or {}).get('rmse_m'), 0), 'missing trajectory RMSE')
    require(at_least((trajectory.get('paired_displacement') or {}).get('ground_truth_path_m'), .5), 'no measured displacement')
    for name, kind in REQUIRED.items():
        meta = topics.get(name, {})
        require(meta.get('type') == kind and at_least(meta.get('count'), 1), 'missing or wrong-type topic ' + name)
    require(at_least(topics.get('/cmd_vel', {}).get('count'), 1), 'missing recorded command topic')
    require(at_least(native.get('clock_samples'), 2) and native.get('clock_monotonic') is True
            and at_least(native.get('clock_span_s'), 1), 'invalid simulated clock')
    require(at_least(native.get('map_samples'), 1) and native.get('nontrivial_map') is True, 'no nontrivial recorded map')
    require(at_least(native.get('health_samples'), 1) and at_least(native.get('max_visual_updates'), 1), 'no recorded visual updates')
    require(all(status.get(k) == '0' for k in ('mission', 'trajectory', 'recovery', 'gui', 'video')), 'upstream desktop gates failed')
    require(video.get('poster_present') is True and at_least(video.get('bytes'), 1)
            and video.get('valid_video_stream') is True, 'missing native desktop capture')
    return errors


def inspect_bag(run):
    """Read recorded native messages, rather than trusting a screenshot."""
    import yaml
    import rosbag2_py
    from rclpy.serialization import deserialize_message
    from rosidl_runtime_py.utilities import get_message

    info = yaml.safe_load((run / 'bag' / 'metadata.yaml').read_text())['rosbag2_bagfile_information']
    if info['storage_identifier'] != 'mcap':
        raise ValueError('Expected MCAP storage')
    for name in info['relative_file_paths']:
        path = (run / 'bag' / name).resolve()
        if not path.is_relative_to((run / 'bag').resolve()) or not path.is_file() or path.stat().st_size == 0:
            raise ValueError('Missing or invalid bag file')
    topics = {row['topic_metadata']['name']: {'type': row['topic_metadata']['type'], 'count': row['message_count']}
              for row in info['topics_with_message_count']}
    selected = {'/clock', '/map', '/aegis/visual_health'}
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=str(run / 'bag'), storage_id='mcap'),
                rosbag2_py.ConverterOptions('cdr', 'cdr'))
    types = {x.name: get_message(x.type) for x in reader.get_all_topics_and_types() if x.name in selected}
    if set(types) != selected:
        raise ValueError('Missing selected bag topics')
    reader.set_filter(rosbag2_py.StorageFilter(topics=sorted(selected)))
    clocks = []
    map_samples = health_samples = max_updates = 0
    nontrivial = False
    while reader.has_next():
        topic, raw, _ = reader.read_next()
        msg = deserialize_message(raw, types[topic])
        if topic == '/clock':
            clocks.append(msg.clock.sec * 10**9 + msg.clock.nanosec)
        elif topic == '/map':
            map_samples += 1
            data = msg.data
            if len(data) != msg.info.width * msg.info.height:
                raise ValueError('Invalid occupancy grid dimensions')
            nontrivial |= (sum(x == 0 for x in data) > 100 and sum(x >= 65 for x in data) > 10)
        else:
            sample = json.loads(msg.data)
            score, updates, stamp = sample['risk'], sample['accepted_updates'], sample['clock_ns']
            if not number(score) or not 0 <= score <= 1 or type(updates) is not int or updates < 0 or type(stamp) is not int or stamp < 0:
                raise ValueError('Malformed visual-health record')
            health_samples += 1
            max_updates = max(max_updates, updates)
    native = {'clock_samples': len(clocks), 'clock_monotonic': all(a <= b for a, b in zip(clocks, clocks[1:])),
              'clock_span_s': (clocks[-1] - clocks[0]) / 1e9 if clocks else 0,
              'map_samples': map_samples, 'nontrivial_map': nontrivial,
              'health_samples': health_samples, 'max_visual_updates': max_updates}
    return topics, native


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('desktop', type=Path)
    parser.add_argument('scenario', choices=('dynamic', 'recovery'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    summary = {'scope': 'native ground-robot evidence gate; not UAV integration or safety certification', 'scenario': args.scenario}
    try:
        report = json.loads((args.run / 'report.json').read_text())
        trajectory = json.loads((args.run / 'trajectory_report.json').read_text())
        topics, native = inspect_bag(args.run)
        status = dict(line.split('=', 1) for line in (args.desktop / 'status.txt').read_text().splitlines())
        video = json.loads((args.desktop / 'video_metadata.json').read_text())
        video_check = {'poster_present': (args.desktop / 'mission_poster.png').stat().st_size > 0,
                       'bytes': (args.desktop / 'mission.mp4').stat().st_size,
                       'valid_video_stream': any(s.get('codec_type') == 'video' and int(s.get('width', 0)) > 0
                                                 and int(s.get('height', 0)) > 0 for s in video.get('streams', []))}
        errors = audit(report, trajectory, topics, native, status, video_check, args.scenario)
        if args.scenario == 'recovery' and json.loads((args.run / 'dropout_report.json').read_text()).get('passed') is not True:
            errors.append('dropout recovery evaluator failed')
        summary.update({'errors': errors, 'topics': topics, 'native': native, 'mission': report,
                        'trajectory': trajectory, 'desktop_status': status, 'video': video_check})
    except Exception as exc:
        summary['errors'] = [f'{type(exc).__name__}: {exc}']
    summary['passed'] = not summary['errors']
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
    print(json.dumps(summary, indent=2, allow_nan=False))
    return 0 if summary['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
