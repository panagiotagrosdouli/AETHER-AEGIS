"""Experimental SITL-only continuation veto; never selects or sends actions."""
from collections import deque
import math


class ReserveContinuation:
    def __init__(self):
        self.history = deque()

    def reset(self):
        self.history.clear()

    def update(self, now, margin):
        """Use a trailing 2 s slope and fixed 5 s horizon from offline pilot."""
        if not math.isfinite(now) or not math.isfinite(margin):
            self.reset()
            return False, None
        if self.history and (now <= self.history[-1][0] or now-self.history[-1][0] > 1.0):
            self.reset()
        self.history.append((now, margin))
        while self.history and self.history[0][0] < now-2.0:
            self.history.popleft()
        forecast = None
        if len(self.history) >= 3 and now-self.history[0][0] >= 1.0:
            points = [(t-now,m) for t,m in self.history]
            mt = sum(t for t,m in points)/len(points)
            mm = sum(m for t,m in points)/len(points)
            slope = sum((t-mt)*(m-mm) for t,m in points)/sum((t-mt)**2 for t,m in points)
            forecast = margin+5.0*min(0.0,slope)
        return margin > 0 and (forecast is None or forecast > 0), forecast


def veto_candidates(candidates, allowed):
    """Only remove normal-action feasibility; never promote recovery actions."""
    from dataclasses import replace
    normal = {'CONTINUE_MISSION', 'REDUCE_SPEED', 'HOLD_POSITION'}
    return [replace(c, safety_feasible=False) if not allowed and c.action.value in normal else c for c in candidates]
