"""防守追球独占与规则例外；仅检查假后端命令，不推断实测速度或稳定性。"""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from test_compliance import Backend, SoccerSimAgent, context, Phase
from src.framework.types import BallState, Pose2D, RobotState, GameState, SetPlay, TeamState, PlayerState, Penalty
from src.param import MAX_LINEAR, ACTIVE_STALL_S, DEFENSIVE_CHASE_RULE_STALL_S
from src.player import Player


class DefensiveChase(unittest.TestCase):
    def setUp(self):
        self.store=SimpleNamespace();SoccerSimAgent.init_store(None,self.store)
        self.store.cur_phase=Phase.NORMAL;self.store.active_ids={1,2,3}
        self.store.tactics.anchor_id=1
        self.players=[Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        self.ctx=replace(context(),ball=BallState(-2.,0.),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(-4.,0.)),
            3:RobotState(3,Pose2D(0.,3.))},opponents={4:RobotState(4,Pose2D(-4.7,0.))})

    def tick(self,ctx):
        for p in self.players:p.context=ctx
        SoccerSimAgent.play(ctx,self.players,self.store)

    def test_neighbor_turn_and_body_direction_do_not_reduce_chase_command(self):
        for theta in (0.,math.pi/2,math.pi):
            with self.subTest(theta=theta):
                self.setUp()
                ctx=replace(self.ctx,teammates={**self.ctx.teammates,2:RobotState(2,Pose2D(-4.,0.,theta))})
                self.tick(ctx)
                p=self.players[1];command=p._backend.calls[-1]
                self.assertEqual(p.action,'defend:chase')
                self.assertEqual(command[0],'velocity')
                self.assertAlmostEqual(math.hypot(command[1],command[2]),MAX_LINEAR)
                wx=command[1]*math.cos(theta)-command[2]*math.sin(theta)
                self.assertAlmostEqual(wx,MAX_LINEAR)

    def test_normal_walking_keeps_existing_near_robot_limit(self):
        p=self.players[1];p.context=self.ctx;p.defensive_chasing=False
        p.set_velocity(2.,0.,0.)
        for i in range(1,30):
            p.context=replace(self.ctx,now=i/30);p.set_velocity(2.,0.,0.)
        self.assertAlmostEqual(p._backend.calls[-1][1],.6)

    def test_owner_is_locked_and_other_events_go_to_remaining_players(self):
        self.tick(self.ctx)
        self.store.tactics.pass_plan=dict(passer=2,receiver=3,target=(-2.,0.),origin=(-4.,0.),
            power=1.,launched=True,until=100.)
        closer=replace(self.ctx,now=.1,teammates={**self.ctx.teammates,
            3:RobotState(3,Pose2D(-2.,1.))})
        self.tick(closer)
        self.assertEqual(self.store.tactics.defensive_chaser_id,2)
        self.assertIsNone(self.store.tactics.pass_plan)
        self.assertEqual(self.players[1].action,'defend:chase')
        self.assertEqual({self.players[0].action,self.players[2].action},{'cover:goal','press:outlet'})
        self.assertEqual([p.id for p in self.players if p.rule_can_kick],[2])

    def test_only_rule_inactivity_margin_can_interrupt_stalled_chaser(self):
        self.tick(self.ctx)
        self.tick(replace(self.ctx,now=ACTIVE_STALL_S+.1))
        self.assertEqual(self.players[1].action,'defend:chase')
        self.tick(replace(self.ctx,now=DEFENSIVE_CHASE_RULE_STALL_S+.1))
        self.assertTrue(self.players[1]._retreating)
        self.assertNotEqual(self.store.tactics.defensive_chaser_id,2)

    def test_sdk_is_not_started_at_two_meters_and_starts_at_near_ball(self):
        self.tick(self.ctx)
        p=self.players[1]
        self.assertFalse(p.is_kicking)
        near=replace(self.ctx,now=.1,ball=BallState(-3.2,0.))
        self.tick(near)
        self.assertIsNone(self.store.tactics.defensive_chaser_id)
        self.assertTrue(p.is_kicking)
        self.assertEqual(p._backend.calls[-1][2],9.5)
        self.assertFalse(p.defensive_chasing)

    def test_premature_non_clearance_sdk_task_is_released_only_once(self):
        p=self.players[1];p.context=self.ctx;p.action='shoot';p.rule_can_kick=True;p.kick(0.,9.5)
        p._backend.calls.clear();self.tick(self.ctx)
        self.assertFalse(p.is_kicking)
        self.assertEqual(sum(c[0]=='release' for c in p._backend.calls),1)
        self.tick(replace(self.ctx,now=.1))
        self.assertEqual(sum(c[0]=='release' for c in p._backend.calls),1)

    def test_existing_clearance_followup_is_not_taken_over_by_chase(self):
        p=self.players[1];p.context=self.ctx;p.action='home:clear';p.rule_can_kick=True;p.kick(0.,9.5)
        p._backend.calls.clear();self.tick(self.ctx)
        self.assertEqual(p.action,'home:clear')
        self.assertTrue(p.is_kicking)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_other_players_old_clearance_event_cannot_cancel_locked_chase(self):
        self.tick(self.ctx)
        ctx=replace(self.ctx,now=.1,teammates={**self.ctx.teammates,
            3:RobotState(3,Pose2D(-2.,1.1))})
        p=self.players[2];p.context=ctx;p.action='home:clear';p.rule_can_kick=True;p.kick(0.,9.5)
        self.tick(ctx)
        self.assertEqual(self.store.tactics.defensive_chaser_id,2)
        self.assertEqual(self.players[1].action,'defend:chase')
        self.assertFalse(p.is_kicking)

    def test_penalty_or_fall_reassigns_the_locked_task(self):
        for reason in ('penalty','fall'):
            with self.subTest(reason=reason):
                self.setUp();self.tick(self.ctx);ctx=replace(self.ctx,now=.1)
                if reason=='fall':self.players[1]._backend.fall_down_state='fallen'
                else:ctx=replace(ctx,game=replace(ctx.game,teams=(TeamState(team_number=1,players=(
                    PlayerState(),PlayerState(penalty=Penalty.SENT_OFF),PlayerState())),)))
                self.tick(ctx)
                self.assertEqual(self.store.tactics.defensive_chaser_id,3)
                self.assertFalse(self.players[1].defensive_chasing)

    def test_stop_restart_and_missing_ball_cancel_exclusive_chase(self):
        for ctx in (replace(self.ctx,game=replace(self.ctx.game,state=GameState.SET)),
                    replace(self.ctx,game=replace(self.ctx.game,stopped=True)),
                    replace(self.ctx,game=replace(self.ctx.game,set_play=SetPlay.THROW_IN,kicking_team=2)),
                    replace(self.ctx,game=None),replace(self.ctx,ball=None)):
            self.setUp();self.tick(self.ctx);self.tick(ctx)
            self.assertIsNone(self.store.tactics.defensive_chaser_id)
            self.assertFalse(self.players[1].defensive_chasing)

    def test_rule_boundary_can_still_stop_full_speed_request(self):
        p=self.players[1]
        p.context=replace(self.ctx,teammates={**self.ctx.teammates,2:RobotState(2,Pose2D(-6.5,0.))})
        p.defensive_chasing=True;p.set_velocity(-2.,0.,0.)
        self.assertEqual(p._backend.calls[-1],('velocity',0.,0.,0.))

    def test_chase_does_not_call_normal_navigation_or_preparation(self):
        p=self.players[1]
        with patch.object(p,'walk_to',side_effect=AssertionError('normal navigation took over')), \
             patch.object(p,'face_to',side_effect=AssertionError('turn preparation took over')), \
             patch.object(p,'_prepare_unpressured_shot',side_effect=AssertionError('shot preparation took over')):
            self.tick(self.ctx)
        self.assertEqual(p.action,'defend:chase')
        self.assertAlmostEqual(math.hypot(*p._backend.calls[-1][1:3]),2.)

    def test_ball_leaving_own_half_ends_chase_without_flag_leak(self):
        self.tick(self.ctx)
        self.tick(replace(self.ctx,now=.1,ball=BallState(.5,0.)))
        self.assertIsNone(self.store.tactics.defensive_chaser_id)
        self.assertFalse(any(p.defensive_chasing for p in self.players))


if __name__=='__main__':unittest.main()
