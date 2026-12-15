"""Read only timestamp coverage of selected native PX4 ULog v1 topics."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import struct
import zipfile

MAGIC = b'ULog\x01\x12\x35\x01'
TOPICS = {'battery_status', 'vehicle_local_position', 'vehicle_status'}
SOURCES = (
    (49490779722, '7a49299b658cd95657bbdc0793af19b127e2b62ef31ed343160f6a4a0648a571'),
    (49508146645, 'db925f6a1cc7aa60970fc4c6c2a50b2e147bd9032d9bb448b9851c9dd6bd91a7'),
)


def coverage(raw):
    if len(raw)<16 or raw[:8]!=MAGIC:
        raise ValueError('Expected ULog version 1')
    formats, subscriptions = {}, {}
    stamps = defaultdict(list)
    dropouts = []
    pos = 16
    flag_seen = False
    while pos < len(raw):
        if pos+3>len(raw):
            raise ValueError('Truncated header')
        size, kind = struct.unpack_from('<Hc',raw,pos)
        end = pos+3+size
        if end>len(raw):
            raise ValueError('Truncated payload')
        data = raw[pos+3:end]
        if kind==b'B':
            if pos!=16 or size!=40 or any(data[8:]):
                raise ValueError('Unsupported flags or appended data')
            flag_seen = True
        elif kind==b'F':
            name, fields = data.decode('ascii').split(':',1)
            if name in formats:
                raise ValueError('Repeated message format')
            formats[name]=fields
        elif kind==b'A':
            instance, msg_id = struct.unpack_from('<BH',data)
            name=data[3:].decode('ascii')
            if msg_id in subscriptions:
                raise ValueError('Repeated active subscription')
            subscriptions[msg_id]=(name,instance)
        elif kind==b'R':
            subscriptions.pop(struct.unpack('<H',data)[0])
        elif kind==b'O':
            dropouts.append(struct.unpack('<H',data)[0])
        elif kind==b'D':
            msg_id=struct.unpack_from('<H',data)[0]
            name,instance=subscriptions[msg_id]
            if name in TOPICS:
                if not formats[name].startswith('uint64_t timestamp;') or len(data)<10:
                    raise ValueError('Unsupported timestamp field layout')
                stamps[(name,instance)].append(struct.unpack_from('<Q',data,2)[0])
        pos=end
    if not flag_seen:
        raise ValueError('Missing flags')
    result={}
    for (name,instance),values in sorted(stamps.items()):
        if any(a>b for a,b in zip(values,values[1:])):
            raise ValueError('Nonmonotonic selected topic timestamps')
        result[f'{name}:{instance}']={'samples':len(values),'first_us':values[0],'last_us':values[-1],
                                    'max_gap_us':max((b-a for a,b in zip(values,values[1:])),default=0)}
    if not all(name+':0' in result for name in TOPICS):
        raise ValueError('Missing expected instance 0 topic')
    return {'topics':result,'logger_dropout_messages':len(dropouts),'logger_dropout_ms':sum(dropouts),
            'position_after_last_battery_us':result['vehicle_local_position:0']['last_us']-result['battery_status:0']['last_us']}


def audit(path,run,digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError('Unexpected archive digest')
    with zipfile.ZipFile(path) as z:
        names=[n for n in z.namelist() if n.endswith('.ulg')]
        if len(names)!=1:
            raise ValueError('Expected one native ULog')
        raw=z.read(names[0])
    return {'run_id':run,'archive_sha256':digest,'ulog_path':names[0],
            'ulog_sha256':hashlib.sha256(raw).hexdigest(),**coverage(raw)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archives',nargs=2,type=Path)
    args=p.parse_args()
    print(json.dumps({'scope':'ULog v1 selected-topic timestamp coverage, not full log validation or publisher/DDS root-cause proof. Native PX4 time is not ROS receipt time.',
                      'runs':[audit(path,*source) for path,source in zip(args.archives,SOURCES)]},indent=2))


if __name__=='__main__':
    main()
