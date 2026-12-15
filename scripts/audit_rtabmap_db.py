"""Read-only RTAB-Map SQLite audit of two failed native RGB-D SITL captures.
Not a reconstruction, an odometry accuracy metric, or flight evidence.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import struct
import tempfile
import zipfile

ARCHIVES = {
    '49490779722': '7a49299b658cd95657bbdc0793af19b127e2b62ef31ed343160f6a4a0648a571',
    '49508146645': 'db925f6a1cc7aa60970fc4c6c2a50b2e147bd9032d9bb448b9851c9dd6bd91a7',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pose(blob, allow_null=False):
    if blob is None or len(blob) != 48:
        raise ValueError('Invalid pose size')
    v = struct.unpack('<12f', blob)
    if not all(map(math.isfinite, v)):
        raise ValueError('Nonfinite pose')
    if not any(v) and allow_null:
        return None
    r = [v[i:i+3] for i in (0, 4, 8)]
    for i in range(3):
        for j in range(3):
            if abs(sum(a*b for a,b in zip(r[i],r[j])) - (i==j)) > 1e-3:
                raise ValueError('Invalid rotation')
    det = sum(r[0][i]*(r[1][(i+1)%3]*r[2][(i+2)%3]-r[1][(i+2)%3]*r[2][(i+1)%3]) for i in range(3))
    if abs(det-1) > 1e-3:
        raise ValueError('Invalid rotation determinant')
    return v[3],v[7],v[11]


def png_shape(blob):
    if not blob or len(blob) < 33 or blob[:16] != b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR':
        raise ValueError('Unsupported depth payload')
    w,h,bit,color = struct.unpack_from('>IIBB',blob,16)
    if not w or not h or bit not in (8,16) or color not in (0,2,4,6):
        raise ValueError('Invalid PNG dimensions/type')
    return w,h,bit,color


def inspect(c):
    if c.execute('PRAGMA quick_check').fetchall() != [('ok',)]:
        raise ValueError('SQLite integrity check failed')
    admin = c.execute('SELECT version,opt_cloud,opt_poses,opt_ids,opt_map FROM Admin').fetchall()
    if len(admin)!=1 or admin[0][0]!='0.23.14':
        raise ValueError('Unexpected database version')
    rows=c.execute('SELECT id,map_id,weight,stamp,pose,ground_truth_pose FROM Node ORDER BY id').fetchall()
    ids={r[0] for r in rows}
    if not rows or len(ids)!=len(rows): raise ValueError('Invalid nodes')
    times=[r[3] for r in rows]
    if not all(map(math.isfinite,times)) or any(b<=a for a,b in zip(times,times[1:])): raise ValueError('Invalid node time')
    xyz=[pose(r[4]) for r in rows]; gt=[pose(r[5],True) for r in rows]
    img,dep,cal=set(),set(),set(); pairs=set(); shapes=set(); seen=set()
    for i,im,d,k in c.execute('SELECT id,image,depth,calibration FROM Data'):
        if i in seen or i not in ids or not im or not d or not k: raise ValueError('Incomplete data association')
        seen.add(i); a,b=sha(im),sha(d);img.add(a);dep.add(b);cal.add(sha(k));pairs.add((a,b));shapes.add(png_shape(d))
    if seen!=ids: raise ValueError('Missing node data')
    links=Counter(); adjacency={i:set() for i in ids}; self_links=0; null_links=0; valid_links=0
    for a,b,k,t,info in c.execute('SELECT from_id,to_id,type,transform,information_matrix FROM Link'):
        if a not in ids or b not in ids: raise ValueError('Dangling link')
        transform=pose(t,True)
        null_links+=transform is None;valid_links+=transform is not None
        if info is None or len(info)!=288 or not all(map(math.isfinite,struct.unpack('<36d',info))): raise ValueError('Invalid information matrix')
        links[k]+=1;adjacency[a].add(b);adjacency[b].add(a);self_links+=a==b
    components=0; remaining=set(ids)
    while remaining:
        components+=1; q=[remaining.pop()]
        while q:
            neighbors=adjacency[q.pop()]&remaining;remaining-=neighbors;q.extend(neighbors)
    nfeature,valid=0,0
    for i,x,y,z in c.execute('SELECT node_id,depth_x,depth_y,depth_z FROM Feature'):
        if i not in ids: raise ValueError('Dangling feature')
        nfeature+=1;valid+=all(v is not None and math.isfinite(v) for v in (x,y,z))
    return dict(database_version=admin[0][0],nodes=len(rows),map_ids=sorted({r[1] for r in rows}),node_weights=dict(sorted(Counter(r[2] for r in rows).items())),node_stamp_span_s=times[-1]-times[0],stored_pose_max_displacement_m=max(math.dist(p,xyz[0]) for p in xyz),stored_pose_path_length_m=sum(math.dist(a,b) for a,b in zip(xyz,xyz[1:])),nonnull_ground_truth_poses=sum(p is not None for p in gt),rgb_payloads=len(seen),unique_rgb_payloads=len(img),unique_depth_payloads=len(dep),unique_rgb_depth_pairs=len(pairs),unique_calibration_payloads=len(cal),depth_png_headers=[list(x) for x in sorted(shapes)],feature_rows=nfeature,finite_feature_xyz=valid,links_by_numeric_type=dict(sorted(links.items())),self_links=self_links,null_link_transforms=null_links,valid_link_transforms=valid_links,structural_connected_components=components,admin_optimized_cloud_present=bool(admin[0][1]),admin_optimized_poses_present=bool(admin[0][2]),admin_optimized_ids_present=bool(admin[0][3]),admin_optimized_map_present=bool(admin[0][4]))


def run(paths):
    reports={}
    for path in paths:
        digest=sha(Path(path).read_bytes()); run_id=next((k for k,v in ARCHIVES.items() if v==digest),None)
        if run_id is None or run_id in reports: raise ValueError('Unknown or duplicate archive')
        with zipfile.ZipFile(path) as z:
            names=[n for n in z.namelist() if n.endswith('/map.db')]
            if len(names)!=1: raise ValueError('Expected exactly one RTAB-Map database')
            raw=z.read(names[0])
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'map.db';db.write_bytes(raw)
            with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
                results=inspect(c)
        reports[run_id]=dict(archive_sha256=digest,database_sha256=sha(raw),database_bytes=len(raw),**results)
    if set(reports)!=set(ARCHIVES): raise ValueError('Both original archives required')
    return dict(scope='Recorded RTAB-Map database structure and diversity audit, failed native SITL runs, not a reconstruction or SLAM accuracy claim.',runs=reports,limitations=['Distinct compressed payload bytes are not a metric of visual motion or exact decoded-image diversity. PNG headers checked, not pixel depth units.','Stored pose displacement is internal odometry, not independent truth. All-zero ground truth treated as absent; no ATE/RPE or map geometry accuracy.','Numeric link types and weights reported without interpreting them as accepted keyframes or validated loop closures. Connectivity does not imply good geometry.','Absent Admin optimized cloud does not imply absence of every possible published cloud. No new native flight or mapping run.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archives',nargs=2,type=Path)
    print(json.dumps(run(p.parse_args().archives),indent=2,allow_nan=False))
