"""Apply a narrowly scoped experimental veto only in a disposable Actions checkout."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess

REVISION='d6063ddd4f26a3e9738b484c03c2677e98b45fb9'
SUPERVISOR='risk_rth/planning/supervisor.py'
PLANNER='src/uav_planner/uav_planner/planner_node.py'
EXPECTED={SUPERVISOR:'b6929519d5d35181f6a2887ce1a33866219fa0ef',PLANNER:'49df9f68c3dfbd77960ff91f5e4e201ae4b5b5bd'}


def replace_once(text, old, new):
    if text.count(old)!=1: raise ValueError('Unexpected patch anchor: '+old)
    return text.replace(old,new,1)


def patch(supervisor, planner):
    supervisor=replace_once(supervisor,'from risk_rth.planning.action_candidates import build_recovery_candidates', 'from risk_rth.planning.action_candidates import build_recovery_candidates\nfrom risk_rth.planning.reserve_continuation import veto_candidates')
    supervisor=replace_once(supervisor,'        time_s: float = 0.0,\n    ) -> SupervisorDecision:', '        time_s: float = 0.0,\n        continuation_allowed: bool = True,\n    ) -> SupervisorDecision:')
    supervisor=replace_once(supervisor,'        selected = self.policy.select(candidates)', '        selected = self.policy.select(veto_candidates(candidates, continuation_allowed))')
    planner=replace_once(planner,'import math\nimport time','import math\nimport os\nimport time')
    planner=replace_once(planner,'from risk_rth.planning.sequential_policy import MissionAction, SequentialRiskPolicy','from risk_rth.planning.reserve_continuation import ReserveContinuation\nfrom risk_rth.planning.sequential_policy import MissionAction, SequentialRiskPolicy')
    planner=replace_once(planner,'        self.sitl_abort_latched = False','        self.sitl_abort_latched = False\n        self.reserve_guard = ReserveContinuation()')
    planner=replace_once(planner,'        if not self._sitl_inputs_ready():\n            return','        if not self._sitl_inputs_ready():\n            self.reserve_guard.reset()\n            return')
    planner=replace_once(planner,'        decision = self.supervisor.decide(','''        # Experimental veto only for armed SITL with explicit opt-in.
        continuation_allowed = True
        if (os.environ.get('AETHER_SITL_RESERVE_VETO') == '1'
                and self.state.source == 'px4_sitl' and self.state.armed):
            position = np.array([self.state.x, self.state.y], dtype=float)
            available = self._battery_model().available_energy_wh(soc)
            required = self.energy.required_energy_wh(
                position, self.home, self._wind_model().deterministic(time_s)
            )
            margin = available - required - self.supervisor.policy.minimum_reserve_wh
            continuation_allowed, prediction = self.reserve_guard.update(time.monotonic(), margin)
            if not continuation_allowed:
                self.get_logger().warning(
                    f'SITL continuation veto: margin={margin:.6f} Wh '
                    f'prediction={prediction}'
                )
        else:
            self.reserve_guard.reset()

        decision = self.supervisor.decide(''')
    planner=replace_once(planner,'            time_s=time_s,\n        )','            time_s=time_s,\n            continuation_allowed=continuation_allowed,\n        )')
    compile(supervisor,SUPERVISOR,'exec');compile(planner,PLANNER,'exec')
    return supervisor,planner


def git_blob(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()


def run(root, module):
    if os.environ.get('GITHUB_ACTIONS')!='true' or os.environ.get('AETHER_SITL_RESERVE_VETO')!='1': raise ValueError('Disposable SITL workflow only')
    if subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()!=REVISION: raise ValueError('Wrong upstream revision')
    raw={k:(root/k).read_bytes() for k in EXPECTED}
    if any(git_blob(raw[k])!=v for k,v in EXPECTED.items()): raise ValueError('Unexpected upstream source blob')
    target=root/'risk_rth/planning/reserve_continuation.py'
    if target.exists(): raise ValueError('Expected fresh checkout')
    a,b=patch(raw[SUPERVISOR].decode(),raw[PLANNER].decode())
    guard=module.read_bytes();compile(guard,str(module),'exec')
    (root/SUPERVISOR).write_text(a);(root/PLANNER).write_text(b);target.write_bytes(guard)
    print('Applied experimental SITL veto; original action scoring and emergency handling retained')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('module',type=Path);a=p.parse_args();run(a.checkout,a.module)
