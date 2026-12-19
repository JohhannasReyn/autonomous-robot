"""Wheel speeds for a two-wheeled robot. Session 2 is built here."""

from autonomous_robot.config import DriveConfig
from autonomous_robot.interfaces import WheelSpeeds
from autonomous_robot.navigation.visual_seek import Action


def wheel_speeds(action: Action, config: DriveConfig) -> WheelSpeeds:
    """Return the wheel speeds that carry out an action.

    The robot turns in place when its wheels spin in opposite directions.
    """
    if action == Action.STOP:
        return WheelSpeeds(0.0, 0.0)
    if action == Action.SEARCH:
        return WheelSpeeds(config.search_speed, -config.search_speed)
    if action == Action.TURN_LEFT:
        return WheelSpeeds(-config.turn_speed, config.turn_speed)
    if action == Action.TURN_RIGHT:
        return WheelSpeeds(config.turn_speed, -config.turn_speed)
    if action == Action.FORWARD:
        return WheelSpeeds(config.forward_speed, config.forward_speed)
    raise NotImplementedError(f"Session 2, step 2: wheel_speeds({action})")
