"""解围请求之后的连续机会；不把假后端请求次数当作真实出脚次数。"""
import unittest
import math
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from test_compliance import Backend, SoccerSimAgent, context, Phase
from src.framework.types import BallState, GameState, Pose2D, RobotState
from src.player import Player


class ClearanceFollowup(unittest.TestCase):
    def setUp(self):
        self.store=SimpleNamespace();SoccerSimAgent.init_store(None,self.store)
        self.store.cur_phase=Phase.NORMAL;self.store.active_ids={1,2,3}
        self.store.tactics.anchor_id=1;self.store.tactics.attacker_id=2
        self.players=[Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        self.ctx=replace(context(),ball=BallState(-2.,0.),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(-2.3,0.)),
            3:RobotState(3,Pose2D(2.,2.))})

    def tick(self,ctx):
        for p in self.players:p.context=ctx
        SoccerSimAgent.play(ctx,self.players,self.store)

    def test_missed_first_request_keeps_immediate_full_power_followup(self):
        self.tick(self.ctx)
        p=self.players[1];p._backend.calls.clear()
        self.tick(replace(self.ctx,now=.1))
        self.assertEqual(p.action,'home:clear')
        self.assertTrue(p._clearance_pending)
        self.assertEqual((p._backend.calls[-1][0],p._backend.calls[-1][2]),('kick',9.5))
        self.assertGreater(math.cos(p._backend.calls[-1][1]),0.)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_finished_task_can_request_second_kick_between_two_and_two_point_five_meters(self):
        self.tick(self.ctx)
        p=self.players[1];p._kicking=False;p._backend.calls.clear()
        rebound=replace(self.ctx,now=.1,ball=BallState(-.1,0.))
        with patch.object(p,'walk_to',side_effect=AssertionError('approached instead of retry')):
            self.tick(rebound)
        self.assertTrue(p.is_kicking)
        self.assertEqual((p._backend.calls[-1][0],p._backend.calls[-1][2]),('kick',9.5))
        self.assertGreater(math.cos(p._backend.calls[-1][1]),0.)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_keeper_first_clearance_can_follow_blocked_ball_outside_penalty_area(self):
        ctx=replace(self.ctx,ball=BallState(-5.8,0.),teammates={**self.ctx.teammates,
            1:RobotState(1,Pose2D(-6.2,0.)),2:RobotState(2,Pose2D(.5,2.))})
        self.tick(ctx)
        p=self.players[0];self.assertTrue(p._clearance_pending)
        p._kicking=False;p._backend.calls.clear()
        self.tick(replace(ctx,now=.1,ball=BallState(-3.8,0.)))
        self.assertEqual(self.store.tactics.attacker_id,1)
        self.assertTrue(p.is_kicking)
        self.assertEqual(p._backend.calls[-1][2],9.5)
        self.assertEqual(sum(q.rule_can_kick for q in self.players),1)

    def test_short_rebound_over_midline_becomes_priority_shot_at_feet(self):
        ctx=replace(self.ctx,ball=BallState(-.2,0.),teammates={**self.ctx.teammates,
            2:RobotState(2,Pose2D(-.4,0.))})
        self.tick(ctx)
        self.tick(replace(ctx,now=.1,ball=BallState(.3,0.)))
        self.assertEqual(self.players[1].action,'shoot')
        self.assertTrue(self.players[1]._shot_pending)

    def test_followup_ends_when_ball_is_clear_far_or_officially_stopped(self):
        self.tick(self.ctx)
        p=self.players[1]
        for ball in ((.6,0.),(-5.,0.)):
            p.context=replace(self.ctx,ball=BallState(*ball))
            self.assertFalse(p.clearance_followup_ready())
        p._backend.calls.clear()
        self.tick(replace(self.ctx,now=.1,game=replace(self.ctx.game,state=GameState.SET)))
        self.assertFalse(p._clearance_pending)
        self.assertFalse(any(c[0]=='kick' for c in p._backend.calls))

    def test_better_placed_teammate_can_take_second_opportunity_exclusively(self):
        self.tick(self.ctx)
        rebound=replace(self.ctx,now=.1,ball=BallState(-.1,0.),teammates={**self.ctx.teammates,
            3:RobotState(3,Pose2D(-.2,.05))})
        self.tick(rebound)
        self.assertEqual(self.store.tactics.attacker_id,3)
        self.assertFalse(self.players[1]._clearance_pending)
        self.assertEqual([p.id for p in self.players if p.is_kicking],[3])
        self.assertEqual([p.id for p in self.players if p.rule_can_kick],[3])


if __name__=='__main__':unittest.main()
