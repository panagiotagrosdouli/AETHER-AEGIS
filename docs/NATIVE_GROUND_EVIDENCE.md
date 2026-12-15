# Native ground mission — verified run 49490416145

The cloud workflow completed successfully on 2026-12-15. All steps including native desktop mission, recorded-bag audit and artifact upload succeeded. The central audit JSON was extracted from the actual job log and is preserved in [evidence/native_ground_49490416145.json](../evidence/native_ground_49490416145.json).

[Run](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490416145) · [Artifact ZIP](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490416145/artifacts/16854724868), 19,534,777 bytes, expires 2026-12-22. Download the original archive before expiry; video and raw MCAP are not stored in Git. The video stream was checked by the cloud auditor, not manually visually reviewed here.

| Metric | Result |
| --- | ---: |
| Goal error | 0.114889 m |
| Sampled moving-obstacle clearance | 0.111380 m |
| Absolute navigation odometry RMSE (no fitted alignment) | 0.264369 m |
| Paired displacement RMSE, VIO | 0.264507 m |
| Paired displacement RMSE, wheel comparator | 0.195247 m |
| Accepted visual updates during mission | 244 |
| Map messages in bag | 79 |
| IMU messages | 6160 |
| Stereo messages | 616 each |
| Ground-truth path | 5.073107 m |

Wheel odometry had lower paired displacement RMSE in this recording; it was an offline comparator, not the navigation source. One successful dynamic crossing does not establish generalization, calibrated uncertainty, continuous collision clearance or physical safety. The native mission uses upstream Nav2, SLAM Toolbox and VIO. AETHER's central planner did not control the robot.

## Next increment: recorded SLAM map replay

The central VoxelMap path search consumes the recorded /map and /plan topics. It uses only a previously received map in the same frame and within five simulated seconds of the plan header. It takes the Nav2 plan endpoints (not ground truth) and finds a four-neighbour path on observed zero-occupancy cells in a single voxel layer. Unknown and uncertain cells are blocked. The adapter handles map origin yaw and emits every attempted plan outcome. This is a point-cell geometry replay, not an independent navigation task, footprint-aware path, live integration or three-dimensional SLAM.

Four local synthetic unit tests passed on exact source blobs, with PYTHONPATH=src python -m unittest discover -s tests -p test_slam_map_replay.py -v. The cloud replay runs on the original MCAP artifact. Its result has not yet been observed. A separate native recovery workflow runs a controlled three-second visual dropout using the same pinned upstream revision. Neither pending run is marked successful in this document.
