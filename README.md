# AETHER–AEGIS

**Uncertainty-aware autonomous robotics · Research integration framework**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](pyproject.toml)
[![Scope](https://img.shields.io/badge/Scope-native%20simulation%20research-blue)](docs/ARCHITECTURE.md)

A modular research workspace for connecting state-estimation health, environmental belief, motion planning and mission energy assessment. The underlying scientific question is whether joint uncertainty-conditioned decisions improve autonomy under degraded sensing and resource constraints.

## Native simulation evidence

**Verified ground-robot mission:** [ROS 2 Jazzy / Gazebo / SLAM Toolbox / Nav2 / VIO / RViz2 run 49490416145](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490416145). Goal error 0.115 m, sampled dynamic clearance 0.111 m, 244 accepted visual updates. The central recorded-bag audit passed. See the [evidence report](docs/NATIVE_GROUND_EVIDENCE.md) and [machine-readable audit](evidence/native_ground_49490416145.json) for the wheel-odometry comparison and limitations.

The original recording (MCAP, actual desktop video, logs) is available in the [workflow artifact](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490416145/artifacts/16854724868) until its configured expiry on 22 December 2026. A separate [native PX4 / concurrent RTAB-Map experiment](docs/NATIVE_AERIAL_SIMULATION.md) has not yet been verified. New map replay and controlled dropout experiments are in progress, not validated.

## Phase 1 — executable offline foundation

```mermaid
flowchart LR
    A[Simulated pose and covariance] --> D[Validated snapshot]
    B[Observed free and occupied grid] --> D
    C[Energy telemetry and cost estimate] --> D
    D --> E[Known-free path search]
    E --> F[Policy ablation supervisor]
    F --> G[Abstract grid environment]
    G --> D
    G --> H[Trial traces and provenance]
```

This increment implements a 2D discrete grid model, not an actual UAV, VIO estimator, SLAM system or flight controller. Pose uncertainty and sensor health are injected diagnostic inputs. Unknown cells are blocked. A deterministic path search and four supervisor policies are evaluated on matched exogenous schedules. No calibration or physical safety claim is made.

## Reproduce

Python 3.10+; no third-party runtime dependencies. From the repository root on Linux/macOS:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m aether_aegis.experiment --seeds 7 11 23 --output results/offline
```

Alternatively, install with `python -m pip install -e .` and omit `PYTHONPATH=src`.

The CLI writes `report.json` (including per-tick traces and truth hashes) and `trials.csv` (one row per scenario/seed/policy). Outcomes distinguish mission completion, early recovery, not dispatched, energy exhaustion and timeout. Recovery is not mission completion.

## Research design

- **State:** cell, explicit clock and frame, 2D covariance, diagnostic health score.
- **Planning:** known-free four-neighbour shortest paths; optional uncertainty-derived clearance proxy.
- **Energy:** explicit Wh and Wh/step estimates; a model margin, not a probabilistic guarantee.
- **Policies:** baseline, pose-only, energy-only and joint; return decisions are latched.
- **Evaluation:** five synthetic scenarios and three default seeds; disturbances generated before policy evaluation.

The default scenarios are nominal, wind-cost increase, pose dropout, combined stress and an unknown goal cell. This is a deliberately small integration harness, not a representative flight benchmark. No causal generalization or policy superiority is established.

## Repository structure

| Path | Purpose |
| --- | --- |
| `src/aether_aegis/contracts.py` | Typed snapshot and validation |
| `src/aether_aegis/planning.py` | Known-free grid planner |
| `src/aether_aegis/supervisor.py` | Offline policy variants |
| `src/aether_aegis/experiment.py` | Deterministic paired experiment and exports |
| `tests/` | Unit and reproducibility tests |
| `docs/ARCHITECTURE.md` | Scope, assumptions and integration gates |
| `docs/ROADMAP.md` | Research milestones |

## Research boundaries

The repository now orchestrates a verified upstream ground-robot native baseline. Its central planner has not yet controlled a native robot, and aerial joint autonomy and full 3D SLAM integration remain unvalidated. Real hardware is outside scope. All future interfaces require independent verification of timestamps, frames, units, provenance and scientific validity. Do not use this package to command physical robots. No license grant is asserted until the repository owner selects one.
