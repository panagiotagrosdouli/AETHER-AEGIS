# Native dynamic-obstacle prediction: reference-track baseline

Two original verified native ground-mission ZIP files were downloaded and their SHA-256 verified. Extracted 1,431 and 1,239 recorded obstacle ground-truth positions. The predictor receives an oracle observation of past and present position; this is deliberately an isolated algorithm benchmark, never a deployable sensor stream or a navigation input. Both missions use the same scripted crossing, so the two recordings do not establish independent-environment generalization.

Fixed protocol: 0.5 s trailing velocity estimate; forecast at actual sample origins separated by at least 2 s; endpoints at 0.5, 1 and 2 s; interpolate the future reference only for evaluation. All 43 eligible origins and 129 horizon evaluations retained. Stationary baseline vs constant velocity, no fitting or tuning. Four local synthetic tests passed (including future-invariance, nonmonotonic timestamps and short tracks).

| Horizon | Stationary mean endpoint error | CV mean endpoint error | Stationary RMSE | CV RMSE |
| --- | ---: | ---: | ---: | ---: |
| 0.5 s | 0.03315 m | 0.00475 m | 0.06275 m | 0.02194 m |
| 1 s | 0.06630 m | 0.00951 m | 0.12550 m | 0.04389 m |
| 2 s | 0.13213 m | 0.03004 m | 0.24460 m | 0.10010 m |

At 2 s the largest CV error is 0.42438 m. The low mean reflects a simple scripted object motion including stationary segments; no significance, real pedestrian, sensor tracking, uncertainty calibration or collision claim. No ground truth is fed into a native controller. Actual benchmark ran locally with Python 3.13; [aggregate](../evidence/native_track_forecast_summary.json).

Reproduce using the pinned original archives (artifact IDs 16854724868 and 16863237166, before expiry) with:

```bash
python -m unittest discover -s benchmarks/native_tracks -v
python benchmarks/native_tracks/forecast_native_tracks.py original.zip shadow.zip --output results/forecast.json
```

The branch workflow repeats the computation and checks the full per-window report SHA-256 against the local report. This consumes prior native recordings; it is not a new native simulation.

Cloud reproduction [49512185748](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49512185748) succeeded, including the exact report SHA-256 check. The complete window report is preserved in the workflow artifact.
