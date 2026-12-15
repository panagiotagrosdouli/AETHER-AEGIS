"""Offline planar relative-pose comparison on original native ground recordings."""
import argparse
import bisect
import hashlib
import json
import math
from pathlib import Path
import struct
import zipfile
import zlib

ARCHIVES = {
    '49490416145': 'ed8db776d62be3d7b4a476e11de425ad7c2a48bdf18467beae5a334175a14659',
    '49508146618': 'd9077be2ccc6a254135ffacfd78733b059dfc8fc7f3e9afdfe7b215017b36deb',
    '49508717128': 'aebc631af1c9dd2b7c56b0927e7b5055e31187ad4179684f2e06dc0171abeac1',
}
TOPICS = ('/nav/odom', '/wheel/odom', '/ground_truth/odom')
HORIZONS = (1, 2, 5)
GAP_NS = 100_000_000
MAGIC = b'\x89MCAP0\r\n'


def records(raw):
    p = 0
    while p < len(raw):
        if p+9 > len(raw):
            raise ValueError('Truncated record header')
        k, size = struct.unpack_from('<BQ', raw, p)
        end = p+9+size
        if end > len(raw):
            raise ValueError('Truncated record')
        yield k, raw[p+9:end]
        p = end


def string(raw, p):
    n, = struct.unpack_from('<I', raw, p)
    if p+4+n > len(raw):
        raise ValueError('Truncated string')
    return bytes(raw[p+4:p+4+n]).decode('utf8'), p+4+n


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def odom(raw):
    if bytes(raw[:4]) != b'\x00\x01\x00\x00':
        raise ValueError('Unsupported CDR encoding')
    sec, ns = struct.unpack_from('<iI', raw, 4)
    if sec < 0 or ns >= 10**9:
        raise ValueError('Invalid timestamp')
    frame, p = string(raw, 12)
    p += (-(p-4)) % 4
    child, p = string(raw, p)
    p += (-(p-4)) % 8
    if not all(s.endswith('\0') and s.count('\0') == 1 and len(s)>1 for s in (frame, child)):
        raise ValueError('Invalid frame')
    x,y,z,qx,qy,qz,qw = struct.unpack_from('<7d',raw,p)
    if not all(map(math.isfinite,(x,y,z,qx,qy,qz,qw))) or abs(qx*qx+qy*qy+qz*qz+qw*qw-1)>1e-3:
        raise ValueError('Invalid pose')
    yaw=math.atan2(2*(qw*qz+qx*qy),1-2*(qy*qy+qz*qz))
    return sec*10**9+ns,(x,y,yaw), (frame[:-1],child[:-1])


def extract(raw):
    if raw[:8]!=MAGIC or raw[-8:]!=MAGIC:
        raise ValueError('Invalid MCAP magic')
    channels={};schemas={};streams={k:[] for k in TOPICS}
    def scan(data,top):
        for k,r in records(data):
            if k==3:
                sid,=struct.unpack_from('<H',r);name,_=string(r,2)
                if sid in schemas and schemas[sid]!=name: raise ValueError('Schema conflict')
                schemas[sid]=name
            elif k==4:
                cid,sid=struct.unpack_from('<HH',r);name,p=string(r,4);enc,_=string(r,p)
                entry=(sid,name,enc)
                if cid in channels and channels[cid]!=entry: raise ValueError('Channel conflict')
                channels[cid]=entry
            elif k==5:
                cid,seq,log,pub=struct.unpack_from('<HIQQ',r);sid,name,enc=channels[cid]
                if name in streams:
                    if enc!='cdr' or schemas[sid]!='nav_msgs/msg/Odometry': raise ValueError('Unsupported odometry schema')
                    streams[name].append(odom(r[22:]))
            elif k==6:
                if not top: raise ValueError('Nested chunks')
                start,end,usize,crc=struct.unpack_from('<QQQI',r);comp,p=string(r,28);size,=struct.unpack_from('<Q',r,p);body=r[p+8:]
                if comp or size!=usize or size!=len(body): raise ValueError('Unsupported chunk')
                if crc and zlib.crc32(body)!=crc: raise ValueError('Bad CRC')
                scan(body,False)
            elif k==15 and top:
                break
    scan(memoryview(raw)[8:-8],True)
    return streams


def prepare(rows):
    poses={}; frames=set()
    for t,p,f in rows:
        frames.add(f)
        if t in poses and poses[t]!=p:
            raise ValueError('Conflicting poses at identical timestamp')
        poses[t]=p
    if len(frames)!=1 or len(poses)<2:
        raise ValueError('Mixed frames or insufficient poses')
    stamps=sorted(poses)
    return stamps,[poses[t] for t in stamps],list(next(iter(frames)))


def interp(track,t):
    stamps,poses,_=track
    i=bisect.bisect_left(stamps,t)
    if i<len(stamps) and stamps[i]==t: return poses[i]
    if i==0 or i==len(stamps) or stamps[i]-stamps[i-1]>GAP_NS: return None
    a,b=poses[i-1],poses[i];w=(t-stamps[i-1])/(stamps[i]-stamps[i-1])
    return a[0]+w*(b[0]-a[0]),a[1]+w*(b[1]-a[1]),wrap(a[2]+w*wrap(b[2]-a[2]))


def delta(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; c,s=math.cos(a[2]),math.sin(a[2])
    return c*dx+s*dy,-s*dx+c*dy,wrap(b[2]-a[2])


def error(a,b,c,d):
    p,q=delta(a,b),delta(c,d)
    return math.hypot(p[0]-q[0],p[1]-q[1]),abs(math.degrees(wrap(p[2]-q[2])))


def summarize(streams, interval):
    tracks={k:prepare(streams[k]) for k in TOPICS}
    reports=[]
    for h in HORIZONS:
        ns=h*10**9; errors={k:[] for k in TOPICS[:2]}; attempted=0
        # All models evaluated on the same fixed, nonoverlapping simulator-time windows.
        for t in range(interval[0],interval[1]-ns+1,ns):
            attempted+=1
            points={k:(interp(v,t),interp(v,t+ns)) for k,v in tracks.items()}
            if any(a is None or b is None for a,b in points.values()): continue
            for k in errors: errors[k].append(error(*points[k],*points[TOPICS[2]]))
        n=len(errors[TOPICS[0]])
        if n==0: raise ValueError('No common matched windows')
        stats={k:dict(translation_rmse_m=math.sqrt(sum(x*x for x,y in v)/n),yaw_rmse_deg=math.sqrt(sum(y*y for x,y in v)/n),translation_max_m=max(x for x,y in v)) for k,v in errors.items()}
        reports.append(dict(horizon_s=h,attempted=attempted,matched=n,models=stats))
    return dict(interval_ns=interval,streams={k:dict(records=len(streams[k]),unique_stamps=len(tracks[k][0]),frames=tracks[k][2]) for k in TOPICS},results=reports)


def run(paths):
    reports={}
    for path in paths:
        digest=hashlib.sha256(Path(path).read_bytes()).hexdigest()
        run_id=next((k for k,v in ARCHIVES.items() if v==digest),None)
        if run_id is None or run_id in reports: raise ValueError('Unknown or duplicate archive')
        with zipfile.ZipFile(path) as z:
            names=[n for n in z.namelist() if n.endswith('.mcap')]
            if len(names)!=1: raise ValueError('Expected one MCAP')
            raw=z.read(names[0]); audit=json.loads(z.read('native-evidence/audit.json'))
        streams=extract(raw)
        if any(len(streams[k])!=audit['topics'][k]['count'] for k in TOPICS): raise ValueError('Recorded count mismatch')
        reports[run_id]=dict(archive_sha256=digest,mcap_sha256=hashlib.sha256(raw).hexdigest(),**summarize(streams,audit['trajectory']['mission_observation_interval_ns']))
        del raw
    if set(reports)!=set(ARCHIVES): raise ValueError('All three archives required')
    return dict(scope='Planar relative pose error of recorded navigation odometry versus wheel odometry and simulation reference; not new VIO execution.',runs=reports,limitations=['No fitted global alignment; relative motion expressed in each initial body frame. Assumes planar body axes/origins are comparable; base_link versus base_footprint extrinsics not independently verified.','Linear XY and shortest-arc yaw interpolation, max bracket 100 ms; offline future endpoints only. No covariance or NEES claim.','Same scripted ground environment, one visual-dropout run; windows within runs dependent, no population inference.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archives',nargs=3,type=Path)
    print(json.dumps(run(p.parse_args().archives),indent=2,allow_nan=False))
