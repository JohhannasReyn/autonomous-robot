"""The whole cycle, using a fake camera and fake motors."""

from autonomous_robot import seek_loop
from autonomous_robot.config import load_camera_config, load_robot_config
from autonomous_robot.interfaces import Frame, WheelSpeeds
from autonomous_robot.navigation.visual_seek import Action
from autonomous_robot.seek_loop import SeekLoop


class FakeCamera:
    def __init__(self, image):
        self.image = image

    def read(self):
        return None if self.image is None else Frame(self.image, 0.0)


class FakeDrive:
    def __init__(self):
        self.speeds = WheelSpeeds(9, 9)

    def set_speeds(self, speeds):
        self.speeds = speeds

    def stop(self):
        self.speeds = WheelSpeeds(0, 0)


def run_once(image):
    drive = FakeDrive()
    loop = SeekLoop(FakeCamera(image), drive, load_camera_config(), load_robot_config())
    result = loop.step()
    if result.unfinished:
        raise NotImplementedError(result.unfinished)
    return result, drive.speeds


def test_unwritten_exercise_stops_the_motors(make_image, monkeypatch):
    def unwritten(*_):
        raise NotImplementedError("some step")

    monkeypatch.setattr(seek_loop, "detect_target", unwritten)
    drive = FakeDrive()
    loop = SeekLoop(FakeCamera(make_image()), drive, load_camera_config(), load_robot_config())
    assert loop.step().unfinished == "some step"
    assert drive.speeds == WheelSpeeds(0, 0)


def test_lost_camera_stops_the_motors():
    result, speeds = run_once(None)
    assert result.action is Action.STOP
    assert speeds == WheelSpeeds(0, 0)


def test_target_on_the_right_turns_the_robot_right(make_image):
    result, speeds = run_once(make_image((260, 100, 40, 40, (30, 180, 20))))
    assert result.action is Action.TURN_RIGHT
    assert speeds.left > speeds.right
