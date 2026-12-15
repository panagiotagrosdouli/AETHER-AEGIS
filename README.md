<div align="center">

<img src="assets/aether-aegis-hero.svg" alt="AETHER–AEGIS research identity" width="100%">

**Unified uncertainty-aware autonomous robotics research**

[![Native ground evidence](https://img.shields.io/badge/Native%20ground%20mission-verified-198f80)](docs/NATIVE_GROUND_EVIDENCE.md)
[![ROS 2](https://img.shields.io/badge/ROS%202-Jazzy-314a67)](docs/NATIVE_SIMULATION.md)
[![Gazebo](https://img.shields.io/badge/Gazebo-Harmonic-4a6b80)](docs/NATIVE_SIMULATION.md)
[![PX4](https://img.shields.io/badge/PX4-SITL%20experimental-63738c)](docs/NATIVE_AERIAL_SIMULATION.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](pyproject.toml)

[Research vision](#research-vision) · [Native demonstrations](#native-demonstrations) · [Control center](#research-control-center) · [Evidence](#scientific-evidence) · [Architecture](#architecture) · [Datasets](#datasets) · [Reproduce](#reproduce) · [Roadmap](#research-roadmap)

</div>

---

## Research vision

**AETHER–AEGIS investigates whether autonomous robots can make more reliable decisions by propagating uncertainty from sensing and localization through mapping, prediction, planning and mission energy assessment.**

The project connects independently developed research modules through explicit, versioned interfaces. The long-term program encompasses aerial and ground robots, active perception, event-driven sensing, adaptive learning and collaborative mapping. It is an experimental research framework, not a certified autonomy product.

**Research lead:** Panagiota Grosdouli · [Complete 57-section master specification](docs/MASTER_RESEARCH_SPECIFICATION.md) · [Engineering summary](MASTER_SPECIFICATION.md) · [Research task graph](research/tasks.json)

## Native demonstrations

### 01 / Ground robot — dynamic obstacle crossing

<img src="assets/native-ground-metrics.svg" alt="Verified ground mission metrics from the recorded native audit" width="100%">

A real **native software simulation** ran in ROS 2 Jazzy and Gazebo, using stereo images and IMU for AEGIS-VIO, LiDAR with SLAM Toolbox, and Nav2 for navigation. RViz2 and Gazebo were recorded during the same experiment. The upstream mission and central bag-based audit both passed.

| Native experiment | Evidence |
| --- | --- |
| Dynamic crossing, VIO-only navigation odometry | [Successful run 49490416145](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490416145) |
| Actual desktop MP4, MCAP bag, logs and reports | [Original artifact ZIP (19.5 MB)](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490416145/artifacts/16854724868) |
| Permanent aggregate record | [Native audit JSON](evidence/native_ground_49490416145.json) |
| Methodology and limitations | [Evidence report](docs/NATIVE_GROUND_EVIDENCE.md) |
| Controlled visual interruption | [Recovery run passed](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49508146618) — initial job cancelled during setup |
| Central planner on recorded SLAM maps | [Successful replay 49492437103](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49492437103) — 45/58 paths found |

> The original artifact has a configured expiry of **22 December 2026**. Download it before expiry. The original ZIP includes the complete MCAP and logs. The original MP4 and a visually reviewed frame are preserved below.

[<img src="assets/native-ground/mission_active.png" alt="Original Gazebo and RViz2 desktop capture from run 49490416145" width="100%">](assets/native-ground/mission.mp4)

**Actual recording:** [Watch / download original MP4 (89.5 s)](assets/native-ground/mission.mp4) · [Capture provenance and SHA-256](assets/native-ground/manifest.json). These unchanged files from the verified native run are now preserved in Git; the preview is a real frame at 45 s of video playback, selected after visual inspection of the original recording. [Preview provenance](assets/native-ground/active-frame.json).

### 02 / Aerial robot — native PX4 + concurrent RGB-D SLAM

The aerial workflow builds PX4 SITL, matching ROS messages and DDS, an ideal registered RGB-D camera, Gazebo and RTAB-Map. The required evidence includes an ordered outbound leg, a risk-triggered direct return, native AUTO_RTL, near-home disarm and SLAM messages received during airborne operation.

[**Native PX4 workflow**](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490779722) · [Aerial validation gates](docs/NATIVE_AERIAL_SIMULATION.md)

**Initial run failed:** battery telemetry expired during early takeoff, the native RTL sequence was not observed, and no SLAM cloud was recorded. The [controlled retry](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49508146645) also failed, with expired battery telemetry, no airborne state samples and only one 41-point cloud. [Second failure record](evidence/native_aerial_failure_49508146645.json). The two original native ULogs show battery records ending 6.712 s and 6.684 s before the final position timestamps. [ULog diagnostic](docs/PX4_BATTERY_DIAGNOSTICS.md). The central 3D planner does not yet command the aircraft.

### 03 / Controlled visual interruption and live AETHER shadow planning

| Native experiment | Recorded result |
| --- | --- |
| [Visual dropout recovery](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49508146618) | 2.942 s observed interruption, 56 stopped command samples, resumed motion, 0.075994 m goal error |
| [Live ROS 2 AETHER shadow planner](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49508717128) | 32 paths found / 44 received plans; 12 endpoint rejections; native mission passed |
| [Matched footprint replay](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49508146646) | 43 paths found / 58 at radius 0.25 m versus 45/58 point-cell baseline |

All original acceptance gates passed for the two ground missions and matched replay. The shadow planner publishes diagnostic paths only; Nav2 still controls the robot. The footprint result is offline and not a continuous clearance guarantee. [Footprint evidence](evidence/native_footprint_49508146646.json) · [Recovery evidence](evidence/native_recovery_49508146618.json) · [Shadow evidence](evidence/native_shadow_49508717128.json).

[<img src="assets/native-recovery/mission_active.png" alt="Actual native recovery mission" width="49%">](assets/native-recovery/mission.mp4) [<img src="assets/native-shadow/mission_active.png" alt="Actual native shadow-planning mission" width="49%">](assets/native-shadow/mission.mp4)

[Recovery video](assets/native-recovery/mission.mp4) · [Recovery provenance](assets/native-recovery/manifest.json) · [Shadow-run video](assets/native-shadow/mission.mp4) · [Shadow provenance](assets/native-shadow/manifest.json). Actual Gazebo/RViz2 captures; the shadow path was not displayed in the upstream RViz configuration.

## Research control center

[**Interactive mission explorer (HTML source/download)**](dashboard/index.html) · [Reproduction and scope](dashboard/README.md)

Use the GitHub file's download control and open the standalone HTML in a browser. GitHub's source preview is not an interactive web host.

A functional standalone research dashboard displays the final recorded SLAM map, actual reference trajectories, estimator-health diagnostics, applied commands and ROS topic counts. It includes a time scrubber, playback and topic filtering. The generator verifies the original artifact checksum and map counts; the map and reference coordinate views remain separate. This is recorded-data analysis, not a live robot controller.

## Scientific evidence

Results below deliberately separate native simulation, measured offline data and abstract simulation.

### Native ground-robot metrics

| Metric | Recorded value |
| --- | ---: |
| Goal error | 0.114889 m |
| Minimum sampled moving-obstacle clearance | 0.111380 m |
| Absolute navigation odometry RMSE (no fitted alignment) | 0.264369 m |
| Paired displacement RMSE — VIO | 0.264507 m |
| Paired displacement RMSE — wheel comparator | 0.195247 m |
| Accepted visual updates during mission | 244 |
| LiDAR scan messages in bag | 613 |
| IMU messages in bag | 6,160 |
| Stereo frames in bag | 616 per camera |
| Map messages in bag | 79 |
| Matched reference path length | 5.073107 m |

Wheel odometry had lower paired displacement RMSE in this recording; it was an offline comparator, not the navigation source. One run cannot establish statistical superiority, calibrated uncertainty or physical safety.

### Measured UAV energy — AMOVFLY

Four prepared flight recordings from a pinned source revision, 11,682 voltage/current samples. A constant-power baseline was fit on three flights and evaluated on one different speed setting.

| Quantity | Value |
| --- | ---: |
| Predicted energy | 29.758 Wh |
| Integrated measured energy | 32.015 Wh |
| Absolute error | 2.257 Wh |
| Signed relative error | −7.05% |

This is retrospective estimation using observed full-flight duration, not online return feasibility. [Measured-data report](docs/AMOVFLY_ENERGY_PILOT.md) · [Source manifest and results](evidence/amovfly_energy_pilot.json)

### Synthetic planning and supervision

| Experiment | Baseline | Guarded |
| --- | --- | --- |
| 2D grid, 60 trials total (4 policies) | 6 complete, 6 exhausted, 3 not dispatched | Joint: 6 complete, 6 recovered, 3 not dispatched |
| 3D grid, 18 trials total (2 policies) | 3 complete, 6 exhausted | 3 complete, 6 recovered |

Both experiments use idealized grid geometry and synthetic energy costs. Recovery is not mission completion; these are not physical robot or native simulation results.

[2D evidence](evidence/offline_summary.json) · [3D evidence](evidence/voxel_summary.json) · [3D protocol](docs/VOXEL_EXPERIMENT.md)

### Recorded-map integration — AETHER planner

The central discrete planner successfully read the original native MCAP SLAM and Nav2 plan topics after the ROS environment fix. Across all **58** recorded plans, it found **45** paths through observed free cells and rejected **13** with endpoints not observed free. No future map or ground-truth position was supplied to the planner.

This is offline point-cell search using existing plan endpoints, not live navigation, footprint-aware planning or continuous clearance validation. The 13 rejections are retained. [Replay result](evidence/native_map_replay_49492437103.json) · [Full path report artifact](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49492437103/artifacts/16856845084) · [Diagnostics](docs/SLAM_REPLAY_DIAGNOSTICS.md)

### Dynamic obstacle prediction — native reference tracks

A causal constant-velocity baseline was evaluated offline on 2,670 simulated obstacle reference samples from the two native crossing recordings. 43 origins, three horizons, 129 evaluations. At 2 s, mean endpoint error was 0.03004 m versus 0.13213 m for a stationary baseline. This is an oracle-track pilot on repeated scripted motion, not actual sensor detection or independent real-world generalization. [Protocol](docs/NATIVE_TRACK_FORECAST.md) · [Aggregate results](evidence/native_track_forecast_summary.json).

## Architecture

The full architecture below is the research target. The current native ground mission uses the upstream VIO, SLAM Toolbox and Nav2 pipeline. Central planning now runs both in recorded-map replay and as a live ROS 2 shadow node; Nav2 still executes the mission.

```mermaid
flowchart TD
    S["Stereo · IMU · LiDAR · RGB-D · Events"] --> E["State estimation and health"]
    S --> M["Geometric and semantic world belief"]
    E --> M
    M --> P["Dynamic prediction"]
    E --> B["Joint belief and assessment contracts"]
    M --> B
    P --> B
    T["Battery · energy · weather"] --> B
    B --> A["AETHER planning and active exploration"]
    A --> R["Mission assessment and independent supervision"]
    R --> N["Native simulation: UAV / ground robot"]
    N --> S
    N --> V["Recorded evidence and research evaluation"]
```

| Research layer | Implementation status |
| --- | --- |
| State estimation and health | Native upstream baseline reproduced; calibration research continues |
| SLAM and mapping | Native planar SLAM; experimental central 3D log-odds voxel belief |
| Motion planning | Tested discrete planners; recorded footprint replay (43/58) and live shadow planning (32/44) |
| Energy intelligence | Measured-data pilot; synthetic supervisor ablations |
| Common uncertainty interface | Versioned metadata and replay; not full joint distribution |
| Native simulation | Ground dynamic, dropout recovery and shadow missions passed; two aerial attempts failed; diagnosis retained |
| Event cameras / SNN / adaptive learning | Research extensions, not yet integrated |
| Research control center | Standalone recorded-data dashboard, browser-tested |
| Multi-robot autonomy | Planned research milestone |

[Assessment contracts](docs/ASSESSMENT_REPLAY.md) · [Probabilistic voxel mapping](docs/PROBABILISTIC_VOXEL.md) · [Native architecture](docs/NATIVE_SIMULATION.md)

## Datasets

The registry tracks candidate datasets and acquisition requirements. Only documented acquired/read recordings count as data evidence.

| Dataset family | Research use |
| --- | --- |
| EuRoC, TUM-VI, NTU VIRAL, UZH-FPV | VIO and localization |
| Redwood RGB-D, TUM RGB-D | Mapping and point clouds |
| AMOVFLY, CMU DJI Matrice 100 | Measured energy and flight telemetry |
| MVSEC, DSEC | Event-based vision |
| CamVid, Cityscapes, BDD100K | Semantic perception |
| IMPTC, DLR Urban Traffic | Motion forecasting |
| MR.CLAM, SCITOS G5 | Ground robotics |
| Native Gazebo / ROS bags | Synchronized simulated sensor evidence |

[Candidate registry](datasets/registry/candidates.json) · [Data acquisition and integrity protocol](docs/DATASET_PROTOCOL.md). Raw restricted datasets and private research material are not redistributed.

## Reproduce

### Offline research

Python 3.10+, no third-party runtime dependencies for the core grid models.

```bash
git clone https://github.com/panagiotagrosdouli/AETHER-AEGIS.git
cd AETHER-AEGIS
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m aether_aegis.experiment --seeds 7 11 23 --output results/offline
PYTHONPATH=src python -m aether_aegis.voxel_experiment --output results/voxel.json
python scripts/research_queue.py
```

### Native ROS 2 simulation

Use the repository's [Actions workflows](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions) or compatible Ubuntu 24.04 / ROS 2 Jazzy environments. The workflows pin upstream revisions, retain failure artifacts and check recorded outputs rather than merely launching simulator processes.

- [Ground robot workflow](.github/workflows/native-ros2-slam.yml): dynamic crossing or controlled visual dropout.
- [PX4 aerial workflow](.github/workflows/native-px4-slam.yml): native return and concurrent SLAM.
- [Live shadow workflow](.github/workflows/native-shadow.yml): non-actuating central path computation during a native mission.
- [Recorded SLAM replay](.github/workflows/native-map-replay.yml): consumes the original MCAP artifact; [import failure diagnostics](docs/SLAM_REPLAY_DIAGNOSTICS.md) retained.

## Repository map

| Location | Role |
| --- | --- |
| [src/aether_aegis/](src/aether_aegis/) | Contracts, planning, supervision and experiments |
| [scripts/](scripts/) | Dataset verification, native audits, SLAM replay |
| [tests/](tests/) | Unit tests and synthetic evidence-gate fixtures |
| [evidence/](evidence/) | Versioned aggregate results and provenance |
| [datasets/](datasets/) | Candidate dataset inventory |
| [research/](research/) | Dependency-ordered implementation tasks |
| [docs/](docs/) | Scientific protocols, design and limitations |
| [dashboard/](dashboard/) | Standalone recorded-data mission explorer and reproducible generator |
| [AGENTS.md](AGENTS.md) | Cloud agent collaboration and evidence requirements |

## Research roadmap

1. Reproduce native ground and aerial baseline missions, including failures.
2. Connect recorded estimator, mapping and energy assessments through validated interfaces.
3. Evaluate central footprint-aware planning and calibrated uncertainty in native simulation.
4. Execute matched multi-seed ablations, dynamic prediction and active perception.
5. Add event-driven sensing, adaptive and collaborative autonomy only after independent validation.
6. Build a recorded-data research control center and reproducible publication artifacts.

[Detailed roadmap](docs/ROADMAP.md) · [Full research specification](MASTER_SPECIFICATION.md)

## Citation and contributions

[Citation metadata](CITATION.cff) · [Contribution guidelines](CONTRIBUTING.md). Cite the exact source revision and experiment evidence rather than treating this repository as an independently peer-reviewed publication.

## Scientific integrity and research boundaries

No fictional telemetry, fabricated experimental footage, unmeasured hardware energy or unsupported safety claims. Distinguish real measurements, native simulated sensor streams, synthetic fixtures and planned work. This software must not command physical robots. No license grant is asserted until the owner selects one.

<div align="center">

**AETHER–AEGIS** · Autonomous systems under uncertainty

</div>
