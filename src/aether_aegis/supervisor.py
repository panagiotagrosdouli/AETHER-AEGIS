"""Offline policy ablations. These decisions cannot authorize real actuation."""
from dataclasses import dataclass
from enum import Enum

from .contracts import Cell, Snapshot
from .planning import route


class Policy(str, Enum):
    BASELINE = "baseline"
    POSE = "pose_only"
    ENERGY = "energy_only"
    JOINT = "joint"


@dataclass(frozen=True)
class Decision:
    mode: str
    path: tuple[Cell, ...]
    reason: str


def decide(s: Snapshot, tick: int, home: Cell, goal: Cell,
           returning: bool, policy: Policy) -> Decision:
    """Choose an offline next path. Return mode is latched by the caller."""
    try:
        s.validate(tick)
    except (ValueError, TypeError, OverflowError) as exc:
        return Decision("HOLD", (), f"invalid_input: {exc}")
    pose_gate = policy in (Policy.POSE, Policy.JOINT)
    energy_gate = policy in (Policy.ENERGY, Policy.JOINT)
    if pose_gate and s.pose.health_risk >= 0.8:
        return Decision("HOLD", (), "pose_health_threshold")
    clearance = 2 * s.pose.sigma() if pose_gate else 0.0
    back = route(s, s.pose.cell, home, clearance)
    if back is None:
        return Decision("HOLD", (), "no_known_home_path")
    if returning:
        return Decision("RETURN", back, "return_latched")
    out = route(s, s.pose.cell, goal, clearance)
    goal_back = route(s, goal, home, clearance)
    if out is None or goal_back is None:
        return Decision("RETURN", back, "no_known_round_trip")
    if energy_gate:
        required = (len(out) + len(goal_back) - 2) * s.energy.estimate_wh_per_step
        if required + s.energy.margin_wh > s.energy.remaining_wh:
            return Decision("RETURN", back, "energy_budget")
    return Decision("CONTINUE", out, "round_trip_candidate")
