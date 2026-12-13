"""RGB and thermal fusion. Module 5 is built here."""

import numpy as np

from autonomous_robot.interfaces import Frame

from .thermal_camera import ThermalFrame


def align_thermal(thermal: ThermalFrame, rgb: Frame, homography: np.ndarray) -> ThermalFrame:
    """Resample the temperatures so each one lines up with an RGB pixel."""
    raise NotImplementedError("Module 5: align_thermal")
