"""定位球力度与最终出球通道；仅用官方 Context 和假控制后端。"""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace

from test_compliance import Backend, SoccerSimAgent, context
from src.framework.types import BallState, GameState, Pose2D, RobotState, SetPlay
from src.param import (
    KICK_POWER_OUR_KICKOFF, RESTART_THROW_IN_POWER, RESTART_CORNER_POWER,
    RESTART_GOAL_KICK_POWER, RESTART_GOAL_KICK_BLOCKED_POWER, RESTART_PUSH_POWER,
    RESTART_TEAMMATE_LANE_HALF_WIDTH_M,
    RESTART_OUR_HALF_THROW_IN_POWER,
    RESTART_OPP_BOX_THROW_IN_POWER,
)
from src.player import Player
from src.utils.rules import safe_push_direction


class RestartPowerTests(unittest.TestCase):
    def player(self, kind=SetPlay.GOAL_KICK, ball=(-6., 0.), teammates=None):
        player = Player(1, SimpleNamespace(team_id=1), Backend())
        player.context = replace(context(set_play=kind, kicking_team=1),
            ball=BallState(*ball), teammates={1:RobotState(1, Pose2D(ball[0]-.3, ball[1])),
                                             **(teammates or {})})
        player.rule_can_kick = True
        player.rule_shot_origin = ball
        return player

    def command(self, player):
        player.kick(0., 9.5)
        return [c for c in player._backend.calls if c[0]=='kick'][-1]

    def on_ray(self, player, ahead, lateral=0.):
        angle = safe_push_direction(player.context)
        ball = player.context.ball
        return Pose2D(ball.x+ahead*math.cos(angle)-lateral*math.sin(angle),
                      ball.y+ahead*math.sin(angle)+lateral*math.cos(angle))

    def test_clear_goal_kick_uses_9_5_on_final_safe_direction(self):
        player = self.player()
        command = self.command(player)
        self.assertEqual(command[2], RESTART_GOAL_KICK_POWER)
        self.assertAlmostEqual(command[1]+player.pose.theta, safe_push_direction(player.context))

    def test_near_and_distant_teammate_on_actual_ray_reduce_goal_kick(self):
        for ahead in (.2, 3., 9.):
            with self.subTest(ahead=ahead):
                player = self.player()
                player.context = replace(player.context, teammates={**player.context.teammates,
                    2:RobotState(2, self.on_ray(player, ahead))})
                self.assertEqual(self.command(player)[2], RESTART_GOAL_KICK_BLOCKED_POWER)

    def test_teammate_behind_ball_or_outside_corridor_does_not_block(self):
        for ahead, lateral in ((-1., 0.), (3., RESTART_TEAMMATE_LANE_HALF_WIDTH_M+.05)):
            with self.subTest(ahead=ahead, lateral=lateral):
                player = self.player()
                player.context = replace(player.context, teammates={**player.context.teammates,
                    2:RobotState(2, self.on_ray(player, ahead, lateral))})
                self.assertEqual(self.command(player)[2], RESTART_GOAL_KICK_POWER)

    def test_unknown_teammate_pose_keeps_conservative_power(self):
        player = self.player(teammates={2:RobotState(2, None)})
        self.assertEqual(self.command(player)[2], RESTART_GOAL_KICK_BLOCKED_POWER)

    def test_outside_field_extension_does_not_block_actual_route(self):
        player = self.player()
        player.context = replace(player.context, teammates={**player.context.teammates,
            2:RobotState(2, self.on_ray(player, 20.))})
        self.assertEqual(self.command(player)[2], RESTART_GOAL_KICK_POWER)

    def test_goal_kick_still_checks_team_route_after_ball_leaves_origin(self):
        player = self.player()
        player.rule_shot_origin = (-7., 0.)
        player.context = replace(player.context, teammates={**player.context.teammates,
            2:RobotState(2, Pose2D(-3., 0.))})
        self.assertEqual(self.command(player)[2], RESTART_GOAL_KICK_BLOCKED_POWER)

    def test_other_requested_restarts_get_individual_increased_powers(self):
        for kind, expected in ((SetPlay.NONE, KICK_POWER_OUR_KICKOFF),
                               (SetPlay.THROW_IN, RESTART_THROW_IN_POWER),
                               (SetPlay.CORNER_KICK, RESTART_CORNER_POWER)):
            with self.subTest(kind=kind):
                player = self.player(kind, ball=(0., 0.))
                player.context = replace(player.context, game=replace(player.context.game,
                    secondary_time=10 if kind==SetPlay.NONE else 0))
                self.assertEqual(self.command(player)[2], expected)

    def test_strength_does_not_remove_inward_throw_or_goal_direction_guard(self):
        for kind, ball in ((SetPlay.THROW_IN, (0., 4.45)),
                           (SetPlay.CORNER_KICK, (6.8, 4.3)),
                           (SetPlay.GOAL_KICK, (-6., 0.))):
            with self.subTest(kind=kind):
                player = self.player(kind, ball)
                player.context = replace(player.context, teammates={1:RobotState(1,
                    Pose2D(ball[0]-.2, ball[1]-.2))})
                command = self.command(player)
                direction = command[1]+player.pose.theta
                self.assertFalse(player.kick_can_score(direction))
                if kind==SetPlay.THROW_IN:
                    self.assertLess(math.sin(direction), 0.)

    def test_throw_in_half_selects_power_on_both_touchlines_and_at_midline(self):
        for x in (-3., -.01, 0., .01, 3.):
            for y in (-4.45, 4.45):
                with self.subTest(x=x, y=y):
                    player = self.player(SetPlay.THROW_IN, (x, y))
                    expected = RESTART_OUR_HALF_THROW_IN_POWER if x < 0. else RESTART_THROW_IN_POWER
                    command = self.command(player)
                    self.assertEqual(command[2], expected)
                    self.assertLess(math.sin(command[1]+player.pose.theta)*y, 0.)

    def test_own_half_throw_keeps_power_after_release_and_midline_crossing(self):
        store = SimpleNamespace()
        SoccerSimAgent.init_store(None, store)
        player = self.player(SetPlay.THROW_IN, (-.1, 4.45))
        SoccerSimAgent.play(player.context, [player], store)
        self.assertEqual(self.command(player)[2], 4.0)
        released = replace(player.context, now=.1, ball=BallState(.15, 4.45),
            game=replace(player.context.game, set_play=SetPlay.NONE, kicking_team=255))
        player.context = released
        SoccerSimAgent.play(released, [player], store)
        self.assertEqual(player.rule_restart_type, SetPlay.THROW_IN)
        self.assertEqual(self.command(player)[2], 4.0)

    def test_opponent_box_level_throw_reduces_power_on_both_sidelines(self):
        player = self.player(SetPlay.THROW_IN)
        line = player.context.field.length/2-player.context.field.penalty_area_length
        for y in (-4.45, 4.45):
            for x, power in ((line-.01, 1.5), (line, 1.3), (line+.01, 1.3), (-line, 4.0)):
                with self.subTest(x=x,y=y):
                    self.assertEqual(self.command(self.player(SetPlay.THROW_IN,(x,y)))[2],power)
        self.assertEqual(RESTART_OPP_BOX_THROW_IN_POWER,1.3)

    def test_box_level_throw_keeps_original_zone_after_ball_moves(self):
        player = self.player(SetPlay.THROW_IN,(5.5,4.45))
        player.rule_restart_type = SetPlay.THROW_IN
        player.context = replace(player.context,ball=BallState(4.75,4.45),
            teammates={1:RobotState(1,Pose2D(4.5,4.2))},
            game=replace(player.context.game,set_play=SetPlay.NONE,kicking_team=255))
        self.assertEqual(self.command(player)[2],1.3)

    def test_phase_release_preserves_kind_and_ready_clears_it(self):
        store = SimpleNamespace()
        SoccerSimAgent.init_store(None, store)
        player = self.player()
        SoccerSimAgent.play(player.context, [player], store)
        self.assertEqual(player.rule_restart_type, SetPlay.GOAL_KICK)
        released = replace(player.context, now=.1,
            game=replace(player.context.game, set_play=SetPlay.NONE, kicking_team=255))
        player.context = released
        SoccerSimAgent.play(released, [player], store)
        self.assertEqual(player.rule_restart_type, SetPlay.GOAL_KICK)
        player.rule_can_kick = True
        self.assertEqual(self.command(player)[2], RESTART_GOAL_KICK_POWER)
        ready = replace(released, now=.2, game=replace(released.game, state=GameState.READY))
        player.context = ready
        SoccerSimAgent.play(ready, [player], store)
        self.assertIsNone(store.shot_set_play)
        self.assertIsNone(player.rule_restart_type)

    def test_free_kick_and_normal_shot_remain_unchanged(self):
        player = self.player(SetPlay.DIRECT_FREE_KICK)
        self.assertEqual(self.command(player)[2], RESTART_PUSH_POWER)
        player.context = replace(player.context, game=replace(player.context.game,
            set_play=SetPlay.NONE, kicking_team=255), ball=BallState(-4., 0.))
        player.rule_shot_origin = None
        self.assertEqual(self.command(player)[2], 9.5)

    def test_stop_and_opponent_restart_never_receive_stronger_kick(self):
        for update in ({'state':GameState.SET}, {'stopped':True}, {'kicking_team':2}):
            with self.subTest(update=update):
                player = self.player()
                player.context = replace(player.context, game=replace(player.context.game, **update))
                player.kick(0., 9.5)
                self.assertFalse(any(c[0]=='kick' for c in player._backend.calls))


if __name__=='__main__':
    unittest.main()
