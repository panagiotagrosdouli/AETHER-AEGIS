"""Deterministic four-neighbour shortest paths in known free cells."""
from collections import deque
from math import hypot

from .contracts import Cell, Snapshot


def route(snapshot: Snapshot, start: Cell, goal: Cell,
          clearance_cells: float = 0.0) -> tuple[Cell, ...] | None:
    """Return a cell path, including endpoints, or None; unknown is blocked."""
    def allowed(cell: Cell) -> bool:
        if cell not in snapshot.free:
            return False
        x, y = cell
        if clearance_cells <= 0:
            return True
        if min(x + 1, y + 1, snapshot.width - x, snapshot.height - y) <= clearance_cells:
            return False
        # All cells outside the observed free set are conservatively nontraversable.
        for i in range(snapshot.width):
            for j in range(snapshot.height):
                if (i, j) not in snapshot.free and hypot(x - i, y - j) <= clearance_cells:
                    return False
        return True

    if not allowed(start) or not allowed(goal):
        return None
    parents: dict[Cell, Cell | None] = {start: None}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        if cell == goal:
            path = [cell]
            while parents[path[-1]] is not None:
                path.append(parents[path[-1]])
            return tuple(reversed(path))
        x, y = cell
        for nxt in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)):
            if nxt not in parents and allowed(nxt):
                parents[nxt] = cell
                queue.append(nxt)
    return None
