"""Causal shadow reserve forecasting on a pinned failed native SITL trace.
No flight commands, no calibrated risk or controller validation.
"""
import argparse
import bisect
import hashlib
import json
import math
from pathlib import Path
import zipfile

from audit_headless_reserve import ARCHIVE_SHA256, margin

HORIZONS = (1.0, 2.0, 5.0)
HISTORY_S = 2.0


def observations(records):
    latest = {}
    result = []
    last = -math.inf
    for r in records:
        t = r['receipt_s']
        if not math.isfinite(t) or t < last:
            raise ValueError('Nonmonotonic receipt time')
        last = t
        k = r['topic']
        if k in ('state', 'battery', 'wind'):
            latest[k] = r
        if k != 'decision':
            continue
        s, b, w = (latest.get(k) for k in ('state', 'battery', 'wind'))
        if not s or s.get('source') != 'px4_sitl' or s.get('armed') is not True:
            continue
        if not b or not w or b.get('source') != 'px4_battery_status':
            raise ValueError('Missing source')
        if any(t-x['receipt_s'] > limit for x, limit in zip((s,b,w),(.5,3.,3.))):
            raise ValueError('Stale input')
        if w['north_mps'] != 0 or w['east_mps'] != 0:
            raise ValueError('Zero nominal wind only')
        result.append((t, margin(math.hypot(s['x'],s['y']),b['soc']), r['action']))
        if r['action'] != 'CONTINUE_MISSION':
            break
    return result


def forecast(history, horizon):
    """Linear regression over trailing 2 s; do not extrapolate increasing margin."""
    if not math.isfinite(horizon) or horizon <= 0 or len(history)<3:
        raise ValueError('Insufficient history or invalid horizon')
    if any(not all(map(math.isfinite,p)) for p in history) or any(b[0]<=a[0] for a,b in zip(history,history[1:])):
        raise ValueError('Invalid history')
    now, current = history[-1]
    recent = [(t-now,m) for t,m in history if t>=now-HISTORY_S]
    if len(recent)<3 or recent[-1][0]-recent[0][0]<1.0:
        return None
    mt=sum(t for t,m in recent)/len(recent); mm=sum(m for t,m in recent)/len(recent)
    slope=sum((t-mt)*(m-mm) for t,m in recent)/sum((t-mt)**2 for t,m in recent)
    return current + min(0.,slope)*horizon


def evaluate(rows):
    if not rows or rows[-1][2]!='EMERGENCY_LAND':
        raise ValueError('Expected first emergency boundary')
    times=[t for t,m,a in rows]
    if any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError('Nonmonotonic decisions')
    results=[]
    for h in HORIZONS:
        errors={'persistence':[],'trailing_slope':[]}; first=None; first_pred=None
        for i,(t,m,a) in enumerate(rows[:-1]):
            if a!='CONTINUE_MISSION': raise ValueError('Unexpected prior action')
            if i<2: continue
            pred=forecast([(x,y) for x,y,_ in rows[:i+1]],h)
            if pred is None: continue
            if pred<=0 and first is None:
                first=t; first_pred=pred
            j=bisect.bisect_left(times,t+h)
            if j>=len(rows) or times[j]-(t+h)>.1: continue
            # Only evaluate targets in the recorded pre-emergency segment or its endpoint.
            actual=rows[j][1]
            errors['persistence'].append(m-actual)
            errors['trailing_slope'].append(pred-actual)
        n=len(errors['persistence'])
        results.append(dict(horizon_s=h,matched_targets=n,first_shadow_warning_s=first,first_warning_prediction_wh=first_pred,lead_to_recorded_emergency_s=times[-1]-first if first is not None else None,mae_wh={k:sum(abs(e) for e in v)/n if n else None for k,v in errors.items()}))
    return dict(observations=len(rows),first_emergency_s=times[-1],results=results,limitations=['One previously examined failed SITL run; exploratory, not independent validation.', 'Receipt-time association, nominal zero-wind model, no actual electrical energy or probability calibration.', 'Forecast uses current and past observations; future targets only for scoring. Matched target tolerance 0.1 s; windows overlap.', 'Shadow warning is not a return command or evidence that return would succeed.'])


def run(path):
    digest=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest!=ARCHIVE_SHA256: raise ValueError('Archive hash mismatch')
    with zipfile.ZipFile(path) as z:
        names=[n for n in z.namelist() if n.endswith('/telemetry.jsonl')]
        if len(names)!=1: raise ValueError('Expected one telemetry log')
        raw=z.read(names[0])
    return dict(run_id=49512604192,archive_sha256=digest,telemetry_sha256=hashlib.sha256(raw).hexdigest(),**evaluate(observations(json.loads(l) for l in raw.splitlines())))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path)
    print(json.dumps(run(p.parse_args().archive),indent=2,allow_nan=False))
