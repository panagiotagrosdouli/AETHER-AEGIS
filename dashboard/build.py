"""Build a standalone recorded-data dashboard from the original native artifact."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np

SHA = 'ed8db776d62be3d7b4a476e11de425ad7c2a48bdf18467beae5a334175a14659'
PREFIX = 'upstream/aegis-vio/results/dynamic/vio-vio-true-structureless-enriched/'


def load_archive(path):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA:
            raise ValueError('Original archive SHA-256 mismatch')
    with zipfile.ZipFile(path) as z:
        audit = json.loads(z.read('native-evidence/audit.json'))
        if audit['passed'] is not True:
            raise ValueError('Native audit did not pass')
        m = audit['mission']['generated_map']
        grid = np.load(io.BytesIO(z.read(PREFIX+'slam_occupancy.npy')), allow_pickle=False)
        if grid.shape != (m['height'], m['width']):
            raise ValueError('Invalid map shape')
        vals, counts = np.unique(grid, return_counts=True)
        if dict(zip(vals.tolist(), counts.tolist())) != {-1:m['unknown_cells'],0:m['free_cells'],100:m['occupied_cells']}:
            raise ValueError('Map differs from audited counts')
        def series(name, fields):
            rows = [[int(r['timestamp_ns'])/1e9]+[float(r[k]) for k in fields]
                    for r in csv.DictReader(io.StringIO(z.read(PREFIX+name).decode()))]
            if not rows or not np.isfinite(np.array(rows)).all() or any(b[0]<a[0] for a,b in zip(rows,rows[1:])):
                raise ValueError('Invalid ordered series: '+name)
            return rows
        data = {'run':49490416145,'source_sha256':SHA,'audit':audit,
                'grid':grid.ravel().tolist(),
                'robot':series('ground_truth.csv',['x','y']),
                'obstacle':series('obstacle_ground_truth.csv',['x','y']),
                'risk':series('vio_risk.csv',['risk']),
                'updates':series('visual_updates.csv',['accepted_updates']),
                'commands':series('commands.csv',['v','w'])}
        if any(not 0<=r[1]<=1 for r in data['risk']):
            raise ValueError('Invalid diagnostic score')
        return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    data=load_archive(args.archive)
    template=Path(__file__).with_name('template.html').read_text()
    if template.count('/*__DATA__*/')!=1:
        raise ValueError('Template token missing or repeated')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(template.replace('/*__DATA__*/',json.dumps(data,allow_nan=False,separators=(',',':')).replace('<','\\u003c')))
    print(json.dumps({'run':data['run'],'grid_cells':len(data['grid']),**{k:len(data[k]) for k in ('robot','obstacle','risk','updates','commands')}},indent=2))


if __name__=='__main__':
    main()
