# Recorded SLAM replay diagnostics

Run [49491689946](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49491689946) failed before reading the recording: `ModuleNotFoundError: No module named 'rosbag2_py'`. Explicit ROS Python reader, serialization and runtime packages were added to the replay workflow. This is a dependency fix, not a confirmed successful replay. The rerun must demonstrate actual map and plan processing. Preserve the initial failure in the record.

Retry [49491984148](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49491984148) also failed with the same import error despite `ros-jazzy-rosbag2-py` being installed and the artifact download succeeding with matching SHA-256. The invocation `PYTHONPATH=src` overwrote the sourced ROS Python module path. The next revision preserves that path, uses `/usr/bin/python3`, and explicitly probes the import before replay. Both failures remain recorded; the third attempt must still be verified.
