# Research roadmap

This is a dependency-ordered plan, not completed functionality.

| Stage | Acceptance gate |
| --- | --- |
| 1. Offline scaffold | Typed inputs, known-free search, policy variants, paired synthetic traces and tests |
| 2. External adapters | Pin authorized source revisions; consume timestamped estimator and energy records, validate clocks/frames/units and reject malformed input |
| 3. 3D planning | Independent occupancy and continuous clearance evaluation; compare planning baselines on frozen worlds |
| 4. Joint uncertainty | Define prediction and recovery events; test calibration and dependence on sequence-disjoint data |
| 5. Native simulation | Reproduce an actual ROS 2 / Gazebo / PX4 SITL mission, with telemetry, reference pose and strict success/failure criteria |
| 6. Benchmark | Predeclare outcomes, paired multi-seed ablations, include failed and incomplete missions and report uncertainty intervals |
| 7. Perception extensions | Separately validate semantic, dynamic-motion and event-camera modules before integration |
| 8. Multi-robot extensions | Measure correlated map fusion, communication failure and scaling on independent scenarios |
| 9. Publication | Review primary literature, freeze evidence and document reproducibility and negative results |

Keep existing independent repositories separate. Do not import private material into this public workspace without explicit authorization. Hardware testing is a separate supervised milestone, not an automated action.
