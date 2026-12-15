"""Offline wheel-translation/VIO-yaw ablation, not a covariance filter."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import zipfile
from audit_ground_rpe import ARCHIVES, TOPICS, extract, prepare, interp, delta, error, wrap

PINNED = {**ARCHIVES, '49524496199': '696311a8e82dff73a3dab8ffdc166e895db2bdf5d925a6c99b7d3714e4e92fbf'}
STEP_NS = 20_000_000


def compose(a, b):
    c,s = math.cos(a[2]),math.sin(a[2])
    return a[0]+c*b[0]-s*b[1], a[1]+s*b[0]+c*b[1], wrap(a[2]+b[2])


def fuse_window(vio, wheel, start, end):
    """Use wheel body-frame translation and VIO relative yaw; no fitted weight."""
    if end <= start:
        raise ValueError('Invalid window')
    times=list(range(start,end,STEP_NS))+[end]
    result=(0.,0.,0.)
    a,b=interp(vio,times[0]),interp(wheel,times[0])
    if a is None or b is None: return None
    for t in times[1:]:
        c,d=interp(vio,t),interp(wheel,t)
        if c is None or d is None: return None
        dx,dy,_=delta(b,d)
        result=compose(result,(dx,dy,wrap(c[2]-a[2])))
        a,b=c,d
    return result


def evaluate(streams, interval):
    vio,wheel,ref=(prepare(streams[k]) for k in TOPICS)
    results=[]
    for h in (1,2,5):
        ns=h*10**9; errs={k:[] for k in ('fusion','vio','wheel')};attempted=0
        for t in range(interval[0],interval[1]-ns+1,ns):
            attempted+=1
            points=[(interp(track,t),interp(track,t+ns)) for track in (vio,wheel,ref)]
            if any(a is None or b is None for a,b in points): continue
            f=fuse_window(vio,wheel,t,t+ns)
            if f is None: continue
            for k, pair in zip(errs,[((0.,0.,0.),f),points[0],points[1]]):
                errs[k].append(error(*pair,*points[2]))
        n=len(errs['fusion'])
        if not n: raise ValueError('No common fully supported windows')
        results.append(dict(horizon_s=h,attempted=attempted,matched=n,models={k:dict(translation_rmse_m=math.sqrt(sum(x*x for x,y in v)/n),yaw_rmse_deg=math.sqrt(sum(y*y for x,y in v)/n)) for k,v in errs.items()}))
    return results


def run(paths):
    reports={}
    for path in paths:
        digest=hashlib.sha256(Path(path).read_bytes()).hexdigest()
        key=next((k for k,v in PINNED.items() if v==digest),None)
        if key is None or key in reports: raise ValueError('Unknown or duplicate archive')
        with zipfile.ZipFile(path) as z:
            names=[n for n in z.namelist() if n.endswith('.mcap')]
            if len(names)!=1: raise ValueError('Expected one MCAP')
            raw=z.read(names[0]);audit=json.loads(z.read('native-evidence/audit.json'))
        if audit['passed'] is not True: raise ValueError('Native gate not passed')
        streams=extract(raw)
        if any(len(streams[k])!=audit['topics'][k]['count'] for k in TOPICS): raise ValueError('Count mismatch')
        interval=audit['trajectory']['mission_observation_interval_ns']
        reports[key]=dict(archive_sha256=digest,mcap_sha256=hashlib.sha256(raw).hexdigest(),interval_ns=interval,results=evaluate(streams,interval))
        del raw
    if set(reports)!=set(PINNED): raise ValueError('All four pinned archives required')
    return dict(scope='Exploratory offline planar relative-motion component ablation on native simulated recordings.',step_ms=20,runs=reports,limitations=['Wheel translation and navigation VIO yaw may share information; no independence or covariance consistency claim.','Offline interpolation can use future samples; reset at each window, not a continuous estimator or online control.','Same scripted environment; previously examined recordings, no independent generalization. Assumes comparable planar body frames.','Identical complete-window availability for all methods; unavailable interior samples exclude windows. No fitted weights or global alignment.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archives',nargs=4,type=Path)
    print(json.dumps(run(p.parse_args().archives),indent=2,allow_nan=False))
