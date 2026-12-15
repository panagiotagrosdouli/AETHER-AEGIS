"""Read-only PX4 v1.17 ULog battery source diagnostics, not a flight controller."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import zipfile

from audit_px4_retry import parse_ulog

PX4_REVISION = 'd6f12ad1c4f70ad3230afd7d86e971421e02fef4'


def summarize(rows):
    spans = {}
    for (name, instance), values in sorted(rows.items()):
        if not values:
            continue
        timestamps = [r['timestamp'] for r in values]
        if any(b < a for a, b in zip(timestamps, timestamps[1:])):
            raise ValueError('Nonmonotonic ULog timestamps')
        spans[f'{name}:{instance}'] = dict(count=len(values), first_s=timestamps[0]/1e6,
                                           last_s=timestamps[-1]/1e6)
    battery = rows.get(('battery_status', 0), [])
    if not battery:
        raise ValueError('No battery instance zero')
    voltage = [r['voltage_v'] for r in battery if math.isfinite(r['voltage_v']) and r['voltage_v'] > 0]
    current = [r['current_a'] for r in battery]
    sentinel = sum(a == -1.0 for a in current)
    invalid = sum(not math.isfinite(a) or a < 0 for a in current)
    last_battery = spans['battery_status:0']['last_s']
    later = {k: v['last_s']-last_battery for k,v in spans.items()
             if k != 'battery_status:0' and v['last_s'] > last_battery}
    return dict(topic_spans=spans, battery_invalid_minus_one_count=sentinel,
                battery_invalid_current_count=invalid,
                battery_valid_current_count=len(current)-invalid,
                voltage_valid_count=len(voltage), voltage_range_v=[min(voltage), max(voltage)] if voltage else None,
                other_topics_recorded_after_last_battery_s=later,
                measured_energy_available=False if invalid or len(voltage) != len(battery) else None)


def run(path):
    with zipfile.ZipFile(path) as archive:
        names = [name for name in archive.namelist() if name.endswith('.ulg')]
        if len(names) != 1:
            raise ValueError('Expected exactly one ULog')
        raw = archive.read(names[0])
    return dict(scope='Recorded SITL diagnostic, no physical battery measurement',
                px4_revision=PX4_REVISION, ulog_sha256=hashlib.sha256(raw).hexdigest(),
                source_reference=f'https://github.com/PX4/PX4-Autopilot/blob/{PX4_REVISION}/msg/versioned/BatteryStatus.msg',
                simulator_reference=f'https://github.com/PX4/PX4-Autopilot/blob/{PX4_REVISION}/src/modules/simulation/battery_simulator/BatterySimulator.cpp',
                **summarize(parse_ulog(raw)),
                limitations=['The -1 A sentinel denotes unavailable current, not measured charging or discharge.',
                             'A missing ULog record does not prove a missing uORB publication; logger selection and loss remain possible.',
                             'No cross-clock latency inference; no modification to PX4, DDS or safety thresholds.'])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    a = p.parse_args()
    print(json.dumps(run(a.archive), indent=2, allow_nan=False))
