"""Audit PX4 native RTL and concurrent RGB-D SLAM from recorded simulation only."""
import argparse
from bisect import bisect_left
import json
from math import hypot, isfinite
from pathlib import Path


class OrderedReturn:
    def __init__(self):
        self.outbound = self.direct = self.rtl = self.home = False
        self.airborne_ns = []
        self._armed = False
        self._aborted = False
        self._last_mode_rtl = None
        self._last_ns = None

    def _time(self, time_ns):
        if type(time_ns) is not int or time_ns < 0:
            raise ValueError('Invalid receipt timestamp')
        if self._last_ns is not None and time_ns < self._last_ns:
            raise ValueError('Nonmonotonic mission receipt timestamps')
        self._last_ns = time_ns

    def state(self, time_ns, x, y, z, armed, source):
        self._time(time_ns)
        if source != 'px4_sitl' or type(armed) is not bool or not all(isfinite(v) for v in (x, y, z)):
            return
        if self.home:
            return
        distance = hypot(x, y)
        if armed and not self._armed:
            self._aborted = False
            self.outbound = self.direct = self.rtl = False
            self.airborne_ns.clear()
        if armed and not self._aborted and z >= 2:
            self.airborne_ns.append(time_ns)
            if distance >= 10:
                self.outbound = True
        if self._armed and not armed:
            if self.rtl and distance <= 5 and abs(z) <= 1.5:
                self.home = True
            else:
                self.outbound = self.direct = self.rtl = False
                self.airborne_ns.clear()
        self._armed = armed

    def decision(self, action, time_ns):
        self._time(time_ns)
        if self.home or not self._armed or self._aborted:
            return
        if action in ('ABORT_MISSION', 'EMERGENCY_LAND'):
            self._aborted = True
            self.outbound = self.direct = self.rtl = False
            self.airborne_ns.clear()
        elif self.outbound and action == 'RETURN_HOME_DIRECT':
            self.direct = True

    def mode(self, is_rtl, time_ns):
        self._time(time_ns)
        if self.home:
            return
        # A repeated pre-existing RTL state cannot establish a post-decision transition.
        if self._armed and self.direct and is_rtl and self._last_mode_rtl is False:
            self.rtl = True
        self._last_mode_rtl = is_rtl


def associated_count(samples, reference, tolerance_ns=500_000_000):
    """Unique bag receipt-time associations, not sensor-clock synchronization."""
    reference = sorted(set(reference))
    count = 0
    for t in set(samples):
        i = bisect_left(reference, t)
        if any(abs(reference[j] - t) <= tolerance_ns for j in (i - 1, i) if 0 <= j < len(reference)):
            count += 1
    return count


def gate(progress, odom_times, cloud_times, probe, status, capture, video_present, native_logs):
    errors = []
    if not progress.home:
        errors.append('ordered outbound/direct return/native RTL/home disarm not recorded')
    if associated_count(odom_times, progress.airborne_ns) < 5:
        errors.append('insufficient airborne SLAM odometry receipt-time matches')
    if associated_count(cloud_times, progress.airborne_ns) < 1:
        errors.append('no airborne nonempty SLAM cloud receipt-time match')
    points = probe.get('max_cloud_points', 0)
    if probe.get('passed') is not True or type(points) is not int or points < 100:
        errors.append('upstream RGB-D perception gate failed')
    if status.get('flight') != '0' or status.get('perception') != '0':
        errors.append('upstream concurrent mission failed')
    if capture.get('experiment_exit') != '0' or capture.get('capture_early') != '0' or int(capture.get('both_windows_seconds', 0)) < 5 or not video_present:
        errors.append('native desktop video gate failed')
    if not native_logs:
        errors.append('native PX4 ULog absent')
    return errors


def valid_ulog(path):
    with path.open('rb') as stream:
        header = stream.read(16)
        return len(header) == 16 and header[:8] == b'ULog\x01\x12\x35\x01' and bool(stream.read(1))


def inspect_bag(path):
    import yaml
    import rosbag2_py
    from rclpy.serialization import deserialize_message
    from rosidl_runtime_py.utilities import get_message
    from px4_msgs.msg import VehicleStatus

    metadata = yaml.safe_load((path / 'metadata.yaml').read_text())['rosbag2_bagfile_information']
    selected = {'/uav/state', '/uav/mission_supervisor/decision', '/fmu/out/vehicle_status_v1',
                '/uav/slam/odom', '/uav/slam/cloud_map', '/clock'}
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=str(path), storage_id=metadata['storage_identifier']),
                rosbag2_py.ConverterOptions('cdr', 'cdr'))
    types = {x.name: get_message(x.type) for x in reader.get_all_topics_and_types() if x.name in selected}
    if set(types) != selected:
        raise ValueError('Missing actual flight, SLAM or clock topics')
    reader.set_filter(rosbag2_py.StorageFilter(topics=sorted(selected)))
    progress = OrderedReturn()
    odom, cloud, clocks = [], [], []
    while reader.has_next():
        topic, raw, receipt_ns = reader.read_next()
        msg = deserialize_message(raw, types[topic])
        if topic == '/uav/state':
            progress.state(receipt_ns, msg.x, msg.y, msg.z, msg.armed, msg.source)
        elif topic == '/uav/mission_supervisor/decision':
            progress.decision(msg.action, receipt_ns)
        elif topic == '/fmu/out/vehicle_status_v1':
            progress.mode(msg.nav_state == VehicleStatus.NAVIGATION_STATE_AUTO_RTL, receipt_ns)
        elif topic == '/uav/slam/odom':
            p = msg.pose.pose.position
            if all(isfinite(v) for v in (p.x, p.y, p.z)):
                odom.append(receipt_ns)
        elif topic == '/uav/slam/cloud_map':
            if msg.width * msg.height >= 100 and msg.data:
                cloud.append(receipt_ns)
        else:
            clocks.append(msg.clock.sec * 10**9 + msg.clock.nanosec)
    if len(clocks) < 2 or clocks[-1] <= clocks[0] or any(a > b for a, b in zip(clocks, clocks[1:])):
        raise ValueError('Invalid recorded simulator clock')
    return progress, odom, cloud


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = {'scope': 'native PX4 RTL and concurrent RGB-D SLAM smoke; not SLAM-guided flight or absolute accuracy'}
    try:
        root = args.run
        p, odom, cloud = inspect_bag(root / 'evidence/bag')
        probe = json.loads((root / 'evidence/perception.json').read_text())
        status = dict(line.split('=', 1) for line in (root / 'evidence/status.txt').read_text().splitlines())
        capture = dict(line.split('=', 1) for line in (root / 'capture-status.txt').read_text().splitlines())
        video = (root / 'candidate.mp4').is_file() and (root / 'candidate.mp4').stat().st_size > 0
        logs = [x for x in (root / 'native-px4').rglob('*.ulg') if valid_ulog(x)]
        out.update({'errors': gate(p, odom, cloud, probe, status, capture, video, logs),
                    'ordered_home_disarm': p.home, 'airborne_state_samples': len(p.airborne_ns),
                    'airborne_odom_matches': associated_count(odom, p.airborne_ns),
                    'airborne_cloud_matches': associated_count(cloud, p.airborne_ns),
                    'ulog_count': len(logs), 'perception': probe})
    except Exception as exc:
        out['errors'] = [f'{type(exc).__name__}: {exc}']
    out['passed'] = not out['errors']
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, allow_nan=False) + '\n')
    print(json.dumps(out, indent=2, allow_nan=False))
    return 0 if out['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
