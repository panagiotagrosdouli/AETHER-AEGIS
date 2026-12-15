"""Offline 2-D inverse sensor model on one pinned native Gazebo recording.
Uses a common initial reference pose; no subsequent reference for estimated maps.
Not SLAM or calibrated collision risk.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
from lidar_icp import ARCHIVE_SHA, RUN_ID, read_scans
from audit_ground_rpe import TOPICS, extract, prepare, interp, delta

RES = .05
ORIGIN = np.array([-2.1, -2.6])
SHAPE = (104, 138)  # y, x
HIT = math.log(.7/.3)
FREE = -HIT
NAMES = {'west_wall','east_wall','north_wall','south_wall','nav_obstacle'}


def transform(points, pose):
    x,y,a = pose
    c,s = math.cos(a),math.sin(a)
    return np.asarray(points) @ np.array([[c,s],[-s,c]]) + [x,y]


def cell_ids(points):
    ij = np.floor((np.asarray(points)-ORIGIN)/RES).astype(int)
    inside = (ij[:,0]>=0)&(ij[:,0]<SHAPE[1])&(ij[:,1]>=0)&(ij[:,1]<SHAPE[0])
    return ij[inside,1]*SHAPE[1]+ij[inside,0]


def update(log, seen, points, pose):
    """Half-cell ray sampling; at most one update per cell per scan, hits win."""
    points=np.asarray(points,float)
    if points.ndim!=2 or points.shape[1]!=2 or not np.isfinite(points).all() or not all(map(math.isfinite,pose)):
        raise ValueError('Invalid scan/pose')
    hits=np.unique(cell_ids(transform(points,pose)))
    lengths=np.linalg.norm(points,axis=1)
    if np.any(lengths>20): raise ValueError('Unexpected ray length')
    # Sample from origin through the ray, but exclude the terminal half cell.
    distances=np.arange(0,20,RES/2)
    ii,jj=np.nonzero(distances[None,:]<lengths[:,None]-RES/2)
    rays=points[ii]*(distances[jj]/lengths[ii])[:,None]
    free=np.setdiff1d(np.unique(cell_ids(transform(rays,pose))),hits,assume_unique=True)
    log[free]=np.maximum(-4,log[free]+FREE)
    log[hits]=np.minimum(4,log[hits]+HIT)
    seen[free]=True;seen[hits]=True


def static_boxes(raw):
    root=ET.fromstring(raw); boxes={}
    for m in root.findall('./world/model'):
        n=m.get('name')
        if m.findtext('static')!='true':continue
        for link in m.findall('link'):
            for collision in link.findall('collision'):
                if n=='floor' and collision.find('geometry/plane') is not None:continue
                if n not in NAMES or n in boxes or link.find('pose') is not None or collision.find('pose') is not None:
                    raise ValueError('Unexpected static collision geometry')
                pose=list(map(float,m.findtext('pose').split()));size=list(map(float,collision.findtext('geometry/box/size').split()))
                if len(pose)!=6 or len(size)!=3 or any(pose[3:]) or not all(math.isfinite(v) for v in pose+size) or min(size)<=0 or not pose[2]-size[2]/2<=.18<=pose[2]+size[2]/2:
                    raise ValueError('Unexpected box at LiDAR plane')
                boxes[n]=(pose[:2],size[:2])
    if set(boxes)!=NAMES:raise ValueError('Missing reference boxes')
    return boxes


def reference(boxes):
    y,x=np.indices(SHAPE);xy=np.stack((x,y),axis=-1).reshape(-1,2)*RES+ORIGIN+RES/2
    distances=[];interior=np.zeros(len(xy),bool)
    for center,size in boxes.values():
        q=np.abs(xy-center)-np.array(size)/2
        signed=np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(np.max(q,axis=1),0)
        distances.append(np.abs(signed));interior|=signed<-.025
    # Evaluate visible-facing boundaries of the room and obstacle rather than hidden outer wall faces.
    room=(xy[:,0]>=-1.9)&(xy[:,0]<=4.55)&(np.abs(xy[:,1])<=2.4)
    surface=(np.min(distances,axis=0)<=RES/2)&room
    near=np.min(distances,axis=0)<=.10
    return surface,near,interior


def metrics(log,seen,boxes):
    surf,near,inside=reference(boxes)
    occupied=seen&(log>=math.log(.65/.35));free=seen&(log<=math.log(.35/.65))
    # Boundary coverage: any predicted occupied cell within 10 cm of a reference surface cell.
    from scipy.spatial import cKDTree
    occ_xy=np.column_stack(np.unravel_index(np.flatnonzero(occupied),SHAPE))*RES
    ref_xy=np.column_stack(np.unravel_index(np.flatnonzero(surf),SHAPE))*RES
    covered=int(np.count_nonzero(cKDTree(occ_xy).query(ref_xy)[0]<=.10+1e-12)) if len(occ_xy) else 0
    return dict(observed_cells=int(seen.sum()),unobserved_cells=int((~seen).sum()),occupied_cells=int(occupied.sum()),free_cells=int(free.sum()),ambiguous_observed_cells=int((seen&~occupied&~free).sum()),occupied_near_static_boundary=int((occupied&near).sum()),occupied_static_agreement=float((occupied&near).sum()/occupied.sum()) if occupied.any() else None,reference_surface_cells=int(surf.sum()),reference_surface_covered=covered,reference_surface_coverage=covered/int(surf.sum()),free_inside_static_boxes=int((free&inside).sum()))


def run(path, output):
    digest=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest!=ARCHIVE_SHA:raise ValueError('Archive mismatch')
    with zipfile.ZipFile(path) as z:
        names=[n for n in z.namelist() if n.endswith('.mcap')];worlds=[n for n in z.namelist() if n.endswith('/world.sdf')]
        if len(names)!=1 or len(worlds)!=1:raise ValueError('Expected one MCAP and world')
        raw=z.read(names[0]);world=z.read(worlds[0]);audit=json.loads(z.read('native-evidence/audit.json'))
    if audit['passed'] is not True:raise ValueError('Original mission not passed')
    scans,tf=read_scans(raw);streams=extract(raw)
    if len(scans)!=audit['topics']['/scan']['count'] or any(len(streams[k])!=audit['topics'][k]['count'] for k in TOPICS):raise ValueError('Topic count mismatch')
    tracks={k:prepare(streams[k]) for k in TOPICS};boxes=static_boxes(world)
    logs={k:np.zeros(np.prod(SHAPE)) for k in TOPICS};seen={k:np.zeros(np.prod(SHAPE),bool) for k in TOPICS}
    initial=None;count=0
    for t,frame,points in scans[::5]:
        poses={k:interp(track,t) for k,track in tracks.items()}
        if any(p is None for p in poses.values()):continue
        if initial is None:initial=poses.copy()
        for k in TOPICS:
            p=poses[k]
            if k!=TOPICS[2]:
                rel=delta(initial[k],p);xy=transform([rel[:2]],initial[TOPICS[2]])[0];p=(float(xy[0]),float(xy[1]),initial[TOPICS[2]][2]+rel[2])
            update(logs[k],seen[k],points,p)
        count+=1
    if count<2:raise ValueError('Insufficient common scans')
    output.mkdir(parents=True,exist_ok=True)
    reports={}
    for k in TOPICS:
        result=metrics(logs[k],seen[k],boxes)
        # Deterministic raw cell encoding: -1 unknown, 0..100 occupancy score.
        values=np.where(seen[k],np.rint(100/(1+np.exp(-logs[k]))),-1).astype('i1').reshape(SHAPE)
        name=k.strip('/').replace('/','_')+'.npy';np.save(output/name,values,allow_pickle=False)
        result.update(grid_file=name,grid_sha256=hashlib.sha256((output/name).read_bytes()).hexdigest());reports[k]=result
    return dict(scope='Offline planar inverse sensor mapping on native simulated LiDAR; known-pose reference and initial-reference-aligned estimated poses.',run_id=RUN_ID,archive_sha256=digest,mcap_sha256=hashlib.sha256(raw).hexdigest(),world_sha256=hashlib.sha256(world).hexdigest(),resolution_m=RES,origin_xy=ORIGIN.tolist(),shape_yx=list(SHAPE),scans_used=count,scan_stride=5,static_boxes=sorted(boxes),maps=reports,limitations=['Static SDF collision boundaries only; moving obstacle not in reference, so disagreement is not a pure false positive rate.','All methods use common first reference pose, then VIO/wheel relative pose or simulator truth; offline interpolation can use future samples. Assumes comparable planar body frames.','Half-cell ray sampling approximation, one update per scan per cell; prior .5, hit .7, free .3, log odds clipped to +/-4. Not calibrated probabilities.','One native simulated environment, no physical measurements, no 3D or pose graph optimization. Reference is used for known-pose mapping, not for estimating subsequent VIO/wheel poses.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(run(a.archive,a.output),indent=2,allow_nan=False))
