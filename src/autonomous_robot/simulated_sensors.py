"""Made-up sensor data for Sessions 3 to 5, so no camera is needed. Provided, not an exercise.

Everything starts from the same picture of the arena. Because the picture is known, so is the
right answer, which is what lets the tests check the results.
"""

from pathlib import Path

import cv2
import numpy as np

from autonomous_robot.interfaces import Frame
from autonomous_robot.perception.rgb_isp import RawImage
from autonomous_robot.perception.thermal_camera import ThermalFrame

ARENA = Path(__file__).resolve().parents[2] / "docs" / "images" / "target_search.png"

THERMAL_SIZE = (160, 120)  # width, height
COLD_C, HOT_C = 15.0, 50.0  # temperatures of the two reference surfaces
MAX_COUNT = 2**14 - 1


def arena_photo() -> np.ndarray:
    """The 640 x 480 BGR scene that the simulated cameras look at."""
    return cv2.imread(str(ARENA))[:, 160:800].copy()


# --- RGB -----------------------------------------------------------------------------------


def photo_with_chart() -> np.ndarray:
    """The arena with a gray card and some very fine stripes, which are hard to demosaic."""
    photo = arena_photo()
    photo[340:440, 40:140] = 128
    photo[340:440, 150:250] = 40
    photo[340:440, 150:250:3] = 230
    return photo


def simulate_raw(seed: int = 0) -> RawImage:
    """Undo a camera's processing: photo -> linear light -> one color per pixel -> 12-bit."""
    rng = np.random.default_rng(seed)
    black, white, gains = 256, 4095, (2.0, 1.0, 1.6)
    blue, green, red = np.moveaxis((photo_with_chart() / 255.0) ** 2.2, -1, 0)

    light = green / gains[1]
    light[0::2, 0::2] = red[0::2, 0::2] / gains[0]
    light[1::2, 1::2] = blue[1::2, 1::2] / gains[2]

    electrons = rng.poisson(light * 10_000) / 10_000
    counts = black + electrons * (white - black) + rng.normal(0, 2, light.shape)
    mosaic = np.clip(np.round(counts), 0, white).astype(np.uint16)
    return RawImage(mosaic, black, white, gains)


# --- Thermal -------------------------------------------------------------------------------


def arena_celsius() -> np.ndarray:
    """A temperature for every pixel of `arena_photo`. The blue cube is the hot one."""
    photo = arena_photo()
    hsv = cv2.cvtColor(photo, cv2.COLOR_BGR2HSV)
    height, width = photo.shape[:2]
    celsius = np.tile(np.linspace(20.0, 22.0, width, dtype=np.float32), (height, 1))
    celsius[cv2.inRange(hsv, (110, 150, 60), (130, 255, 255)) > 0] = 45.0
    celsius[208:252, 285:345] = 27.0  # rover body
    cv2.ellipse(celsius, (320, 252), (12, 10), 0, 0, 360, 38.0, -1)  # wheel motors
    cv2.ellipse(celsius, (320, 208), (11, 5), 0, 0, 360, 38.0, -1)
    return celsius


class ThermalSensor:
    """An uncooled thermal sensor with the usual faults, at 40 counts per degree."""

    def __init__(self, seed: int = 0) -> None:
        self._rng = rng = np.random.default_rng(seed)
        width, height = THERMAL_SIZE
        shape = (height, width)
        self._gain = rng.normal(1.0, 0.03, shape)
        self._offset = rng.normal(0, 60, shape) + rng.normal(0, 80, (1, width))
        faults = rng.random(shape)
        self._dead = faults < 0.001
        self._stuck = (faults >= 0.001) & (faults < 0.002)
        self._gain[(faults >= 0.002) & (faults < 0.003)] *= 0.3
        self._drift = rng.normal(0, 25, shape) + rng.normal(0, 40, (1, width))
        self.faulty = faults < 0.003

    def capture(self, celsius: np.ndarray | float, warmed_up: bool = False) -> np.ndarray:
        """Return one raw uint16 frame. `warmed_up` adds the drift of a camera left running."""
        counts = self._gain * (6000 + 40 * np.asarray(celsius)) + self._offset
        if warmed_up:
            counts = counts + self._drift
        counts = counts + self._rng.normal(0, 2, counts.shape)
        counts[self._dead] = 0
        counts[self._stuck] = MAX_COUNT
        return np.clip(np.round(counts), 0, MAX_COUNT).astype(np.uint16)

    def reference(self, celsius: float, warmed_up: bool = False) -> np.ndarray:
        """Average 64 frames of a surface at one even temperature."""
        return np.mean([self.capture(celsius, warmed_up) for _ in range(64)], axis=0)


def thermal_scene() -> np.ndarray:
    """The arena's temperatures at the resolution of the thermal sensor."""
    return cv2.resize(arena_celsius(), THERMAL_SIZE, interpolation=cv2.INTER_AREA)


# --- Both cameras --------------------------------------------------------------------------


def true_homography(distance_m: float = 2.0) -> np.ndarray:
    """The exact thermal-to-RGB matrix for a flat scene at this distance.

    The thermal camera sits 5 cm to the right of the RGB camera and is mounted slightly crooked.
    """
    rgb = np.array([[600, 0, 320], [0, 600, 240], [0, 0, 1.0]])
    thermal = np.array([[155, 0, 80], [0, 155, 60], [0, 0, 1.0]])
    rotation, _ = cv2.Rodrigues(np.radians([0.5, -1.0, 1.5]))
    shift = np.outer([-0.05, 0, 0], [0, 0, 1 / distance_m])
    rgb_to_thermal = thermal @ (rotation + shift) @ np.linalg.inv(rgb)
    return np.linalg.inv(rgb_to_thermal / rgb_to_thermal[2, 2])


def camera_pair(distance_m: float = 2.0) -> tuple[Frame, ThermalFrame]:
    """One RGB frame and one already cleaned-up thermal frame of the same flat scene."""
    blurred = cv2.GaussianBlur(arena_celsius(), (0, 0), 2)  # avoids jagged edges when shrinking
    to_thermal = np.linalg.inv(true_homography(distance_m))
    celsius = cv2.warpPerspective(
        blurred, to_thermal, THERMAL_SIZE, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
    )
    return Frame(arena_photo(), 0.0), ThermalFrame(celsius, 0.0)


def calibration_points(seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Matching (thermal, rgb) points from a board of 12 heated dots, 2 m away.

    The measurements are slightly noisy, and the pair at index 5 is simply wrong.
    """
    rng = np.random.default_rng(seed)
    x, y = np.meshgrid([80, 240, 400, 560], [80, 240, 400])
    rgb = np.column_stack([x.ravel(), y.ravel()]).astype(np.float64)
    to_thermal = np.linalg.inv(true_homography())
    thermal = cv2.perspectiveTransform(rgb.reshape(-1, 1, 2), to_thermal).reshape(-1, 2)
    thermal += rng.normal(0, 0.1, thermal.shape)
    thermal[5] += (12, -9)
    return thermal, rgb
