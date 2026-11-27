"""脚下射门按压迫决定是否短调，补射保持连续；不模拟SDK真实出脚结果。"""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from test_compliance import Backend, SoccerSimAgent, context, Phase
from src.framework.types import BallState, GameState, Pose2D, RobotState, SetPlay
from src.param import KICK_TASK_STALL_S, SHOT_PRESSURE_DISTANCE_M, SHOT_SETUP_MAX_S
from src.player import Player


class ShotPriority(unittest.TestCase):
    def setUp(self):
        self.store=SimpleNamespace();SoccerSimAgent.init_store(None,self.store)
        self.store.cur_phase=Phase.NORMAL;self.store.active_ids={1,2,3}
        self.store.tactics.anchor_id=1;self.store.tactics.attacker_id=2
        self.players=[Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        self.ctx=replace(context(),ball=BallState(2.,0.),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(1.9,.5,math.pi)),
            3:RobotState(3,Pose2D(3.5,2.))},opponents={4:RobotState(4,Pose2D(2.05,0.))})

    def tick(self,ctx):
        for p in self.players:p.context=ctx
        SoccerSimAgent.play(ctx,self.players,self.store)

    def test_foot_ball_shoots_before_side_turn_or_alignment(self):
        p=self.players[1]
        with patch.object(p,'turn_and_clear',side_effect=AssertionError('turned first')), \
             patch.object(p,'_prepare_unpressured_shot',side_effect=AssertionError('aligned first')):
            self.tick(self.ctx)
        self.assertEqual(p.action,'shoot')
        self.assertTrue(p.is_kicking)
        self.assertEqual(p._backend.calls[-1][2],9.5)
        self.assertEqual([q.id for q in self.players if q.is_kicking],[2])

    def test_existing_sdk_task_switches_from_side_turn_without_cancel(self):
        p=self.players[1];p.context=self.ctx;p.rule_can_kick=True;p.action='recover:side_shot'
        p.kick(0.,6.5);p._backend.calls.clear()
        self.tick(self.ctx)
        self.assertEqual(p.action,'shoot')
        self.assertFalse(any(c[0] in ('release','velocity') for c in p._backend.calls))
        self.assertEqual(p._backend.calls[-1][2],9.5)

    def test_failed_task_near_rebound_immediately_requests_followup_shot(self):
        self.tick(self.ctx)
        p=self.players[1];p._kicking=False;p._backend.calls.clear()
        rebound=replace(self.ctx,now=.1,ball=BallState(2.9,.5),opponents={})
        with patch.object(p,'_prepare_unpressured_shot',side_effect=AssertionError('prepared again')), \
             patch.object(p,'walk_to',side_effect=AssertionError('walked instead of retry')):
            self.tick(rebound)
        self.assertEqual(p.action,'shoot')
        self.assertTrue(p._shot_pending)
        self.assertTrue(p.is_kicking)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_unlaunched_pass_cannot_lock_out_foot_shooter(self):
        self.store.tactics.pass_plan=dict(passer=3,receiver=2,target=(3.,0.),power=1.,
            origin=(2.,0.),launched=False,until=10.)
        self.tick(self.ctx)
        self.assertIsNone(self.store.tactics.pass_plan)
        self.assertEqual(self.store.tactics.attacker_id,2)
        self.assertEqual(self.players[1].action,'shoot')

    def test_launched_receiver_can_shoot_when_ball_arrives_at_feet(self):
        self.store.tactics.pass_plan=dict(passer=3,receiver=2,target=(2.,0.),power=1.,
            origin=(3.5,2.),launched=True,until=10.)
        self.tick(replace(self.ctx,opponents={}))
        self.assertIsNone(self.store.tactics.pass_plan)
        self.assertEqual(self.players[1].action,'shoot')
        self.assertEqual([p.id for p in self.players if p.rule_can_kick],[2])

    def test_existing_shooter_survives_small_distance_sort_changes(self):
        self.tick(self.ctx)
        p=self.players[1];p._backend.calls.clear()
        for i in range(1,5):
            ctx=replace(self.ctx,now=i/30,teammates={**self.ctx.teammates,
                3:RobotState(3,Pose2D(2.1,.45 if i%2 else .6))})
            self.tick(ctx)
            self.assertEqual(self.store.tactics.attacker_id,2)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_no_shot_priority_in_own_half_or_official_restart(self):
        p=self.players[1]
        for ctx in (replace(self.ctx,ball=BallState(-.1,0.)),
                    replace(self.ctx,game=None),
                    replace(self.ctx,game=replace(self.ctx.game,state=GameState.SET)),
                    replace(self.ctx,game=replace(self.ctx.game,stopped=True)),
                    replace(self.ctx,game=replace(self.ctx.game,set_play=SetPlay.THROW_IN,kicking_team=2))):
            p.context=ctx
            self.assertFalse(p.shot_priority_ready())

    def test_shot_priority_keeps_bounded_inactivity_reposition(self):
        self.tick(self.ctx)
        p=self.players[1]
        self.assertFalse(p.recover_inactivity(emergency=True))
        p.context=replace(self.ctx,now=KICK_TASK_STALL_S+.1)
        self.assertTrue(p.recover_inactivity(emergency=True))
        self.assertFalse(p._shot_pending)

    def test_unpressured_foot_ball_keeps_shooter_and_allows_short_setup(self):
        ctx=replace(self.ctx,opponents={4:RobotState(4,Pose2D(6.,3.))})
        self.tick(ctx)
        p=self.players[1]
        self.assertEqual(self.store.tactics.attacker_id,2)
        self.assertEqual(p.action,'shoot')
        self.assertFalse(p.is_kicking)
        self.assertTrue(any(c[0]=='velocity' for c in p._backend.calls))
        self.assertFalse(any(q.is_kicking for q in self.players))
        self.assertAlmostEqual(p._shot_setup_since,ctx.now)

    def test_unpressured_shooter_turns_to_goal_then_shoots_without_waiting_deadline(self):
        ctx=replace(self.ctx,opponents={},teammates={**self.ctx.teammates,
            2:RobotState(2,Pose2D(1.65,0.,math.pi))})
        self.tick(ctx)
        p=self.players[1]
        self.assertFalse(p.is_kicking)
        self.assertNotEqual(p._backend.calls[-1][3],0.)
        aligned=replace(ctx,now=.1,teammates={**ctx.teammates,
            2:RobotState(2,Pose2D(1.65,0.,0.))})
        self.tick(aligned)
        self.assertTrue(p.is_kicking)
        self.assertAlmostEqual(p._backend.calls[-1][1],0.)

    def test_opponent_enters_during_foot_setup_shoots_that_frame_and_stays_committed(self):
        ctx=replace(self.ctx,opponents={})
        self.tick(ctx)
        p=self.players[1]
        self.assertFalse(p.is_kicking)
        entering=replace(ctx,now=.1,opponents={4:RobotState(4,
            Pose2D(ctx.ball.x+SHOT_PRESSURE_DISTANCE_M,ctx.ball.y))})
        p._backend.calls.clear()
        with patch.object(p,'_prepare_unpressured_shot',side_effect=AssertionError('kept adjusting')):
            self.tick(entering)
        self.assertTrue(p.is_kicking)
        self.assertEqual(p._backend.calls[-1][0],'kick')
        self.assertFalse(any(c[0] in ('release','velocity') for c in p._backend.calls))
        p._backend.calls.clear()
        with patch.object(p,'_prepare_unpressured_shot',side_effect=AssertionError('restarted setup')):
            self.tick(replace(ctx,now=.2))
        self.assertTrue(p.is_kicking)
        self.assertFalse(any(c[0] in ('release','velocity') for c in p._backend.calls))

    def test_pressure_radius_covers_ball_and_shooter_on_all_sides(self):
        p=self.players[1]
        radius=SHOT_PRESSURE_DISTANCE_M
        for point in ((2.+radius,0.),(2.-radius,0.),(2.,-radius),(1.9,.5+radius)):
            with self.subTest(point=point):
                p.context=replace(self.ctx,opponents={4:RobotState(4,Pose2D(*point))})
                p.rule_can_kick=True;p.action='shoot'
                with patch.object(p,'_prepare_unpressured_shot',side_effect=AssertionError('adjusted under pressure')):
                    p.play_ball((2.,0.),(7.,0.),9.5)
                self.assertTrue(p.is_kicking)
                p.release_kick()

    def test_unpressured_foot_setup_expires_even_without_position_progress(self):
        ctx=replace(self.ctx,opponents={})
        self.tick(ctx)
        p=self.players[1]
        self.assertFalse(p.is_kicking)
        self.tick(replace(ctx,now=SHOT_SETUP_MAX_S+.01))
        self.assertTrue(p.is_kicking)
        self.assertTrue(p._shot_pending)

    def test_unpressured_aligned_foot_ball_shoots_immediately(self):
        ctx=replace(self.ctx,opponents={},teammates={**self.ctx.teammates,
            2:RobotState(2,Pose2D(1.65,0.,0.))})
        self.tick(ctx)
        self.assertTrue(self.players[1].is_kicking)

    def test_fast_foot_ball_does_not_wait_for_safe_setup(self):
        p=self.players[1]
        p.context=replace(self.ctx,opponents={})
        p.rule_can_kick=True;p.action='shoot';p.ball_motion=SimpleNamespace(speed=1.)
        with patch.object(p,'kick') as kick, patch.object(p,'walk_to',side_effect=AssertionError('waited for fast ball')):
            p.play_ball((2.,0.),(7.,0.),9.5)
        kick.assert_called_once()


if __name__=='__main__':unittest.main()
