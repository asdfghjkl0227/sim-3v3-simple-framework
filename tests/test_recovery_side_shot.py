"""侧前方直接衔接踢球，不先原地转完；我方半场保留大脚优先。"""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from test_compliance import Backend, Phase, SoccerSimAgent, context
from src.framework.types import BallState, GameState, Penalty, PlayerState, Pose2D, RobotState, SetPlay, TeamState
from src.param import SIDE_TACKLE_POWER, RECOVER_SIDE_REACH_M, RECOVER_SIDE_KEEP_REACH_M
from src.player import Player


class RecoverySideShotTests(unittest.TestCase):
    def setUp(self):
        self.store = SimpleNamespace()
        SoccerSimAgent.init_store(None,self.store)
        self.store.cur_phase = Phase.NORMAL
        self.store.active_ids = {1,2,3}
        self.store.tactics.anchor_id = 1
        self.store.tactics.attacker_id = 2
        self.players = [Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        self.ctx = replace(context(),now=.1,ball=BallState(2.,0.),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(0.4,0.)),
            3:RobotState(3,Pose2D(1.9,.85,math.pi))},
            opponents={4:RobotState(4,Pose2D(2.05,0.))})

    def tick(self,ctx):
        for p in self.players:p.context=ctx
        SoccerSimAgent.play(ctx,self.players,self.store)

    def moved(self,x=1.9,y=.85,theta=0.,now=.2):
        return replace(self.ctx,now=now,teammates={**self.ctx.teammates,
            3:RobotState(3,Pose2D(x,y,theta))})

    def test_left_and_right_front_side_kick_without_waiting_for_turn_or_center(self):
        for side in (-1.,1.):
            with self.subTest(side=side):
                self.setUp()
                ctx=self.moved(y=side*.85,theta=math.pi,now=.1)
                with patch.object(self.players[2],'walk_to',side_effect=AssertionError('kept running')), \
                     patch.object(self.players[2],'face_to',side_effect=AssertionError('waited to turn')):
                    self.tick(ctx)
                p=self.players[2]
                self.assertEqual(p.action,'recover:side_shot')
                self.assertEqual(self.store.tactics.attacker_id,3)
                self.assertEqual([p.id for p in self.players if p.rule_can_kick],[3])
                self.assertTrue(p.is_kicking)
                self.assertEqual(p._backend.calls[-1][0],'kick')
                self.assertEqual(p._backend.calls[-1][2],SIDE_TACKLE_POWER)
                self.assertEqual(self.players[0].action,'cover:goal')

    def test_kick_continues_while_diagonal_position_and_body_angle_change(self):
        self.tick(self.ctx)
        p=self.players[2]
        with patch.object(p,'_prepare_unpressured_shot',side_effect=AssertionError('waited for center')):
            self.tick(self.moved(theta=math.radians(35)))
        self.assertEqual(p.action,'recover:side_shot')
        self.assertTrue(p.is_kicking)
        self.assertEqual([p.id for p in self.players if p.is_kicking],[3])
        command=[c for c in p._backend.calls if c[0]=='kick'][-1]
        self.assertEqual(command[2],SIDE_TACKLE_POWER)
        self.assertGreater(math.cos(command[1]+p.pose.theta),0.)

    def test_side_level_slightly_before_ball_line_can_already_kick(self):
        self.tick(self.moved(x=2.1,theta=math.pi,now=.1))
        self.assertEqual(self.players[2].action,'recover:side_shot')
        self.assertEqual(self.players[2]._backend.calls[-1][0],'kick')

    def test_started_side_kick_has_reach_hysteresis_and_continuous_kick(self):
        self.tick(self.ctx)
        self.assertLess(RECOVER_SIDE_REACH_M,RECOVER_SIDE_KEEP_REACH_M)
        middle=(RECOVER_SIDE_REACH_M+RECOVER_SIDE_KEEP_REACH_M)/2
        self.tick(self.moved(x=2.,y=middle,theta=0.))
        p=self.players[2]
        self.assertTrue(p.is_kicking)
        p._backend.calls.clear()
        self.tick(self.moved(x=2.,y=middle,theta=math.pi,now=.3))
        self.assertEqual(p.action,'recover:side_shot')
        self.assertTrue(p.is_kicking)
        self.assertFalse(any(c[0] in ('release','velocity') for c in p._backend.calls))

    def test_existing_near_sdk_handler_is_not_cancelled_for_side_option(self):
        p=self.players[1]
        p.context=self.ctx;p.rule_can_kick=True
        p.kick(0.,9.5)
        p._backend.calls.clear()
        self.tick(self.ctx)
        self.assertTrue(p.is_kicking)
        self.assertFalse(self.players[2].rule_can_kick)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_close_handler_is_not_replaced_by_more_distant_side_player(self):
        ctx=replace(self.ctx,teammates={**self.ctx.teammates,
            2:RobotState(2,Pose2D(1.7,0.))})
        self.tick(ctx)
        self.assertTrue(self.players[1].is_kicking)
        self.assertFalse(self.players[2].rule_can_kick)

    def test_far_or_bypassed_player_does_not_get_side_shot(self):
        for point in ((2.,2.),(2.6,.7)):
            with self.subTest(point=point):
                self.setUp()
                self.tick(self.moved(*point,theta=math.pi,now=.1))
                self.assertNotEqual(self.players[2].action,'recover:side_shot')

    def test_attacking_possession_does_not_enable_recovery_shot(self):
        self.tick(replace(self.ctx,opponents={}))
        self.assertFalse(any(p.action=='recover:side_shot' for p in self.players))

    def test_loose_contested_ball_kicks_without_transition_or_goal_threat(self):
        ctx=replace(self.ctx,opponents={4:RobotState(4,Pose2D(2.85,0.))})
        self.tick(ctx)
        self.assertEqual(self.store.tactics.possession,'loose')
        self.assertFalse(self.store.tactics.transition_active)
        self.assertEqual(self.players[2].action,'recover:side_shot')
        self.assertEqual(self.players[2]._backend.calls[-1][0],'kick')

    def test_same_sdk_handler_changes_to_side_kick_without_cancel_or_turn(self):
        p=self.players[2]
        self.store.tactics.attacker_id=3
        p.context=self.ctx;p.rule_can_kick=True;p.action='press:tackle'
        p.kick(0.,SIDE_TACKLE_POWER)
        p._backend.calls.clear()
        with patch.object(p,'walk_to',side_effect=AssertionError('ran to ball front')), \
             patch.object(p,'face_to',side_effect=AssertionError('waited to turn')):
            self.tick(self.ctx)
        self.assertEqual(p.action,'recover:side_shot')
        self.assertTrue(p.is_kicking)
        self.assertFalse(any(c[0] in ('release','velocity') for c in p._backend.calls))
        self.tick(self.moved(theta=math.radians(35)))
        self.assertTrue(p.is_kicking)
        releases=sum(c[0]=='release' for c in p._backend.calls)
        self.tick(self.moved(theta=math.pi,now=.3))
        self.assertTrue(p.is_kicking)
        self.assertEqual(sum(c[0]=='release' for c in p._backend.calls),releases)

    def test_side_kick_only_starts_within_ninety_centimeters(self):
        for reach,expected in ((.85,True),(.9,True),(.95,False),(1.05,False)):
            with self.subTest(reach=reach):
                self.setUp()
                self.tick(self.moved(x=2.,y=reach,theta=math.pi,now=.1))
                self.assertEqual(self.players[2].action=='recover:side_shot',expected)

    def test_stop_penalty_restart_and_missing_data_never_start_turn_or_kick(self):
        p=self.players[2]
        blocked=(replace(self.ctx,game=replace(self.ctx.game,state=GameState.SET)),
            replace(self.ctx,game=replace(self.ctx.game,stopped=True)),
            replace(self.ctx,game=replace(self.ctx.game,set_play=SetPlay.THROW_IN,kicking_team=2)),
            replace(self.ctx,game=replace(self.ctx.game,set_play=SetPlay.GOAL_KICK,kicking_team=1)),
            replace(self.ctx,game=None),replace(self.ctx,ball=None),replace(self.ctx,teammates={}),
            replace(self.ctx,game=replace(self.ctx.game,teams=(TeamState(team_number=1,
                players=(PlayerState(),PlayerState(),PlayerState(penalty=Penalty.SENT_OFF))),))))
        for ctx in blocked:
            with self.subTest(ctx=ctx):
                p.context=ctx;p.rule_can_kick=True;p._backend.calls.clear()
                self.assertFalse(p.recovery_side_ready())
                p.turn_and_clear((7.,0.))
                self.assertFalse(any(c[0]=='kick' for c in p._backend.calls))
                self.assertEqual(p._backend.calls[-1],('velocity',0.,0.,0.))


if __name__=='__main__':
    unittest.main()
