"""Read uncompressed native ROS 2 MCAP records and audit /clock and battery.
https://mcap.dev/spec — deliberately rejects compressed chunks, not a general reader.
"""
import argparse
import collections
import hashlib
import json
import struct
import zipfile
import zlib
from statistics import median

MAGIC = b'\x89MCAP0\r\n'

def records(raw):
    p = 0
    while p < len(raw):
        if p+9 > len(raw): raise ValueError('Truncated record header')
        k, n = struct.unpack_from('<BQ', raw, p)
        end = p+9+n
        if end>len(raw): raise ValueError('Truncated record')
        yield k, raw[p+9:end]
        p=end

def string(raw,p):
    n,=struct.unpack_from('<I',raw,p)
    if p+4+n>len(raw): raise ValueError('Truncated string')
    return raw[p+4:p+4+n].decode('utf8'),p+4+n


def audit(raw):
    if raw[:8]!=MAGIC or raw[-8:]!=MAGIC: raise ValueError('Bad MCAP magic')
    channels={}; counts=collections.Counter(); times=collections.defaultdict(list); clock=[]; chunks=0; crc_checked=0
    def scan(stream,top):
        nonlocal chunks,crc_checked
        for k,r in records(stream):
            if k==4:
                cid,sid=struct.unpack_from('<HH',r);name,p=string(r,4);encoding,p=string(r,p)
                if cid in channels and channels[cid]!=(name,encoding): raise ValueError('Conflicting channel')
                channels[cid]=(name,encoding)
            elif k==5:
                cid,seq,log,pub=struct.unpack_from('<HIQQ',r);name,encoding=channels[cid];counts[name]+=1;times[name].append(log)
                if name=='/clock':
                    if encoding!='cdr' or len(r)!=34 or r[22:26]!=b'\x00\x01\x00\x00': raise ValueError('Unsupported /clock payload')
                    sec,nsec=struct.unpack_from('<iI',r,26)
                    if nsec>=10**9: raise ValueError('Invalid nanoseconds')
                    clock.append((log,sec*10**9+nsec))
            elif k==6:
                if not top: raise ValueError('Nested chunks')
                start,end,usize,crc=struct.unpack_from('<QQQI',r);compression,p=string(r,28);size,=struct.unpack_from('<Q',r,p);data=r[p+8:]
                if compression or size!=len(data) or size!=usize: raise ValueError('Unsupported chunk or size mismatch')
                if crc:
                    if zlib.crc32(data)!=crc: raise ValueError('CRC mismatch')
                    crc_checked+=1
                chunks+=1;scan(data,False)
            elif k==15 and top:
                # DataEnd: summary repeats channels, but contains no data messages.
                break
    scan(raw[8:-8],True)
    clock.sort();bat=sorted(times['/fmu/out/battery_status_v1']);first=clock[0][0];last=clock[-1][0]
    def gap(xs):return [(b-a)/1e9 for a,b in zip(xs,xs[1:])]
    sim=[c[1] for c in clock];wall=[c[0] for c in clock]
    if len(clock)<2 or len(bat)<2: raise ValueError('Insufficient samples')
    return dict(mcap_sha256=hashlib.sha256(raw).hexdigest(),messages=sum(counts.values()),topic_counts=dict(sorted(counts.items())),chunks=chunks,crc_checked=crc_checked,clock_log_span_s=(last-first)/1e9,clock_sim_span_s=(sim[-1]-sim[0])/1e9,clock_sim_to_log_ratio=(sim[-1]-sim[0])/(last-first),clock_backwards_count=sum(x<0 for x in gap(sim)),clock_median_log_gap_s=median(gap(wall)),battery_log_gap_s=gap(bat),battery_log_relative_first_clock_s=[(b-first)/1e9 for b in bat],limitations=['Log timestamps are recorder timestamps; no exact PX4 boot-to-ROS mapping established.', 'Ratio is average clock advancement over recorded log-time span, not a causal attribution of DDS behavior.', 'Only uncompressed MCAP and little-endian ROS Clock CDR supported.'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive');a=p.parse_args()
    with zipfile.ZipFile(a.archive) as z:
        names=[n for n in z.namelist() if n.endswith('.mcap')]
        if len(names)!=1: raise ValueError('Expected exactly one MCAP')
        print(json.dumps(audit(z.read(names[0])),indent=2,allow_nan=False))
