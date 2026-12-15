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

Run the same pinned upstream high-risk native scenario, registered RGB-D model/world, PX4 and DDS versions, with the original strict outbound/RTL/near-home-disarm probe. Remove RTAB-Map, RViz2 and desktop capture from the diagnostic run and run headless. No safety gate or telemetry freshness limit is changed. This changes several resource and startup conditions at once, so it is an isolation step, not a single-factor causal experiment. It does not satisfy concurrent SLAM or full mission completion even if successful. Preserve native ULogs and original telemetry. The workflow outcome is pending.
