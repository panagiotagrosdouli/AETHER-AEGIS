"""Sparse camera-frame 3D ray occupancy; unobserved voxels remain unknown."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np

NATIVE = {
    '49490779722-node-1-optical.ply': '3b0e4f9588e85502fe8afc50ff59abe6cd7b6d078e881c43973a3d8a0d9df726',
    '49490779722-node-2-optical.ply': '7b873dc1781b7212d63318c3e0def47f307e78ec9ba0b4be33b447f1af49348e',
    '49508146645-node-1-optical.ply': '7b873dc1781b7212d63318c3e0def47f307e78ec9ba0b4be33b447f1af49348e',
}
TUM = {'tum-optical.ply': 'd51a82a542946b6750fbd7eb1b4abc38f0c48f5ea6a2dc5648d4bb2ac1663dcf'}
RES = .05


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_cloud(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError('Cloud hash mismatch')
    header, data = raw.split(b'end_header\n', 1)
    lines = header.decode('ascii').splitlines()
    if lines[:2] != ['ply', 'format binary_little_endian 1.0']:
        raise ValueError('Unsupported PLY format')
    n = [int(x.split()[-1]) for x in lines if x.startswith('element vertex ')]
    props = [x for x in lines if x.startswith('property ')]
    xyz = ['property float x', 'property float y', 'property float z']
    rgb = ['property uchar red', 'property uchar green', 'property uchar blue']
    if len(n) != 1 or not 1 <= n[0] <= 100000 or props not in (xyz, xyz+rgb):
        raise ValueError('Unsupported cloud schema')
    dtype = np.dtype([('xyz', '<f4', (3,))] + ([('rgb', 'u1', (3,))] if props == xyz+rgb else []))
    if len(data) != n[0]*dtype.itemsize:
        raise ValueError('Invalid PLY payload length')
    points = np.frombuffer(data, dtype=dtype)['xyz'].astype(float)
    if not np.isfinite(points).all() or np.any(points[:, 2] <= 0) or np.any(np.linalg.norm(points, axis=1) > 20):
        raise ValueError('Invalid camera-frame endpoints')
    return points


def trace(endpoint, resolution):
    """Positive-length intersections of origin-to-point segment, then hit cell.

    Tied boundary crossings advance together; zero-length touches are excluded.
    Grid origin is the optical center; cells are half-open in every axis.
    """
    if not math.isfinite(resolution) or not .01 <= resolution <= 1:
        raise ValueError('Unsupported resolution')
    p = tuple(float(v) for v in endpoint)
    if len(p) != 3 or not all(map(math.isfinite, p)) or p[2] <= 0 or math.hypot(*p) > 20:
        raise ValueError('Invalid endpoint')
    q = [v/resolution for v in p]
    hit = tuple(math.floor(v) for v in q)
    cell = [0, 0, 0]
    step = [(v > 0)-(v < 0) for v in q]
    crossing = [1/v if v > 0 else (0. if v < 0 else math.inf) for v in q]
    increment = [1/abs(v) if v else math.inf for v in q]
    free = set()
    t = 0.
    while t < 1:
        end = min(crossing)
        nxt = min(1., end)
        if nxt > t+1e-12:
            free.add(tuple(cell))
        if end >= 1-1e-12:
            break
        for i in range(3):
            if abs(crossing[i]-end) <= 1e-12:
                cell[i] += step[i]
                crossing[i] += increment[i]
        t = end
    free.discard(hit)
    return free, hit


def integrate(points, resolution=RES):
    """Deduplicate evidence within a single frame; occupied wins conflicts."""
    free, hits = set(), set()
    for p in points:
        ray, hit = trace(p, resolution)
        free.update(ray)
        hits.add(hit)
    conflicts = len(free & hits)
    free.difference_update(hits)
    if not hits:
        raise ValueError('No valid endpoints')
    # One inverse-sensor update from prior 0.5 per observed voxel.
    # Occupied p=.7, free p=.3; absent keys mean unknown, not free.
    voxels = np.array([(*k, 30) for k in sorted(free)] + [(*k, 70) for k in sorted(hits)], dtype='<i4')
    return voxels, conflicts


def run(directory, output, mode):
    expected = NATIVE if mode == 'native' else TUM
    output.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, digest in expected.items():
        points = read_cloud(directory/name, digest)
        voxels, conflicts = integrate(points)
        target = output/(Path(name).stem+'-voxels.npy')
        np.save(target, voxels, allow_pickle=False)
        low, high = voxels[:, :3].min(0), voxels[:, :3].max(0)
        results[name] = dict(cloud_sha256=digest, points=len(points), free_voxels=int((voxels[:,3]==30).sum()), occupied_voxels=int((voxels[:,3]==70).sum()), hit_free_conflicts=conflicts, bounding_box_unknown_voxels=int(np.prod(high-low+1)-len(voxels)), min_index=low.tolist(), max_index=high.tolist(), voxel_file=target.name, voxel_sha256=sha(target.read_bytes()))
    return dict(scope='Single-frame sparse 3D ray occupancy, camera optical frame; no pose estimation or multi-frame fusion.',mode=mode,resolution_m=RES,results=results,limitations=['One hit/free update per voxel per frame, heuristic .7/.3 occupancy scores, not calibrated probabilities.','No observation behind endpoints; absent voxels are unknown. Unknown count refers only to the observed voxel bounding box.','Only archived downsampled point clouds; no invalid or max-range ray inference, no extrinsic transform, dynamic modeling or independent map reference.','Native inputs are simulated failed-flight snapshots; TUM input is a physical single-image sample with nominal intrinsics. No SLAM accuracy or navigation safety claim.'])


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--mode',choices=('native','tum'),required=True);a=p.parse_args();print(json.dumps(run(a.directory,a.output,a.mode),indent=2,allow_nan=False))
