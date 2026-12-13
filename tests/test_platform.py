"""Parts of the project that are provided rather than written in a session."""

import re
from pathlib import Path

import cv2
import numpy as np
import pytest

from autonomous_robot.config import load_robot_config
from autonomous_robot.hardware.webots import WebotsCamera, WebotsDrive
from autonomous_robot.interfaces import WheelSpeeds
from autonomous_robot.perception.rgb_camera import VideoCamera
from autonomous_robot.perception.thermal_camera import ThermalFrame, colorize

PROTO = Path(__file__).parents[1] / "simulation" / "protos" / "Rover.proto"


class FakeDevice:
    velocity = None
    data = bytes([1, 2, 3, 255] * 6)

    def enable(self, period): ...
    def disable(self): ...
    def getImage(self):
        return self.data

    def getWidth(self):
        return 3

    def getHeight(self):
        return 2

    def setPosition(self, position): ...
    def setVelocity(self, velocity):
        self.velocity = velocity


class FakeRobot:
    def __init__(self):
        self.devices = {}

    def getDevice(self, name):
        return self.devices.setdefault(name, FakeDevice())

    def getTime(self):
        return 1.5


def test_webots_camera_drops_alpha_and_reports_loss():
    camera = WebotsCamera(FakeRobot(), "camera", 32)
    frame = camera.read()
    assert (frame.width, frame.height, frame.timestamp) == (3, 2, 1.5)
    assert frame.image[0, 0].tolist() == [1, 2, 3]
    camera.set_enabled(False)
    assert camera.read() is None


def test_webots_drive_limits_speed():
    robot, config = FakeRobot(), load_robot_config().drive
    WebotsDrive(robot, config).set_speeds(WheelSpeeds(99, -99))
    assert robot.devices[config.left_motor].velocity == config.max_speed
    assert robot.devices[config.right_motor].velocity == -config.max_speed


def test_config_matches_the_simulated_robot():
    proto, drive = PROTO.read_text(encoding="utf-8"), load_robot_config().drive
    motors = dict(re.findall(r'RotationalMotor \{ name "([^"]+)" maxVelocity (\S+)', proto))
    assert set(motors) == {drive.left_motor, drive.right_motor}
    assert all(float(limit) >= drive.max_speed for limit in motors.values())


def test_video_camera_returns_none_at_the_end(tmp_path):
    path = str(tmp_path / "clip.avi")
    writer = cv2.VideoWriter(path, cv2.VideoWriter.fourcc(*"MJPG"), 10, (64, 48))
    assert writer.isOpened()
    writer.write(np.zeros((48, 64, 3), np.uint8))
    writer.release()
    camera = VideoCamera(path)
    assert camera.read().width == 64
    assert camera.read() is None
    camera.close()


def test_colorize_uses_a_fixed_range_and_keeps_the_measurements():
    celsius = np.array([[0.0, 20.0, 40.0, 90.0]], np.float32)
    picture = colorize(ThermalFrame(celsius, 0.0), 20, 40)
    assert picture.shape == (1, 4, 3)
    assert picture[0, 0].tolist() == picture[0, 1].tolist()
    assert picture[0, 2].tolist() == picture[0, 3].tolist()
    assert celsius.tolist() == [[0.0, 20.0, 40.0, 90.0]]
    with pytest.raises(ValueError):
        colorize(ThermalFrame(celsius, 0.0), 40, 20)
