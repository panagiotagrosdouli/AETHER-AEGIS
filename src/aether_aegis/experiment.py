"""Small deterministic, paired, abstract grid experiment; no ROS/PX4 or VIO."""
import argparse
import csv
import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from random import Random

from .contracts import Cell, Energy, Pose, Snapshot
from .supervisor import Policy, decide


@dataclass(frozen=True)
class Scenario:
    name: str
    seed: int
    energy_wh: float
    actual_step_wh: tuple[float, ...]
    health: tuple[float, ...]
    sigma: tuple[float, ...]
    unknown: tuple[Cell, ...] = ()

    def digest(self) -> str:
        truth = {"scenario": asdict(self), "home": HOME, "goal": GOAL,
                 "size": (WIDTH, HEIGHT), "obstacles": sorted(OBSTACLES)}
        encoded = json.dumps(truth, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(encoded.encode()).hexdigest()


HOME, GOAL = (1, 2), (7, 2)
WIDTH, HEIGHT = 9, 5
OBSTACLES = frozenset({(4, 2), (4, 3)})


def scenarios(seed: int) -> tuple[Scenario, ...]:
    rng = Random(seed)
    noise = tuple(rng.uniform(0.9, 1.1) for _ in range(40))
    nominal = (0.1,) * 40
    degraded = tuple(0.9 if 3 <= i < 7 else 0.1 for i in range(40))
    wide = tuple(0.65 if 3 <= i < 7 else 0.1 for i in range(40))
    windy = tuple(v * (1.7 if i >= 3 else 1.0) for i, v in enumerate(noise))
    return (
        Scenario("nominal", seed, 30, noise, nominal, nominal),
        Scenario("wind", seed, 23, windy, nominal, nominal),
        Scenario("pose_dropout", seed, 30, noise, degraded, wide),
        Scenario("combined", seed, 23, windy, degraded, wide),
        Scenario("unknown_goal", seed, 30, noise, nominal, nominal, (GOAL,)),
    )


def run(scenario: Scenario, policy: Policy) -> dict:
    cell, remaining = HOME, scenario.energy_wh
    returning = reached = False
    steps = holds = 0
    trace = []
    occupied = OBSTACLES
    free = frozenset((x, y) for x in range(WIDTH) for y in range(HEIGHT))
    free = free - occupied - frozenset(scenario.unknown)
    status = "timeout"
    for tick, cost in enumerate(scenario.actual_step_wh):
        # Idealized grid-cell observation; no real estimator or continuous dynamics.
        var = scenario.sigma[tick] ** 2
        # Prior tick's realized cost is available only after that step; no future access.
        estimate = max(1.0, trace[-1]["observed_step_wh"]) if trace else 1.0
        snap = Snapshot(Pose(tick, "grid_xy", cell, (var, 0.0, var), scenario.health[tick]),
                        Energy(tick, remaining, estimate, 2.0), free, occupied, WIDTH, HEIGHT)
        decision = decide(snap, tick, HOME, GOAL, returning, policy)
        returning = returning or decision.mode == "RETURN"
        trace.append({"tick": tick, "cell": cell, "remaining_wh": remaining,
                      "mode": decision.mode, "reason": decision.reason,
                      "observed_step_wh": 0.0})
        if returning and cell == HOME:
            status = "mission_complete" if reached else ("recovered" if steps else "not_dispatched")
            break
        if decision.mode == "HOLD":
            holds += 1
            consumed = 0.2 * cost  # explicit toy stationary-energy assumption
        elif len(decision.path) > 1:
            cell = decision.path[1]
            steps += 1
            consumed = cost
        else:
            consumed = 0.2 * cost
        trace[-1]["observed_step_wh"] = consumed
        remaining -= consumed
        if remaining <= 0:
            status = "energy_exhausted"
            break
        if cell == GOAL:
            reached = returning = True
        if returning and cell == HOME:
            status = "mission_complete" if reached else "recovered"
            break
    return {"scenario": scenario.name, "seed": scenario.seed, "policy": policy.value,
            "truth_sha256": scenario.digest(), "status": status, "goal_reached": reached,
            "home_reached": cell == HOME and remaining > 0, "steps": steps, "holds": holds,
            "remaining_wh": remaining, "trace": trace}


def benchmark(seeds: tuple[int, ...]) -> list[dict]:
    return [run(s, p) for seed in seeds for s in scenarios(seed) for p in Policy]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=[7, 11, 23])
    parser.add_argument("--output", type=Path, default=Path("results/offline"))
    args = parser.parse_args()
    if len(set(args.seeds)) != len(args.seeds):
        parser.error("seeds must be unique")
    records = benchmark(tuple(args.seeds))
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"schema_version": 1, "scope": "synthetic abstract grid; not flight validation",
              "seeds": args.seeds, "rows": len(records), "records": records}
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    rows = [{k: v for k, v in r.items() if k != "trace"} for r in records]
    with (args.output / "trials.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(records)} synthetic trials to {args.output}")


if __name__ == "__main__":
    main()
