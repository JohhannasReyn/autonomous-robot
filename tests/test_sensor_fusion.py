"""Session 5."""

import cv2
import numpy as np
import pytest

from autonomous_robot import simulated_sensors as sim
from autonomous_robot.interfaces import Frame
from autonomous_robot.perception.sensor_fusion import (
    align_thermal,
    blend,
    estimate_homography,
    reprojection_errors,
)
from autonomous_robot.perception.thermal_camera import ThermalFrame, colorize

SHIFT_AND_DOUBLE = np.array([[2.0, 0, 10], [0, 2, 20], [0, 0, 1]])


def test_homography_from_perfect_points():
    thermal = np.array([[0, 0], [50, 0], [50, 40], [0, 40]], np.float64)
    found = estimate_homography(thermal, thermal * 2 + (10, 20))
    assert found == pytest.approx(SHIFT_AND_DOUBLE, abs=1e-6)


def test_homography_needs_four_pairs():
    points = np.array([[0, 0], [50, 0], [50, 40]], np.float64)
    with pytest.raises(ValueError):
        estimate_homography(points, points)


def test_reprojection_error_is_the_distance_in_rgb_pixels():
    thermal = np.array([[5, 5], [5, 5]], np.float64)
    rgb = np.array([[20, 30], [23, 34]], np.float64)
    assert reprojection_errors(thermal, rgb, SHIFT_AND_DOUBLE) == pytest.approx([0, 5])


def test_one_wrong_pair_does_not_spoil_the_calibration():
    thermal, rgb = sim.calibration_points()
    errors = reprojection_errors(thermal, rgb, estimate_homography(thermal, rgb))
    assert np.argmax(errors) == 5 and errors[5] > 30
    assert np.delete(errors, 5).max() < 2


def test_alignment_moves_heat_and_marks_what_was_not_seen():
    celsius = np.full((40, 50), 20, np.float32)
    celsius[8:13, 18:23] = 80
    rgb = Frame(np.zeros((120, 160, 3), np.uint8), 1.0)
    aligned = align_thermal(ThermalFrame(celsius, 7.5), rgb, SHIFT_AND_DOUBLE)
    assert aligned.celsius.shape == (120, 160)
    assert aligned.timestamp == 7.5
    assert aligned.celsius[40, 50] == pytest.approx(80)  # (20, 10) moved to (50, 40)
    assert aligned.celsius[80, 100] == pytest.approx(20)
    assert np.isnan(aligned.celsius[0, 0])


def test_heat_lands_on_the_blue_cube():
    rgb, thermal = sim.camera_pair()
    aligned = align_thermal(thermal, rgb, estimate_homography(*sim.calibration_points()))
    hot = (np.nan_to_num(aligned.celsius) > 40).astype(np.uint8)
    blue = (sim.arena_celsius() == 45).astype(np.uint8)
    assert (hot & blue).sum() / (hot | blue).sum() > 0.75
    stretched = cv2.resize(thermal.celsius, (rgb.width, rgb.height)) > 40
    assert (stretched & blue).sum() / (stretched | blue).sum() < 0.6


def test_blend_mixes_and_keeps_rgb_where_there_is_no_heat_data():
    image = np.full((1, 2, 3), 100, np.uint8)
    frame = ThermalFrame(np.array([[40, np.nan]], np.float32), 0.0)
    hot = colorize(ThermalFrame(np.array([[40]], np.float32), 0.0), 20, 40)[0, 0]
    result = blend(image, frame, 20, 40, opacity=0.5)
    assert result.dtype == np.uint8
    assert result[0, 0] == pytest.approx(0.5 * hot + 50, abs=1)
    assert result[0, 1].tolist() == [100, 100, 100]
