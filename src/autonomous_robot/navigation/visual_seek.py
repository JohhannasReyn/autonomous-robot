"""Choose an action from what the camera sees. Session 2 is built here."""

from enum import Enum

from autonomous_robot.config import NavigationConfig
from autonomous_robot.interfaces import Frame
from autonomous_robot.perception.object_detection import Detection


class Action(Enum):
    STOP = "stop"
    SEARCH = "search"
    TURN_LEFT = "turn left"
    TURN_RIGHT = "turn right"
    FORWARD = "forward"


def horizontal_offset(detection: Detection, frame_width: int) -> float:
    """Return how far the object is from the middle: -1 left edge, 0 center, +1 right edge."""
    raise NotImplementedError("Session 2, step 1: horizontal_offset")


def decide(frame: Frame | None, detection: Detection | None, config: NavigationConfig) -> Action:
    """Pick the next action.

    | Observation                         | Action               |
    |-------------------------------------|----------------------|
    | Camera data unavailable             | STOP                 |
    | No object detected                  | SEARCH               |
    | Object fills enough of the frame    | STOP                 |
    | Object left / right of center       | TURN_LEFT/TURN_RIGHT |
    | Object centered                     | FORWARD              |
    """
    raise NotImplementedError("Session 2, step 2: decide")
