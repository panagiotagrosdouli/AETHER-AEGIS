import unittest
from reserve_continuation import ReserveContinuation, veto_candidates
from dataclasses import dataclass
from enum import Enum


class GuardTests(unittest.TestCase):
    def test_decline(self):
        g=ReserveContinuation()
        self.assertTrue(g.update(0,3)[0]); self.assertTrue(g.update(.5,2.5)[0])
        self.assertEqual(g.update(1,2),(False,-3.0))

    def test_positive_stable(self):
        g=ReserveContinuation()
        for t in (0,.5,1): self.assertTrue(g.update(t,2)[0])
        self.assertEqual(g.update(1.5,2),(True,2))

    def test_no_credit_for_rise(self):
        g=ReserveContinuation()
        for t,m in [(0,1),(.5,2),(1,3)]: result=g.update(t,m)
        self.assertEqual(result,(True,3))

    def test_invalid_and_negative(self):
        g=ReserveContinuation()
        self.assertEqual(g.update(0,-.1),(False,None))
        self.assertEqual(g.update(1,float('nan')),(False,None))
        self.assertFalse(g.history)

    def test_gap_resets(self):
        g=ReserveContinuation()
        g.update(0,3);g.update(.5,2)
        self.assertEqual(g.update(3,1),(True,None))
        self.assertEqual(len(g.history),1)

    def test_explicit_reset(self):
        g=ReserveContinuation();g.update(0,1);g.reset()
        self.assertEqual(g.update(1,1),(True,None))

    def test_veto_does_not_promote_or_select_recovery(self):
        class Action(str, Enum):
            CONTINUE_MISSION='CONTINUE_MISSION'
            REDUCE_SPEED='REDUCE_SPEED'
            HOLD_POSITION='HOLD_POSITION'
            RETURN_HOME_DIRECT='RETURN_HOME_DIRECT'
            EMERGENCY_LAND='EMERGENCY_LAND'
        @dataclass(frozen=True)
        class Candidate:
            action: Action
            safety_feasible: bool
        original=[Candidate(a,a!=Action.RETURN_HOME_DIRECT) for a in Action]
        self.assertEqual(veto_candidates(original,True),original)
        changed=veto_candidates(original,False)
        self.assertEqual([x.safety_feasible for x in changed],[False,False,False,False,True])
        self.assertEqual(changed[-2:],original[-2:])
        self.assertTrue(original[0].safety_feasible)

if __name__=='__main__': unittest.main()
