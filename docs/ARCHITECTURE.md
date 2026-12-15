# Integration architecture and scientific scope

## Current offline contract

All ticks share one synthetic discrete clock. Grid coordinates are integer cells in `grid_xy`. Pose covariance is stored as (xx, xy, yy) in cell squared; its maximum eigenvalue gives a descriptive standard-deviation scale. A health score in [0,1] is a diagnostic input, not a calibrated probability. The pose-only and joint policies use twice this scale as a heuristic clearance, not a confidence guarantee. No position error is actually injected into the ideal cell observations. Health and covariance are scheduled, not estimated from sensors.

The planner searches observed free cells with four-neighbour connectivity. Unknown and occupied cells are excluded; boundary distance is treated conservatively by the optional clearance proxy. The static observed grid is supplied by the scenario; no SLAM, frontier exploration or dynamic map updates occur.

Energy is synthetic remaining Wh, with estimated Wh per move and a fixed 2 Wh margin. The estimate uses the previous tick's realized consumption, floored at 1 Wh. Holding costs 20% of a move in this toy model. The wind condition is a scheduled increase in energy cost, not aerodynamic dynamics. A matched schedule is hashed with the static geometry and initial conditions. Policies consume it on the same discrete clock, but their actions and realized energy use differ. Returning is latched. The baseline uses the same input-validation and known-free planning rules, without optional pose or energy gates.

A return path is not a guarantee of feasible recovery: energy can still be exhausted, perception may remain degraded, and timeout is possible. No real-world collision probability, calibration, continuous geometry or hardware safety is evaluated.

## Future interface gates

Before connecting external estimator, mapping, planner or energy modules, require versioned data contracts, source hashes and monotonic clock semantics; explicit frame transformations and SI units; independent reference data unavailable to the policy; disjoint model fitting and evaluation; and frozen disturbance schedules. Do not conflate diagnostic scores with probabilities or assume independent uncertainty sources.

The next experiment must use actual recorded estimator and mission-assessment outputs via offline adapters. Native ROS 2 / Gazebo / PX4 simulation follows only after offline checks. Real actuation is outside this project's current scope.
