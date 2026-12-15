# Native PX4 battery-stream diagnosis

Both actual failed mission archives were downloaded and SHA-256 verified. A bounded ULog v1 parser reads only the timestamps of selected native PX4 logged topics, following the [PX4 ULog format specification](https://docs.px4.io/main/en/dev_log/ulog_file_format). It rejects unsupported flags, appended data, truncated records and unsupported selected timestamp layouts. It is not a full ULog validator. Three local synthetic parser tests passed. Actual original logs were executed locally; the resulting JSON SHA-256 is `6c9a3531d426ab45fa2bb8a3cdd1e93f550ad453764ee6f75f0629adbf736c25`.

| Run | Native battery records | Native position records | Position timestamps continue after last battery record |
| --- | ---: | ---: | ---: |
| 49490779722 | 37 | 1607 | 6.712 s |
| 49508146645 | 38 | 1639 | 6.684 s |

Both ULogs contain zero logger dropout messages. That does not exclude other loss mechanisms. The observed battery stream ceases in the native logged data while position continues; this argues against treating the issue as solely a ROS subscription defect. Logger topic selection/rate, simulator battery generation, DDS, clock mapping and scheduling still require investigation. Do not equate PX4 internal timestamps with ROS receipt time. Both ROS traces contain only four raw battery messages and subsequently abort on invalid/expired telemetry.

[Permanent selected-topic results](../evidence/native_px4_ulog_coverage.json). Reproduce:
```bash
python -m unittest discover -s benchmarks/px4_ulog -v
python benchmarks/px4_ulog/audit_px4_ulog.py first-aerial.zip second-aerial.zip
```

## Next controlled diagnostic

Run the same pinned upstream high-risk native scenario, registered RGB-D model/world, PX4 and DDS versions, with the original strict outbound/RTL/near-home-disarm probe. Remove RTAB-Map, RViz2 and desktop capture from the diagnostic run and run headless. No safety gate or telemetry freshness limit is changed. This changes several resource and startup conditions at once, so it is an isolation step, not a single-factor causal experiment. It does not satisfy concurrent SLAM or full mission completion even if successful. Preserve native ULogs and original telemetry. The [actual headless diagnostic run 49512604192](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49512604192) completed with failure (strict probe exit 2). The native outbound leg was observed, but the probe did not observe a direct-return action, subsequent RTL, or home disarm. The original archive SHA-256 and ULog SHA-256 were independently verified. Offline parsing found 235 native battery records and 286 raw ROS battery receipts; native battery recording extended to 49.752 s, while local position extended to 49.844 s. All 235 current values were the unavailable -1 A sentinel. The 571 decisions comprised 535 CONTINUE_MISSION and 36 EMERGENCY_LAND; no direct return. These counts do not measure transport loss. The different headless conditions coincided with a sustained battery stream but did not solve mission completion or establish causality. [Permanent measured failure report](../evidence/native_headless_failure_49512604192.json). The strict gate remains unchanged.
