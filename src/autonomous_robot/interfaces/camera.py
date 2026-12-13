from dataclasses import dataclass
from typing import Protocol

import numpy as np


@dataclass(frozen=True)
class Frame:
    """One RGB camera image.

    `image` is height x width x 3, uint8, in OpenCV's BGR channel order.
    `timestamp` is in seconds. Fusion uses it later to pair RGB and thermal frames.
    """

    image: np.ndarray
    timestamp: float

    @property
    def width(self) -> int:
        return self.image.shape[1]

    @property
    def height(self) -> int:
        return self.image.shape[0]


class CameraSource(Protocol):
    def read(self) -> Frame | None:
        """Return the newest frame, or None when no camera data is available."""
        ...
