"""球过中线后的立即分工，独立于持球估计、比分和旧进攻计划。"""
import unittest
import math
from unittest.mock import patch
from dataclasses import replace
from types import SimpleNamespace

from test_compliance import context, Backend, SoccerSimAgent, Phase
from src.framework.types import BallState, RobotState, Pose2D, TeamState
from src.player import Player
from src.tactics import TeamTactics
from src.utils.ball_motion import BallMotion
from src.param import CLEARANCE_POWER


class HomeHalfDefense(unittest.TestCase):
    def setUp(self):
        self.ctx = replace(context(),ball=BallState(-.01,.4),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(.5,.4)),
            3:RobotState(3,Pose2D(2.,-2.))})
        self.players = [Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        self.tactics = TeamTactics()
        self.motion = BallMotion()

    def plan(self,ctx):
        for p in self.players:p.context=ctx
        self.motion.position=(ctx.ball.x,ctx.ball.y)
        return self.tactics.plan(ctx,self.players,self.motion)

    def test_own_half_possession_does_not_order_automatic_retreat(self):
        intents=self.plan(self.ctx)
        self.assertEqual(intents[3].role,'triangle:wing')
        self.assertGreater(intents[3].target[0],self.ctx.ball.x)
        self.assertFalse(any(i.role.startswith('transition:') or i.role=='defend:quarter' for i in intents.values()))

    def test_score_never_enables_parking(self):
        for ours,theirs in ((0,3),(1,1),(4,0)):
            ctx=replace(self.ctx,game=replace(self.ctx.game,teams=(
                TeamState(team_number=1,score=ours),TeamState(team_number=2,score=theirs))))
            intents=self.plan(ctx)
            self.assertEqual(self.tactics.mode,'possession')
            self.assertGreater(intents[3].target[0],ctx.ball.x)

    def test_losing_ball_keeps_one_challenger_and_one_outlet_pressure(self):
        ctx=replace(self.ctx,ball=BallState(-2.,0.),opponents={4:RobotState(4,Pose2D(-2.,.1))})
        intents=self.plan(ctx)
        self.assertTrue(any(i.role=='defend:chase' for i in intents.values()))
        self.assertEqual(sum(i.role=='press:outlet' for i in intents.values()),1)
        self.assertEqual(sum(i.role=='cover:goal' for i in intents.values()),1)

    def test_only_one_field_player_keeps_press_and_goal_cover(self):
        self.players=self.players[:2]
        intents=self.plan(self.ctx)
        self.assertEqual(len(intents),2)
        self.assertEqual(intents[1].role,'cover:goal')
        self.assertIsNotNone(intents[2].kick_target)

    def test_expired_counterpress_does_not_disable_challenge(self):
        self.tactics.transition_active=True
        self.tactics.counterpress_until=-1.
        intents=self.plan(self.ctx)
        self.assertIsNotNone(intents[2].kick_target)
        self.assertFalse(any(i.role.startswith('transition:') for i in intents.values()))

    def test_full_clearance_precedes_ours_theirs_and_loose_side_turn(self):
        for opponent_x in (-1.95,-1.25,4.):
            with self.subTest(opponent_x=opponent_x):
                ctx=replace(self.ctx,ball=BallState(-2.,0.),teammates={
                    1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(-2.1,.75,math.pi)),
                    3:RobotState(3,Pose2D(2.,-2.))},
                    opponents={4:RobotState(4,Pose2D(opponent_x,0.))})
                store=SimpleNamespace();SoccerSimAgent.init_store(None,store)
                for p in self.players:p.context=ctx
                with patch.object(self.players[1],'turn_and_clear',side_effect=AssertionError('waited to turn')):
                    SoccerSimAgent.play(ctx,self.players,store)
                p=self.players[1]
                self.assertEqual(p.action,'home:clear')
                self.assertTrue(p.is_kicking)
                self.assertEqual([c for c in p._backend.calls if c[0]=='kick'][-1][2],CLEARANCE_POWER)
                self.assertEqual(sum(q.is_kicking for q in self.players),1)

    def test_old_pass_lock_cannot_delay_nearest_home_clearer(self):
        self.tactics.attacker_id=3
        self.tactics.pass_plan={'passer':3,'receiver':2,'launched':True}
        intents=self.plan(self.ctx)
        self.assertIsNone(self.tactics.pass_plan)
        self.assertEqual(self.tactics.attacker_id,2)
        self.assertEqual(intents[2].role,'home:clear')
        self.assertEqual(intents[2].power,9.5)

    def test_active_sdk_side_task_is_updated_without_release_or_turn_wait(self):
        ctx=replace(self.ctx,ball=BallState(-2.,0.),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(-2.1,.75,math.pi)),
            3:RobotState(3,Pose2D(2.,-2.))})
        store=SimpleNamespace();SoccerSimAgent.init_store(None,store)
        store.cur_phase=Phase.NORMAL;store.active_ids={1,2,3}
        store.tactics.attacker_id=2;store.tactics.anchor_id=1
        for q in self.players:q.context=ctx
        p=self.players[1];p.rule_can_kick=True;p.action='recover:side_shot';p.kick(0.,6.5)
        p._backend.calls.clear()
        with patch.object(p,'turn_and_clear',side_effect=AssertionError('cancelled to turn')):
            SoccerSimAgent.play(ctx,self.players,store)
        self.assertEqual(p.action,'home:clear')
        self.assertTrue(p.is_kicking)
        self.assertFalse(any(c[0] in ('release','velocity') for c in p._backend.calls))
        self.assertEqual(p._backend.calls[-1][2],9.5)

    def test_half_line_limits_home_clearance_priority(self):
        for x,expected in ((-.01,True),(0.,False),(.01,False)):
            with self.subTest(x=x):
                ctx=replace(self.ctx,ball=BallState(x,.4))
                intents=self.plan(ctx)
                self.assertEqual(any(i.role=='home:clear' for i in intents.values()),expected)

    def test_defensive_approach_has_no_behind_ball_offset_or_turn_gate(self):
        ctx=replace(self.ctx,ball=BallState(-2.,0.),teammates={**self.ctx.teammates,
            2:RobotState(2,Pose2D(1.,1.))})
        p=self.players[1];p.context=ctx;p.action='home:clear';p.rule_can_kick=True
        with patch.object(p,'walk_to') as move:
            p.play_ball((-2.,0.),(6.6,0.),9.5)
        self.assertEqual(move.call_args.args[0],(-2.,0.))
        p.context=replace(ctx,teammates={**ctx.teammates,2:RobotState(2,Pose2D(-1.9,.8,math.pi))})
        with patch.object(p,'walk_to',side_effect=AssertionError('kept circling')), \
             patch.object(p,'face_to',side_effect=AssertionError('waited for full turn')):
            p.play_ball((-2.,0.),(6.6,0.),9.5)
        self.assertTrue(p.is_kicking)
        self.assertEqual(p._backend.calls[-1][2],9.5)


if __name__=='__main__':unittest.main()
