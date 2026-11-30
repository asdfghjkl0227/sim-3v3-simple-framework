"""受压解围失败的跨帧纠偏；同时约束前场进攻和无压迫前插不变。"""
from dataclasses import replace
from types import SimpleNamespace
import unittest

from test_compliance import Backend, SoccerSimAgent, Phase, context
from src.framework.types import BallState, Pose2D, RobotState, GameState, SetPlay
from src.param import KICK_TASK_STALL_S, URGENT_STRIKE_RETRY_S
from src.player import Player


class DefensiveClearanceRecovery(unittest.TestCase):
    def setUp(self):
        self.store = SimpleNamespace()
        SoccerSimAgent.init_store(None,self.store)
        self.store.cur_phase = Phase.NORMAL
        self.store.active_ids = {1,2,3}
        self.store.tactics.anchor_id = 1
        self.store.tactics.attacker_id = 3
        self.players = [Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        self.ctx = replace(context(),ball=BallState(-3.5,-1.),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),
            2:RobotState(2,Pose2D(-2.,1.)),
            3:RobotState(3,Pose2D(-3.2,-1.2))},
            opponents={4:RobotState(4,Pose2D(-3.,-1.))})

    def tick(self,ctx):
        for p in self.players:
            p.context = ctx
            p._backend.calls.clear()
        SoccerSimAgent.play(ctx,self.players,self.store)

    def moved(self,t,x,y=-1.):
        return replace(self.ctx,now=t,ball=BallState(x,y),teammates={**self.ctx.teammates,
            3:RobotState(3,Pose2D(x+.3,y-.2))},
            opponents={4:RobotState(4,Pose2D(x+.5,y))})

    def test_retreating_ball_refreshes_before_two_seconds_and_replans_aim(self):
        self.tick(self.ctx)
        p = self.players[2]
        p._clear_aim = (6.6,2.8)
        p._clear_until = 100.
        self.tick(self.moved(.5,-3.9))
        self.assertTrue(p.defensive_clearance_recheck)
        self.assertEqual([c[0] for c in p._backend.calls],['release','kick'])
        self.assertEqual(p._urgent_ball_progress_at,0.)
        self.assertLess(p._clear_until,100.)
        self.assertEqual(p._backend.calls[-1][2],9.5)

    def test_retreating_ball_updates_real_activity_but_not_clearance_budget(self):
        self.tick(self.ctx)
        for t,x in ((.5,-3.9),(1.3,-4.3),(2.1,-4.7)):
            self.tick(self.moved(t,x))
        p = self.players[2]
        self.assertEqual(p._urgent_ball_progress_at,0.)
        self.assertEqual(p._activity_since,2.1)
        self.assertTrue(p.is_kicking)

    def test_worsening_refresh_does_not_repeat_for_same_ball_or_each_frame(self):
        self.tick(self.ctx)
        self.tick(self.moved(.5,-3.9))
        self.tick(self.moved(.6,-4.3))
        self.assertFalse(any(c[0]=='release' for c in self.players[2]._backend.calls))
        self.tick(self.moved(1.3,-4.3))
        self.assertTrue(self.players[2].defensive_clearance_recheck)
        self.tick(self.moved(1.4,-4.3))
        self.assertFalse(any(c[0]=='release' for c in self.players[2]._backend.calls))

    def test_forward_clearance_progress_starts_new_retry_window(self):
        self.tick(self.ctx)
        self.tick(self.moved(1.9,-3.2))
        self.tick(self.moved(2.1,-3.2))
        p = self.players[2]
        self.assertEqual(p._urgent_ball_progress_at,1.9)
        self.assertFalse(any(c[0]=='release' for c in p._backend.calls))

    def test_safe_outward_movement_counts_but_backward_diagonal_does_not(self):
        self.tick(self.ctx)
        self.tick(self.moved(1.,-3.5,-1.3))
        self.assertEqual(self.players[2]._urgent_ball_progress_at,1.)
        self.tick(self.moved(1.5,-3.8,-1.7))
        self.assertEqual(self.players[2]._urgent_ball_progress_at,1.)

    def test_lateral_approach_to_goal_opening_also_triggers_correction(self):
        ctx = replace(self.moved(0.,-4.5,-3.),now=0.)
        self.tick(ctx)
        self.tick(self.moved(.5,-4.5,-2.))
        self.assertTrue(self.players[2].defensive_clearance_recheck)
        self.assertEqual(self.players[2]._urgent_ball_progress_at,0.)

    def test_four_seconds_of_bad_progress_yields_task_despite_robot_moving(self):
        self.tick(self.ctx)
        self.tick(self.moved(.5,-3.9))
        self.tick(self.moved(2.,-4.3))
        self.tick(self.moved(KICK_TASK_STALL_S+.1,-4.7))
        p = self.players[2]
        self.assertTrue(p._retreating)
        self.assertFalse(p.is_kicking)
        self.assertTrue(any(q.is_kicking or q.action=='defend:chase' for q in self.players if q is not p))
        self.assertLessEqual(sum(q.is_kicking for q in self.players),1)

    def test_still_ball_keeps_existing_two_second_refresh(self):
        self.tick(self.ctx)
        self.tick(replace(self.ctx,now=URGENT_STRIKE_RETRY_S))
        p = self.players[2]
        self.assertEqual([c[0] for c in p._backend.calls],['release','kick'])
        self.assertTrue(p.defensive_clearance_recheck)

    def test_front_half_ball_retreat_keeps_original_progress_and_shooting(self):
        self.ctx = replace(self.ctx,ball=BallState(3.5,-1.),teammates={**self.ctx.teammates,
            3:RobotState(3,Pose2D(3.8,-1.2))},
            opponents={4:RobotState(4,Pose2D(4.,-1.))})
        self.tick(self.ctx)
        for t,x in ((1.,3.1),(2.1,2.7)):
            self.tick(self.moved(t,x))
            p = self.players[2]
            self.assertEqual(p.action,'shoot')
            self.assertTrue(p.is_kicking)
            self.assertFalse(p.defensive_clearance_recheck)
            self.assertFalse(any(c[0]=='release' for c in p._backend.calls))
            self.assertEqual(p._urgent_ball_progress_at,t)
            self.assertEqual(self.players[1].action,'triangle:wing')

    def test_second_defender_covers_even_when_possession_estimate_is_ours_or_loose(self):
        for dx,expected in ((.5,'loose'),(1.5,'ours')):
            with self.subTest(possession=expected):
                self.setUp()
                ctx = replace(self.ctx,opponents={4:RobotState(4,Pose2D(-3.5+dx,-1.))})
                self.tick(ctx)
                self.assertEqual(self.store.tactics.possession,expected)
                self.assertEqual(self.players[1].action,'press:outlet')
                self.assertEqual(self.players[2].action,'home:clear')
                self.assertEqual(self.players[0].action,'cover:goal')
                self.assertEqual(sum(p.is_kicking for p in self.players),1)

    def test_second_player_resumes_attack_as_soon_as_home_pressure_is_gone(self):
        self.tick(self.ctx)
        self.assertEqual(self.players[1].action,'press:outlet')
        self.tick(replace(self.ctx,now=.1,opponents={}))
        self.assertEqual(self.players[1].action,'triangle:wing')
        self.assertEqual(self.players[2].action,'home:clear')

    def test_corrective_handoff_requires_advantage_and_releases_old_task_first(self):
        self.ctx = replace(self.ctx,ball=BallState(-3.5,0.),teammates={
            1:RobotState(1,Pose2D(-6.5,0.)),2:RobotState(2,Pose2D(-2.6,0.)),
            3:RobotState(3,Pose2D(-2.9,0.))},
            opponents={4:RobotState(4,Pose2D(-3.5,.5))})
        self.tick(self.ctx)
        self.assertTrue(self.players[2].is_kicking)
        ctx = replace(self.ctx,now=.5,ball=BallState(-3.9,0.),teammates={**self.ctx.teammates,
            2:RobotState(2,Pose2D(-4.5,0.)),3:RobotState(3,Pose2D(-3.,0.))})
        self.tick(ctx)
        self.assertTrue(self.players[2].defensive_clearance_recheck)
        self.assertEqual(self.store.tactics.attacker_id,2)
        self.assertFalse(self.players[2].is_kicking)
        self.assertTrue(self.players[1].is_kicking)
        self.assertEqual(sum(p.is_kicking for p in self.players),1)
        self.tick(replace(ctx,now=.6))
        self.assertEqual(self.store.tactics.attacker_id,2)

    def test_worsening_does_not_change_handler_without_better_teammate(self):
        self.tick(self.ctx)
        self.tick(self.moved(.5,-3.9))
        self.assertEqual(self.store.tactics.attacker_id,3)
        self.assertTrue(self.players[2].is_kicking)

    def test_stopped_and_opponent_restart_cancel_without_corrective_kick(self):
        for game in (replace(self.ctx.game,stopped=True),
                     replace(self.ctx.game,state=GameState.SET),
                     replace(self.ctx.game,set_play=SetPlay.THROW_IN,kicking_team=2)):
            with self.subTest(game=game):
                self.setUp()
                self.tick(self.ctx)
                self.tick(replace(self.moved(.5,-3.9),game=game))
                self.assertFalse(any(p.is_kicking for p in self.players))
                self.assertFalse(any(c[0]=='kick' for p in self.players for c in p._backend.calls))


if __name__ == '__main__':
    unittest.main()
