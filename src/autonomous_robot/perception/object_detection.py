"""Find a colored object in a camera image. Session 1 is built here."""

from dataclasses import dataclass

import numpy as np

from autonomous_robot.config import HsvRange, TargetConfig


@dataclass(frozen=True)
class Detection:
    """Bounding box in pixels. (x, y) is the top-left corner and y grows downward."""

    x: int
    y: int
    width: int
    height: int

    @property
    def area(self) -> int:
        return self.width * self.height

    @property
    def center(self) -> tuple[float, float]:
        """Center of the box as (x, y)."""
        raise NotImplementedError("Session 1, step 5: Detection.center")


def to_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert a BGR image to a single-channel grayscale image."""
    raise NotImplementedError("Session 1, step 1: to_grayscale")


def to_hsv(image: np.ndarray) -> np.ndarray:
    """Convert a BGR image to HSV."""
    raise NotImplementedError("Session 1, step 2: to_hsv")


def color_mask(hsv: np.ndarray, ranges: tuple[HsvRange, ...]) -> np.ndarray:
    """Return a uint8 mask: 255 where a pixel falls inside any of the ranges, 0 elsewhere."""
    raise NotImplementedError("Session 1, step 3: color_mask")


def find_largest_object(mask: np.ndarray, min_area_px: int) -> Detection | None:
    """Return the box around the largest white region, or None if it is under min_area_px."""
    raise NotImplementedError("Session 1, step 4: find_largest_object")


def draw_detection(image: np.ndarray, detection: Detection) -> np.ndarray:
    """Return a copy of the image with the box and its center drawn on it."""
    raise NotImplementedError("Session 1, step 6: draw_detection")


def detect_target(image: np.ndarray, target: TargetConfig) -> Detection | None:
    """Run the whole color detection pipeline on one BGR image."""
    mask = color_mask(to_hsv(image), target.hsv_ranges)
    return find_largest_object(mask, target.min_area_px)
