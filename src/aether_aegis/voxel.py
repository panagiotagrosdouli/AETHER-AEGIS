"""Discrete 3D mapping and exploration; not continuous flight or SLAM."""
from collections import deque
from dataclasses import dataclass, field

Cell = tuple[int, int, int]
AXES = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def add(a, b, step=1):
    return tuple(x + step*y for x, y in zip(a, b))


def distance(a, b):
    return sum(abs(x-y) for x, y in zip(a, b))


@dataclass
class VoxelMap:
    shape: Cell
    free: set[Cell] = field(default_factory=set)
    occupied: set[Cell] = field(default_factory=set)

    def __post_init__(self):
        if len(self.shape) != 3 or any(type(n) is not int or n <= 0 for n in self.shape):
            raise ValueError("Invalid map shape")
        if self.free & self.occupied or not all(self.inside(c) for c in self.free | self.occupied):
            raise ValueError("Invalid initial evidence")

    def inside(self, cell):
        return len(cell) == 3 and all(type(x) is int and 0 <= x < n for x, n in zip(cell, self.shape))

    def observe(self, origin, rays, max_range):
        """Six-axis ideal range observations: (direction, first-hit distance or None)."""
        if not self.inside(origin) or type(max_range) is not int or max_range < 1:
            raise ValueError("Invalid observation origin/range")
        free, occupied, seen = {origin}, set(), set()
        for direction, hit in rays:
            if direction not in AXES or direction in seen:
                raise ValueError("Invalid or duplicate ray direction")
            seen.add(direction)
            if hit is not None and (type(hit) is not int or not 1 <= hit <= max_range):
                raise ValueError("Invalid hit distance")
            for i in range(1, (hit if hit is not None else max_range) + 1):
                cell = add(origin, direction, i)
                if not self.inside(cell):
                    if hit is not None:
                        raise ValueError("Hit outside map")
                    break
                (occupied if i == hit else free).add(cell)
        if (free & (occupied | self.occupied)) or (occupied & self.free):
            raise ValueError("Contradictory static-world observation")
        self.free.update(free)
        self.occupied.update(occupied)

    def path(self, start, goal):
        if start not in self.free or goal not in self.free:
            return None
        parents = {start: None}
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            if cell == goal:
                route = [cell]
                while parents[route[-1]] is not None:
                    route.append(parents[route[-1]])
                return tuple(reversed(route))
            for direction in AXES:
                nxt = add(cell, direction)
                if nxt in self.free and nxt not in parents:
                    parents[nxt] = cell
                    queue.append(nxt)
        return None

    def explore_path(self, start, goal):
        """Known-free path to goal, else reachable frontier nearest the goal."""
        direct = self.path(start, goal)
        if direct is not None:
            return direct
        candidates = []
        for cell in sorted(self.free):
            if cell == start:
                continue
            if any(self.inside(nxt) and nxt not in self.free and nxt not in self.occupied
                   for nxt in (add(cell, d) for d in AXES)):
                path = self.path(start, cell)
                if path is not None:
                    candidates.append((distance(cell, goal), len(path), cell, path))
        return min(candidates)[-1] if candidates else None
