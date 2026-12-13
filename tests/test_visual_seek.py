"""Session 2."""

import pytest

from autonomous_robot.control.differential_drive import wheel_speeds
from autonomous_robot.interfaces import Frame
from autonomous_robot.navigation.visual_seek import Action, decide, horizontal_offset
from autonomous_robot.perception.object_detection import Detection


@pytest.mark.parametrize(("x", "offset"), [(0, -0.875), (140, 0.0), (280, 0.875)])
def test_offset_is_signed_and_normalized(x, offset):
    assert horizontal_offset(Detection(x, 100, 40, 40), 320) == pytest.approx(offset)


@pytest.mark.parametrize(
    ("detection", "expected"),
    [
        (None, Action.SEARCH),
        (Detection(20, 100, 40, 40), Action.TURN_LEFT),
        (Detection(260, 100, 40, 40), Action.TURN_RIGHT),
        (Detection(140, 100, 40, 40), Action.FORWARD),
        (Detection(100, 60, 120, 120), Action.STOP),
        (Detection(0, 60, 120, 120), Action.STOP),
    ],
)
def test_decision_table(make_image, robot, detection, expected):
    assert decide(Frame(make_image(), 0.0), detection, robot.navigation) is expected


def test_no_camera_data_means_stop(robot):
    assert decide(None, None, robot.navigation) is Action.STOP


def test_wheel_speeds(robot):
    speeds = {action: wheel_speeds(action, robot.drive) for action in Action}
    assert (speeds[Action.STOP].left, speeds[Action.STOP].right) == (0, 0)
    assert speeds[Action.FORWARD].left == speeds[Action.FORWARD].right > 0
    assert speeds[Action.TURN_LEFT].left < 0 < speeds[Action.TURN_LEFT].right
    assert speeds[Action.TURN_RIGHT].right < 0 < speeds[Action.TURN_RIGHT].left
    assert speeds[Action.SEARCH].left == -speeds[Action.SEARCH].right != 0
