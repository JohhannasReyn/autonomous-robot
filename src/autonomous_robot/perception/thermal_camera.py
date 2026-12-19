"""Thermal frames. Sessions 4 and 5 build on this file.

The measured temperatures are the data; a colorized picture is only a view of them.
Detection and fusion read `celsius`. `colorize` is for people looking at a screen.
"""

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class ThermalFrame:
    """`celsius` is a height x width float32 array of temperatures."""

    celsius: np.ndarray
    timestamp: float


def colorize(frame: ThermalFrame, low: float, high: float) -> np.ndarray:
    """Return a BGR picture with `low`..`high` degrees Celsius spread over the color map.

    The range is fixed by the caller so that a color always means the same temperature
    from one frame to the next.
    """
    if high <= low:
        raise ValueError("high must be greater than low")
    scaled = np.clip((frame.celsius - low) / (high - low), 0.0, 1.0)
    return cv2.applyColorMap((scaled * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
