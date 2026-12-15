# AMOVFLY measured-energy pilot

The authors' prepared flight CSVs were read in full through GitHub at a fixed source revision. Four selected UavY P0A10 files (speed settings 2, 4, 6 and 8) contained 11,682 rows in total. All used timestamps were nondecreasing with no duplicates, positive voltage and nonnegative current. Source documentation defines time in seconds, voltage in V and current in A. Electrical energy was computed by trapezoidal integration of V*I over elapsed time, divided by 3600.

A deliberately simple constant-mean-power baseline was fit on the three lower speed settings using pooled energy divided by pooled duration. The 8-setting flight was held out of fitting; its **observed** duration was multiplied by that mean power. It is a retrospective different-speed pilot, not chronological forecasting or a deployable RTH estimator.

| Setting | Rows | Energy (Wh) | Mean power (W) |
| --- | ---: | ---: | ---: |
| 2 | 3316 | 36.858 | 199.125 |
| 4 | 2975 | 33.921 | 205.307 |
| 6 | 2784 | 33.004 | 213.464 |
| 8 (held out) | 2607 | 32.015 | 221.125 |

Prediction 29.758 Wh, actual 32.015 Wh; absolute error 2.257 Wh, signed relative error -7.05%. This is one evaluation flight, not evidence of population performance. No uncertainty calibration, wind effect or battery-state estimation was performed.

Source: [AMOVFLY pinned revision](https://github.com/YujiaoHu/AMOVFLY-Dataset/tree/67069ed00ddbebd62b71aa9bb1272415e9b15ff8). No explicit license file found at this revision; permission to redistribute is unverified. No raw CSV, coordinates or personal metadata are included. The JSON summary records source paths and API-reported Git blob IDs. Raw SHA-256 hashes were not computed.

The actual CSV computation ran in JavaScript against the source text. The equivalent Python reproduction tool, scripts/amovfly_energy.py, passed 3 synthetic unit tests locally; it has not yet been rerun on the actual CSV files because the local runtime has no network access. On an authorized local checkout of the pinned source, run `python scripts/amovfly_energy.py /path/to/AMOVFLY-Dataset`; the script checks the exact Git blob IDs before parsing. Do not copy restricted raw data into this repository.
