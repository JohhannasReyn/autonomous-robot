"""One sense-think-act cycle, independent of where frames come from or motors live."""

from dataclasses import dataclass

from autonomous_robot.config import CameraConfig, RobotConfig
from autonomous_robot.control.differential_drive import wheel_speeds
from autonomous_robot.interfaces import CameraSource, Drive, Frame, WheelSpeeds
from autonomous_robot.navigation.visual_seek import Action, decide
from autonomous_robot.perception.object_detection import Detection, detect_target


@dataclass(frozen=True)
class CycleResult:
    frame: Frame | None
    detection: Detection | None = None
    action: Action | None = None
    speeds: WheelSpeeds | None = None
    unfinished: str | None = None  # names the first exercise that still has to be written


class SeekLoop:
    def __init__(
        self, camera: CameraSource, drive: Drive, camera_config: CameraConfig, robot: RobotConfig
    ) -> None:
        self._camera = camera
        self._drive = drive
        self._target = camera_config.target
        self._robot = robot

    def step(self) -> CycleResult:
        frame = self._camera.read()
        detection = None
        try:
            if frame is not None:
                detection = detect_target(frame.image, self._target)
            action = decide(frame, detection, self._robot.navigation)
            speeds = wheel_speeds(action, self._robot.drive)
        except NotImplementedError as missing:
            self._drive.stop()
            return CycleResult(frame, detection, unfinished=str(missing))
        self._drive.set_speeds(speeds)
        return CycleResult(frame, detection, action, speeds)
