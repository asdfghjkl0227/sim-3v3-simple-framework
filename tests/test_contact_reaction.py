"""追到球后的策略响应；不将SDK请求时刻冒充物理摆腿/触球时刻。"""
from dataclasses import replace
from types import SimpleNamespace
import unittest

from test_compliance import Backend, SoccerSimAgent, Phase, context
from src.framework.types import BallState, Pose2D, RobotState, GameState, SetPlay
from src.param import URGENT_STRIKE_RETRY_S, KICK_TASK_STALL_S
from src.player import Player


class ContactReaction(unittest.TestCase):
    def setUp(self):
        self.store=SimpleNamespace();SoccerSimAgent.init_store(None,self.store)
        self.store.cur_phase=Phase.NORMAL;self.store.active_ids={1,2,3}
        self.store.tactics.anchor_id=1;self.store.tactics.attacker_id=2
        self.players=[Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        self.ctx=replace(context(),ball=BallState(2.,0.),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(1.9,.5)),
            3:RobotState(3,Pose2D(-1.,3.))},opponents={4:RobotState(4,Pose2D(3.,0.))})

    def tick(self,ctx):
        for p in self.players:p.context=ctx
        SoccerSimAgent.play(ctx,self.players,self.store)

    def test_old_walk_reposition_cannot_exclude_player_that_now_has_pressed_foot_ball(self):
        p=self.players[1]
        p._activity_anchor=(1.9,.5);p._activity_ball=(2.,0.);p._activity_since=0.
        p._retreating=True;p._rescue_target=(1.,1.)
        self.tick(replace(self.ctx,now=2.))
        self.assertEqual(p.action,'shoot')
        self.assertTrue(p.is_kicking)
        self.assertFalse(p._retreating)
        self.assertEqual([q.id for q in self.players if q.is_kicking],[2])

    def test_stalled_sdk_refreshes_once_at_half_old_stall_time_and_requests_same_frame(self):
        self.assertLessEqual(URGENT_STRIKE_RETRY_S,KICK_TASK_STALL_S/2)
        self.tick(self.ctx);p=self.players[1];p._backend.calls.clear()
        self.tick(replace(self.ctx,now=URGENT_STRIKE_RETRY_S-.01))
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))
        p._backend.calls.clear()
        self.tick(replace(self.ctx,now=URGENT_STRIKE_RETRY_S))
        self.assertEqual([c[0] for c in p._backend.calls],['release','kick'])
        self.assertTrue(p._shot_pending)
        self.assertEqual(p._activity_since,0.)
        p._backend.calls.clear()
        self.tick(replace(self.ctx,now=URGENT_STRIKE_RETRY_S+.1))
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_repeated_requests_cannot_hide_real_inactivity(self):
        self.tick(self.ctx)
        self.tick(replace(self.ctx,now=URGENT_STRIKE_RETRY_S))
        self.tick(replace(self.ctx,now=KICK_TASK_STALL_S+.1))
        p=self.players[1]
        self.assertTrue(p._retreating)
        self.assertFalse(p.is_kicking)

    def test_unpressured_task_is_not_restarted_by_shorter_retry(self):
        ctx=replace(self.ctx,opponents={})
        self.tick(ctx);self.tick(replace(ctx,now=.5))
        p=self.players[1];self.assertTrue(p.is_kicking);p._backend.calls.clear()
        self.tick(replace(ctx,now=URGENT_STRIKE_RETRY_S+.1))
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_sdk_circling_does_not_reset_ball_stall_clock(self):
        self.tick(self.ctx);p=self.players[1];p._backend.calls.clear()
        moved=replace(self.ctx,now=URGENT_STRIKE_RETRY_S,teammates={**self.ctx.teammates,
            2:RobotState(2,Pose2D(1.55,.2))})
        self.tick(moved)
        self.assertEqual([c[0] for c in p._backend.calls],['release','kick'])
        moved=replace(moved,now=KICK_TASK_STALL_S+.1,teammates={**moved.teammates,
            2:RobotState(2,Pose2D(1.9,-.5))})
        self.tick(moved)
        self.assertTrue(p._retreating)
        self.assertFalse(p.is_kicking)
        repositioned=replace(moved,now=KICK_TASK_STALL_S+.2,teammates={**moved.teammates,
            2:RobotState(2,Pose2D(1.6,.05))})
        self.tick(repositioned)
        self.assertFalse(p._retreating)
        self.assertTrue(p.is_kicking)

    def test_real_ball_progress_restarts_contact_retry_budget(self):
        self.tick(self.ctx);p=self.players[1]
        moved=replace(self.ctx,now=URGENT_STRIKE_RETRY_S-.1,ball=BallState(2.3,0.))
        self.tick(moved);p._backend.calls.clear()
        self.tick(replace(moved,now=URGENT_STRIKE_RETRY_S+.1))
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_committed_contact_survives_sdk_detour_outside_initial_one_meter(self):
        self.tick(self.ctx);p=self.players[1]
        p._backend.calls.clear()
        for x in (.7,-.3):
            with self.subTest(x=x):
                self.setUp();self.tick(self.ctx);p=self.players[1];p._backend.calls.clear()
                wider=replace(self.ctx,now=URGENT_STRIKE_RETRY_S,teammates={**self.ctx.teammates,
                    2:RobotState(2,Pose2D(x,.5))})
                self.tick(wider)
                self.assertEqual([c[0] for c in p._backend.calls],['release','kick'])

    def test_unknown_opponent_pose_does_not_mean_safe_to_wait(self):
        self.tick(replace(self.ctx,opponents={4:RobotState(4,None)}))
        self.assertTrue(self.players[1].is_kicking)

    def test_rule_and_recovery_gates_still_block_contact_priority(self):
        p=self.players[1]
        for ctx in (replace(self.ctx,game=None),replace(self.ctx,ball=None),
                    replace(self.ctx,game=replace(self.ctx.game,state=GameState.SET)),
                    replace(self.ctx,game=replace(self.ctx.game,stopped=True)),
                    replace(self.ctx,game=replace(self.ctx.game,set_play=SetPlay.THROW_IN,kicking_team=2))):
            p.context=ctx;self.assertFalse(p.urgent_strike_ready())
        p.context=self.ctx;p._recovery_soft_until=1.
        self.assertFalse(p.urgent_strike_ready())

    def test_pressed_box_shot_keeps_big_kick_power(self):
        p=self.players[1]
        p.context=replace(self.ctx,ball=BallState(6.,0.),teammates={2:RobotState(2,Pose2D(5.8,0.))},
                          opponents={4:RobotState(4,Pose2D(6.5,0.))})
        self.assertEqual(p.strike_power((7.,0.)),9.5)


if __name__=='__main__':unittest.main()
