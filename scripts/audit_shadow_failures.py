"""Offline first-recovery shadow replay; never publishes flight commands."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import zipfile

from audit_headless_reserve import margin
from audit_reserve_lookahead import forecast

ARCHIVES = {
    '49490779722': '7a49299b658cd95657bbdc0793af19b127e2b62ef31ed343160f6a4a0648a571',
    '49508146645': 'db925f6a1cc7aa60970fc4c6c2a50b2e147bd9032d9bb448b9851c9dd6bd91a7',
    '49512604192': '894befceb127c2525224880760f6195a73a0410348246c92a8184268f06a4ca8',
}
SCENARIO_SHA = '175add78e8765bac89c176d838cc573503fe65a8779ac918163687ed66988d31'
LIMITS = {'state': .5, 'battery': 3., 'wind': 3.}


def inspect_inputs(latest, now):
    for key, limit in LIMITS.items():
        if key not in latest:
            return f'MISSING_{key.upper()}', None
        age = now-latest[key]['receipt_s']
        if not math.isfinite(age) or age < 0 or age > limit:
            return f'STALE_{key.upper()}', None
    s,b,w = (latest[k] for k in LIMITS)
    if s.get('source') != 'px4_sitl' or b.get('source') != 'px4_battery_status':
        return 'INVALID_SOURCE', None
    if w.get('north_mps') != 0 or w.get('east_mps') != 0:
        return 'UNSUPPORTED_WIND', None
    try:
        value = margin(math.hypot(s['x'],s['y']),b['soc'])
    except (ValueError, TypeError, KeyError):
        return 'INVALID_MEASUREMENT', None
    return 'VALID', value


def replay(records):
    latest, history, counts = {}, [], Counter()
    last, first_warning, terminal = -math.inf, None, None
    for r in records:
        t = r['receipt_s']
        if not math.isfinite(t) or t < 0 or t < last:
            raise ValueError('Invalid receipt time')
        last = t
        k = r['topic']
        if k in LIMITS:
            latest[k] = r
            if k == 'state' and (r.get('armed') is not True or r.get('source') != 'px4_sitl'):
                history.clear()
                first_warning = None
        if k != 'decision' or latest.get('state',{}).get('armed') is not True:
            continue
        status, value = inspect_inputs(latest,t)
        prediction = None
        if status != 'VALID':
            history.clear()
        else:
            history.append((t,value))
            if value <= 0:
                status = 'RESERVE_EXHAUSTED'
            elif len(history)>=3:
                prediction = forecast(history,5.)
                status = 'LOOKAHEAD_WARNING' if prediction is not None and prediction <= 0 else ('NO_WARNING' if prediction is not None else 'WARMUP')
            else:
                status = 'WARMUP'
        counts[status] += 1
        if status == 'LOOKAHEAD_WARNING' and first_warning is None:
            first_warning = t
        if r['action'] != 'CONTINUE_MISSION':
            terminal = dict(action=r['action'],receipt_s=t,shadow_status=status,margin_wh=value,predicted_margin_wh=prediction)
            break
    if terminal is None:
        raise ValueError('No armed recovery boundary')
    return dict(decisions=sum(counts.values()),statuses=dict(sorted(counts.items())),terminal=terminal,first_lookahead_warning_s=first_warning,warning_lead_s=terminal['receipt_s']-first_warning if first_warning is not None else None)


def run(paths):
    reports = {}
    for path in paths:
        raw = Path(path).read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        run_id = next((k for k,v in ARCHIVES.items() if v==sha),None)
        if run_id is None or run_id in reports:
            raise ValueError('Unknown or duplicate archive')
        with zipfile.ZipFile(path) as z:
            def unique(suffix):
                names = [n for n in z.namelist() if n.endswith(suffix)]
                if len(names)!=1: raise ValueError('Missing or ambiguous '+suffix)
                return z.read(names[0])
            scenario = unique('/scenario.yaml')
            if hashlib.sha256(scenario).hexdigest()!=SCENARIO_SHA:
                raise ValueError('Scenario mismatch')
            telemetry = unique('/telemetry.jsonl')
        reports[run_id] = dict(archive_sha256=sha,telemetry_sha256=hashlib.sha256(telemetry).hexdigest(),**replay(json.loads(l) for l in telemetry.splitlines()))
    if set(reports)!=set(ARCHIVES):
        raise ValueError('All three pinned archives required')
    return dict(scope='Offline shadow classification on three previously examined failed SITL recordings; no flight commands or safety certification.',scenario_sha256=SCENARIO_SHA,runs=reports,limitations=['Receipt-time association, nominal zero-wind model, original freshness limits unchanged.','Two additional recordings test telemetry failure, not independent prediction of energy exhaustion.','No successful mission control, physical energy inference, or generalization claim.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archives',nargs=3,type=Path)
    print(json.dumps(run(p.parse_args().archives),indent=2,allow_nan=False))
