"""开球仅有直行到中心、停步转向、持续踢球三个阶段。"""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from test_compliance import Backend, SoccerSimAgent, context
from src.framework.types import BallState, GameState, Penalty, PlayerState, Pose2D, RobotState, TeamState
from src.param import *
from src.player import Player
from src.utils.rules import safe_velocity


class CenterKickoff(unittest.TestCase):
    def setUp(self):
        self.store = SimpleNamespace()
        SoccerSimAgent.init_store(None,self.store)
        self.players = [Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        self.ctx = replace(context(kicking_team=1,secondary_time=10),ball=BallState(),teammates={
            1:RobotState(1,Pose2D(-2.3,0.)),2:RobotState(2,Pose2D(-3.8,2.)),
            3:RobotState(3,Pose2D(-6.5,0.))})

    def tick(self,ctx):
        for p in self.players:
            p.context = ctx
        SoccerSimAgent.play(ctx,self.players,self.store)

    def at(self,x,y,theta,now=.1):
        return replace(self.ctx,now=now,teammates={**self.ctx.teammates,
            1:RobotState(1,Pose2D(x,y,theta))})

    def test_first_command_goes_straight_to_center_without_diagonal_setup(self):
        p = self.players[0]
        with patch.object(p,'walk_to',side_effect=AssertionError('used old navigation')):
            self.tick(self.ctx)
        self.assertEqual(p.action,'restart:approach')
        self.assertEqual(p._nav_goal,(0.,0.))
        vx,vy,yaw = p._backend.calls[-1][1:]
        self.assertGreater(vx,0.)
        self.assertEqual(vy,0.)
        self.assertEqual(yaw,0.)
        self.assertFalse(p.is_kicking)

    def test_approach_turn_and_kick_happen_in_that_order(self):
        self.tick(self.ctx)
        p = self.players[0]
        self.tick(self.at(-.35,0.,0.))
        self.assertEqual(p.action,'restart:turn')
        self.assertEqual(p._backend.calls[-1][1:3],(0.,0.))
        self.assertGreater(p._backend.calls[-1][3],0.)
        self.assertFalse(p.is_kicking)
        self.tick(self.at(-.35,0.,KICKOFF_PASS_ANGLE_RAD,.2))
        self.assertEqual(p.action,'restart:push')
        self.assertTrue(p.is_kicking)
        command = p._backend.calls[-1]
        self.assertEqual(command[0],'kick')
        self.assertEqual(command[2],KICK_POWER_OUR_KICKOFF)

    def test_turn_does_not_restart_walking_when_position_jitters(self):
        self.tick(self.at(-.35,0.,0.,0.))
        p = self.players[0]
        self.assertEqual(p._kickoff_step,'turn')
        self.tick(self.at(-.45,.05,0.,.1))
        self.assertEqual(p.action,'restart:turn')
        self.assertEqual(p._backend.calls[-1][1:3],(0.,0.))
        self.assertIsNone(p._nav_detour)

    def test_left_and_right_only_change_turn_direction_not_approach_route(self):
        for side in (-1.,1.):
            with self.subTest(side=side):
                self.setUp()
                self.ctx = replace(self.ctx,teammates={**self.ctx.teammates,
                    2:RobotState(2,Pose2D(-3.8,side*2.))})
                self.tick(self.ctx)
                p = self.players[0]
                self.assertEqual(p._backend.calls[-1][2],0.)
                self.assertEqual(p._backend.calls[-1][3],0.)
                self.tick(self.at(-.35,0.,0.))
                self.assertGreater(side*p._backend.calls[-1][3],0.)
                self.tick(self.at(-.35,0.,side*KICKOFF_PASS_ANGLE_RAD,.2))
                self.assertTrue(p.is_kicking)

    def test_actual_sdk_kick_is_not_cancelled_for_small_position_changes(self):
        self.tick(self.at(-.25,-.2,KICKOFF_PASS_ANGLE_RAD,0.))
        p = self.players[0]
        self.assertTrue(p.is_kicking)
        p._backend.calls.clear()
        self.tick(self.at(-.08,-.15,KICKOFF_PASS_ANGLE_RAD,.1))
        self.assertTrue(p.is_kicking)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_same_center_target_does_not_follow_ball_observation_jitter(self):
        self.tick(self.ctx)
        for i,y in enumerate((.01,-.01,.02),1):
            self.tick(replace(self.ctx,now=i/30,ball=BallState(0.,y)))
            self.assertEqual(self.players[0]._nav_goal,(0.,0.))
            self.assertEqual(self.players[0]._backend.calls[-1][2],0.)

    def test_sdk_near_midline_guard_and_normal_half_margin_are_preserved(self):
        self.tick(self.at(-.25,-.2,KICKOFF_PASS_ANGLE_RAD,0.))
        self.tick(self.at(-.01,-.15,KICKOFF_PASS_ANGLE_RAD,.1))
        self.assertFalse(self.players[0].is_kicking)
        self.assertEqual(self.players[0]._backend.calls[-1][0],'velocity')
        pose = Pose2D(-.4,0.)
        vx,vy = safe_velocity(self.ctx,pose,1.,0.,own_half=True)
        self.assertEqual((vx,vy),(0.,0.))
        vx,vy = safe_velocity(self.ctx,pose,.5,0.,own_half=True,half_margin=KICKOFF_TAKER_LINE_MARGIN_M)
        self.assertGreater(vx,0.)
        self.assertLessEqual(pose.x+vx*RULE_LOOKAHEAD_S,-KICKOFF_TAKER_LINE_MARGIN_M)

    def test_stopped_and_penalized_players_never_continue_the_sequence(self):
        for state in (GameState.SET,GameState.PLAYING):
            with self.subTest(state=state):
                self.setUp()
                self.tick(self.ctx)
                game = replace(self.ctx.game,state=state)
                if state == GameState.PLAYING:
                    game = replace(game,teams=(TeamState(team_number=1,players=(
                        PlayerState(penalty=Penalty.SENT_OFF),PlayerState(),PlayerState())),))
                self.tick(replace(self.ctx,now=.1,game=game))
                p = self.players[0]
                self.assertFalse(p.is_kicking)
                self.assertEqual(p._backend.calls[-1],('velocity',0.,0.,0.))

    def test_turn_wait_is_not_replaced_with_generic_random_repositioning(self):
        self.tick(self.at(-.35,0.,0.,0.))
        p = self.players[0]
        with patch.object(p,'recover_inactivity',side_effect=AssertionError('generic reposition')):
            self.tick(self.at(-.35,0.,0.,ACTIVE_STALL_S+.1))
        self.assertEqual(p.action,'restart:turn')
        self.assertEqual(p._backend.calls[-1][1:3],(0.,0.))

    def test_velocity_integration_reaches_turn_then_kick_without_path_planning(self):
        # 仅验证命令和状态；不模拟接触、步态或真实触球。
        for start in ((-2.3,0.),(-.8,2.05),(-2.3,-1.2)):
            with self.subTest(start=start):
                self.setUp()
                ctx = self.at(*start,0.,0.)
                states = []
                p = self.players[0]
                with patch.object(p,'walk_to',side_effect=AssertionError('navigation called')):
                    for frame in range(240):
                        self.tick(replace(ctx,now=frame/30))
                        if not states or states[-1] != p.action:
                            states.append(p.action)
                        if p.is_kicking:
                            break
                        command = p._backend.calls[-1]
                        self.assertEqual(command[0],'velocity')
                        vx,vy,yaw = command[1:]
                        old = p.pose
                        x = old.x+(vx*math.cos(old.theta)-vy*math.sin(old.theta))/30
                        y = old.y+(vx*math.sin(old.theta)+vy*math.cos(old.theta))/30
                        self.assertLess(x,0.)
                        if p.action=='restart:approach':
                            self.assertLess(abs(x*start[1]-y*start[0])/math.hypot(*start),.05)
                        else:
                            self.assertEqual((vx,vy),(0.,0.))
                        ctx = replace(ctx,teammates={**ctx.teammates,
                            1:RobotState(1,Pose2D(x,y,old.theta+yaw/30))})
                self.assertTrue(p.is_kicking)
                self.assertEqual(states,['restart:approach','restart:turn','restart:push'])


if __name__=='__main__':
    unittest.main()
