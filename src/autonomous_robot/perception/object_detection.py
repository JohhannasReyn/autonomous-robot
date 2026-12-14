"""Find a colored object in a camera image. Session 1 is built here."""

from dataclasses import dataclass

import numpy as np
import cv2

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
        return self.x + self.width / 2, self.y + self.height / 2


def to_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert a BGR image to a single-channel grayscale image."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def to_hsv(image: np.ndarray) -> np.ndarray:
    """Convert a BGR image to HSV."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2HSV)


def color_mask(hsv: np.ndarray, ranges: tuple[HsvRange, ...]) -> np.ndarray:
    """Return a uint8 mask: 255 where a pixel falls inside any of the ranges, 0 elsewhere."""
    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for r in ranges:
        mask |= cv2.inRange(hsv, np.array(r.lower), np.array(r.upper))
    return mask


def find_largest_object(mask: np.ndarray, min_area_px: int) -> Detection | None:
    """Return the box around the largest white region, or None if it is under min_area_px."""
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    detection = Detection(*cv2.boundingRect(max(contours, key=cv2.contourArea)))
    return detection if detection.area >= min_area_px else None

    
def draw_detection(image: np.ndarray, detection: Detection) -> np.ndarray:
    """Return a copy of the image with the box and its center drawn on it."""
    drawn = image.copy()
    d = detection
    cv2.rectangle(drawn, (d.x, d.y), (d.x + d.width, d.y + d.height), (0, 255, 255), 2)
    cx, cy = d.center
    cv2.circle(drawn, (round(cx), round(cy)), 3, (0, 0, 255), -1)
    return drawn


def detect_target(image: np.ndarray, target: TargetConfig) -> Detection | None:
    """Run the whole color detection pipeline on one BGR image."""
    mask = color_mask(to_hsv(image), target.hsv_ranges)
    return find_largest_object(mask, target.min_area_px)