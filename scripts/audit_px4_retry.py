"""Read-only targeted ULog/ROS evidence audit for the native aerial retry.
Format: https://docs.px4.io/main/en/dev_log/ulog_file_format
Supports flat selected message definitions, no appended sections; fails closed.
"""
import argparse
import collections
import hashlib
import json
import math
import re
import struct
import zipfile
from pathlib import Path
from statistics import median

TYPES = dict(uint8_t='B', int8_t='b', uint16_t='H', int16_t='h', uint32_t='I', int32_t='i', uint64_t='Q', int64_t='q', float='f', double='d', bool='?', char='c')
TARGET = {'battery_status': ('timestamp','connected','current_a','voltage_v','faults'), 'vehicle_local_position': ('timestamp','z'), 'vehicle_status': ('timestamp','arming_state','nav_state'), 'vehicle_land_detected': ('timestamp','landed')}

def layout(definition, fields):
    offset = 0
    out = {}
    required_size = 0
    for entry in definition.strip(';').split(';'):
        kind, name = entry.split()
        match = re.fullmatch(r'(\w+)(?:\[(\d+)\])?', kind)
        if not match or match[1] not in TYPES:
            raise ValueError(f'Unsupported field {entry}')
        code = TYPES[match[1]]
        count = int(match[2] or 1)
        if name in fields:
            if count != 1: raise ValueError('Selected field is not scalar')
            out[name] = (offset, code)
        offset += struct.calcsize('<'+code)*count
        if not name.startswith('_padding'): required_size = offset
    if set(out) != set(fields): raise ValueError('Missing field')
    return out, required_size

def parse_ulog(raw):
    if len(raw)<16 or raw[:8] != b'ULog\x01\x12\x35\x01': raise ValueError('Unsupported ULog header')
    formats, subs, rows = {}, {}, collections.defaultdict(list)
    pos = 16
    while pos < len(raw):
        if pos+3 > len(raw): raise ValueError('Truncated header')
        size, kind = struct.unpack_from('<HB', raw, pos)
        end = pos+3+size
        if end > len(raw): raise ValueError('Truncated message')
        data = raw[pos+3:end]; pos = end
        if kind == ord('B'):
            if len(data)<40 or any(data[8:]): raise ValueError('Unsupported incompatibility flags or appended data')
        elif kind == ord('F'):
            name, fmt = data.decode('ascii').split(':',1); formats[name] = fmt
        elif kind == ord('A'):
            instance, mid = struct.unpack_from('<BH',data)
            name = data[3:].decode('ascii')
            subs[mid] = (name,instance,layout(formats[name],TARGET[name]) if name in TARGET else None)
        elif kind == ord('R'):
            subs.pop(struct.unpack_from('<H',data)[0],None)
        elif kind == ord('D'):
            mid = struct.unpack_from('<H',data)[0]
            if mid not in subs: raise ValueError('Unknown subscription')
            name,instance,selected = subs[mid]
            if selected is None: continue
            fields,minimum = selected
            if len(data)-2 < minimum: raise ValueError('Truncated selected message')
            record = {k:struct.unpack_from('<'+code,data,2+off)[0] for k,(off,code) in fields.items()}
            key = (name,instance)
            if rows[key] and record['timestamp'] < rows[key][-1]['timestamp']: raise ValueError('Nonmonotonic ULog timestamp')
            rows[key].append(record)
    return rows

def cadence(t):
    gaps = [b-a for a,b in zip(t,t[1:])]
    if not gaps or min(gaps)<0: raise ValueError('Insufficient/nonmonotonic timestamps')
    return dict(count=len(t),first_s=t[0],last_s=t[-1],median_gap_s=median(gaps),max_gap_s=max(gaps))

def run(path):
    with zipfile.ZipFile(path) as z:
        def unique(suffix):
            names=[n for n in z.namelist() if n.endswith(suffix)]
            if len(names)!=1: raise ValueError(f'Expected unique {suffix}')
            return z.read(names[0])
        raw=unique('.ulg'); telemetry=unique('/telemetry.jsonl'); audit=json.loads(unique('/native-aerial/audit.json'))
    u=parse_ulog(raw); grouped=collections.defaultdict(list)
    for line in telemetry.splitlines():
        r=json.loads(line); grouped[r['topic']].append(r)
    battery=u[('battery_status',0)]; ros=grouped['px4_battery_raw']; abort=next(r for r in grouped['decision'] if r['action']=='ABORT_MISSION'); state=grouped['state']
    landed=u[('vehicle_land_detected',0)]; local=u[('vehicle_local_position',0)]
    return dict(scope='Recorded native simulation failure; PX4 boot clock and ROS monotonic receipt clock are not directly subtracted.', archive_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),ulog_sha256=hashlib.sha256(raw).hexdigest(),telemetry_sha256=hashlib.sha256(telemetry).hexdigest(),ulog_battery=cadence([r['timestamp']/1e6 for r in battery]),ulog_battery_connected_count=sum(r['connected'] for r in battery),ulog_battery_negative_current_count=sum(r['current_a']<0 for r in battery),ulog_battery_faults_nonzero=sum(r['faults']!=0 for r in battery),ulog_local_position_count=len(local),ulog_min_ned_z_m=min(r['z'] for r in local if math.isfinite(r['z'])),ulog_landed_false_count=sum(not r['landed'] for r in landed),ros_raw_battery=cadence([r['receipt_s'] for r in ros]),ros_state=cadence([r['receipt_s'] for r in state]),abort_receipt_s=abort['receipt_s'],battery_age_at_abort_s=abort['receipt_s']-ros[-1]['receipt_s'],abort_reason=abort['reason'],audit=audit,limitations=['Selected flat ULog messages only; not a general ULog decoder.', 'Clock domains differ; no one-to-one transport latency inference.', 'Message loss location and root cause require DDS/clock instrumentation; ULog counts alone do not prove transport loss.', 'No change to safety gates or control.'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);a=p.parse_args();print(json.dumps(run(a.archive),indent=2,allow_nan=False))
