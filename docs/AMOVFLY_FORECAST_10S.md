# Causal 10-second energy-forecast pilot

Eight actual prepared flight CSVs from the pinned AMOVFLY source were parsed and evaluated in the JavaScript execution environment. Three A10 settings (2,4,6) were used for fitting pooled mean power; A10 setting 8 and A20 settings 2,4,6,8 were evaluated without fitting on them. These are exploratory held-out files, not a pristine preregistered test set. The earlier energy pilot already inspected the A10S8 flight.

At each forecast origin, three point predictors estimate energy over exactly the next 10 seconds: pooled training mean power, latest measured power, and trailing 10-second integrated power. The outcome is obtained by trapezoidal integration with linearly interpolated endpoint. Forecasts use only samples at or before their origin. Origins are at least 10 seconds apart. No future duration or future power is used in prediction. A self-check changes future power while verifying all predictions at the same origin remain unchanged.

Five implementation self-checks passed in the same JavaScript environment. 272 evaluation windows across five flights. Micro-average MAE (Wh): pooled 0.06947, instantaneous 0.05153, trailing 0.05322. See JSON for per-flight errors and negative bias. Windows are not independent statistical replicates; no significance test, calibrated uncertainty or route feasibility claim is made. The causality of upstream preprocessing has not been audited.

## Reproduction

Run `node scripts/amovfly_forecast.mjs --self-test` or `node scripts/amovfly_forecast.mjs /path/to/authorized/AMOVFLY`. The Node wrapper verifies pinned Git blob hashes from local bytes before analysis. The analytic functions were executed directly in JavaScript against source API text; the standalone Node wrapper has not been run on a local checkout. Raw CSVs are not included; source licensing and redistribution remain unverified. No paid compute or native flight simulation was used.
