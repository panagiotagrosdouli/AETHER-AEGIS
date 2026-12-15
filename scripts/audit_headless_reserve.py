"""Offline receipt-time reserve audit of pinned headless SITL recording.
Not a controller or a probability-of-safe-return estimator.
"""
import argparse
import bisect
import hashlib
import json
import math
from pathlib import Path
import zipfile

ARCHIVE_SHA256 = '894befceb127c2525224880760f6195a73a0410348246c92a8184268f06a4ca8'
# Fixed high_risk.yaml values in archived scenario and pinned upstream revision.
CAPACITY_WH, RESERVE_SOC, MIN_RESERVE_WH = 12.0, 0.20, 0.5
BASE_WH_PER_M, SAFETY_FACTOR = 0.020, 1.15


def margin(distance, soc):
    if not math.isfinite(distance) or distance < 0 or not math.isfinite(soc) or not 0 <= soc <= 1:
        raise ValueError('Invalid distance or SoC')
    return CAPACITY_WH * max(0.0, soc - RESERVE_SOC) - BASE_WH_PER_M * SAFETY_FACTOR * distance - MIN_RESERVE_WH


def audit(records):
    topics = {k: [] for k in ('state', 'battery', 'wind', 'decision')}
    for r in records:
        if r['topic'] in topics:
            stream = topics[r['topic']]
            t = r['receipt_s']
            if not math.isfinite(t) or t < 0 or (stream and t < stream[-1]['receipt_s']):
                raise ValueError('Invalid receipt time')
            stream.append(r)
    stamps = {k: [r['receipt_s'] for r in v] for k,v in topics.items()}
    def previous(k,t):
        i = bisect.bisect_right(stamps[k],t)-1
        return topics[k][i] if i >= 0 else None
    eligible = []
    for d in topics['decision']:
        t = d['receipt_s']
        s,b,w = (previous(k,t) for k in ('state','battery','wind'))
        if not s or s.get('source') != 'px4_sitl' or s.get('armed') is not True:
            continue
        if not b or not w or b.get('source') != 'px4_battery_status':
            raise ValueError('Missing actual battery/wind input at armed decision')
        ages = [t-r['receipt_s'] for r in (s,b,w)]
        if any(a > limit for a,limit in zip(ages,(0.5,3.0,3.0))):
            raise ValueError('Stale evidence at armed decision')
        if w['north_mps'] != 0 or w['east_mps'] != 0:
            raise ValueError('Audit only supports zero nominal wind scenario')
        distance = math.hypot(s['x'],s['y'])
        eligible.append(dict(receipt_s=t,action=d['action'],distance_m=distance,soc=b['soc'],nominal_margin_wh=margin(distance,b['soc']),state_age_s=ages[0],battery_age_s=ages[1],wind_age_s=ages[2],recorded_probability=d['probability_safe_return']))
    if not eligible:
        raise ValueError('No eligible armed decisions')
    emergency = next((r for r in eligible if r['action']=='EMERGENCY_LAND'),None)
    if emergency is None:
        raise ValueError('No recorded emergency landing')
    prior = [r for r in eligible if r['receipt_s'] < emergency['receipt_s'] and r['action']=='CONTINUE_MISSION']
    return dict(armed_decisions=len(eligible),first_emergency=emergency,last_continue=prior[-1] if prior else None,first_continue_below_nominal_reserve=next((r for r in prior if r['nominal_margin_wh']<0),None),continue_below_nominal_reserve_count=sum(r['nominal_margin_wh']<0 for r in prior),scope='Post-hoc receipt-time association, nominal zero-wind model margin only; not exact planner inputs, calibrated energy, probabilistic safety, or a proposed control action.')


def run(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != ARCHIVE_SHA256:
        raise ValueError('Archive differs from pinned headless evidence')
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.endswith('/telemetry.jsonl')]
        if len(names)!=1:
            raise ValueError('Expected exactly one telemetry log')
        raw=z.read(names[0])
    return dict(run_id=49512604192,archive_sha256=digest,telemetry_sha256=hashlib.sha256(raw).hexdigest(),**audit(json.loads(l) for l in raw.splitlines()))


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    print(json.dumps(run(p.parse_args().archive),indent=2,allow_nan=False))
