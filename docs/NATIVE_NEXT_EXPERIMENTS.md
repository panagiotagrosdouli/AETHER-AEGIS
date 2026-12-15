# Native simulation: next controlled experiments

## Actual aerial failure (run 49490779722)

The original 52,022,651-byte artifact was downloaded; SHA-256 verified against GitHub: `7a49299b658cd95657bbdc0793af19b127e2b62ef31ed343160f6a4a0648a571`. Local analysis of telemetry.jsonl and flight, perception and simulator logs found four battery updates and 5,847 state records. The last battery receipt was at 11.2513 s; ABORT_MISSION at 14.5020 s (age 3.2507 s, exceeding the pinned 3-second freshness condition). The abort explicitly reports invalid or expired telemetry. Estimated maximum height 0.336 m, horizontal distance 0.052 m. PX4 logs confirm arming, takeoff detection and landing at the current position; there is no verified ordered outbound or native RTL. Perception recorded 240 RGB, 267 depth, 71 odometry and zero cloud messages. RTAB-Map reports missing transforms and extrapolation warnings. No cloud accuracy or successful airborne SLAM evidence.

[Failed run](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490779722) · [Raw artifact](https://github.com/panagiotagrosdouli/AETHER-AEGIS/actions/runs/49490779722/artifacts/16856434579) · [Permanent aggregate](../evidence/native_aerial_failure_49490779722.json).

The retry reduces only desktop capture resolution from 1920×1080 to 1600×900, maintaining 15 fps, the registered camera geometry, pinned upstream and all original freshness/flight/SLAM acceptance gates. This is a workload hypothesis, not proof of cause; CPU contention and missing telemetry must be investigated independently. No simulated or physical safety mechanism is disabled.

## Controlled ground-robot interruption

The prior recovery job 49491689719 was cancelled during package installation; no mission result exists. Retry uses bounded network timeouts and the same three-second dropout protocol and acceptance gates.

## Footprint-aware recorded-map experiment

The pinned Nav2 configuration sets robot_radius to 0.25 m. Use it as a planar disk approximation. From each recorded SLAM map, preserve only observed free centers whose neighboring blocked cell squares and half-step cardinal-edge interpolation are excluded by a conservative erosion margin. Point-cell baseline (45/58 paths) must reproduce; compare all 58 matched requests without discarding rejected endpoints. Four unit tests of the erosion passed locally on byte-identical code. The comparison wrapper and ROS adapter modifications await cloud validation. Neither the discrete centerline nor the snapped endpoints establish continuous clearance or live collision avoidance. No physical commands are published.
