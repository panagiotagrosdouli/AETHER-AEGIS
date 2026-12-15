# Native AETHER shadow-planning increment

A separate ROS 2 node subscribes to actual SLAM Toolbox OccupancyGrid and Nav2 Path messages in the pinned native dynamic Gazebo mission (ROS domain 82). It reuses the central observed-free point-cell planner, rejects unmatched frames, future/stale stamps and unknown endpoints, rate-limits heavy requests, and publishes only /aether/shadow_plan and /aether/shadow_status. It never publishes actuator commands, never replaces Nav2, and never subscribes to ground truth. Every received plan is recorded in JSONL, including rejected or rate-limited requests. No footprint, dynamic feasibility, covariance calibration or collision safety claim follows from a shadow path.

The native mission must pass its existing independent audit AND at least one valid shadow path must be recorded. Five synthetic audit fixtures are configured to run before native execution; not yet executed at submission. The workflow retains all output and failure logs. Native outcomes pending. The node uses a separate simulated clock and a bounded map size; timestamps and paths are checked again by the independent audit. This is a live observation/compute interface, not closed-loop AETHER control. RViz2 may subscribe to the shadow path for analysis; the upstream view is not modified in this revision.

## Completed native run — 15 December 2026

Run 49508717128 passed the original native mission gate and the new live shadow gate. Five synthetic audit tests passed. 44 received plans: 32 observed-free paths, 12 endpoint rejections. Goal error 0.157526 m. Nav2 retained motion control. No actuator command, footprint guarantee or claim of improved navigation. [Recorded audit](../evidence/native_shadow_49508717128.json).
