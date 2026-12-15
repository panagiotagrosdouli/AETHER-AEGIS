"""Matched recorded-map point versus conservative footprint study, no commands."""
import argparse
from collections import Counter
import json
from pathlib import Path
from replay_slam_map import read_bag


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bag', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    point = read_bag(args.bag, 0.)
    disk = read_bag(args.bag, .25)
    if len(point) != 58 or len(disk) != len(point):
        raise ValueError('Unexpected recorded plan count')
    if any((a['plan_stamp_ns'],a['receipt_ns']) != (b['plan_stamp_ns'],b['receipt_ns'])
           for a,b in zip(point,disk)):
        raise ValueError('Unpaired recording')
    if any(b['status']=='path_found' and a['status']!='path_found' for a,b in zip(point,disk)):
        raise ValueError('Footprint erosion created an impossible new path')
    baseline = dict(Counter(x['status'] for x in point))
    if baseline != {'path_found':45,'endpoint_not_observed_free':13}:
        raise ValueError('Historical point-cell reference not reproduced')
    report = {'scope':'Matched offline point-cell versus conservative disk erosion on one recorded native SLAM mission; no live navigation or safety guarantee',
              'radius_m':.25,'point':baseline,'footprint':dict(Counter(x['status'] for x in disk)),
              'plans': [{'point':a,'footprint':b} for a,b in zip(point,disk)]}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='plans'},indent=2))


if __name__=='__main__':
    main()
