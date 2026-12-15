"""Simulation-only ROS 2 shadow planner. No actuator or command publishers."""
import argparse
import json
from math import atan2, hypot, isfinite
from pathlib import Path
import time

from replay_slam_map import compatible, map_model, replay_plan, stamp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
    from geometry_msgs.msg import PoseStamped
    from nav_msgs.msg import OccupancyGrid, Path as RosPath
    from std_msgs.msg import String

    args.output.parent.mkdir(parents=True, exist_ok=True)

    class Shadow(Node):
        def __init__(self, stream):
            super().__init__('aether_shadow_planner', parameter_overrides=[
                rclpy.parameter.Parameter('use_sim_time', value=True)])
            self.stream = stream
            self.latest = None
            self.sequence = 0
            self.last_plan_wall = None
            self.map_sub = self.create_subscription(OccupancyGrid, '/map', self.on_map,
                QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                           durability=DurabilityPolicy.TRANSIENT_LOCAL))
            self.plan_sub = self.create_subscription(RosPath, '/plan', self.on_plan, 5)
            self.status_pub = self.create_publisher(String, '/aether/shadow_status', 10)
            self.path_pub = self.create_publisher(RosPath, '/aether/shadow_plan', 10)

        def on_map(self, msg):
            self.latest = None
            p, q = msg.info.origin.position, msg.info.origin.orientation
            if msg.info.width * msg.info.height > 250000:
                return
            if not all(isfinite(v) for v in (p.x,p.y,q.x,q.y,q.z,q.w,msg.info.resolution)):
                return
            if abs(q.x)>1e-5 or abs(q.y)>1e-5 or abs(hypot(q.z,q.w)-1)>1e-5 or msg.info.resolution<=0:
                return
            try:
                grid = map_model(msg.info.width,msg.info.height,msg.data)
            except ValueError:
                return
            origin = (p.x,p.y,atan2(2*q.w*q.z,1-2*q.z*q.z))
            self.latest = (msg.header.frame_id,stamp(msg),origin,msg.info.resolution,grid)

        def on_plan(self, msg):
            started = time.monotonic()
            self.sequence += 1
            row = {'sequence':self.sequence,'plan_stamp_ns':stamp(msg),
                   'clock_ns':self.get_clock().now().nanoseconds,
                   'frame':msg.header.frame_id,'mode':'simulation_shadow_only'}
            out = RosPath()
            out.header = msg.header
            if self.last_plan_wall is not None and started-self.last_plan_wall < .5:
                row['status']='rate_limited'
            elif self.latest is None or not compatible(self.latest[0],self.latest[1],msg.header.frame_id,stamp(msg)):
                row['status']='no_compatible_prior_map'
            elif row['clock_ns'] < stamp(msg) or row['clock_ns']-stamp(msg)>5_000_000_000:
                row['status']='invalid_plan_clock'
            elif len(msg.poses)<2 or any(p.header.frame_id != msg.header.frame_id for p in (msg.poses[0],msg.poses[-1])):
                row['status']='invalid_plan_endpoints'
            else:
                self.last_plan_wall=started
                a,b=[p.pose.position for p in (msg.poses[0],msg.poses[-1])]
                row['map_stamp_ns']=self.latest[1]
                try:
                    result=replay_plan(self.latest[4],self.latest[2],self.latest[3],(a.x,a.y),(b.x,b.y))
                    row['status']=result['status']
                    if result['status']=='path_found':
                        row['length_m']=result['length_m']
                        for x,y in result['path_xy_m']:
                            pose=PoseStamped()
                            pose.header=msg.header
                            pose.pose.position.x=x
                            pose.pose.position.y=y
                            pose.pose.orientation.w=1.
                            out.poses.append(pose)
                except ValueError as exc:
                    row.update(status='invalid_geometry',reason=str(exc))
            row['path_points']=len(out.poses)
            row['compute_ms']=(time.monotonic()-started)*1000
            payload=json.dumps(row,allow_nan=False)
            self.stream.write(payload+'\n')
            self.stream.flush()
            status=String()
            status.data=payload
            self.status_pub.publish(status)
            # Empty path explicitly clears the previous shadow path.
            self.path_pub.publish(out)

    rclpy.init(args=[])
    try:
        with args.output.open('x') as stream:
            node=Shadow(stream)
            try:
                rclpy.spin(node)
            except (KeyboardInterrupt,rclpy.executors.ExternalShutdownException):
                pass
            finally:
                node.destroy_node()
    finally:
        if rclpy.ok():
            rclpy.shutdown()


if __name__=='__main__':
    main()
