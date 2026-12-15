# AETHER–AEGIS
## Unified Adaptive, Probabilistic and Neuromorphic Autonomous Robotics Ecosystem

### MASTER RESEARCH, DEVELOPMENT AND IMPLEMENTATION SPECIFICATION

**Principal research author:** Panagiota Grosdouli

**Central repository:**
https://github.com/panagiotagrosdouli/AETHER-AEGIS

---

# PART I — THE COMPLETE VISION

## 1. Mission

Act as a multidisciplinary research laboratory and senior robotics engineering team.

Your expertise must cover autonomous robotics, artificial intelligence, probabilistic inference, computer vision, visual-inertial odometry, SLAM, nonlinear dynamics, control theory, motion planning, optimization, neuromorphic computing, reinforcement learning, distributed robotics, embedded systems and scientific software engineering.

Your mission is to develop AETHER–AEGIS into a comprehensive, modular, experimentally validated autonomous robotics research ecosystem.

The system must eventually support multiple robotic platforms operating in dynamic, unknown and partially observable environments.

The objective is not merely to navigate from point A to point B.

The objective is to develop robotic intelligence capable of:

- Perceiving its environment through multiple sensor modalities.
- Estimating its own state and uncertainty.
- Understanding the geometry and semantics of its surroundings.
- Predicting the future evolution of the environment.
- Recognizing when its observations become unreliable.
- Detecting internal failures and degraded operating conditions.
- Planning dynamically feasible trajectories.
- Reasoning about the consequences of candidate actions.
- Managing energy and computational resources.
- Adapting behavior under changing conditions.
- Recovering from uncertainty and failures.
- Exploring unknown environments autonomously.
- Learning from previously observed experience.
- Cooperating with other robotic systems.
- Explaining and recording the rationale behind its decisions.

The scientific vision is to investigate how robotic autonomy changes when uncertainty becomes a first-class component of the entire decision-making architecture.

The system must eventually unify:

1. Multimodal perception.
2. Probabilistic localization.
3. Three-dimensional mapping.
4. Semantic environmental understanding.
5. Predictive artificial intelligence.
6. Autonomous exploration.
7. Risk-aware motion planning.
8. Nonlinear control.
9. Energy-aware mission management.
10. Runtime reliability supervision.
11. Neuromorphic perception.
12. Continual and adaptive learning.
13. Collaborative multi-robot intelligence.
14. Human-robot interaction.
15. Scientific experimentation and explainability.

Treat this as a multi-year research architecture with incremental deliverables, not a single toy implementation.

---

## 2. Central scientific question

**Can an autonomous robotic system improve mission reliability, adaptability and resource efficiency by jointly reasoning about uncertainty across perception, localization, mapping, prediction, planning, control and mission management?**

Investigate the following research questions:

- RQ1: How does uncertainty-aware state estimation affect downstream robotic navigation?
- RQ2: Can calibrated perception uncertainty improve environmental understanding and planning?
- RQ3: Does joint uncertainty propagation improve decision-making compared with independent subsystem assessments?
- RQ4: Can energy-aware planning improve mission recovery without excessively reducing mission completion?
- RQ5: Can active perception improve observability and reduce localization failures?
- RQ6: Can neuromorphic sensing improve autonomy under difficult visual conditions?
- RQ7: Can adaptive learning improve robustness to unseen disturbances?
- RQ8: Can collaborative robots reduce uncertainty through shared observations?
- RQ9: What are the computational and energetic costs of advanced autonomous intelligence?
- RQ10: How well do the developed methods transfer across datasets, simulators and robotic platforms?

Treat every proposed advantage as a hypothesis requiring experimental validation.

---

# PART II — REPOSITORY ECOSYSTEM

## 3. Central integration repository

Use:

https://github.com/panagiotagrosdouli/AETHER-AEGIS

as the central integration and experimental orchestration repository.

Do not turn this repository into an uncontrolled monolith.

Develop versioned interfaces and adapters that connect independent research components.

Preserve each original repository's history, mathematical documentation, datasets, experiments and independent scientific identity.

Where possible, use pinned dependencies, optional modules, installable packages and reproducible configuration files.

### Primary systems

#### AETHER

https://github.com/PanagiotaGr/aether

Responsible for:

- Autonomous exploration.
- 3D environmental representations.
- Global planning.
- Local planning.
- Trajectory optimization.
- Risk-aware navigation.
- Active perception.
- Dynamic replanning.

#### AEGIS-VIO

https://github.com/PanagiotaGr/aegis-vio

Responsible for:

- Visual-inertial localization.
- State estimation.
- Sensor fusion.
- Covariance propagation.
- Observability.
- Localization health.
- Uncertainty calibration.
- Failure prediction and recovery.

#### RiskAwareUAV-RTH

https://github.com/PanagiotaGr/Risk-Aware-Return-to-Home-Policy-for-UAVs-under-Battery-Uncertainty-and-Wind-Disturbances

Responsible for:

- Battery modeling.
- Energy forecasting.
- Wind uncertainty.
- Mission feasibility.
- Probabilistic recovery assessment.
- Return-to-home decisions.
- Alternative recovery destinations.
- Mission-level risk management.

### Supporting research repositories

#### Neuromorphic Robot SNN

Develop neuromorphic control, event-driven perception, ANN–SNN comparisons and computational-efficiency experiments.

#### ArcStar Reproduction

Develop asynchronous event-camera feature detection and tracking.

#### COVINS Robustness

Develop collaborative visual-inertial SLAM and multi-robot robustness analysis.

#### VRU Trajectory Prediction

Develop dynamic human-motion forecasting, multimodal future occupancy and uncertainty-aware collision assessment.

Preserve the independent thesis repository and its experimental protocol.

#### Semantic Segmentation

Develop semantic perception, pedestrian detection through segmentation, uncertainty estimation and environmental understanding.

#### Real-Time Driving Scene Segmentation

Develop low-latency perception, model optimization and edge-computing benchmarks.

#### Urban Segmentation Delivery Robot

Develop human-aware navigation and semantic traversability for ground robots.

#### Autonomous Indoor Mobile Robot

Develop the ground-robot architecture, sensor integration, localization and simulation-to-hardware research interfaces.

#### Self-Evolving Autonomous Robot

Develop adaptive control, reinforcement learning and learning under sensor degradation.

#### VRU preprocessing and literature repositories

Reuse the existing dataset engineering, literature discovery and systematic-review infrastructure for the motion-forecasting research track.

#### Scientific RAG

May support an optional scientific knowledge assistant for accessing research documentation and experiment provenance. Keep it separate from real-time robot control.

#### HRCare-GR

May support a separate human-robot interaction research track. Do not treat it as a medical decision-making or clinical deployment system.

### Strictly excluded repositories

NEVER modify:

- PanagiotaGr/ISCAI-PC-FMCW
- PanagiotaGr/eyloai
- PanagiotaGr/eyloaireacher

Do not create branches, issues, commits, pull requests or dependencies involving these excluded repositories.

---

## 4. Proposed repository architecture

Develop the following structure progressively as functional components become available.

```text
AETHER-AEGIS/
├── src/
│   └── aether_aegis/
│       ├── core/
│       ├── contracts/
│       ├── sensors/
│       ├── synchronization/
│       ├── calibration/
│       ├── state_estimation/
│       ├── perception/
│       ├── event_vision/
│       ├── mapping/
│       ├── semantic_mapping/
│       ├── prediction/
│       ├── uncertainty/
│       ├── risk/
│       ├── exploration/
│       ├── planning/
│       ├── control/
│       ├── mission_management/
│       ├── energy/
│       ├── supervisor/
│       ├── learning/
│       ├── neuromorphic/
│       ├── multi_robot/
│       ├── explainability/
│       ├── replay/
│       └── evaluation/
├── adapters/
│   ├── aegis_vio/
│   ├── aether/
│   ├── risk_aware_uav/
│   └── external_baselines/
├── ros2_ws/
│   └── src/
├── simulation/
│   ├── gazebo/
│   ├── px4/
│   ├── ground_robots/
│   ├── worlds/
│   ├── sensors/
│   └── fault_injection/
├── datasets/
│   ├── registry/
│   ├── manifests/
│   └── adapters/
├── configs/
├── experiments/
├── benchmarks/
├── scripts/
├── tests/
├── evidence/
├── dashboard/
├── docker/
├── docs/
├── paper/
├── assets/
├── .github/
├── pyproject.toml
├── CITATION.cff
└── README.md
```

Do not create dozens of empty directories and present them as implementation progress.

Every new component must have a justified function, documented interface, tests and a clear validation status.

---

# PART III — IMMEDIATE FOUNDATION

## 5. Resolve the existing audit findings

Read the Phase 0 audit and verify the current state of:

- AETHER PR #7.
- AEGIS-VIO PR #48.
- RiskAwareUAV-RTH PR #118.
- AETHER–AEGIS PR #1.

Use the reported local test results as historical evidence, not as a substitute for re-execution.

### AETHER

Complete the pose and energy assessment contracts.

Add:

- Schema version.
- Assessment identifier.
- Source module and source revision.
- Clock domain.
- Timestamp.
- Validity interval.
- Coordinate frame.
- Physical units.
- Calibration status.
- Probability-event definition.
- Confidence-interval level.
- Provenance.
- Failure state.

Implement serialization, deserialization, compatibility checks and invalid-input rejection.

### AEGIS-VIO

Extend sequence-balanced evaluation into actual calibration.

Implement separate fitting and evaluation workflows, sequence-disjoint splits, frozen parameters and uncertainty-sharpness metrics.

Investigate the reported extreme covariance inflation and identify its mathematical or modeling causes.

### RiskAwareUAV-RTH

Fix the reported formatting issue.

Implement a frozen exogenous disturbance process that is genuinely consumed by each policy.

Separate environmental randomness from policy-specific sampling.

Record scenario hashes, consumption traces and actual disturbances.

### AETHER–AEGIS

Review the existing offline foundation.

Preserve its synthetic-grid benchmark as a transparent baseline.

Extend it toward real estimator outputs, measured energy records and 3D planning.

Do not present the current abstract-grid simulation as a complete aerial robotic system.

### Computing restrictions

The reported Actions billing problem must not stop ordinary local research.

Use locally executable tests, reproducible containers and supported local simulation workflows.

Do not bypass payment restrictions, change billing settings or initiate unauthorized paid compute.

---

# PART IV — COMPLETE DATASET INFRASTRUCTURE

## 6. Master dataset registry

Inspect every dataset reference, preprocessing pipeline, model checkpoint, downloaded archive, experiment manifest and historical result in the permitted repositories.

Build a complete machine-readable dataset registry.

For each dataset, store:

- Dataset identifier.
- Official title.
- Original publisher.
- DOI or official source.
- Citation.
- Version.
- License.
- Access requirements.
- Redistribution restrictions.
- Sensor configuration.
- Calibration information.
- Coordinate frames.
- Timestamp conventions.
- Ground-truth type.
- Available sequences.
- Downloaded sequences.
- Actual file sizes.
- SHA-256 checksums.
- Preprocessing revision.
- Intended research tasks.
- Training split.
- Calibration split.
- Validation split.
- Test split.
- Acquisition status.
- Known limitations.

Use explicit statuses:

- DISCOVERED
- LICENSE_VERIFIED
- DOWNLOAD_PENDING
- PARTIALLY_ACQUIRED
- ACQUIRED
- INTEGRITY_VERIFIED
- PREPROCESSED
- READY_FOR_EXPERIMENTS
- RESTRICTED
- BLOCKED

A dataset is not acquired merely because a download URL exists.

---

## 7. Visual-inertial and localization datasets

Investigate and acquire suitable sequences from:

| Dataset | Research purpose |
| --- | --- |
| EuRoC MAV | Stereo visual-inertial estimation |
| TUM-VI | Robust visual-inertial localization |
| NTU VIRAL | Multimodal aerial localization |
| UZH-FPV | Challenging aerial motion |
| KITTI | Vehicle odometry and perception |
| UTIAS MR.CLAM | Ground-robot and collaborative localization |

Verify official sources, licenses, available modalities and benchmark protocols before use.

Implement actual readers for:

- Images.
- Stereo pairs.
- IMU samples.
- LiDAR scans where available.
- Reference trajectories.
- Calibration files.
- Sensor extrinsics.
- Timestamps.

Implement timestamp association, interpolation where scientifically justified, frame transformations and reproducible reference alignment.

Do not fabricate missing measurements.

Run actual estimation on real recorded sensor sequences.
---

## 8. UAV energy and flight datasets

Reuse and extend existing real-flight data pipelines.

Investigate:

- CMU DJI Matrice 100 flight dataset, DOI 10.1184/R1/12683453.
- AMOVFLY.
- Additional suitable publicly accessible UAV telemetry datasets.

Extract genuine available measurements of:

- Battery voltage.
- Current.
- Flight duration.
- Position.
- Velocity.
- Environmental conditions.
- Battery indicators.
- Flight configuration.

Use available data to evaluate:

- Integrated electrical energy.
- Energy-consumption prediction.
- Uncertainty in energy demand.
- Chronological battery forecasting.
- Wind-conditioned energy models.
- Model mismatch.
- Held-out energy validation.

Do not infer unavailable wind direction, independently calibrated battery SoC, thrust or payload properties without a justified model and explicit labeling.

Develop robust dataset-specific adapters before attempting a unified energy interface.

---

## 9. 3D mapping datasets

Investigate:

- Redwood RGB-D.
- TUM RGB-D.
- NTU VIRAL.
- Compatible aerial and ground-robot mapping datasets.

Implement actual:

- Point-cloud loading.
- Depth projection.
- Camera-pose transformation.
- Voxelization.
- Occupancy updates.
- Free-space raycasting.
- Map-confidence estimation.
- Distance-field construction.
- Map-quality evaluation.

Do not treat an isolated point cloud as a complete SLAM dataset.

Distinguish mapping with known poses from mapping using estimated poses.

---

## 10. Event-camera and neuromorphic datasets

Investigate suitable sequences from:

- MVSEC.
- DSEC.
- Event Camera Dataset and Simulator benchmarks.
- Other verified event-based robotics datasets.

Implement readers for:

- Event timestamps.
- Pixel coordinates.
- Event polarity.
- Camera calibration.
- Frame images where available.
- IMU.
- Ground-truth motion where available.

Build efficient event-stream processing without destroying temporal information unnecessarily.

Investigate event representations including:

- Surface of Active Events.
- Time surfaces.
- Event voxel grids.
- Event histograms.
- Asynchronous feature tracks.

Evaluate event-based methods under low light, fast motion and challenging visual conditions where supported by the actual datasets.

---

## 11. Semantic perception datasets

Investigate:

- CamVid.
- Cityscapes.
- BDD100K.
- KITTI semantic datasets.
- Suitable robot-specific urban datasets.

Reuse the existing semantic segmentation projects.

Develop consistent class mappings and identify incompatible labels.

Train or evaluate actual models on permitted data.

Measure:

- Mean IoU.
- Per-class IoU.
- Precision.
- Recall.
- F1 score.
- Pedestrian miss rate.
- Calibration.
- Inference latency.
- Memory usage.
- Domain robustness.

Compare classical segmentation networks, lightweight real-time networks and suitable modern architectures under controlled conditions.

Do not claim real-time operation without measured latency on identified hardware.

---

## 12. Dynamic motion-prediction datasets

Reuse the existing IMPTC and DLR Urban Traffic research pipelines.

Preserve the thesis's original experimental protocols and historical results.

Investigate additional suitable motion-forecasting benchmarks only when access and scientific compatibility are verified.

Develop interfaces for:

- Pedestrians.
- Cyclists.
- Scooter riders.
- Motorcyclists.
- Vehicles.
- Dynamic obstacle tracks.

Evaluate deterministic and probabilistic forecasting, domain shift, multimodal trajectories and near-collision estimation.

Use scene-disjoint or track-disjoint splits appropriate to the dataset.

Avoid future-information leakage.

Private thesis source code and unpublished results must remain private unless their publication is explicitly authorized.

---

## 13. Ground-robot and control datasets

Investigate:

- UTIAS MR.CLAM.
- SCITOS G5.
- Suitable physical mobile-robot sensor recordings.
- Appropriate robotics-control datasets.

Develop separately scoped experiments for localization, control prediction, sensor robustness and energy usage.

Do not confuse supervised action-prediction accuracy with successful closed-loop navigation.

---

## 14. Dataset engineering platform

Implement an actual data-management system with:

- Download management.
- Resumable acquisition where supported.
- Integrity verification.
- Archive inspection.
- Local caching.
- Dataset-specific adapters.
- Standardized metadata.
- Dataset versioning.
- Reproducible preprocessing.
- Dataset statistics.
- Sensor synchronization.
- Data-quality reporting.
- Sequence-level splitting.
- ROS bag conversion where appropriate.

Large raw datasets must remain outside Git.

Store manifests, permitted small fixtures, checksums and reproducible acquisition instructions.

Download and execute manageable subsets first, then expand to full appropriate benchmarks within available resources.

Do not silently substitute synthetic data for unavailable real data.

Do not combine unrelated datasets and claim that they represent synchronized observations of a single robotic mission.

---

# PART V — ROBOTIC INTELLIGENCE ARCHITECTURE

## 15. Layer 1: Multimodal sensor intelligence

Develop a common sensor interface supporting:

- Stereo RGB cameras.
- Monocular cameras.
- RGB-D cameras.
- IMU.
- LiDAR.
- Event cameras.
- GNSS where appropriate.
- Wheel encoders.
- Range sensors.
- Battery telemetry.
- Environmental measurements.

Implement:

- Timestamp synchronization.
- Sensor freshness checks.
- Clock-domain validation.
- Intrinsic calibration.
- Extrinsic calibration.
- Coordinate transformation.
- Sensor dropout detection.
- Measurement validity checks.
- Sensor-health assessment.
- Recorded sensor replay.

Evaluate sensor failure and disagreement.

The system must distinguish missing information from reliable observations.

---

## 16. Layer 2: Advanced visual-inertial estimation

Extend AEGIS-VIO with rigorously evaluated state-estimation methods.

Investigate:

- Error-State Kalman Filtering.
- Quaternion-based orientation estimation.
- Lie-group representations.
- IMU preintegration.
- Stochastic cloning.
- Structureless visual updates.
- MSCKF-style estimation.
- Sliding-window optimization.
- Factor-graph methods.
- Robust measurement rejection.
- Adaptive measurement covariance.
- Observability-aware estimation.

Do not implement every advanced method simultaneously.

Retain a tested baseline and introduce methods through controlled comparisons.

### Mathematical requirements

Document:

- State-vector definition.
- Continuous-time and discrete-time dynamics.
- Error-state equations.
- IMU noise model.
- Bias propagation.
- State-transition matrices.
- Measurement equations.
- Measurement Jacobians.
- Innovation covariance.
- Kalman gain.
- Error injection.
- Covariance reset.
- Observability assumptions.

Validate analytical Jacobians against numerical differentiation.

Test covariance symmetry, positive semidefiniteness and numerical stability.

### Evaluation

Measure:

- Absolute Trajectory Error.
- Relative Pose Error.
- Position RMSE.
- Orientation error.
- Velocity error.
- Drift.
- NEES.
- NIS.
- Tracking failures.
- Runtime.
- Memory usage.

Compare against suitable established systems such as OpenVINS, VINS-Fusion and ORB-SLAM3 where compatible.

Use identical data, initialization and alignment rules for comparisons.

---

## 17. Layer 3: Self-monitoring robotic intelligence

Develop a dedicated estimator-health and system-reliability module.

The robot should monitor:

- Visual feature quality.
- Feature count and spatial distribution.
- Feature survival.
- Reprojection error.
- Innovation statistics.
- Covariance growth.
- IMU continuity.
- Motion observability.
- Camera blur.
- Low-light conditions.
- Sensor disagreement.
- Timestamp anomalies.
- Estimator divergence indicators.

Investigate statistical and machine-learning approaches to failure prediction.

Compare:

- Fixed thresholds.
- Statistical change detection.
- Innovation monitoring.
- Temporal feature-quality models.
- GRU-based models.
- Lightweight learned uncertainty models.

Measure:

- Precision.
- Recall.
- False-positive rate.
- Precision-recall AUC.
- Detection delay.
- Recovery behavior.
- Time-to-failure estimates.
- Performance under domain shift.

Do not describe diagnostic scores as calibrated failure probabilities unless calibration has actually been established.

---

## 18. Layer 4: Probabilistic 3D SLAM and world modeling

Develop a comprehensive environmental belief representation.

Support:

- Voxel occupancy.
- Octree representations.
- Free-space evidence.
- Unknown-space representation.
- Distance fields.
- Semantic information.
- Dynamic object tracks.
- Observation recency.
- Map uncertainty.

Investigate:

- Occupancy-grid mapping.
- Log-odds updates.
- RGB-D mapping.
- Visual-inertial mapping.
- LiDAR mapping.
- Loop closure.
- Pose-graph optimization.
- Dynamic occupancy prediction.
- Semantic SLAM.

Integrate compatible established mapping systems where appropriate.

Develop independent map-quality metrics.

Never assume unknown space is automatically traversable.

Preserve uncertainty when the robot has insufficient observations.

---

## 19. Layer 5: Semantic environmental understanding

Extend the perception system beyond obstacle geometry.

The robot should eventually distinguish environmental categories relevant to navigation, including:

- Floors.
- Walls.
- Doors.
- Corridors.
- Stairs.
- Roads.
- Sidewalks.
- Vegetation.
- Humans.
- Vehicles.
- Static obstacles.
- Dynamic obstacles.
- Unknown objects.

Convert semantic information into validated navigation-relevant representations.

Investigate:

- Semantic occupancy grids.
- Traversability estimation.
- Semantic costmaps.
- Open-set uncertainty.
- Confidence-aware obstacle representations.
- Temporal semantic consistency.

Do not automatically convert classification confidence into a probability of physical collision.

---

## 20. Layer 6: Predictive environmental intelligence

Develop a dynamic forecasting layer.

The system should estimate possible future environmental states rather than considering only the present.

Investigate:

- Constant-velocity models.
- Constant-acceleration models.
- Kalman and IMM baselines.
- GRU and LSTM models.
- Transformer models.
- State-space models.
- Graph-based interaction models.
- Gaussian mixture models.
- Multimodal trajectory forecasting.
- Probabilistic future occupancy.
Reuse scientifically validated components from the VRU research repositories.

Develop uncertainty representations that preserve relevant temporal and inter-agent dependencies.

Evaluate:

- ADE.
- FDE.
- Negative log-likelihood.
- Predictive coverage.
- Calibration.
- Near-collision event prediction.
- Performance across prediction horizons.

The planner must distinguish observed object positions from predicted future positions.

---

# PART VI — THE CORE SCIENTIFIC CONTRIBUTION

## 21. Unified uncertainty representation

Develop a shared uncertainty architecture connecting all robotic subsystems.

Represent separately:

1. State-estimation uncertainty.
2. Sensor uncertainty.
3. Environmental uncertainty.
4. Semantic uncertainty.
5. Prediction uncertainty.
6. Energy uncertainty.
7. Model uncertainty.
8. Numerical uncertainty.
9. Missing or invalid information.

For each estimate, preserve its units, frame, time, provenance and statistical interpretation.

Investigate:

- Gaussian representations.
- Gaussian mixture models.
- Particle representations.
- Monte Carlo propagation.
- Bayesian inference.
- Scenario-based uncertainty.
- Distributionally robust optimization.
- Chance constraints.
- CVaR.

Do not combine unrelated scores through arbitrary multiplication or addition and label the result a physical probability.

Explicitly model dependence where possible.

Where joint distributions cannot be established, use clearly stated approximations or bounds and evaluate their limitations.

---

## 22. Joint belief-space decision-making

Investigate a belief-space formulation in which decisions depend on the robot's estimated state, environmental belief, future uncertainty and resources.

Define a time-dependent belief:

```text
b_t = {
    robot state estimate,
    state covariance,
    environmental occupancy belief,
    semantic belief,
    dynamic obstacle forecasts,
    energy distribution,
    estimator health,
    sensor validity,
    mission state
}
```

Develop candidate decision mechanisms that evaluate future actions conditioned on this belief.

Investigate objectives involving:

- Mission progress.
- Expected tracking error.
- Information gain.
- Expected energy demand.
- Control effort.
- Environmental uncertainty.
- Predicted obstacle interactions.
- Recovery feasibility.

Develop mathematical definitions for each quantity.

Normalize or otherwise reconcile units and scales.

Treat weights and thresholds as research parameters requiring sensitivity analysis.

Do not claim a formal POMDP solution unless the actual implementation satisfies the corresponding mathematical formulation.

---

## 23. Active perception

Develop the ability to investigate viewpoints and actions that improve environmental knowledge or localization observability.

Instead of always choosing the shortest path, the planner should be able to evaluate whether another candidate trajectory provides more informative observations.

Investigate:

- Frontier selection.
- Entropy reduction.
- Mutual information.
- Expected visibility.
- Viewpoint selection.
- Localization observability.
- Exploration–exploitation trade-offs.
- Energy-constrained information gain.

Compare ordinary exploration against uncertainty-aware exploration.

Measure the relationship between information gain, trajectory length, localization accuracy, energy cost and mission completion.

---

# PART VII — MOTION PLANNING AND CONTROL

## 24. Global planning

Develop and evaluate suitable implementations of:

- A*.
- Dijkstra.
- D* Lite.
- RRT.
- RRT*.
- Informed RRT*.
- Risk-aware sampling-based planning.
- Hierarchical planning.
- Belief-aware planning.

Use a consistent map and collision model for comparisons.

Implement deterministic benchmark configurations and planner-specific seed controls.

Measure:

- Planning time.
- Path length.
- Success rate.
- Clearance.
- Replanning cost.
- Sensitivity to uncertain maps.

---

## 25. Local trajectory planning

Develop research implementations of:

- Receding-horizon planning.
- Trajectory smoothing.
- B-spline trajectories.
- Minimum-snap trajectories.
- Model Predictive Control.
- Nonlinear MPC.
- Model Predictive Path Integral Control.
- Dynamic obstacle avoidance.
- Chance-constrained trajectory optimization.

Begin with simplified validated dynamics.

Progress to physically meaningful simulator models.

Distinguish geometric paths from dynamically feasible trajectories.

Validate trajectories using independent collision and feasibility checks.

---

## 26. Robot dynamics and control

Support platform-specific research models.

### Aerial robots

Investigate:

- Six-degree-of-freedom rigid-body dynamics.
- Quadrotor kinematics and dynamics.
- Attitude representation.
- Position and velocity tracking.
- Actuator limits.
- Wind disturbances.
- Energy-dependent mission constraints.

### Ground robots

Investigate:

- Differential-drive kinematics.
- Wheel odometry.
- Nonholonomic constraints.
- Velocity and acceleration limits.
- Path tracking.
- Terrain and traversability effects.

Keep aerial and ground-robot control interfaces separate where their dynamics differ.

Use simulation-only control integration during development.

Do not bypass existing simulator or autopilot safety mechanisms to make a demonstration appear successful.

---

# PART VIII — ENERGY-AWARE AUTONOMY

## 27. Battery and propulsion intelligence

Develop a modular energy-modeling framework.

Investigate:

- Electrical energy integration.
- State-of-Charge estimation.
- State-of-Health where supported by data.
- Voltage sag.
- Discharge uncertainty.
- Flight-speed effects.
- Payload effects where measured.
- Temperature effects where measured.
- Wind-conditioned energy demand.
- Battery-model mismatch.

Use real measured datasets for offline validation.

Separate measured quantities from estimated and simulated quantities.

Evaluate energy models on held-out flights or sequences.

---

## 28. Mission feasibility and recovery intelligence

Extend RiskAwareUAV-RTH beyond fixed return decisions.

The research supervisor should evaluate candidate simulation behaviors including:

- Continue mission.
- Reduce mission scope.
- Replan.
- Pause for reassessment.
- Return to a designated recovery destination.
- Evaluate alternative recovery destinations.
- Terminate a simulated mission conservatively.

For every assessment, record:

- Estimated energy demand.
- Available energy.
- Model uncertainty.
- Route assumptions.
- Recovery destination.
- Assessment time.
- Validity interval.
- Event definition.
- Probability or diagnostic semantics.
- Final observed outcome.

Investigate whether joint localization and energy assessment improves recovery decisions relative to independent modules.

Do not claim that a model-conditional return probability guarantees physical recovery.

---

# PART IX — INDEPENDENT AUTONOMY SUPERVISION

## 29. Runtime supervision framework

Develop a simulation-first independent supervisory layer.

Its purpose is to monitor subsystem validity and reject inconsistent or infeasible decisions.

Investigate states including:

```text
INITIALIZING
NOMINAL
CAUTIOUS
DEGRADED
REASSESSING
REPLANNING
RETURN_REQUESTED
RECOVERY
COMPLETED
HALT
FAILED
```

Define explicit transition rules, hysteresis, timeouts, reason codes and recovery conditions.

The supervisor must independently check:

- Sensor freshness.
- State-estimate validity.
- Coordinate-frame consistency.
- Covariance validity.
- Map consistency.
- Trajectory feasibility.
- Energy-assessment validity.
- Mission-state consistency.
- Unexpected communication failures.

Develop fault-injection tests.

Record both false interventions and missed interventions.

Do not treat this research supervisor as a certified safety system.

---

# PART X — NEUROMORPHIC ROBOTICS

## 30. Event-based visual intelligence

Integrate the research direction from ArcStar and Neuromorphic Robot SNN.

Implement and evaluate:

- Asynchronous event loading.
- Surface of Active Events.
- ArcStar corner detection.
- Event feature tracking.
- Event quality estimation.
- Event-frame fusion.
- Event-based motion estimation.
- Event-based visual-inertial interfaces.

Begin by reproducing the referenced algorithms on suitable real event data.

Compare against conventional feature detectors and frame-based methods under matched conditions.

---

## 31. Spiking neural intelligence

Develop a research framework for Spiking Neural Networks.

Investigate:

- Leaky Integrate-and-Fire neurons.
- Surrogate-gradient training.
- Rate encoding.
- Latency encoding.
- Population encoding.
- Temporal information processing.
- Event-driven inference.
- Lightweight spiking perception.
- Experimental spiking control.

Compare ANN and SNN architectures using identical task definitions and data splits.

Measure:

- Prediction error.
- Task success where closed-loop evaluation exists.
- Inference latency.
- Throughput.
- Spike activity.
- Memory usage.
- Robustness to noise and dropout.

Do not present spike count as measured hardware power consumption.

Investigate actual neuromorphic hardware only under a separately authorized and instrumented protocol.

---

# PART XI — ADAPTIVE AND SELF-EVOLVING INTELLIGENCE

## 32. Learning from experience

Develop a controlled learning layer based on the existing reinforcement-learning research.

Investigate:

- Supervised learning.
- Imitation learning.
- Reinforcement learning.
- Domain randomization.
- Adaptive policies.
- Continual learning.
- Online model adaptation in simulation.
- Experience replay.
- Transfer learning.

The system should investigate adaptation to:

- Sensor degradation.
- Environmental changes.
- Dynamics mismatch.
- Unfamiliar obstacles.
- Changing energy conditions.

Retain fixed classical baselines.

Evaluate learned methods under independent conditions.

Do not allow uncontrolled online learning to modify safety-critical physical control.

All experimental adaptation must remain simulation-only until independently evaluated.

---

## 33. Robotic memory and explainability

Develop a research memory module for storing:

- Previous observations.
- Environmental landmarks.
- Historical estimator-health records.
- Prior planning decisions.
- Mission outcomes.
- Failure patterns.
- Energy-consumption history.
- Relevant experimental metadata.

Investigate whether historical information improves future decisions.

Develop interpretable reason codes and decision traces.

The system should be able to record why a specific candidate behavior was accepted or rejected.

Where scientific knowledge assistance is included, use it for research queries and documentation, not direct safety-critical control.

---

# PART XII — COLLABORATIVE MULTI-ROBOT INTELLIGENCE

## 34. Multi-robot autonomy

Extend the ecosystem toward multiple cooperating simulated robots.

Investigate:

- Collaborative SLAM.
- Relative localization.
- Shared environmental beliefs.
- Multi-robot map fusion.
- Distributed uncertainty propagation.
- Communication-aware exploration.- Task allocation.
- Collaborative information gathering.
- Joint mission management.

Begin with two simulated robots.

Investigate scenarios involving:

- Delayed communication.
- Missing observations.
- Different local maps.
- Asymmetric sensor quality.
- Temporary localization failure.
- Different energy budgets.

Avoid double-counting correlated measurements.

Compare independent navigation against collaboration.

Evaluate:

- Shared-map quality.
- Localization accuracy.
- Mission completion.
- Communication bandwidth.
- Latency.
- Computational scaling.
- Robustness to communication degradation.

---

## 35. Heterogeneous aerial and ground robots

Investigate collaboration between:

- UAVs.
- Ground robots.
- Stationary sensor platforms where justified.

The aerial platform may contribute wider environmental observations.

The ground platform may contribute local semantic and geometric information.

Develop common high-level interfaces while preserving platform-specific dynamics and control.

Evaluate map consistency and collaborative exploration in simulation.

---

# PART XIII — COMPLETE ROBOTICS SIMULATION PLATFORM

## 36. Native simulator integration

Develop reproducible native simulation environments using compatible, verified software versions of:

- ROS 2 Jazzy.
- Gazebo Harmonic.
- PX4 SITL.
- RViz2.
- QGroundControl.
- RTAB-Map where appropriate.
- SLAM Toolbox where appropriate.
- Nav2 for ground robots.
- rosbag2.
- MCAP where supported.

Pin dependency versions.

Develop installation scripts, environment checks and container-based reproduction workflows.

A successful process launch is not sufficient evidence of a successful robotic mission.

Verify sensor streams, timestamps, state estimation, planning, motion execution and mission outcomes independently.

---

## 37. Simulated environments

Develop a scenario library containing:

- Indoor laboratory.
- Residential-style environment.
- Warehouse.
- Long corridors.
- Multiple rooms.
- Narrow passages.
- Unknown building geometry.
- Outdoor terrain.
- Vegetation.
- Urban pedestrian environments.
- Dynamic obstacle environments.
- Multi-level three-dimensional spaces.

Scenarios should support controlled changes in lighting, sensor availability, map knowledge, obstacle motion and resource conditions.

Use deterministic configuration files and reproducible world generation where appropriate.

---

## 38. Fault-injection infrastructure

Develop configurable simulation conditions for:

- Camera blur.
- Reduced illumination.
- Visual occlusion.
- Camera dropout.
- IMU interruption.
- LiDAR sparsity.
- Sensor delay.
- Timestamp inconsistency.
- Calibration mismatch.
- Localization drift.
- Communication loss.
- Energy-model mismatch.
- Environmental disturbances.

Keep injected corruption separate from raw recorded measurements.

Record the exact timing and parameters of each fault.

Do not change acceptance criteria after observing unfavorable outcomes.

---

## 39. Full autonomous UAV mission

The first major integrated demonstration should execute a complete simulated mission.

The mission must include:

1. Environment initialization.
2. Sensor initialization.
3. State-estimator initialization.
4. Validated simulated takeoff.
5. Initial environmental mapping.
6. Autonomous frontier selection.
7. Three-dimensional path planning.
8. Local trajectory generation.
9. Online state estimation.
10. Continuous map updates.
11. Dynamic obstacle assessment.
12. Energy-demand assessment.
13. Runtime health monitoring.
14. Response to a controlled degraded condition.
15. Mission reassessment.
16. Return or mission completion.
17. Validated simulated landing or termination.
18. Complete experimental reporting.

Use actual simulated sensor messages from the same world and clock.

Keep ground-truth state unavailable to deployable decision modules except where explicitly justified for initialization.

Do not substitute a prerecorded animation for native execution.

---

## 40. Full autonomous ground-robot mission

Develop a corresponding ground-robot demonstration.

The simulated robot should investigate:

- Indoor localization.
- Mapping.
- Semantic perception.
- Autonomous navigation.
- Dynamic obstacle awareness.
- Pedestrian-aware planning.
- Traversability.
- Estimator degradation.
- Replanning.
- Mission completion.

Reuse the existing indoor mobile robot and urban delivery research infrastructure where compatible.

Evaluate each component independently before full integration.

---

# PART XIV — PROFESSIONAL CONTROL CENTER

## 41. AETHER–AEGIS Research Dashboard

Develop a functional research dashboard that connects to actual experiment outputs or recorded telemetry.

Possible technology choices include a Python backend and a modern web frontend, selected after evaluating requirements.

The dashboard should eventually provide:

### Robot overview

- Robot identifier.
- Mission status.
- Position estimate.
- Orientation.
- Velocity.
- Operating state.
- Battery estimate.
- Sensor availability.

### 3D world viewer

- Point clouds.
- Voxel occupancy.
- Unknown space.
- Semantic map.
- Planned trajectories.
- Executed trajectories.
- Dynamic obstacles.
- Estimated future occupancy.
- Recovery destinations.

### Localization monitor

- Estimated trajectory.
- Reference trajectory in evaluation mode.
- Covariance ellipses or ellipsoids.
- ATE and RPE where reference data exists.
- NEES and NIS.
- Feature tracks.
- Sensor-health history.

### Energy monitor

- Voltage.
- Current.
- Remaining energy.
- Predicted energy demand.
- Forecast uncertainty.
- Recovery assessment.

### Decision monitor

- Candidate decisions.
- Rejection reasons.
- Supervisor state.
- Planning diagnostics.
- Intervention history.

### Experiment manager

- Dataset selection.
- Configuration selection.
- Scenario selection.
- Seed selection.
- Baseline selection.
- Local experiment execution where available.
- Results comparison.
- Artifact export.

### Scientific analysis

- Metric tables.
- Calibration diagrams.
- Trajectory comparisons.
- Uncertainty visualization.
- Failure distributions.
- Runtime benchmarks.
- Confidence intervals.

Never populate an apparently live dashboard with fabricated telemetry.

Clearly label synthetic scenarios, recorded-data replay and native simulation.

The dashboard must not provide uncontrolled physical actuation.

---

# PART XV — SCIENTIFIC BENCHMARK PLATFORM

## 42. Experimental orchestration

Develop a reproducible experiment runner.

Every experiment must record:

- Experiment identifier.
- Research question.
- Hypothesis.
- Candidate method.
- Baseline.
- Dataset or world.
- Exact configuration.
- Git revision.
- Dependency versions.
- Seed.
- Runtime environment.
- Hardware.
- Raw results.
- Derived metrics.
- Failure status.
- Provenance.
- Known limitations.

Generate machine-readable manifests and experiment summaries.

Support resumable execution and prevent accidental overwriting of historical results.

---

## 43. Main ablation study

Develop a core comparison between:

- A: Conventional autonomy baseline.
- B: Pose-health-aware autonomy.
- C: Environmental-uncertainty-aware planning.
- D: Energy-aware autonomy.
- E: Pose and environmental uncertainty.
- F: Pose and energy uncertainty.
- G: Environmental and energy uncertainty.
- H: Joint pose, environmental and energy uncertainty.
- I: Joint uncertainty with active perception.
- J: Joint uncertainty with dynamic forecasting.
- K: Full validated experimental framework.

Compare equivalent configurations under matched exogenous conditions.

Add neuromorphic, adaptive and collaborative extensions as separately identifiable ablations rather than changing many components simultaneously.

Predefine primary outcomes before final evaluation.

---

## 44. Evaluation metrics

Measure applicable metrics across the complete architecture.

### Localization

- ATE.
- RPE.
- Position RMSE.
- Orientation error.
- Velocity error.
- Drift.
- NEES.
- NIS.
- Empirical coverage.

### Mapping

- Map completeness.
- Geometric accuracy.
- Occupancy consistency.
- Semantic accuracy.
- Unknown-space coverage.

### Planning

- Planning success.
- Planning latency.
- Path length.
- Trajectory smoothness.
- Obstacle clearance.
- Replanning frequency.
- Dynamic feasibility.

### Mission performance

- Mission completion.
- Early recovery.
- Recovery success.
- Energy exhaustion.
- Timeout.
- Failed initialization.
- Mission progress.
- Remaining energy.

### Reliability

- Tracking failure rate.
- False interventions.
- Missed interventions.
- Failure-detection delay.
- Recovery time.
- Robustness under domain shift.

### Computational performance

- CPU usage.
- GPU usage.
- Memory.
- Median latency.
- Tail latency.
- Throughput.
- Actual energy or power measurements where available.

Do not collapse fundamentally different outcomes into a single favorable score without justification.

---

## 45. Statistical methodology

Implement appropriate scientific analysis including:

- Multiple independent seeds.
- Paired comparisons.
- Confidence intervals.
- Effect-size estimation.
- Cluster-aware bootstrap.
- Sensitivity analysis.
- Robustness analysis.
- Appropriate hypothesis tests.

Treat correlated frames as correlated observations.

Use sequence-level or mission-level statistical units where scientifically appropriate.

Separate development, calibration and final evaluation.

Preserve unfavorable results.

Do not claim statistical significance from a single favorable experiment.

Do not interpret zero observed failures as proof of zero failure probability.

---

# PART XVI — VISUALIZATION AND SCIENTIFIC ARTIFACTS

## 46. Research visualization suite

Generate actual visualizations from completed experiments.

Include:

- Estimated and reference trajectories.
- Three-dimensional maps.
- Point clouds.
- Occupancy grids.
- Semantic overlays.
- Covariance ellipses.
- Calibration plots.
- Error distributions.
- Failure timelines.
- Energy forecasts.
- Mission outcome comparisons.
- Planner comparisons.
- Computational-efficiency plots.
- Multi-robot map visualizations.

Record the script, data source, configuration and revision associated with every important figure.

---

## 47. Native simulator recordings
Produce actual recordings of completed simulator experiments.

Capture:

- Gazebo simulator windows.
- RViz2 mapping views.
- Robot trajectory execution.
- Sensor visualizations.
- Mission telemetry.
- Dashboard views.

Preserve original recordings and metadata.

Clearly label whether each recording demonstrates success, partial completion or failure.

Never generate fictional simulator footage and present it as evidence.

---

## 48. Professional repository presentation

Develop a consistent scientific visual identity.

Create:

- AETHER–AEGIS logo.
- Professional hero banner.
- Graphical abstract.
- Architecture diagrams.
- Research-status overview.
- Actual demonstration gallery.
- Benchmark tables.
- Installation instructions.
- Reproduction commands.
- Citation metadata.
- Contribution guidelines.
- Scientific limitations.

Conceptual illustrations must be labeled as conceptual.

README metrics must trace to actual experimental artifacts.

Preserve existing automated README media-generation mechanisms in the upstream repositories.

---

# PART XVII — SCIENTIFIC PUBLICATION PROGRAM

## 49. Potential research papers

Investigate the following possible publication directions.

### Paper 1 — AEGIS-VIO

Uncertainty-aware visual-inertial estimation and estimator-health monitoring under degraded observations.

### Paper 2 — AETHER

Belief-aware autonomous 3D exploration and trajectory planning under environmental and localization uncertainty.

### Paper 3 — Mission intelligence

Energy-aware autonomous mission decisions under uncertain battery and environmental conditions.

### Paper 4 — AETHER–AEGIS

Unified uncertainty-aware robotic autonomy combining localization, environmental belief, motion planning and mission supervision.

### Paper 5 — Neuromorphic autonomy

Event-based perception and neuromorphic robotic intelligence under degraded sensing.

### Paper 6 — Collaborative autonomy

Uncertainty-aware collaborative mapping and exploration using heterogeneous robotic platforms.

These are candidate research directions, not established novel contributions.

Conduct systematic literature analysis before defining originality claims.

Potential publication venues may include ICRA, IROS, IEEE Robotics and Automation Letters, Autonomous Robots, IEEE Transactions on Robotics and other scientifically appropriate venues.

Publication readiness must be determined by actual evidence, not by manuscript completion alone.

---

## 50. Mathematical and scientific documentation

For every major research contribution, produce:

- Literature review.
- Research gap.
- Research hypothesis.
- Mathematical formulation.
- Algorithm description.
- Pseudocode.
- Implementation explanation.
- Complexity analysis.
- Experimental protocol.
- Baseline comparison.
- Statistical analysis.
- Failure analysis.
- Limitations.
- Reproducibility instructions.

Maintain English documentation suitable for international researchers.

Provide detailed Greek academic documentation where useful.

Never fabricate citations, DOIs, references or publication claims.

---

# PART XVIII — ENGINEERING AND VALIDATION

## 51. Professional research software engineering

Require:

- Modular software design.
- Explicit interfaces.
- Typed contracts.
- Versioned schemas.
- Configuration-driven execution.
- Deterministic fixtures.
- Dependency management.
- Structured logging.
- Unit tests.
- Integration tests.
- Regression tests.
- Numerical tests.
- Property-based tests where justified.
- Documentation.
- Continuous integration.

Use small, reviewable increments.

Do not perform destructive refactoring solely for cosmetic consistency.

Preserve working components and historical experiment artifacts.

---

## 52. Security, privacy and repository integrity

The central repository was created as a public repository.

Do not expose:

- Private thesis source code.
- Unpublished private results.
- Private repository material.
- Restricted datasets.
- Credentials.
- API keys.
- Personal data.
- Unauthorized recordings.

Use local adapters for private dependencies.

Publish original integration code and permitted artifacts only.

Do not change repository visibility, ownership or licensing without explicit authorization.

Do not redistribute third-party code or data unless the relevant license permits it.

---

## 53. GitHub development process

You are authorized to perform ordinary research engineering work within the permitted repositories.

This includes:

- Reading source code.
- Cloning repositories.
- Creating feature branches.
- Implementing algorithms.
- Correcting verified defects.
- Adding tests.
- Executing local experiments.
- Downloading permitted data within available resources.
- Training models locally.
- Creating reproducibility artifacts.
- Committing verified changes.
- Pushing research branches.
- Creating and updating pull requests.

Inspect existing branches before modifying them.

Do not overwrite existing user work.

Do not merge into the default branch without explicit authorization.

Do not enable paid infrastructure or modify billing settings.

All physical hardware operation requires a separate authorized protocol.

---

# PART XIX — COMPLETE IMPLEMENTATION ROADMAP

## 54. Dependency-ordered milestones

### Phase 0 — Repository audit

Verify existing code, datasets, tests, branches, evidence and blockers.

### Phase 1 — Scientific foundations

Resolve existing PR findings, establish validated contracts, provenance and reproducible baseline execution.

### Phase 2 — Dataset platform

Implement actual acquisition, integrity verification, preprocessing, adapters and sequence-disjoint evaluation.

### Phase 3 — Robust localization

Execute AEGIS-VIO on real recorded data and establish localization and uncertainty benchmarks.

### Phase 4 — Three-dimensional mapping

Build and evaluate geometric, probabilistic and semantic maps.

### Phase 5 — Motion prediction

Evaluate dynamic forecasting and future occupancy on suitable recorded trajectories.

### Phase 6 — Motion planning

Develop 3D global planning, local trajectories, replanning and independent feasibility checks.

### Phase 7 — Energy intelligence

Validate measured-data energy forecasting and model-conditional recovery assessment.

### Phase 8 — Joint uncertainty

Integrate pose, map, dynamic prediction and energy assessments using explicit statistical semantics.

### Phase 9 — Offline system integration

Execute complete deterministic replay experiments using compatible real subsystem outputs.

### Phase 10 — Native aerial simulation

Execute and record integrated ROS 2 / Gazebo / PX4 SITL missions.

### Phase 11 — Native ground-robot simulation

Execute semantic-aware autonomous navigation in dynamic ground-robot environments.

### Phase 12 — Active perception

Evaluate information-aware exploration and uncertainty reduction.

### Phase 13 — Neuromorphic perception

Evaluate event-camera and spiking approaches on real event datasets and appropriate simulations.

### Phase 14 — Adaptive intelligence

Evaluate learning and adaptation under matched simulated degradation conditions.

### Phase 15 — Collaborative robotics

Evaluate multi-robot mapping, communication and cooperative exploration.

### Phase 16 — Research dashboard

Connect actual experiment and simulator telemetry to a functional visualization and analysis platform.

### Phase 17 — Comprehensive benchmark

Execute the predefined scientific ablations and statistical analysis.

### Phase 18 — Publication artifacts

Freeze reproducible evidence, technical documentation and manuscript drafts.

### Phase 19 — Hardware research preparation

Prepare separately reviewed platform requirements, experimental protocols and hardware-validation prerequisites.

Actual physical operation is outside the current automatic execution authorization.

---

## 55. Definition of completion

The complete ecosystem must eventually provide:

- Working source code.
- Independently tested modules.
- Actual acquired datasets where permitted.
- Reproducible preprocessing.
- Executed real-data estimation.
- Evaluated perception models.
- Measured uncertainty diagnostics.
- Functional 3D mapping.
- Working planning algorithms.
- Validated energy models.
- Joint uncertainty interfaces.
- Executed integrated offline experiments.
- Actual native UAV simulation.
- Actual native ground-robot simulation.
- Fault-injection experiments.
- Neuromorphic experiments.
- Multi-robot experiments.
- Functional research dashboard.
- Original experimental recordings.
- Scientific reports.
- Reproducible benchmark artifacts.

A milestone is complete only when its required implementation and evidence exist.

Documentation alone does not establish completion.

---

# PART XX — EXECUTION DIRECTIVE

## 56. Begin actual development

Do not respond with another generic proposal.

Do not simply restate this specification.

Use it as the master engineering and research objective.

Immediately:

1. Attach the central AETHER–AEGIS repository.
2. Inspect PR #1 and its current implementation.
3. Reinspect the three primary upstream repositories.
4. Resolve the reported Phase 0 findings.
5. Create a versioned master specification in the central repository, excluding private source content.
6. Establish a dependency-ordered implementation backlog.
7. Begin actual dataset inventory and verified acquisition.
8. Execute the existing baselines.
9. Implement the next missing scientifically meaningful component.
10. Run tests and inspect actual results.
11. Diagnose failures.
12. Commit and push verified work.
13. Continue with subsequent executable milestones within available resources.

When blocked by unavailable data, compute, credentials, licenses or hardware, document the blocker and continue with independent executable tasks.

For every work session, report:

- What was implemented.
- Which datasets were actually acquired.
- Which algorithms were executed.
- Which tests passed or failed.
- Which experiments completed.
- Which artifacts were produced.
- Which files and repositories changed.
- Which pull requests were created or updated.
- Which capabilities remain unvalidated.
- The next dependency-ordered milestone.

Do not promise asynchronous completion or claim work that has not been executed.

---

## 57. Non-negotiable scientific integrity

Never fabricate:

- Dataset acquisitions.
- Sensor measurements.
- Ground-truth trajectories.
- Experimental results.
- Benchmark improvements.
- Training runs.
- Model checkpoints.
- Simulator recordings.
- Test results.
- Hardware measurements.
- Scientific references.
- Statistical significance.
- Publication status.
- Safety guarantees.

Do not conceal failed experiments.

Do not weaken evaluation criteria to obtain successful demonstrations.

Do not expose restricted or private research material.

Do not confuse synthetic examples with real evidence.

The ultimate goal is to establish AETHER–AEGIS as a scientifically credible, modular autonomous robotics ecosystem capable of investigating advanced perception, uncertainty, planning, learning, energy management and collaborative intelligence.

**Build an actual research system, not an impressive collection of unverified code.**

**Preserve the independent research value of every participating repository.**

**ISCAI-PC-FMCW and both EYLO repositories must remain completely untouched.**

BEGIN IMPLEMENTATION.