"""Offline AETHER path search on recorded ROS 2 SLAM maps, never publish commands."""
import argparse
import json
from math import atan2, cos, floor, hypot, isfinite, sin
from pathlib import Path

from aether_aegis.voxel import VoxelMap
from aether_aegis.footprint import erode_free


def world_cell(x, y, origin, resolution):
    ox, oy, yaw = origin
    if not all(isfinite(v) for v in (x, y, ox, oy, yaw, resolution)) or resolution <= 0:
        raise ValueError('Invalid map geometry')
    dx, dy = x - ox, y - oy
    return (floor((cos(yaw)*dx + sin(yaw)*dy)/resolution),
            floor((-sin(yaw)*dx + cos(yaw)*dy)/resolution), 0)


def map_model(width, height, data):
    if type(width) is not int or type(height) is not int or width <= 0 or height <= 0 or len(data) != width*height:
        raise ValueError('Invalid map dimensions')
    if any(v < -1 or v > 100 for v in data):
        raise ValueError('Invalid occupancy values')
    free = {(i % width, i // width, 0) for i, v in enumerate(data) if v == 0}
    occupied = {(i % width, i // width, 0) for i, v in enumerate(data) if v >= 65}
    return VoxelMap((width, height, 1), free, occupied)


def replay_plan(grid, origin, resolution, start, goal):
    a, b = [world_cell(*point, origin, resolution) for point in (start, goal)]
    if a not in grid.free or b not in grid.free:
        return {'status': 'endpoint_not_observed_free', 'start': a, 'goal': b}
    path = grid.path(a, b)
    if path is None:
        return {'status': 'no_known_free_path', 'start': a, 'goal': b}
    if not all(c in grid.free for c in path) or any(sum(abs(x-y) for x,y in zip(a,b)) != 1 for a,b in zip(path,path[1:])):
        raise ValueError('Planner violated discrete map constraints')
    ox, oy, yaw = origin
    points = [(ox + resolution*(cos(yaw)*(i+.5)-sin(yaw)*(j+.5)),
               oy + resolution*(sin(yaw)*(i+.5)+cos(yaw)*(j+.5))) for i,j,_ in path]
    return {'status': 'path_found', 'start': a, 'goal': b, 'cells': path,
            'path_xy_m': points, 'length_m': (len(path)-1)*resolution}


def compatible(map_frame, map_stamp, plan_frame, plan_stamp):
    return bool(map_frame and map_frame == plan_frame and 0 < map_stamp <= plan_stamp and plan_stamp-map_stamp <= 5_000_000_000)


def stamp(msg):
    return msg.header.stamp.sec*10**9 + msg.header.stamp.nanosec


def read_bag(path, footprint_radius_m=0.):
    import rosbag2_py
    from rclpy.serialization import deserialize_message
    from rosidl_runtime_py.utilities import get_message

    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=str(path), storage_id='mcap'), rosbag2_py.ConverterOptions('cdr','cdr'))
    names = {'/map', '/plan'}
    types = {x.name: get_message(x.type) for x in reader.get_all_topics_and_types() if x.name in names}
    if set(types) != names:
        raise ValueError('Required recorded map/plan topics missing')
    reader.set_filter(rosbag2_py.StorageFilter(topics=sorted(names)))
    latest = None
    rows = []
    while reader.has_next():
        topic, raw, receipt_ns = reader.read_next()
        msg = deserialize_message(raw, types[topic])
        if topic == '/map':
            p, q = msg.info.origin.position, msg.info.origin.orientation
            if not all(isfinite(v) for v in (q.x,q.y,q.z,q.w)) or abs(q.x)>1e-5 or abs(q.y)>1e-5 or abs(hypot(q.z,q.w)-1)>1e-5:
                raise ValueError('Nonplanar or invalid map orientation')
            origin = (p.x,p.y,atan2(2*q.w*q.z,1-2*q.z*q.z))
            grid = map_model(msg.info.width,msg.info.height,msg.data)
            if footprint_radius_m:
                grid.free = erode_free(grid.free, msg.info.resolution, footprint_radius_m)
            latest = (msg.header.frame_id,stamp(msg),receipt_ns,origin,msg.info.resolution,grid)
            continue
        row = {'plan_stamp_ns':stamp(msg),'receipt_ns':receipt_ns}
        if latest is None or latest[2] > receipt_ns or not compatible(latest[0],latest[1],msg.header.frame_id,stamp(msg)):
            row['status']='no_compatible_prior_map'
        elif len(msg.poses)<2 or any(p.header.frame_id != msg.header.frame_id for p in (msg.poses[0],msg.poses[-1])):
            row['status']='invalid_plan_endpoints'
        else:
            a,b = [p.pose.position for p in (msg.poses[0],msg.poses[-1])]
            row.update(replay_plan(latest[5],latest[3],latest[4],(a.x,a.y),(b.x,b.y)))
            row['map_stamp_ns']=latest[1]
        rows.append(row)
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bag',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    rows=read_bag(args.bag)
    counts={s:sum(r['status']==s for r in rows) for s in sorted({r['status'] for r in rows})}
    report={'scope':'Offline point-cell planning using recorded SLAM maps and Nav2 plan endpoints; not live planning or collision safety',
            'counts':counts,'plans':rows,'passed':counts.get('path_found',0)>0}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='plans'},indent=2))
    return 0 if report['passed'] else 1


if __name__=='__main__':
    raise SystemExit(main())
