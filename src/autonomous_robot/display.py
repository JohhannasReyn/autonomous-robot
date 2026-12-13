"""Operator display: live camera window and console telemetry."""

import cv2
import numpy as np

from autonomous_robot.perception.object_detection import Detection, draw_detection
from autonomous_robot.seek_loop import CycleResult


def annotate(image: np.ndarray, detection: Detection | None) -> np.ndarray:
    if detection is None:
        return image
    try:
        return draw_detection(image, detection)
    except NotImplementedError:
        return image


def show(window: str, image: np.ndarray) -> int:
    """Show an image and return the key pressed, or -1."""
    cv2.imshow(window, image)
    return cv2.waitKey(1)


def describe(time_s: float, result: CycleResult) -> str:
    """Format one line of telemetry."""
    prefix = f"[{time_s:7.2f}s]"
    if result.unfinished:
        camera = "no camera data" if result.frame is None else "camera ok"
        box = f" box={_box(result.detection)}" if result.detection else ""
        return f"{prefix} {camera}{box} | still to write: {result.unfinished}"
    if result.frame is None:
        seen = "no camera data"
    elif result.detection is None:
        seen = "no target"
    else:
        share = result.detection.area / (result.frame.width * result.frame.height)
        seen = f"target box={_box(result.detection)} fills {share:.1%}"
    wheels = f"L={result.speeds.left:+.1f} R={result.speeds.right:+.1f} rad/s"
    return f"{prefix} {result.action.value:<10} {wheels} | {seen}"


def _box(d: Detection) -> str:
    return f"({d.x},{d.y},{d.width}x{d.height})"
