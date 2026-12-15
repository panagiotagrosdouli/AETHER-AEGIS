"""Experimental log-odds voxel belief with known poses and discrete rays."""
from dataclasses import dataclass, field
from math import exp, isfinite, log
from heapq import heappop, heappush

AXES = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


@dataclass
class BeliefMap:
    shape: tuple[int, int, int]
    log_odds: dict = field(default_factory=dict, init=False)

    def __post_init__(self):
        if len(self.shape) != 3 or any(type(n) is not int or n < 1 for n in self.shape):
            raise ValueError("Invalid shape")

    def inside(self, cell):
        return len(cell) == 3 and all(type(x) is int and 0 <= x < n for x, n in zip(cell, self.shape))

    def probability(self, cell):
        if not self.inside(cell):
            raise ValueError("Cell outside map")
        if cell not in self.log_odds:
            return None
        return 1 / (1 + exp(-self.log_odds[cell]))

    def observe(self, origin, rays, max_range):
        """Apply a scan atomically; p_hit=.7, p_miss=.3, prior=.5, clamp ±4."""
        if not self.inside(origin) or type(max_range) is not int or max_range < 1:
            raise ValueError("Invalid origin/range")
        updates = {origin: False}
        directions = set()
        for direction, hit in rays:
            if direction not in AXES or direction in directions:
                raise ValueError("Invalid or repeated direction")
            directions.add(direction)
            if hit is not None and (type(hit) is not int or not 1 <= hit <= max_range):
                raise ValueError("Invalid hit")
            for i in range(1, (hit if hit is not None else max_range) + 1):
                cell = tuple(x + i*d for x, d in zip(origin, direction))
                if not self.inside(cell):
                    if hit is not None:
                        raise ValueError("Hit outside map")
                    break
                updates[cell] = i == hit
        weight = log(.7/.3)
        for cell, occupied in updates.items():
            self.log_odds[cell] = max(-4., min(4., self.log_odds.get(cell, 0.) + (weight if occupied else -weight)))

    def route(self, start, goal, *, max_occupancy=.35, risk_weight=2.):
        """Dijkstra over observed low-occupancy cells; cost is a heuristic, not risk probability."""
        if not isfinite(max_occupancy) or not 0 < max_occupancy < .5:
            raise ValueError("Invalid occupancy threshold")
        if not isfinite(risk_weight) or risk_weight < 0:
            raise ValueError("Invalid cost weight")
        def allowed(cell):
            p = self.probability(cell) if self.inside(cell) else None
            return p is not None and p <= max_occupancy
        if not allowed(start) or not allowed(goal):
            return None
        queue = [(0., start)]
        costs, parents = {start: 0.}, {start: None}
        while queue:
            cost, cell = heappop(queue)
            if cost != costs[cell]:
                continue
            if cell == goal:
                path = [cell]
                while parents[path[-1]] is not None:
                    path.append(parents[path[-1]])
                return tuple(reversed(path))
            for direction in AXES:
                nxt = tuple(x+d for x,d in zip(cell,direction))
                if not allowed(nxt):
                    continue
                candidate = cost + 1 + risk_weight*self.probability(nxt)
                if candidate < costs.get(nxt, float("inf")):
                    costs[nxt], parents[nxt] = candidate, cell
                    heappush(queue, (candidate, nxt))
        return None
