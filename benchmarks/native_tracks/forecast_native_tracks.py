"""Reference-track forecasting benchmark; no sensor perception or control."""
import argparse
from bisect import bisect_left
import csv
import hashlib
import io
import json
from math import hypot, isfinite, sqrt
from pathlib import Path
import zipfile

SOURCES = (
    (49490416145, 'ed8db776d62be3d7b4a476e11de425ad7c2a48bdf18467beae5a334175a14659'),
    (49508717128, 'aebc631af1c9dd2b7c56b0927e7b5055e31187ad4179684f2e06dc0171abeac1'),
)
HORIZONS = (500_000_000, 1_000_000_000, 2_000_000_000)
HISTORY = 500_000_000
STRIDE = 2_000_000_000


def parse_track(raw):
    rows = [(int(r['timestamp_ns']), float(r['x']), float(r['y']))
            for r in csv.DictReader(io.StringIO(raw.decode('utf-8')))]
    if len(rows) < 2 or any(t < 0 or not isfinite(x) or not isfinite(y) for t,x,y in rows):
        raise ValueError('Invalid reference track')
    if any(a[0] >= b[0] for a,b in zip(rows, rows[1:])):
        raise ValueError('Nonmonotonic timestamps')
    return rows


def interpolate(rows, times, t, last):
    if not times[0] <= t <= times[last]:
        raise ValueError('Timestamp outside available support')
    i = bisect_left(times, t, 0, last+1)
    if times[i] == t:
        return rows[i][1:]
    a,b = rows[i-1], rows[i]
    w = (t-a[0])/(b[0]-a[0])
    return tuple(x+w*(y-x) for x,y in zip(a[1:],b[1:]))


def predict(rows, times, i, horizon):
    t,x,y = rows[i]
    old = interpolate(rows,times,t-HISTORY,i)
    velocity = ((x-old[0])/(HISTORY/1e9),(y-old[1])/(HISTORY/1e9))
    return {'stationary':(x,y), 'constant_velocity':(x+velocity[0]*horizon/1e9,y+velocity[1]*horizon/1e9)}


def evaluate(rows):
    times = [r[0] for r in rows]
    next_t = times[0]+HISTORY
    windows = []
    for i,t in enumerate(times):
        if t < next_t:
            continue
        if t+max(HORIZONS) > times[-1]:
            break
        next_t = t+STRIDE
        for h in HORIZONS:
            actual = interpolate(rows,times,t+h,len(rows)-1)
            forecasts = predict(rows,times,i,h)
            errors = {k:hypot(p[0]-actual[0],p[1]-actual[1]) for k,p in forecasts.items()}
            windows.append({'origin_ns':t,'horizon_s':h/1e9,'actual_xy_m':actual,'predictions_xy_m':forecasts,'errors_m':errors})
    if not windows:
        raise ValueError('No complete evaluation windows')
    return windows


def summarize(windows):
    result = {}
    for h in HORIZONS:
        group = [r for r in windows if r['horizon_s']==h/1e9]
        if not group:
            raise ValueError('Missing horizon')
        result[str(h/1e9)] = {'origins':len(group),'methods':{}}
        for k in ('stationary','constant_velocity'):
            e = [r['errors_m'][k] for r in group]
            result[str(h/1e9)]['methods'][k] = {'mean_endpoint_error_m':sum(e)/len(e),'rmse_m':sqrt(sum(x*x for x in e)/len(e)),'max_error_m':max(e)}
    return result


def read_archive(path, run, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError('Source archive digest mismatch')
    with zipfile.ZipFile(path) as archive:
        names = [n for n in archive.namelist() if n.endswith('/obstacle_ground_truth.csv')]
        if len(names)!=1:
            raise ValueError('Expected one obstacle track')
        raw = archive.read(names[0])
    rows = parse_track(raw)
    windows = evaluate(rows)
    return {'run_id':run,'archive_sha256':digest,'track_path':names[0],'track_sha256':hashlib.sha256(raw).hexdigest(),'rows':len(rows),'metrics':summarize(windows),'windows':windows}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archives',nargs=2,type=Path)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    reports=[read_archive(path,*source) for path,source in zip(args.archives,SOURCES)]
    result={'scope':'Offline oracle-track prediction from native simulated reference positions; not camera detection, real pedestrian data, or deployable input. Repeated same scripted crossing, not independent environments.', 'history_s':HISTORY/1e9,'origin_stride_s':STRIDE/1e9,'runs':reports,'pooled':summarize([w for r in reports for w in r['windows']])}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({**result,'runs':[{k:v for k,v in r.items() if k!='windows'} for r in reports]},indent=2))


if __name__=='__main__':
    main()
