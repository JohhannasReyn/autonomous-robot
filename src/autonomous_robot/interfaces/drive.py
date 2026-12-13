from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class WheelSpeeds:
    """Wheel angular velocities in rad/s. Positive rolls the robot forward."""

    left: float
    right: float


class Drive(Protocol):
    def set_speeds(self, speeds: WheelSpeeds) -> None: ...

    def stop(self) -> None: ...
