"""Read-only header synchronization audit of a pinned native ground MCAP."""
import argparse
import bisect
import collections
import hashlib
import json
from pathlib import Path
import struct
import zipfile
import zlib

MAGIC = b'\x89MCAP0\r\n'
ARCHIVE_SHA = 'ed8db776d62be3d7b4a476e11de425ad7c2a48bdf18467beae5a334175a14659'
SELECTED = ('/camera/left/image_raw', '/camera/right/image_raw', '/imu/data', '/scan', '/wheel/odom')


def records(raw):
    p = 0
    while p < len(raw):
        if p+9 > len(raw): raise ValueError('Truncated header')
        k, n = struct.unpack_from('<BQ', raw, p)
        end = p+9+n
        if end > len(raw): raise ValueError('Truncated record')
        yield k, raw[p+9:end]
        p = end


def string(raw, p):
    n, = struct.unpack_from('<I', raw, p)
    if p+4+n > len(raw): raise ValueError('Truncated string')
    return bytes(raw[p+4:p+4+n]).decode('utf8'), p+4+n


def header(raw):
    if len(raw)<17 or bytes(raw[:4])!=b'\x00\x01\x00\x00': raise ValueError('Unsupported CDR header')
    sec, ns, length = struct.unpack_from('<iII', raw, 4)
    if sec<0 or ns>=10**9 or length<1 or 16+length>len(raw) or raw[15+length]!=0:
        raise ValueError('Invalid ROS header')
    frame=bytes(raw[16:15+length]).decode('utf8')
    if not frame or '\x00' in frame: raise ValueError('Invalid frame')
    return sec*10**9+ns, frame


def extract(raw):
    if raw[:8]!=MAGIC or raw[-8:]!=MAGIC: raise ValueError('Bad MCAP magic')
    channels={}; counts=collections.Counter(); streams=collections.defaultdict(list); clocks=[]; chunks=0; crcs=0
    def scan(stream,top):
        nonlocal chunks,crcs
        for k,r in records(stream):
            if k==4:
                cid,sid=struct.unpack_from('<HH',r);name,p=string(r,4);encoding,p=string(r,p)
                if cid in channels and channels[cid]!=(name,encoding): raise ValueError('Conflicting channel')
                channels[cid]=(name,encoding)
            elif k==5:
                cid,seq,log,pub=struct.unpack_from('<HIQQ',r);name,encoding=channels[cid];counts[name]+=1
                if name in SELECTED:
                    if encoding!='cdr': raise ValueError('Unsupported encoding')
                    stamp,frame=header(r[22:]);streams[name].append((stamp,log,frame))
                elif name=='/clock':
                    if encoding!='cdr' or len(r)!=34 or bytes(r[22:26])!=b'\x00\x01\x00\x00': raise ValueError('Invalid clock')
                    sec,ns=struct.unpack_from('<iI',r,26)
                    if sec<0 or ns>=10**9: raise ValueError('Invalid clock stamp')
                    clocks.append((log,sec*10**9+ns))
            elif k==6:
                if not top: raise ValueError('Nested chunks')
                start,end,usize,crc=struct.unpack_from('<QQQI',r);comp,p=string(r,28);size,=struct.unpack_from('<Q',r,p);data=r[p+8:]
                if comp or size!=len(data) or size!=usize: raise ValueError('Unsupported chunk')
                if crc:
                    if zlib.crc32(data)!=crc: raise ValueError('CRC mismatch')
                    crcs+=1
                chunks+=1;scan(data,False)
            elif k==15 and top: break
    scan(memoryview(raw)[8:-8],True)
    return counts,streams,clocks,chunks,crcs


def summarize(streams):
    info={}; unique={}
    for name in SELECTED:
        rows=sorted(streams[name],key=lambda x:x[1]); stamps=[r[0] for r in rows]
        if len(stamps)<2: raise ValueError('Insufficient '+name)
        keys=sorted(set(stamps));unique[name]=keys
        if len(keys)<2: raise ValueError('Insufficient unique stamps '+name)
        gaps=[b-a for a,b in zip(keys,keys[1:])]
        info[name]=dict(count=len(rows),unique_stamps=len(keys),duplicates=len(rows)-len(keys),backwards_in_log_order=sum(b<a for a,b in zip(stamps,stamps[1:])),frames=sorted(set(r[2] for r in rows)),first_stamp_ns=keys[0],last_stamp_ns=keys[-1],median_gap_ms=sorted(gaps)[len(gaps)//2]/1e6,max_gap_ms=max(gaps)/1e6)
    left,right,imu,scan,wheel=(unique[k] for k in SELECTED)
    shared=sorted(set(left)&set(right));counts=[]
    for a,b in zip(shared,shared[1:]): counts.append(bisect.bisect_right(imu,b)-bisect.bisect_right(imu,a))
    def nearest(xs,t):
        i=bisect.bisect_left(xs,t)
        return min(abs(xs[j]-t) for j in (i-1,i) if 0<=j<len(xs))/1e6
    def offsets(xs):
        vals=sorted(nearest(xs,t) for t in shared)
        return dict(n=len(vals),median_ms=vals[len(vals)//2],max_ms=vals[-1])
    if len(shared)<2: raise ValueError('Insufficient exact stereo pairs')
    return dict(streams=info,stereo_exact_pairs=len(shared),unpaired_left=len(left)-len(shared),unpaired_right=len(right)-len(shared),imu_between_stereo_pairs=dict(intervals=len(counts),min=min(counts),max=max(counts),empty=sum(x==0 for x in counts),histogram=dict(sorted(collections.Counter(counts).items()))),nearest_imu=offsets(imu),nearest_scan=offsets(scan),nearest_wheel=offsets(wheel))


def run(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda: f.read(1024*1024),b''): h.update(block)
    digest=h.hexdigest()
    if digest!=ARCHIVE_SHA: raise ValueError('Archive mismatch')
    with zipfile.ZipFile(path) as z:
        names=[n for n in z.namelist() if n.endswith('.mcap')]
        if len(names)!=1: raise ValueError('Expected one MCAP')
        raw=z.read(names[0]); expected=json.loads(z.read('native-evidence/audit.json'))['topics']
    counts,streams,clocks,chunks,crcs=extract(raw)
    if dict(counts)!={k:v['count'] for k,v in expected.items()}: raise ValueError('Topic count mismatch')
    clocks.sort(); sim=[c[1] for c in clocks]
    return dict(scope='Native simulated ground sensor header timing; no real-world calibration or latency claim.',run_id=49490416145,archive_sha256=digest,mcap_sha256=hashlib.sha256(raw).hexdigest(),messages=sum(counts.values()),chunks=chunks,crc_checked=crcs,clock_count=len(sim),clock_backwards_in_log_order=sum(b<a for a,b in zip(sim,sim[1:])),clock_span_s=(max(sim)-min(sim))/1e9,**summarize(streams),limitations=['Exact ROS header timestamp association; not hardware trigger verification or image content validation.','Nearest sample association may use future measurements and is offline only.','Frame names recorded, no intrinsic/extrinsic calibration or TF validity claim.','MCAP parser restricted to uncompressed chunks and little-endian ROS CDR.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path)
    print(json.dumps(run(p.parse_args().archive),indent=2,allow_nan=False))
