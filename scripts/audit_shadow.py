"""Check shadow outputs against native mission evidence; no live control claim."""
import argparse
from collections import Counter
import json
from math import isfinite
from pathlib import Path


def check(rows, native):
    errors=[]
    if native.get('passed') is not True:
        errors.append('native baseline failed')
    if not rows:
        errors.append('no shadow plan messages')
    counts=Counter(r['status'] for r in rows)
    found=[r for r in rows if r['status']=='path_found']
    if not found:
        errors.append('no shadow path')
    if any(r['sequence']!=i or r['mode']!='simulation_shadow_only'
           for i,r in enumerate(rows,1)):
        errors.append('invalid sequence or mode')
    if any(not (0<r['map_stamp_ns']<=r['plan_stamp_ns']<=r['clock_ns']
                and r['plan_stamp_ns']-r['map_stamp_ns']<=5_000_000_000
                and r['clock_ns']-r['plan_stamp_ns']<=5_000_000_000
                and r['path_points']>=1 and r['frame']
                and isfinite(r['length_m']) and r['length_m']>=0)
           for r in found):
        errors.append('invalid accepted path provenance')
    if any(r['path_points']!=0 for r in rows if r['status']!='path_found'):
        errors.append('rejected request emitted a path')
    return {'scope':'Live ROS 2 shadow path computation alongside native Nav2; no command control or footprint guarantee',
            'counts':dict(counts),'messages':len(rows),'errors':errors,'passed':not errors}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trace',type=Path)
    p.add_argument('native',type=Path)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    try:
        report=check([json.loads(x) for x in args.trace.read_text().splitlines()],
                     json.loads(args.native.read_text()))
    except Exception as exc:
        report={'passed':False,'errors':[f'{type(exc).__name__}: {exc}']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps(report,indent=2))
    return 0 if report['passed'] else 1


if __name__=='__main__':
    raise SystemExit(main())
