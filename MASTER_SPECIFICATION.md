# AETHER–AEGIS — research master specification

## Mission and research question
Develop a modular simulation-first robotics platform investigating whether uncertainty propagated through perception, state estimation, environmental belief, prediction, planning and mission energy can improve mission reliability and resource use. This is a hypothesis, not a proven result. The public integration workspace must never contain private thesis code or restricted data. Preserve independent upstream components; integrate through versioned, authorized interfaces. Exclude ISCAI-PC-FMCW and both EYLO repositories entirely.

## Research architecture
- Multimodal acquisition: stereo/RGB-D/IMU/LiDAR/event sensors, wheel odometry and battery telemetry; synchronize clocks and calibration, reject stale/missing data, distinguish measured and modeled values.
- AEGIS: ESKF and visual tracking; validate Jacobians, covariance, observability and sequence-disjoint calibration; compare compatible reference systems, investigate preintegration, cloning, sliding window or factor graphs incrementally.
- World belief: probabilistic voxel occupancy, free/unknown space, raycasting, distance fields, semantic and dynamic occupancy. Distinguish known-pose reconstruction from SLAM.
- Forecasting: CV/CA/IMM and learned recurrent/graph/multimodal baselines; preserve temporal dependence and evaluate ADE/FDE/NLL/coverage on scene-disjoint data.
- AETHER: known-free geometric planning, A*/Dijkstra/RRT* baselines, incremental replanning, frontier information gain and dynamically feasible simulated trajectories; evaluate local MPC/MPPI only after appropriate dynamics and validation.
- Energy: measured voltage/current integration, train-only demand forecasts, chronological testing, uncertainty and model mismatch; recovery assessment tied to a destination, route, time and defined event, never a physical guarantee.
- Joint belief: explicit schema version, IDs, clock/frame, SI units, source revision, validity, uncertainty semantics, calibration and provenance. Do not multiply unrelated confidence scores; justify dependence assumptions and compare alternatives.
- Supervisor: explicit simulation-only states, stale/malformed input rejection, independent checks, intervention trace, conservative fallback requests, negative tests. No physical actuation.
- Advanced tracks: real event-camera data and ArcStar reproduction; ANN/SNN comparison, activity vs measured energy; simulation-only adaptive learning, collaborative SLAM and communication faults, heterogeneous aerial/ground robots; separate nonclinical HRI and scientific QA research.
- Dashboard: read-only actual recorded experiment and native-simulation outputs, map/trajectory/uncertainty/energy/decision traces, data source labels, experiment comparisons. No fictional live telemetry.

## Dataset and experiment program
Use the candidate registry and dataset protocol. Verify license and sources, actual bytes/hash, sequence IDs, sensor calibration and source-to-derived lineage. Train/calibrate/test by independent recording/scene. Do not mix unrelated sensor records into a fictional synchronized mission. Acquire small appropriate real sequences first, then expand. Native simulation must produce coherent same-clock streams; reference truth is evaluation-only except explicitly justified initialization. Use the existing synthetic grid solely as a baseline.

## Scientific benchmark
Predeclare primary outcomes and matched disturbance schedules. Compare conventional, pose-only, map-only, energy-only and combinations; then active perception, dynamic forecasting, neuromorphic, adaptive and collaborative additions separately. Report completion, early recovery, exhaustion, timeout, failure, ATE/RPE, NEES/NIS, coverage/sharpness, map accuracy, clearance, energy, interventions, median/tail latency and resource usage where applicable. Use independent sequence/mission units and appropriate uncertainty intervals, preserve negative results. Never infer physical safety from zero observed failures.

## Execution and publication
Implement dependency-ordered tasks in research/tasks.json. Each verified task requires executable code, tests, observed outputs, versioned data/config and limitations. Native ROS 2/Gazebo/PX4 and ground-robot simulations follow offline adapters. Record actual simulator footage only. Prepare mathematical documentation, reproducible figures and manuscript drafts after validating evidence and literature. Hardware is a separately approved supervised research phase. Never modify billing, visibility, licenses or default branches without explicit authorization. This specification is a target, not a statement of completed functionality.
