"""Typed access to the YAML files in config/."""

from dataclasses import dataclass
from pathlib import Path

import yaml

CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


@dataclass(frozen=True)
class HsvRange:
    lower: tuple[int, int, int]
    upper: tuple[int, int, int]


@dataclass(frozen=True)
class TargetConfig:
    name: str
    hsv_ranges: tuple[HsvRange, ...]
    min_area_px: int


@dataclass(frozen=True)
class CameraConfig:
    device: str
    target: TargetConfig


@dataclass(frozen=True)
class DriveConfig:
    left_motor: str
    right_motor: str
    max_speed: float
    forward_speed: float
    turn_speed: float
    search_speed: float


@dataclass(frozen=True)
class NavigationConfig:
    center_tolerance: float
    stop_area: float


@dataclass(frozen=True)
class RobotConfig:
    drive: DriveConfig
    navigation: NavigationConfig


def load_camera_config(path: Path = CONFIG_DIR / "camera.yaml") -> CameraConfig:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    target = data["target"]
    ranges = tuple(HsvRange(tuple(r["lower"]), tuple(r["upper"])) for r in target["hsv_ranges"])
    return CameraConfig(
        device=data["rgb"]["device"],
        target=TargetConfig(target["name"], ranges, target["min_area_px"]),
    )


def load_robot_config(path: Path = CONFIG_DIR / "robot.yaml") -> RobotConfig:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return RobotConfig(DriveConfig(**data["drive"]), NavigationConfig(**data["navigation"]))
