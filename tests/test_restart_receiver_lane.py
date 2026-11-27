"""按后端实际开球方向验证接应让路；只用假后端，不启动平台。"""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

from test_compliance import Backend, SoccerSimAgent, context
from src.framework.types import BallState, Pose2D, RobotState, SetPlay
from src.param import (KICKOFF_PASS_ANGLE_RAD, RESTART_TEAMMATE_LANE_HALF_WIDTH_M,
                       RESTART_RECEIVER_YIELD_STEP_M)
from src.player import Player
from src.utils.rules import bounds, safe_push_direction, segment_clear


class RestartReceiverLane(unittest.TestCase):
    def scene(self,kind,ball):
        ctx=replace(context(set_play=kind,kicking_team=1,
                            secondary_time=10 if kind==SetPlay.NONE else 0),ball=BallState(*ball))
        heading=safe_push_direction(ctx,KICKOFF_PASS_ANGLE_RAD if kind==SetPlay.NONE else None)
        receiver=(ball[0]+1.6*math.cos(heading),ball[1]+1.6*math.sin(heading))
        if kind==SetPlay.NONE:receiver=(-.1,.4)
        ctx=replace(ctx,teammates={1:RobotState(1,Pose2D(-6.5,0.)),
            2:RobotState(2,Pose2D(ball[0]-.25,ball[1]-.2* (1 if ball[1]>=0 else -1),heading)),
            3:RobotState(3,Pose2D(*receiver))})
        players=[Player(i,SimpleNamespace(team_id=1),Backend()) for i in (1,2,3)]
        store=SimpleNamespace();SoccerSimAgent.init_store(None,store)
        for p in players:p.context=ctx
        with patch.object(players[2],'move_to_position') as move:
            SoccerSimAgent.play(ctx,players,store)
        self.assertEqual(store.kickoff_taker,2)
        target=move.call_args.args[0]
        command=[c for c in players[1]._backend.calls if c[0]=='kick'][-1]
        direction=command[1]+players[1].pose.theta
        return ctx,players,store,target,direction

    def test_receiver_leaves_actual_restart_ray_on_both_touchlines(self):
        cases=[(SetPlay.NONE,(0.,0.)),(SetPlay.GOAL_KICK,(-6.,0.)),
               (SetPlay.DIRECT_FREE_KICK,(-2.,1.))]
        cases += [(SetPlay.THROW_IN,(x,y)) for x in (-3.,3.,5.5) for y in (-4.45,4.45)]
        for kind,ball in cases:
            with self.subTest(kind=kind,ball=ball):
                ctx,players,_,target,a=self.scene(kind,ball)
                lo,hi,bottom,top=bounds(ctx,players[2].rule_own_half)
                self.assertTrue(lo<=target[0]<=hi and bottom<=target[1]<=top)
                along=(target[0]-ball[0])*math.cos(a)+(target[1]-ball[1])*math.sin(a)
                lateral=abs(-(target[0]-ball[0])*math.sin(a)+(target[1]-ball[1])*math.cos(a))
                if along>0:self.assertGreater(lateral,RESTART_TEAMMATE_LANE_HALF_WIDTH_M)
                self.assertFalse(players[2].rule_can_kick)
                self.assertEqual(sum(p.is_kicking for p in players),1)

    def test_blocking_receiver_yields_locally_instead_of_walking_along_ray(self):
        ctx,players,_,target,a=self.scene(SetPlay.THROW_IN,(-3.,4.45))
        p=players[2].pose
        self.assertLessEqual(math.dist((p.x,p.y),target),RESTART_RECEIVER_YIELD_STEP_M+.001)
        self.assertGreater(abs(-(target[0]-p.x)*math.sin(a)+(target[1]-p.y)*math.cos(a)),.75)

    def test_goal_kick_gets_full_power_after_receiver_has_yielded(self):
        ctx,players,store,target,_=self.scene(SetPlay.GOAL_KICK,(-6.,0.))
        moved=replace(ctx,now=.1,teammates={**ctx.teammates,3:RobotState(3,Pose2D(*target))})
        for p in players:p.context=moved;p._backend.calls.clear()
        SoccerSimAgent.play(moved,players,store)
        self.assertEqual([c for c in players[1]._backend.calls if c[0]=='kick'][-1][2],9.5)

    def test_receiver_navigation_contains_constraint_against_recrossing_outlet(self):
        ctx,players,_,_,a=self.scene(SetPlay.THROW_IN,(-3.,4.45))
        ball=ctx.ball
        center=(ball.x+2.*math.cos(a),ball.y+2.*math.sin(a))
        start=(center[0]-1.5*math.sin(a),center[1]+1.5*math.cos(a))
        end=(center[0]+1.5*math.sin(a),center[1]-1.5*math.cos(a))
        self.assertFalse(segment_clear(start,end,players[2].rule_discs))


if __name__=='__main__':unittest.main()
