"""RGB and thermal fusion. Session 5 is built here."""

import cv2  # noqa: F401
import numpy as np

from autonomous_robot.interfaces import Frame

from .thermal_camera import ThermalFrame, colorize  # noqa: F401


def estimate_homography(thermal_points: np.ndarray, rgb_points: np.ndarray) -> np.ndarray:
    """Return the 3x3 matrix that moves thermal pixels onto RGB pixels.

    Both inputs are N x 2 arrays of matching (x, y) points. Needs at least four pairs, and must
    survive a few wrong ones.
    """
    raise NotImplementedError("Session 5, step 1: estimate_homography")


def reprojection_errors(
    thermal_points: np.ndarray, rgb_points: np.ndarray, homography: np.ndarray
) -> np.ndarray:
    """Return, for each pair, how many RGB pixels the moved thermal point misses by."""
    raise NotImplementedError("Session 5, step 2: reprojection_errors")


def align_thermal(thermal: ThermalFrame, rgb: Frame, homography: np.ndarray) -> ThermalFrame:
    """Resample the temperatures so each one lines up with an RGB pixel.

    RGB pixels that the thermal camera cannot see become NaN. The timestamp stays the same.
    """
    raise NotImplementedError("Session 5, step 3: align_thermal")


def blend(
    image: np.ndarray, aligned: ThermalFrame, low: float, high: float, opacity: float = 0.5
) -> np.ndarray:
    """Mix the colorized heat into a BGR image. Pixels with no temperature keep their RGB color."""
    raise NotImplementedError("Session 5, step 4: blend")
