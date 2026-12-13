"""Webots versions of the camera and drive.

Takes an existing Webots Robot object, so importing this file does not require Webots.
"""

import numpy as np

from autonomous_robot.config import DriveConfig
from autonomous_robot.interfaces import Frame, WheelSpeeds


class WebotsCamera:
    def __init__(self, robot, device: str, period_ms: int) -> None:
        self._robot = robot
        self._camera = robot.getDevice(device)
        self._period_ms = period_ms
        self.enabled = False
        self.set_enabled(True)

    def set_enabled(self, enabled: bool) -> None:
        """Switch the camera on or off. Turning it off simulates a lost camera."""
        self.enabled = enabled
        if enabled:
            self._camera.enable(self._period_ms)
        else:
            self._camera.disable()

    def read(self) -> Frame | None:
        if not self.enabled:
            return None
        data = self._camera.getImage()
        if not data:
            return None
        bgra = np.frombuffer(data, np.uint8).reshape(
            (self._camera.getHeight(), self._camera.getWidth(), 4)
        )
        return Frame(bgra[:, :, :3].copy(), self._robot.getTime())


class WebotsDrive:
    def __init__(self, robot, config: DriveConfig) -> None:
        self._max_speed = config.max_speed
        self._left = robot.getDevice(config.left_motor)
        self._right = robot.getDevice(config.right_motor)
        for motor in (self._left, self._right):
            motor.setPosition(float("inf"))  # velocity control instead of position control
            motor.setVelocity(0.0)

    def set_speeds(self, speeds: WheelSpeeds) -> None:
        self._left.setVelocity(self._limit(speeds.left))
        self._right.setVelocity(self._limit(speeds.right))

    def stop(self) -> None:
        self.set_speeds(WheelSpeeds(0.0, 0.0))

    def _limit(self, speed: float) -> float:
        return max(-self._max_speed, min(self._max_speed, speed))
