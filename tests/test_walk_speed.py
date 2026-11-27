"""行走命令的速度利用率与转弯约束；不模拟步态、接触或物理稳定性。"""
import math
import random
import unittest

from src.framework.types import Pose2D
from src.param import (
    MAX_LINEAR, MAX_ANGULAR, WALK_SIDE_LIMIT_MPS, WALK_BACK_LIMIT_MPS,
    WALK_TURN_LIMIT_RADPS, WALK_TURN_SLOWDOWN, WALK_ACCEL_MPS2,
    WALK_YAW_ACCEL_RADPS2,
)
from src.utils.motion_control import WalkCommand


class WalkSpeedTests(unittest.TestCase):
    def step(self, command, frame, request, pose=Pose2D(), speed_limit=MAX_LINEAR):
        result = command.shape(pose, frame/30, 1/30, *request, speed_limit)
        command.record(pose, frame/30, *result)
        return result

    def assert_envelope(self, result, speed_limit=MAX_LINEAR):
        vx, vy, yaw = result
        utilization = max(
            math.hypot(vx/(MAX_LINEAR if vx >= 0 else WALK_BACK_LIMIT_MPS),
                       vy/WALK_SIDE_LIMIT_MPS),
            math.hypot(vx, vy)/speed_limit,
        )
        self.assertLessEqual(utilization*(1+WALK_TURN_SLOWDOWN*abs(yaw)), 1+1e-9)
        self.assertLessEqual(abs(yaw), MAX_ANGULAR+1e-9)
        if vx or vy:
            self.assertLessEqual(abs(yaw), WALK_TURN_LIMIT_RADPS+1e-9)

    def test_partial_speed_is_not_reduced_again_inside_turn_envelope(self):
        command = WalkCommand()
        for frame in range(90):
            result = self.step(command, frame, (1., 0., 1.2))
            self.assert_envelope(result)
        self.assertAlmostEqual(result[0], 1.)
        self.assertAlmostEqual(result[2], 1.2)

    def test_full_straight_sideways_and_backward_limits_are_unchanged(self):
        for request, expected in (((9., 0., 0.), (MAX_LINEAR, 0., 0.)),
                                  ((0., 9., 0.), (0., WALK_SIDE_LIMIT_MPS, 0.)),
                                  ((-9., 0., 0.), (-WALK_BACK_LIMIT_MPS, 0., 0.))):
            with self.subTest(request=request):
                command = WalkCommand()
                for frame in range(90):
                    result = self.step(command, frame, request)
                    self.assert_envelope(result)
                for actual, limit in zip(result, expected):
                    self.assertAlmostEqual(actual, limit)

    def test_fast_turn_brakes_before_yaw_without_a_velocity_jump(self):
        command = WalkCommand()
        for frame in range(60):
            before = self.step(command, frame, (MAX_LINEAR, 0., 0.))
        for frame in range(60, 120):
            result = self.step(command, frame, (MAX_LINEAR, 0., 1.2))
            self.assert_envelope(result)
            self.assertLessEqual(math.dist(before[:2], result[:2]), WALK_ACCEL_MPS2/30+1e-9)
            self.assertLessEqual(abs(result[2]-before[2]), WALK_YAW_ACCEL_RADPS2/30+1e-9)
            before = result
        self.assertAlmostEqual(result[0], MAX_LINEAR/(1+WALK_TURN_SLOWDOWN*1.2))
        self.assertAlmostEqual(result[2], 1.2)

    def test_turn_exit_does_not_accelerate_past_remaining_yaw_envelope(self):
        command = WalkCommand()
        for frame in range(90):
            self.step(command, frame, (MAX_LINEAR, 0., 1.2))
        for frame in range(90, 150):
            result = self.step(command, frame, (MAX_LINEAR, 0., 0.))
            self.assert_envelope(result)
        self.assertAlmostEqual(result[0], MAX_LINEAR)
        self.assertAlmostEqual(result[2], 0.)

    def test_contact_and_recovery_limits_also_keep_turn_margin(self):
        for limit in (.5, .6):
            with self.subTest(limit=limit):
                command = WalkCommand()
                for frame in range(90):
                    result = self.step(command, frame, (2., 1., 1.2), speed_limit=limit)
                    self.assert_envelope(result, limit)

    def test_rotating_body_and_direction_changes_respect_output_envelope(self):
        command = WalkCommand()
        randomizer = random.Random(27)
        for frame in range(600):
            pose = Pose2D(theta=frame*.02)
            request = tuple(randomizer.uniform(-3., 3.) for _ in range(3))
            result = self.step(command, frame, request, pose)
            self.assert_envelope(result)

    def test_explicit_stop_clears_speed_and_turn_memory_immediately(self):
        command = WalkCommand()
        for frame in range(60):
            self.step(command, frame, (2., 0., 1.2))
        self.assertEqual(command.shape(Pose2D(), 2., 1/30, 0., 0., 0.), (0., 0., 0.))
        self.assertEqual(command.world, (0., 0.))
        self.assertEqual(command.yaw, 0.)
        self.assertIsNone(command.at)

    def test_command_gap_does_not_restore_old_cruise_speed(self):
        command = WalkCommand()
        for frame in range(60):
            self.step(command, frame, (MAX_LINEAR, 0., 0.))
        result = command.shape(Pose2D(), 5., 1/30, MAX_LINEAR, 0., 0.)
        self.assertLessEqual(result[0], WALK_ACCEL_MPS2/30+1e-9)


if __name__ == '__main__':
    unittest.main()
