"""Conservative traversability masks from pinned occupancy replay grids.
Reference geometry is evaluation-only; not a collision-free guarantee.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import zipfile
import numpy as np
from scipy.ndimage import distance_transform_edt
from occupancy_replay import RES, ORIGIN, SHAPE, TOPICS, static_boxes, ARCHIVE_SHA, reference

RADII = (.05, .10, .20, .30)
GRID_SHA = {
    'nav_odom.npy': '639cf444fa5125e2c4deef707650faf8ef8c3ba28abbd6c56ec6a44a8a6948e6',
    'wheel_odom.npy': 'ddb1373debfaac5311ee234d98800d724034b18fcea48e13d8844198db2069d0',
    'ground_truth_odom.npy': 'fe40f0d465f2d16e300e2ce960282e3883484f4bb6d8f7ef50225e91f44421cb',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def clearance(grid, resolution):
    """Lower bound to blocked-cell squares and outside, from cell centers."""
    grid=np.asarray(grid)
    if grid.ndim!=2 or not grid.size or not np.issubdtype(grid.dtype,np.integer) or np.any((grid < -1)|(grid > 100)) or not math.isfinite(resolution) or resolution<=0:
        raise ValueError('Invalid occupancy grid or resolution')
    free=(grid>=0)&(grid<=34)
    padded=np.pad(free,1,constant_values=False)
    d=distance_transform_edt(padded,sampling=resolution)[1:-1,1:-1]
    return free,np.maximum(0,d-resolution/math.sqrt(2))


def mask(free, lower, radius):
    if not math.isfinite(radius) or radius<0: raise ValueError('Invalid radius')
    return free & (lower>=radius)


def metrics(free, inside):
    n=int(free.sum()); bad=int((free&inside).sum())
    return dict(candidate_cells=n,inside_reference_cells=bad,inside_reference_fraction=bad/n if n else None)


def run(archive, grids, output):
    if sha(archive.read_bytes())!=ARCHIVE_SHA:raise ValueError('Archive mismatch')
    with zipfile.ZipFile(archive) as z:
        worlds=[n for n in z.namelist() if n.endswith('/world.sdf')]
        if len(worlds)!=1:raise ValueError('Expected one world')
        world=z.read(worlds[0])
    boxes=static_boxes(world);inside=reference(boxes)[2].reshape(SHAPE)
    output.mkdir(parents=True,exist_ok=True);results={}
    for topic in TOPICS:
        name=topic.strip('/').replace('/','_')+'.npy';path=grids/name
        if sha(path.read_bytes())!=GRID_SHA[name]:raise ValueError('Grid mismatch '+name)
        grid=np.load(path,allow_pickle=False)
        if grid.shape!=SHAPE:raise ValueError('Grid shape mismatch')
        free,lower=clearance(grid,RES);baseline=metrics(free,inside);rows=[];previous=free
        for radius in RADII:
            selected=mask(free,lower,radius)
            if np.any(selected&~previous):raise ValueError('Nonmonotonic mask')
            previous=selected
            out=name[:-4]+f'_r{int(round(radius*100)):02d}cm.npy'
            np.save(output/out,selected,allow_pickle=False)
            rows.append(dict(radius_m=radius,**metrics(selected,inside),retained_free_fraction=float(selected.sum()/free.sum()),mask_file=out,mask_sha256=sha((output/out).read_bytes())))
        results[topic]=dict(grid_sha256=GRID_SHA[name],baseline=baseline,sweep=rows)
    return dict(scope='Offline conservative cell-center clearance sweep, not a new map or navigation safety certification.',archive_sha256=ARCHIVE_SHA,world_sha256=sha(world),resolution_m=RES,origin_xy=ORIGIN.tolist(),shape_yx=list(SHAPE),reference_inside_cells=int(inside.sum()),radii_m=list(RADII),maps=results,limitations=['Free candidates require exported integer occupancy score 0..34; rounded score 35 is blocked to avoid accepting values above the original 0.35 cutoff. Thus baseline counts can differ from the unquantized map report. Unknown, ambiguous, occupied and outside are blocked; reference geometry is evaluation-only.','Distance to nearest blocked-cell center minus half cell diagonal is a lower bound to the union of blocked cell squares, not true obstacle distance.','Reference interior counts use static collision geometry and original center-based interior definition; dynamic obstacle and real robot footprint not evaluated.','Fixed sensitivity sweep on previously examined data; no radius selected for deployment, no independent generalization or calibrated safety probability.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('grids',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(run(a.archive,a.grids,a.output),indent=2,allow_nan=False))
