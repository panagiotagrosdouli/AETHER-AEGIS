"""Offline corner/forward-backward tracking audit, not a VIO estimator."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile
import zlib
import cv2
import numpy as np
from audit_ground_rpe import ARCHIVES, MAGIC, records, string

PINNED = {k: ARCHIVES[k] for k in ('49508146618',)}
PINNED['49524496199'] = '696311a8e82dff73a3dab8ffdc166e895db2bdf5d925a6c99b7d3714e4e92fbf'
TOPIC = '/camera/left/image_raw'


def decode_image(raw):
    if bytes(raw[:4]) != b'\x00\x01\x00\x00': raise ValueError('Unsupported CDR')
    sec,ns=struct.unpack_from('<iI',raw,4)
    if sec<0 or ns>=10**9: raise ValueError('Invalid stamp')
    frame,p=string(raw,12);p+=(-(p-4))%4
    h,w=struct.unpack_from('<II',raw,p);enc,p=string(raw,p+8)
    if frame!='aegis_robot/base_link/left\0' or enc!='rgb8\0' or (h,w)!=(240,320) or raw[p]!=0: raise ValueError('Unexpected image layout')
    p+=1;p+=(-(p-4))%4;step,n=struct.unpack_from('<II',raw,p);p+=8
    if step!=w*3 or n!=h*step or p+n!=len(raw): raise ValueError('Invalid image size')
    rgb=np.frombuffer(raw[p:],np.uint8).reshape(h,w,3)
    return sec*10**9+ns,cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)


def images(raw):
    if raw[:8]!=MAGIC or raw[-8:]!=MAGIC: raise ValueError('Bad MCAP magic')
    schemas={};channels={};rows=[]
    def walk(data,top):
        for k,r in records(data):
            if k==3:
                sid,=struct.unpack_from('<H',r);name,_=string(r,2);schemas[sid]=name
            elif k==4:
                cid,sid=struct.unpack_from('<HH',r);name,p=string(r,4);enc,_=string(r,p);entry=(sid,name,enc)
                if cid in channels and channels[cid]!=entry: raise ValueError('Conflicting channel')
                channels[cid]=entry
            elif k==5:
                cid,=struct.unpack_from('<H',r);sid,name,enc=channels[cid]
                if name==TOPIC:
                    if schemas[sid]!='sensor_msgs/msg/Image' or enc!='cdr': raise ValueError('Unexpected schema')
                    rows.append(decode_image(r[22:]))
            elif k==6:
                if not top: raise ValueError('Nested chunks')
                _,_,usize,crc=struct.unpack_from('<QQQI',r);comp,p=string(r,28);size,=struct.unpack_from('<Q',r,p);body=r[p+8:]
                if comp or size!=usize or size!=len(body) or (crc and zlib.crc32(body)!=crc): raise ValueError('Invalid chunk')
                walk(body,False)
            elif k==15 and top: break
    walk(memoryview(raw)[8:-8],True)
    if len(rows)<2 or any(b[0]<=a[0] for a,b in zip(rows,rows[1:])): raise ValueError('Invalid image timestamps')
    return rows


def corners(gray):
    return cv2.goodFeaturesToTrack(gray,300,.01,5,blockSize=3)


def tracked(a,b,p):
    if p is None: return 0
    params=dict(winSize=(21,21),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,30,.01))
    q,s,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,**params)
    if q is None or s is None:return 0
    r,t,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,**params)
    if r is None or t is None:return 0
    q=q.reshape(-1,2);r=r.reshape(-1,2);p=p.reshape(-1,2)
    valid=(s.ravel()==1)&(t.ravel()==1)&np.isfinite(q).all(1)&np.isfinite(r).all(1)&(np.linalg.norm(r-p,axis=1)<=1.)
    valid&=(q[:,0]>=0)&(q[:,0]<b.shape[1])&(q[:,1]>=0)&(q[:,1]<b.shape[0])
    return int(valid.sum())


def summarize(rows,start,end):
    if end<=start: raise ValueError('Invalid interval')
    frames=[(t,g) for t,g in rows if start<=t<end]
    if len(frames)<2: raise ValueError('Too few frames')
    counts=[];survivors=[];attempts=[];duplicates=0
    prev=None;points=None
    for t,g in frames:
        p=corners(g);counts.append(0 if p is None else len(p))
        if prev is not None:
            if t-prev[0]>200_000_000: raise ValueError('Image gap')
            duplicates+=int(np.array_equal(prev[1],g));attempts.append(0 if points is None else len(points));survivors.append(tracked(prev[1],g,points))
        prev=(t,g);points=p
    return dict(frames=len(frames),pairs=len(survivors),identical_consecutive_gray=duplicates,median_corners=float(np.median(counts)),min_corners=min(counts),tracked_points=sum(survivors),attempted_points=sum(attempts),pooled_fb_survival=sum(survivors)/sum(attempts) if sum(attempts) else None,median_tracks=float(np.median(survivors)))


def run(paths):
    cv2.setNumThreads(1);cv2.setRNGSeed(7);results={}
    for path in paths:
        digest=hashlib.sha256(path.read_bytes()).hexdigest();key=next((k for k,v in PINNED.items() if v==digest),None)
        if key is None or key in results: raise ValueError('Unknown or duplicate archive')
        with zipfile.ZipFile(path) as z:
            names=[n for n in z.namelist() if n.endswith('.mcap')]
            if len(names)!=1: raise ValueError('Expected one MCAP')
            raw=z.read(names[0]);audit=json.loads(z.read('native-evidence/audit.json'))
            if audit['passed'] is not True: raise ValueError('Original mission gate failed')
            reports=[n for n in z.namelist() if n.endswith('/dropout_report.json')]
            dropout=json.loads(z.read(reports[0])) if reports else None
        rows=images(raw)
        if len(rows)!=audit['topics'][TOPIC]['count']: raise ValueError('Image count mismatch')
        phases={'whole_recording':(rows[0][0],rows[-1][0]+1)}
        if dropout:
            a,b=dropout['dropout_start_ns'],dropout['dropout_end_ns'];d=b-a
            phases.update(before=(a-d,a),during=(a,b),after=(b,b+d))
        results[key]=dict(archive_sha256=digest,mcap_sha256=hashlib.sha256(raw).hexdigest(),phase_intervals_ns={k:list(v) for k,v in phases.items()},metrics={k:summarize(rows,*v) for k,v in phases.items()})
    if set(results)!=set(PINNED):raise ValueError('Both original recordings required')
    return dict(scope='Offline left-camera corner and forward-backward optical flow audit of native simulated images.',runs=results,limitations=['Shi-Tomasi corners redetected every frame, fixed LK forward/backward error <=1 pixel; no stereo geometry or motion truth validation.','Dropout phases use recorded estimator dropout interval, not a camera blackout claim. Equal-duration neighboring windows are descriptive, not independent samples.','Tracks and images are simulated; no physical camera or VIO accuracy claim.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archives',nargs=2,type=Path);print(json.dumps(run(p.parse_args().archives),indent=2,allow_nan=False))
