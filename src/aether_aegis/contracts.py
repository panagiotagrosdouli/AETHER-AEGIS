"""Typed, simulation-only inputs with explicit units and clock semantics."""
from dataclasses import dataclass
from math import hypot, isfinite, sqrt

Cell = tuple[int, int]


@dataclass(frozen=True)
class Pose:
    tick: int
    frame: str
    cell: Cell
    covariance_cell2: tuple[float, float, float]  # xx, xy, yy
    health_risk: float  # diagnostic score, not a probability

    def sigma(self) -> float:
        xx, xy, yy = self.covariance_cell2
        if not all(isfinite(x) for x in (xx, xy, yy)):
            raise ValueError("nonfinite covariance")
        low = (xx + yy - hypot(xx - yy, 2 * xy)) / 2
        if xx < 0 or yy < 0 or low < -1e-12:
            raise ValueError("non-PSD covariance")
        return sqrt(max(0.0, (xx + yy + hypot(xx - yy, 2 * xy)) / 2))


@dataclass(frozen=True)
class Energy:
    tick: int
    remaining_wh: float
    estimate_wh_per_step: float
    margin_wh: float


@dataclass(frozen=True)
class Snapshot:
    pose: Pose
    energy: Energy
    free: frozenset[Cell]
    occupied: frozenset[Cell]
    width: int
    height: int

    def validate(self, tick: int) -> None:
        p, e = self.pose, self.energy
        if p.frame != "grid_xy" or p.tick != tick or e.tick != tick:
            raise ValueError("incompatible frame or stale/future input")
        if self.width < 1 or self.height < 1:
            raise ValueError("invalid map dimensions")
        if self.free & self.occupied or p.cell not in self.free:
            raise ValueError("inconsistent map or pose")
        if any(not (0 <= x < self.width and 0 <= y < self.height)
               for x, y in self.free | self.occupied):
            raise ValueError("cell outside map")
        p.sigma()
        if not isfinite(p.health_risk) or not 0 <= p.health_risk <= 1:
            raise ValueError("invalid health score")
        if not all(isfinite(v) and v >= 0 for v in
                   (e.remaining_wh, e.estimate_wh_per_step, e.margin_wh)):
            raise ValueError("invalid energy input")
        if e.estimate_wh_per_step == 0:
            raise ValueError("step energy must be positive")
