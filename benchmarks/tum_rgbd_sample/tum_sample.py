"""Backproject the Open3D-distributed physical TUM RGB-D sample, not SLAM."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

import cv2
import numpy as np

SOURCE = 'https://github.com/isl-org/open3d_downloads/releases/download/20220201-data/SampleTUMRGBDImage.zip'
MD5 = '91758d42b142dbad7b0d90e857ad47a8'
K = (525.0, 525.0, 319.5, 239.5)  # TUM recommended nominal intrinsics


def project(depth, rgb, stride=4):
    if depth.dtype != np.uint16 or depth.ndim != 2 or rgb.dtype != np.uint8 or rgb.shape != depth.shape+(3,) or not isinstance(stride,int) or stride < 1:
        raise ValueError('Expected registered uint16 depth and uint8 RGB')
    y,x = np.indices(depth.shape)
    z = depth[::stride,::stride].astype(np.float64)/5000.0
    x,y = x[::stride,::stride],y[::stride,::stride]
    valid = z > 0
    fx,fy,cx,cy = K
    pts = np.column_stack(((x[valid]-cx)*z[valid]/fx,(y[valid]-cy)*z[valid]/fy,z[valid]))
    return pts, rgb[::stride,::stride][valid]


def write_ply(path, points, rgb):
    if points.ndim != 2 or points.shape[1] != 3 or rgb.shape != points.shape or rgb.dtype != np.uint8 or not np.isfinite(points).all():
        raise ValueError('Invalid cloud')
    data = np.empty(len(points),dtype=[('xyz','<f4',(3,)),('rgb','u1',(3,))])
    data['xyz'],data['rgb'] = points,rgb
    header = ('ply\nformat binary_little_endian 1.0\ncomment TUM RGB-D sample nominal intrinsics, camera optical frame\n'
              f'element vertex {len(points)}\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n')
    raw=header.encode('ascii')+data.tobytes()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def run(archive, output):
    raw=archive.read_bytes()
    if hashlib.md5(raw).hexdigest()!=MD5:
        raise ValueError('Open3D published archive checksum mismatch')
    with zipfile.ZipFile(archive) as z:
        def read(name):
            matches=[x for x in z.namelist() if Path(x).name==name]
            if len(matches)!=1: raise ValueError('Missing or ambiguous '+name)
            if z.getinfo(matches[0]).file_size>20_000_000: raise ValueError('Oversized image')
            return z.read(matches[0])
        color, depth = read('TUM_color.png'),read('TUM_depth.png')
    im=cv2.imdecode(np.frombuffer(color,np.uint8),cv2.IMREAD_COLOR)
    d=cv2.imdecode(np.frombuffer(depth,np.uint8),cv2.IMREAD_UNCHANGED)
    if im is None or d is None or d.shape!=(480,640): raise ValueError('Unexpected TUM image dimensions')
    pts,rgb=project(d,cv2.cvtColor(im,cv2.COLOR_BGR2RGB))
    if not len(pts): raise ValueError('No valid points')
    output.mkdir(parents=True,exist_ok=True)
    cloud_hash=write_ply(output/'tum-optical.ply',pts,rgb)
    valid=d[d>0].astype(np.float64)/5000.0
    return dict(scope='One physical Kinect RGB-D image pair distributed by Open3D; nominal-intrinsics camera-frame projection, not SLAM.',source=SOURCE,source_publication='Sturm et al., A Benchmark for the Evaluation of RGB-D SLAM Systems, IROS 2012',source_format='https://cvg.cit.tum.de/data/datasets/rgbd-dataset/file_formats',archive_bytes=len(raw),archive_md5=MD5,archive_sha256=hashlib.sha256(raw).hexdigest(),color_sha256=hashlib.sha256(color).hexdigest(),depth_sha256=hashlib.sha256(depth).hexdigest(),width=640,height=480,valid_depth_pixels=len(valid),invalid_depth_pixels=d.size-len(valid),depth_min_m=float(valid.min()),depth_median_m=float(np.median(valid)),depth_max_m=float(valid.max()),nominal_intrinsics=list(K),depth_scale=5000,points=len(pts),cloud_sha256=cloud_hash,limitations=['Sample is not a complete timestamped sequence; original sequence ID, pose, and specific camera calibration unavailable from this archive.','No independent geometric reference, no pose graph or localization accuracy claim.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    print(json.dumps(run(a.archive,a.output),indent=2,allow_nan=False))
