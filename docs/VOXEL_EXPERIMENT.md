# Discrete 3D exploration experiment

A standalone idealized 7 x 5 x 4 voxel world with six-axis finite-range observations and a static hidden obstacle wall. Mapping tracks free, occupied and unknown cells; planning uses breadth-first search in known free cells and a deterministic frontier heuristic. Truth is used by the simulated sensor and independent step check, not exposed to the planner. The robot's exact cell is supplied, so this is not SLAM or visual-inertial estimation.

The nominal and low-energy worlds require a vertical detour through a single opening. The blocked world has no opening. Two policies share the same world and frozen move-cost schedule; the guarded policy uses a fixed 1.8 Wh/step toy upper bound and 2 Wh reserve, not a learned forecast. The guard can trade task progress for recovery. No real battery, continuous geometry, moving obstacles, pose noise, or flight dynamics.

## Observed local results (Python 3.13.5)

Run:
- PYTHONPATH=src python -m unittest discover -s tests -p test_voxel.py -v
- PYTHONPATH=src python -m aether_aegis.voxel_experiment --output results/voxel.json

Five new unit tests passed. 18 deterministic trials, seeds 7, 11, 23; report SHA-256 5a09ce31dc877d61f035cc0c71b00b37108964a944ad35f2d526f350028841f4.

| Scenario | Baseline (3 runs) | Guarded (3 runs) |
| --- | --- | --- |
| Nominal | 3 mission complete | 3 mission complete |
| Low energy | 3 energy exhausted | 3 early recovery |
| Blocked | 3 energy exhausted | 3 early recovery |

Zero trajectories intersected occupied cells in this idealized model. Early recovery is not task completion. Results are small, synthetic development fixtures with a known cost envelope; they establish neither statistical superiority nor flight safety. Full upstream integration and real dataset validation remain pending.
