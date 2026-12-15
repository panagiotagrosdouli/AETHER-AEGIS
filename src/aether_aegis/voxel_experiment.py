"""Matched 3D grid trials using ideal range rays and a separate truth world."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random

from .voxel import AXES, VoxelMap, add, distance

SHAPE = (7, 5, 4)
HOME, GOAL = (1, 2, 1), (5, 2, 1)


def world(seed, name):
    rng = Random(seed)
    wall = {(3, y, z) for y in range(5) for z in range(4)}
    if name != "blocked":
        wall.remove((3, 2, 2))
    budget = 13. if name == "low_energy" else 40.
    costs = tuple(round(rng.uniform(1.4, 1.8) if name == "low_energy" else rng.uniform(.8, 1.2), 6)
                  for _ in range(80))
    return {"seed": seed, "name": name, "shape": SHAPE, "home": HOME, "goal": GOAL,
            "occupied": sorted(wall), "initial_wh": budget, "costs": costs}


def sense(cell, occupied, shape, max_range=2):
    """Simulated sensor reads truth; planner receives only ray returns."""
    rays = []
    for direction in AXES:
        hit = None
        for i in range(1, max_range + 1):
            nxt = add(cell, direction, i)
            if not all(0 <= x < n for x, n in zip(nxt, shape)):
                break
            if nxt in occupied:
                hit = i
                break
        rays.append((direction, hit))
    return rays


def run(truth, guarded):
    grid = VoxelMap(tuple(truth["shape"]))
    occupied = {tuple(c) for c in truth["occupied"]}
    goal, home = tuple(truth["goal"]), tuple(truth["home"])
    cell = home
    remaining = truth["initial_wh"]
    reached = returning = False
    status = "timeout"
    trace = []
    visited = [cell]
    for tick, cost in enumerate(truth["costs"]):
        grid.observe(cell, sense(cell, occupied, grid.shape), 2)
        if cell == goal:
            reached = returning = True
        if returning and cell == home:
            status = "mission_complete" if reached else ("recovered" if len(visited) > 1 else "not_dispatched")
            break
        route = grid.path(cell, home) if returning else grid.explore_path(cell, goal)
        if not returning and (route is None or len(route) < 2):
            returning = True
            route = grid.path(cell, home)
        if not returning and guarded:
            back = grid.path(route[1], home)
            # Fixed predeclared toy bound, not a learned forecast or a future truth lookup.
            if back is None or 1.8 * len(back) + 2. > remaining:
                returning = True
                route = grid.path(cell, home)
        if returning and cell == home:
            status = "recovered" if len(visited) > 1 else "not_dispatched"
            break
        if route is None or len(route) < 2:
            status = "no_route"
            break
        nxt = route[1]
        if nxt in occupied or distance(cell, nxt) != 1:
            status = "collision_or_invalid_move"
            break
        trace.append({"tick": tick, "from": cell, "to": nxt, "returning": returning,
                      "observed_wh": cost, "remaining_before_wh": remaining})
        remaining -= cost
        cell = nxt
        visited.append(cell)
        if remaining <= 0:
            status = "energy_exhausted"
            break
    return {"scenario": truth["name"], "seed": truth["seed"], "policy": "guarded" if guarded else "baseline",
            "truth_sha256": hashlib.sha256(json.dumps(truth, sort_keys=True).encode()).hexdigest(),
            "status": status, "goal_reached": reached, "remaining_wh": remaining,
            "free_voxels": sorted(grid.free), "occupied_voxels": sorted(grid.occupied),
            "trajectory": visited, "trace": trace}


def benchmark(seeds):
    return [run(world(seed, scenario), guarded) for seed in seeds
            for scenario in ("nominal", "low_energy", "blocked") for guarded in (False, True)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/voxel.json"))
    args = parser.parse_args()
    rows = benchmark((7, 11, 23))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"scope": "synthetic ideal discrete 3D grid", "trials": rows}, indent=2)+"\n")
    print(f"Wrote {len(rows)} trials")


if __name__ == "__main__":
    main()
