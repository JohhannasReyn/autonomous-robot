"""Turn RAW sensor data into a color picture. Session 3 is built here.

ISP stands for image signal processor: the steps between a sensor and a viewable image.
Until the last step, pixels are float32 values from 0.0 (black) to 1.0 (sensor full), and
doubling the light doubles the value.
"""

from dataclasses import dataclass

import cv2  # noqa: F401  (used in step 4)
import numpy as np


@dataclass(frozen=True)
class RawImage:
    """What the sensor recorded, plus what the camera knows about itself.

    `mosaic` is height x width uint16: one number per pixel, behind an RGGB color filter.
    `wb_gains` are the white balance multipliers for red, green and blue.
    """

    mosaic: np.ndarray
    black_level: int
    white_level: int
    wb_gains: tuple[float, float, float]


def subtract_black_level(raw: np.ndarray, black: int, white: int) -> np.ndarray:
    """Return float32 values where `black` became 0.0 and `white` became 1.0, clipped to 0..1."""
    raise NotImplementedError("Session 3, step 1: subtract_black_level")


def bayer_masks(shape: tuple[int, int]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return boolean masks (red, green, blue) marking which pixels sit behind each filter.

    The RGGB pattern repeats every two rows and two columns:

        R G
        G B
    """
    raise NotImplementedError("Session 3, step 2: bayer_masks")


def white_balance(mosaic: np.ndarray, gains: tuple[float, float, float]) -> np.ndarray:
    """Multiply each pixel by the gain for its own color, clipped to 0..1."""
    raise NotImplementedError("Session 3, step 3: white_balance")


def demosaic(mosaic: np.ndarray) -> np.ndarray:
    """Fill in the two missing colors at every pixel by averaging the nearest neighbors.

    Returns height x width x 3 float32 in BGR order, like every other image in this project.
    """
    raise NotImplementedError("Session 3, step 4: demosaic")


def encode_gamma(linear: np.ndarray, gamma: float = 2.2) -> np.ndarray:
    """Brighten the dark tones for display and return uint8 values from 0 to 255."""
    raise NotImplementedError("Session 3, step 5: encode_gamma")


def develop(raw: RawImage) -> np.ndarray:
    """Run the whole pipeline and return a BGR uint8 picture."""
    mosaic = subtract_black_level(raw.mosaic, raw.black_level, raw.white_level)
    return encode_gamma(demosaic(white_balance(mosaic, raw.wb_gains)))
