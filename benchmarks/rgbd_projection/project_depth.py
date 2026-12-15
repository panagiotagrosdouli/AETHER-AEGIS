"""Decode archived simulated RTAB-Map float depth and export camera-frame points.
Not SLAM or metric accuracy validation. Requires numpy and opencv-python.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import struct
import tempfile
import zipfile

import cv2
import numpy as np

ARCHIVES = {
    '49490779722': '7a49299b658cd95657bbdc0793af19b127e2b62ef31ed343160f6a4a0648a571',
    '49508146645': 'db925f6a1cc7aa60970fc4c6c2a50b2e147bd9032d9bb448b9851c9dd6bd91a7',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def calibration(raw):
    if len(raw) != 372:
        raise ValueError('Unsupported calibration size')
    major, minor, patch, kind, w, h, nk, nd, nr, np_, nl = struct.unpack_from('<11i', raw)
    if (major, minor, patch, kind, nk, nd, nr, np_, nl) != (0, 23, 14, 0, 9, 5, 9, 12, 12) or w <= 0 or h <= 0:
        raise ValueError('Unsupported calibration layout')
    K = np.frombuffer(raw, '<f8', 9, 44).reshape(3, 3)
    D = np.frombuffer(raw, '<f8', 5, 116)
    R = np.frombuffer(raw, '<f8', 9, 156).reshape(3, 3)
    P = np.frombuffer(raw, '<f8', 12, 228).reshape(3, 4)
    if not np.isfinite(K).all() or K[0, 0] <= 0 or K[1, 1] <= 0:
        raise ValueError('Invalid intrinsics')
    if not (np.allclose(D, 0) and np.allclose(R, np.eye(3)) and np.allclose(P[:, :3], K) and np.allclose(P[:, 3], 0) and np.allclose(K[2], [0, 0, 1]) and K[0, 1] == K[1, 0] == 0):
        raise ValueError('Only ideal registered zero-distortion cameras supported')
    return w, h, K


def depth_image(blob):
    if not blob.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('Expected PNG')
    image = cv2.imdecode(np.frombuffer(blob, np.uint8), cv2.IMREAD_UNCHANGED)
    if image is None or image.ndim != 3 or image.shape[2] != 4 or image.dtype != np.uint8:
        raise ValueError('Expected RTAB-Map 4-channel float-byte PNG')
    # OpenCV returns the same BGRA byte layout used by RTAB-Map's legacy decoder.
    return np.ascontiguousarray(image).view('<f4').reshape(image.shape[:2])


def project(depth, K, stride=4):
    if depth.ndim != 2 or stride < 1:
        raise ValueError('Invalid depth/stride')
    y, x = np.indices(depth.shape)
    z = depth[::stride, ::stride].astype(np.float64)
    x, y = x[::stride, ::stride], y[::stride, ::stride]
    valid = np.isfinite(z) & (z > 0)
    z, x, y = z[valid], x[valid], y[valid]
    return np.column_stack(((x-K[0, 2])*z/K[0, 0], (y-K[1, 2])*z/K[1, 1], z))


def ply(points):
    points = np.asarray(points, dtype='<f4')
    if points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
        raise ValueError('Invalid cloud')
    header = ('ply\nformat binary_little_endian 1.0\ncomment camera optical frame XYZ metres\n'
              f'element vertex {len(points)}\nproperty float x\nproperty float y\nproperty float z\nend_header\n')
    return header.encode('ascii') + points.tobytes()


def compare(a, b):
    if a.shape != b.shape:
        raise ValueError('Depth shape changed')
    good = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
    delta = np.abs(a[good].astype(np.float64)-b[good].astype(np.float64))
    if not len(delta):
        raise ValueError('No common valid pixels')
    return dict(common_valid_pixels=len(delta), mean_abs_depth_difference_m=float(delta.mean()), max_abs_depth_difference_m=float(delta.max()), pixels_changed_over_1mm=int(np.count_nonzero(delta > .001)))


def run(paths, output):
    output.mkdir(parents=True, exist_ok=True)
    result = {}
    for path in paths:
        digest = sha(Path(path).read_bytes())
        run_id = next((k for k, v in ARCHIVES.items() if v == digest), None)
        if run_id is None or run_id in result:
            raise ValueError('Unknown or duplicate archive')
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.endswith('/map.db')]
            if len(names) != 1:
                raise ValueError('Expected one map.db')
            raw = z.read(names[0])
        frames = []
        seen = set()
        first = None
        previous_hash = None
        repeated = 0
        with tempfile.TemporaryDirectory() as td:
            db = Path(td)/'map.db'
            db.write_bytes(raw)
            with sqlite3.connect(db.as_uri()+'?mode=ro', uri=True) as c:
                rows = c.execute('SELECT id,depth,calibration FROM Data ORDER BY id')
                for node, blob, cal in rows:
                    key = sha(blob)
                    repeated += key == previous_hash
                    previous_hash = key
                    if key in seen:
                        continue
                    seen.add(key)
                    w, h, K = calibration(cal)
                    depth = depth_image(blob)
                    if depth.shape != (h,w):
                        raise ValueError('Calibration/image shape mismatch')
                    valid = depth[np.isfinite(depth) & (depth > 0)]
                    if not len(valid):
                        raise ValueError('No valid depth')
                    points = project(depth,K)
                    cloud = ply(points)
                    name = f'{run_id}-node-{node}-optical.ply'
                    (output/name).write_bytes(cloud)
                    frames.append(dict(node_id=node, depth_blob_sha256=key, calibration_sha256=sha(cal), width=w, height=h, valid_pixels=len(valid), depth_min_m=float(valid.min()), depth_median_m=float(np.median(valid)), depth_max_m=float(valid.max()), fx=float(K[0,0]), fy=float(K[1,1]), cx=float(K[0,2]), cy=float(K[1,2]), points=len(points), cloud_file=name, cloud_sha256=sha(cloud), comparison_to_first=None if first is None else compare(first,depth)))
                    if first is None:
                        first = depth
        result[run_id] = dict(archive_sha256=digest, database_sha256=sha(raw), repeated_consecutive_depth_payloads=repeated, distinct_depth_payloads=len(seen), frames=frames)
    if set(result) != set(ARCHIVES):
        raise ValueError('Both original archives required')
    return dict(scope='Simulated sensor depth backprojection in per-frame optical coordinates; no registration, pose estimation, fused map or independent geometric accuracy claim.', stride_pixels=4, runs=result, limitations=['Pinned failed native flights, not physical RGB-D recordings.', 'Only unique compressed depth payloads projected. No motion inference from identical payloads alone.', 'Depth interpretation follows RTAB-Map legacy float-byte PNG and archived zero-distortion calibration. No world-frame extrinsic applied.'])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archives', nargs=2, type=Path)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(run(a.archives, a.output), indent=2, allow_nan=False))
