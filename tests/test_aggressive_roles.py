"""果断出脚、双前场互斥分工、左右开球及减员的假后端场景。"""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from test_compliance import Backend, SoccerSimAgent, context
from src.framework.types import BallState, GameState, Penalty, PlayerState, Pose2D, RobotState, SetPlay, TeamState
from src.param import *
from src.player import Player
from src.utils.ball_motion import BallMotion

# 复用夹具已隔离导入的策略模块，不再次加载平台入口依赖。
_act_normal = SoccerSimAgent.play.__globals__['_act_normal']


class AggressiveRoles(unittest.TestCase):
    def setUp(self):
        self.store = SimpleNamespace()
        SoccerSimAgent.init_store(None,self.store)
        self.players = [Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]

    def scene(self,ball=(1.,0.),positions=((-6.5,0.),(.6,0.),(2.,2.)),opponents=()):
        return replace(context(),ball=BallState(*ball),
            teammates={i:RobotState(i,Pose2D(*p)) for i,p in enumerate(positions,1)},
            opponents={i:RobotState(i,Pose2D(*p)) for i,p in enumerate(opponents,4)})

    def tick(self,ctx):
        for p in self.players:p.context=ctx
        SoccerSimAgent.play(ctx,self.players,self.store)

    def plan(self,ctx,players=None):
        players = self.players if players is None else players
        for p in players:p.context=ctx
        motion = BallMotion()
        motion.position = (ctx.ball.x,ctx.ball.y)
        return self.store.tactics.plan(ctx,players,motion)

    def test_box_shot_and_long_shot_powers_reach_backend(self):
        for x,power in ((3.9,9.5),(4.,8.5),(6.,8.5)):
            with self.subTest(x=x):
                self.setUp()
                ctx = self.scene(ball=(x,0.),positions=((-6.5,0.),(x-.25,0.),(x-1.,2.)))
                self.tick(ctx)
                commands = [c for c in self.players[1]._backend.calls if c[0]=='kick']
                self.assertEqual(commands[-1][2],power)
                self.assertEqual([p.id for p in self.players if p.rule_can_kick],[2])

    def test_wide_ball_outside_box_uses_full_power(self):
        ctx = self.scene(ball=(5.,3.2),positions=((-6.5,0.),(4.75,3.2),(3.,0.)))
        intents = self.plan(ctx)
        self.assertEqual(intents[2].power,9.5)

    def test_home_clearance_uses_full_power_from_front_or_side(self):
        cases = (((-4.4,0.),9.5),((-4.,.4),9.5))
        for pose,power in cases:
            with self.subTest(pose=pose):
                self.setUp()
                ctx = self.scene(ball=(-4.,0.),positions=((-6.5,0.),pose,(-2.,2.)))
                self.tick(ctx)
                commands = [c for c in self.players[1]._backend.calls if c[0]=='kick']
                self.assertEqual(commands[-1][2],power)
                self.assertGreater(math.cos(commands[-1][1]),0.)

    def test_clearance_at_contact_never_waits_for_shot_alignment(self):
        ctx = self.scene(ball=(-4.5,0.),positions=((-6.5,0.),(-4.5,.5),(-2.,2.)))
        p = self.players[1]
        p.context = ctx
        p.rule_can_kick = True
        p.action = 'penalty:clear'
        with patch.object(p,'_prepare_unpressured_shot',side_effect=AssertionError('clearance waited')):
            p.play_ball((-4.5,0.),(7.,0.),9.5)
        self.assertTrue(p.is_kicking)

    def test_pressure_aborts_optional_alignment_immediately(self):
        p = self.players[1]
        ctx = self.scene(ball=(1.,0.),positions=((-6.5,0.),(1.,1.),(3.,2.)))
        p.context,p.rule_can_kick,p.action = ctx,True,'shoot'
        p.play_ball((1.,0.),(7.,0.),9.5)
        self.assertFalse(p.is_kicking)
        p.context = replace(ctx,now=.1,opponents={4:RobotState(4,Pose2D(1.8,0.))})
        p.play_ball((1.,0.),(7.,0.),9.5)
        self.assertTrue(p.is_kicking)

    def test_safe_alignment_has_a_deadline_and_does_not_cancel_active_kick(self):
        p = self.players[1]
        ctx = self.scene(ball=(1.,0.),positions=((-6.5,0.),(1.,1.),(3.,2.)))
        p.context,p.rule_can_kick,p.action = ctx,True,'shoot'
        p.play_ball((1.,0.),(7.,0.),9.5)
        self.assertFalse(p.is_kicking)
        p.context = replace(ctx,now=SHOT_SETUP_MAX_S+.01)
        p.play_ball((1.,0.),(7.,0.),9.5)
        self.assertTrue(p.is_kicking)
        p._backend.calls.clear()
        p.context = replace(ctx,now=SHOT_SETUP_MAX_S+.02)
        p.play_ball((1.,0.),(7.,0.),9.5)
        self.assertTrue(p.is_kicking)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_attack_has_one_striker_and_one_forward_runner_outside_shot_lane(self):
        ctx = self.scene()
        intents = self.plan(ctx)
        self.assertEqual({i.role for i in intents.values()},{'shoot','triangle:wing','cover:goal'})
        self.assertEqual(sum(i.kick_target is not None for i in intents.values()),1)
        wing = intents[3]
        self.assertGreater(wing.target[0],ctx.ball.x)
        self.assertGreater(abs(wing.target[1]),ATTACK_SHOT_LANE_RADIUS_M)
        self.tick(ctx)
        self.assertFalse(self.players[2].rule_can_kick)
        self.assertTrue(self.players[2].rule_discs)

    def test_second_defender_screens_shot_line_and_takes_over_when_ball_reaches_him(self):
        ctx = self.scene(ball=(-2.,0.),positions=((-6.5,0.),(-2.5,0.),(-4.,1.)),opponents=((-1.9,0.),))
        intents = self.plan(ctx)
        self.assertEqual(intents[3].role,'press:outlet')
        self.assertAlmostEqual(intents[3].target[1],0.)
        self.assertLess(intents[3].target[0],ctx.ball.x)
        self.assertGreater(intents[3].target[0],intents[1].target[0])
        moved = replace(ctx,now=.1,ball=BallState(-4.,.8))
        intents = self.plan(moved)
        self.assertEqual(self.store.tactics.attacker_id,3)
        self.assertIsNotNone(intents[3].kick_target)
        self.assertIsNone(intents[2].kick_target)

    def test_handoff_releases_later_list_player_before_starting_new_task(self):
        ctx = self.scene(ball=(1.,0.),positions=((.7,0.),(-6.5,0.),(4.,2.)),opponents=((1.9,0.),))
        for p in self.players:p.context = ctx
        old = self.players[2]
        old.rule_can_kick = True
        old.kick(0.,9.5)
        self.assertTrue(old.is_kicking)
        start = self.players[0]._backend.kick
        def checked_start(*args):
            self.assertFalse(old.is_kicking,'old task was still active at handoff')
            start(*args)
        self.store.ball_motion.update(ctx)
        with patch.object(self.players[0]._backend,'kick',side_effect=checked_start):
            _act_normal(ctx,self.players,self.store)
        self.assertTrue(self.players[0].is_kicking)
        self.assertFalse(old.is_kicking)

    def test_restarts_assign_unique_taker_receiver_cover_and_opponent_roles(self):
        for owner in (1,2):
            for kind in (SetPlay.GOAL_KICK,SetPlay.CORNER_KICK):
                with self.subTest(owner=owner,kind=kind):
                    self.setUp()
                    ball = ((-6.,0.) if owner==1 else (6.,0.)) if kind==SetPlay.GOAL_KICK else ((6.8,4.3) if owner==1 else (-6.8,4.3))
                    ctx = self.scene(ball=ball)
                    ctx = replace(ctx,game=context(kicking_team=owner,set_play=kind).game)
                    self.tick(ctx)
                    self.assertEqual(sum(p.rule_can_kick for p in self.players),1 if owner==1 else 0)
                    self.assertLessEqual(sum(p.is_kicking for p in self.players),1 if owner==1 else 0)
                    if owner==2:
                        self.assertEqual(len({p.action for p in self.players}),3)
                        targets = [p._nav_goal for p in self.players]
                        for i,a in enumerate(targets):
                            self.assertIsNotNone(a)
                            for b in targets[i+1:]:
                                self.assertGreaterEqual(math.dist(a,b),READY_TEAM_SEPARATION_M)
                    elif kind==SetPlay.GOAL_KICK:
                        self.assertEqual({p.action for p in self.players},{'restart:push','restart:receive_ready','restart:cover'})

    def test_every_penalty_combination_keeps_only_available_players_in_roles(self):
        for remaining in ((1,2,3),(1,2),(1,3),(2,3),(1,),(2,),(3,),()):
            with self.subTest(remaining=remaining):
                self.setUp()
                ctx = self.scene(opponents=((1.9,0.),))
                penalties = tuple(PlayerState(penalty=Penalty.NONE if i in remaining else Penalty.SENT_OFF) for i in (1,2,3))
                ctx = replace(ctx,game=replace(ctx.game,teams=(TeamState(team_number=1,players=penalties),)))
                self.tick(ctx)
                self.assertEqual(self.store.active_ids,set(remaining))
                self.assertLessEqual(sum(p.rule_can_kick for p in self.players),1)
                self.assertEqual(sum(p.action=='cover:goal' for p in self.players),1 if len(remaining)>1 else 0)
                for p in self.players:
                    if p.id not in remaining:
                        self.assertEqual(p.action,'penalized')
                        self.assertEqual(p._backend.calls[-1],('velocity',0.,0.,0.))

    def test_two_player_own_kickoff_preserves_last_cover(self):
        ctx = self.scene(ball=(0.,0.),positions=((-.4,-.3),(-6.5,0.),(-2.,2.)))
        penalties = (PlayerState(),PlayerState(),PlayerState(penalty=Penalty.SENT_OFF))
        ctx = replace(ctx,game=context(kicking_team=1,secondary_time=10,
            teams=(TeamState(team_number=1,players=penalties),)).game)
        self.tick(ctx)
        self.assertIsNone(self.store.kickoff_receiver)
        self.assertEqual(self.players[1].action,'restart:cover')
        self.assertEqual(self.players[2].action,'penalized')

    def test_restart_roles_degrade_for_every_available_player_combination(self):
        masks = ((1,2,3),(1,2),(1,3),(2,3),(1,),(2,),(3,),())
        for owner in (1,2):
            for kind in (SetPlay.NONE,SetPlay.GOAL_KICK,SetPlay.CORNER_KICK):
                for remaining in masks:
                    with self.subTest(owner=owner,kind=kind,remaining=remaining):
                        self.setUp()
                        point = (0.,0.) if kind==SetPlay.NONE else (-5.,0.) if kind==SetPlay.GOAL_KICK else (6.8,4.3)
                        ctx = self.scene(ball=point)
                        penalties = tuple(PlayerState(penalty=Penalty.NONE if i in remaining else Penalty.SENT_OFF)
                                          for i in (1,2,3))
                        ctx = replace(ctx,game=context(kicking_team=owner,set_play=kind,secondary_time=10,
                            teams=(TeamState(team_number=1,players=penalties),)).game)
                        self.tick(ctx)
                        self.assertEqual(self.store.active_ids,set(remaining))
                        allowed = [p for p in self.players if p.rule_can_kick]
                        self.assertEqual(len(allowed),1 if owner==1 and remaining else 0)
                        self.assertLessEqual(sum(p.is_kicking for p in self.players),len(allowed))
                        for p in self.players:
                            if p.id not in remaining:
                                self.assertEqual(p.action,'penalized')
                        if owner==1 and len(remaining)==2 and kind!=SetPlay.CORNER_KICK:
                            self.assertEqual(sum(p.action=='restart:cover' for p in self.players),1)
                            self.assertFalse(any(p.action=='restart:receive_ready' for p in self.players))


if __name__=='__main__':
    unittest.main()
