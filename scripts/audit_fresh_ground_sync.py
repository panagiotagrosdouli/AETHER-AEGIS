"""Independent synchronization gate for a newly recorded native dynamic mission.
Runs on original bag bytes; does not launch a robot or alter a controller.
"""
import argparse
import hashlib
import json
from pathlib import Path

from audit_ground_sync import extract, summarize, SELECTED


def gate(report, audit):
    errors = []
    if audit.get('passed') is not True or audit.get('scenario') != 'dynamic':
        errors.append('Original dynamic mission gate not passed')
    if report['clock_count'] < 2 or report['clock_backwards_in_log_order'] or report['clock_span_s'] <= 0:
        errors.append('Invalid simulator clock')
    if report['stereo_exact_pairs'] < 100:
        errors.append('Fewer than 100 exact stereo pairs')
    if report['unpaired_left'] or report['unpaired_right']:
        errors.append('Unpaired stereo timestamps')
    for k in SELECTED:
        s=report['streams'][k]
        if s['duplicates'] or s['backwards_in_log_order'] or len(s['frames'])!=1:
            errors.append('Duplicate/backwards/mixed-frame stream: '+k)
    if report['imu_between_stereo_pairs']['empty'] or report['nearest_imu']['max_ms'] > 10:
        errors.append('IMU coverage missing or nearest timestamp more than 10 ms away')
    return errors


def run(bag, audit_path):
    audit=json.loads(Path(audit_path).read_text())
    raw=Path(bag).read_bytes()
    counts,streams,clocks,chunks,crc=extract(raw)
    if dict(counts)!={k:v['count'] for k,v in audit['topics'].items()}:
        raise ValueError('Recorded topic counts differ from independent native audit')
    clocks.sort(); sim=[v for _,v in clocks]
    r=dict(scope='Fresh native ground MCAP independent header gate; no physical synchronization or calibration claim.',mcap_sha256=hashlib.sha256(raw).hexdigest(),messages=sum(counts.values()),clock_count=len(sim),clock_backwards_in_log_order=sum(b<a for a,b in zip(sim,sim[1:])),clock_span_s=(max(sim)-min(sim))/1e9 if sim else 0,**summarize(streams))
    r['errors']=gate(r,audit);r['passed']=not r['errors'];return r


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('bag',type=Path);p.add_argument('native_audit',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    try: r=run(a.bag,a.native_audit)
    except (ValueError, KeyError, OSError) as exc: r={'passed':False,'errors':[str(exc)]}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
    print(json.dumps(r,indent=2,allow_nan=False));raise SystemExit(0 if r['passed'] else 1)
