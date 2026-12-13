"""Wheel speeds for a two-wheeled robot. Session 2 is built here."""

from autonomous_robot.config import DriveConfig
from autonomous_robot.interfaces import WheelSpeeds
from autonomous_robot.navigation.visual_seek import Action


def wheel_speeds(action: Action, config: DriveConfig) -> WheelSpeeds:
    """Return the wheel speeds that carry out an action.

    The robot turns in place when its wheels spin in opposite directions.
    """
    raise NotImplementedError("Session 2, step 3: wheel_speeds")
