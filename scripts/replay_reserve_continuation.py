"""Replay the experimental continuation veto on the pinned headless trace."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from reserve_continuation import ReserveContinuation
from audit_headless_reserve import ARCHIVE_SHA256, margin
import math


def run(path):
    digest=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest!=ARCHIVE_SHA256: raise ValueError('Archive mismatch')
    with zipfile.ZipFile(path) as z:
        names=[n for n in z.namelist() if n.endswith('/telemetry.jsonl')]
        if len(names)!=1: raise ValueError('Expected one telemetry log')
        raw=z.read(names[0])
    latest={};g=ReserveContinuation();first=None;terminal=None;count=0;vetoes=0;last=-math.inf
    for line in raw.splitlines():
        r=json.loads(line);t=r['receipt_s'];k=r['topic']
        if not math.isfinite(t) or t<last: raise ValueError('Nonmonotonic receipts')
        last=t
        if k in ('state','battery','wind'):
            latest[k]=r
            if k=='state' and not r['armed']: g.reset()
        if k!='decision' or not latest.get('state',{}).get('armed'): continue
        s,b,w=(latest[k] for k in ('state','battery','wind'))
        if s['source']!='px4_sitl' or b['source']!='px4_battery_status' or w['north_mps']!=0 or w['east_mps']!=0: raise ValueError('Unsupported sources/wind')
        if any(t-x['receipt_s']>limit for x,limit in zip((s,b,w),(.5,3.,3.))): raise ValueError('Stale input')
        m=margin(math.hypot(s['x'],s['y']),b['soc']);ok,p=g.update(t,m);count+=1
        if r['action']!='CONTINUE_MISSION':
            terminal={'time_s':t,'action':r['action'],'margin_wh':m};break
        if not ok:
            vetoes+=1
            if first is None: first={'time_s':t,'margin_wh':m,'predicted_margin_wh':p}
    if terminal is None or first is None: raise ValueError('Expected observed veto and terminal')
    return dict(scope='Offline replay of a continuation veto; not a counterfactual flight or verified recovery.',run_id=49512604192,archive_sha256=digest,telemetry_sha256=hashlib.sha256(raw).hexdigest(),decisions=count,vetoed_recorded_continue_decisions=vetoes,first_veto=first,terminal=terminal,lead_s=terminal['time_s']-first['time_s'],limitations=['Previously examined run; receipt association approximates planner inputs.','Nominal zero-wind model, no calibrated risk or physical current.','No claim that veto would result in return or successful landing.'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive');print(json.dumps(run(p.parse_args().archive),indent=2,allow_nan=False))
