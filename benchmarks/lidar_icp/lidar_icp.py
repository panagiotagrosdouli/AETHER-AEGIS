"""Offline planar LiDAR scan matching on a pinned native ground mission.

Uses only successive raw scans for estimates. Reference is evaluation-only.
No loop closure, physical actuation, or map-accuracy claim.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import zipfile
import zlib

import numpy as np
from scipy.spatial import cKDTree

from audit_ground_rpe import MAGIC, records, string, extract, TOPICS

ARCHIVE_SHA = '696311a8e82dff73a3dab8ffdc166e895db2bdf5d925a6c99b7d3714e4e92fbf'
RUN_ID = 49524496199


def name(raw, p):
    s,p = string(raw,p)
    if not s.endswith('\0') or s.count('\0') != 1 or len(s)<2:
        raise ValueError('Invalid frame')
    return s[:-1],p


def scan_message(raw):
    if bytes(raw[:4]) != b'\x00\x01\x00\x00': raise ValueError('Unsupported CDR')
    sec,ns = struct.unpack_from('<iI',raw,4)
    if sec<0 or ns>=10**9: raise ValueError('Invalid timestamp')
    frame,p=name(raw,12);p+=(-(p-4))%4
    amin,amax,inc,dt,duration,rmin,rmax,n=struct.unpack_from('<7fI',raw,p);p+=32
    if not all(map(math.isfinite,(amin,amax,inc,dt,duration,rmin,rmax))) or inc<=0 or not 0<=rmin<rmax or not 2<=n<=10000 or p+4*n+4>len(raw):
        raise ValueError('Invalid scan geometry')
    if abs(amin+(n-1)*inc-amax)>inc+.0001: raise ValueError('Inconsistent beam angles')
    ranges=np.frombuffer(raw,'<f4',n,p).astype(float);p+=4*n
    m,=struct.unpack_from('<I',raw,p);p+=4
    if m not in (0,n) or p+4*m!=len(raw): raise ValueError('Invalid intensities')
    angle=amin+np.arange(n)*inc
    # Max-range returns treated as no observed surface, not occupied endpoints.
    valid=np.isfinite(ranges)&(ranges>=rmin)&(ranges<rmax)
    pts=np.column_stack((ranges[valid]*np.cos(angle[valid]),ranges[valid]*np.sin(angle[valid])))
    return sec*10**9+ns,frame,pts


def verify_tf(raw):
    if bytes(raw[:4])!=b'\x00\x01\x00\x00' or struct.unpack_from('<I',raw,4)[0]!=1:
        raise ValueError('Expected single static transform')
    parent,p=name(raw,16);p+=(-(p-4))%4;child,p=name(raw,p);p+=(-(p-4))%8
    if p+56!=len(raw): raise ValueError('Unexpected TF size')
    v=struct.unpack_from('<7d',raw,p)
    if (parent,child)!=('base_link','base_scan') or not np.allclose(v,(0,0,.18,0,0,0,1),rtol=0,atol=1e-8):
        raise ValueError('Expected aligned planar sensor, vertical offset 0.18 m')
    return list(v)


def read_scans(raw):
    if raw[:8]!=MAGIC or raw[-8:]!=MAGIC: raise ValueError('Invalid MCAP magic')
    schemas={}; channels={}; scans=[]; transforms=[]
    def walk(data,top):
        for k,r in records(data):
            if k==3:
                sid,=struct.unpack_from('<H',r);s,_=string(r,2)
                if sid in schemas and schemas[sid]!=s: raise ValueError('Schema conflict')
                schemas[sid]=s
            elif k==4:
                cid,sid=struct.unpack_from('<HH',r);s,p=string(r,4);enc,_=string(r,p);entry=(sid,s,enc)
                if cid in channels and channels[cid]!=entry: raise ValueError('Channel conflict')
                channels[cid]=entry
            elif k==5:
                cid,seq,log,pub=struct.unpack_from('<HIQQ',r);sid,s,enc=channels[cid]
                if s=='/scan':
                    if enc!='cdr' or schemas[sid]!='sensor_msgs/msg/LaserScan': raise ValueError('Unexpected scan schema')
                    scans.append(scan_message(r[22:]))
                elif s=='/tf_static':
                    if enc!='cdr' or schemas[sid]!='tf2_msgs/msg/TFMessage': raise ValueError('Unexpected TF schema')
                    transforms.append(verify_tf(r[22:]))
            elif k==6:
                if not top: raise ValueError('Nested chunks')
                start,end,usize,crc=struct.unpack_from('<QQQI',r);comp,p=string(r,28);size,=struct.unpack_from('<Q',r,p);body=r[p+8:]
                if comp or size!=usize or size!=len(body): raise ValueError('Unsupported chunk')
                if crc and zlib.crc32(body)!=crc: raise ValueError('Bad CRC')
                walk(body,False)
            elif k==15 and top: break
    walk(memoryview(raw)[8:-8],True)
    if len(transforms)!=1 or len(scans)<2 or any(f!='base_scan' for t,f,p in scans): raise ValueError('Missing expected scan/TF')
    if any(b[0]<=a[0] for a,b in zip(scans,scans[1:])): raise ValueError('Nonmonotonic scan')
    return scans,transforms[0]


def rigid_fit(src,dst):
    """Column-vector rotation and translation mapping source to destination."""
    src=np.asarray(src,float);dst=np.asarray(dst,float)
    if src.shape!=dst.shape or src.ndim!=2 or src.shape[1]!=2 or len(src)<3 or not (np.isfinite(src).all() and np.isfinite(dst).all()): raise ValueError('Invalid correspondences')
    a,b=src.mean(axis=0),dst.mean(axis=0)
    u,s,vt=np.linalg.svd((src-a).T@(dst-b))
    if s[0]<=1e-12 or s[1]/s[0]<1e-6: raise ValueError('Degenerate correspondences')
    R=vt.T@u.T
    if np.linalg.det(R)<0:
        vt[-1]*=-1;R=vt.T@u.T
    return R,b-R@a


def icp(src,dst,max_iter=25):
    """Map current scan into previous scan frame, identity initialization."""
    src=np.asarray(src,float);dst=np.asarray(dst,float)
    if len(src)<50 or len(dst)<50: raise ValueError('Too few scan endpoints')
    tree=cKDTree(dst);R=np.eye(2);t=np.zeros(2)
    for _ in range(max_iter):
        moved=src@R.T+t;dist,idx=tree.query(moved)
        candidates=np.flatnonzero(dist<=.25)
        if len(candidates)<50: raise ValueError('Too few nearby matches')
        # Fixed 80% trimming of accepted distances, stable tie handling.
        ids=candidates[np.argsort(dist[candidates],kind='stable')[:max(50,int(.8*len(candidates)))]]
        dR,dt=rigid_fit(moved[ids],dst[idx[ids]])
        R,t=dR@R,dR@t+dt
        if np.linalg.norm(dt)<1e-5 and abs(math.atan2(dR[1,0],dR[0,0]))<1e-5: break
    moved=src@R.T+t;dist,_=tree.query(moved);good=dist<=.25
    if good.sum()<50: raise ValueError('Final correspondence failure')
    return R,t,float(np.sqrt(np.mean(dist[good]**2))),float(np.mean(good))


def trajectory(scans):
    R=np.eye(2);t=np.zeros(2);out=[];res=[];fractions=[];fail=[]
    for i,(stamp,frame,pts) in enumerate(scans):
        if i:
            if stamp-scans[i-1][0]>200_000_000: raise ValueError('Scan gap exceeds 200 ms')
            try:
                dR,dt,r,f=icp(pts,scans[i-1][2]);t=t+R@dt;R=R@dR;res.append(r);fractions.append(f)
            except ValueError as exc:
                fail.append({'stamp_ns':stamp,'error':str(exc)})
                # No fabricated pose or integration after a broken chain.
                break
        out.append((stamp,(float(t[0]),float(t[1]),math.atan2(R[1,0],R[0,0])),('icp_origin','base_scan')))
    return out,dict(successful_pairs=len(res),failures=fail,median_fit_rmse_m=float(np.median(res)) if res else None,median_inlier_fraction=float(np.median(fractions)) if fractions else None)


def run(path):
    digest=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest!=ARCHIVE_SHA: raise ValueError('Archive SHA mismatch')
    with zipfile.ZipFile(path) as z:
        names=[n for n in z.namelist() if n.endswith('.mcap')]
        if len(names)!=1: raise ValueError('Expected one MCAP')
        raw=z.read(names[0]);audit=json.loads(z.read('native-evidence/audit.json'))
    if audit['passed'] is not True: raise ValueError('Expected native mission pass')
    scans,tf=read_scans(raw);streams=extract(raw)
    if len(scans)!=audit['topics']['/scan']['count'] or any(len(streams[k])!=audit['topics'][k]['count'] for k in TOPICS): raise ValueError('Native topic count mismatch')
    poses,fit=trajectory(scans)
    # Compare on common endpoints by replacing the first comparator only; original VIO is evaluated separately.
    if fit['failures']: raise ValueError('ICP chain stopped: '+json.dumps(fit))
    interval=[max(audit['trajectory']['mission_observation_interval_ns'][0],poses[0][0]),min(audit['trajectory']['mission_observation_interval_ns'][1],poses[-1][0])]
    from audit_ground_rpe import prepare,interp,error,HORIZONS
    tracks={k:prepare(v) for k,v in {**streams,'/lidar_icp':poses}.items()}
    result=[]
    for h in HORIZONS:
        ns=h*10**9; errors={k:[] for k in ('/lidar_icp',*TOPICS[:2])};attempted=0
        for t in range(interval[0],interval[1]-ns+1,ns):
            attempted+=1;points={k:(interp(v,t),interp(v,t+ns)) for k,v in tracks.items()}
            if any(a is None or b is None for a,b in points.values()):continue
            for k in errors:errors[k].append(error(*points[k],*points[TOPICS[2]]))
        n=len(errors['/lidar_icp'])
        if not n: raise ValueError('No common comparison windows')
        result.append(dict(horizon_s=h,attempted=attempted,matched=n,models={k:dict(translation_rmse_m=math.sqrt(sum(x*x for x,y in v)/n),yaw_rmse_deg=math.sqrt(sum(y*y for x,y in v)/n)) for k,v in errors.items()}))
    return dict(scope='Offline planar scan-to-scan odometry on a new native simulated mission; no loop closure or physical SLAM claim.',run_id=RUN_ID,archive_sha256=digest,mcap_sha256=hashlib.sha256(raw).hexdigest(),scan_count=len(scans),beam_endpoints_min=min(len(p) for t,f,p in scans),beam_endpoints_max=max(len(p) for t,f,p in scans),static_base_to_scan_xyz_xyzw=tf,pose_count=len(poses),fit=fit,interval_ns=interval,results=result,limitations=['Raw /scan includes moving obstacles. Identity initialization, fixed 0.25 m correspondence limit, 80% trimming, at most 25 iterations. No map optimization or loop closure.','Ground truth used only for evaluation. Shared nonoverlapping simulator-time windows; max interpolation bracket 100 ms. Planar base_footprint equivalence assumed, not independently verified.','One repeated scripted native environment, no physical data or independent environment generalization. Fit residual is not ground truth error.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);print(json.dumps(run(p.parse_args().archive),indent=2,allow_nan=False))
