"""Session 3."""

import numpy as np
import pytest

from autonomous_robot import simulated_sensors as sim
from autonomous_robot.perception.object_detection import detect_target
from autonomous_robot.perception.rgb_isp import (
    bayer_masks,
    demosaic,
    develop,
    encode_gamma,
    subtract_black_level,
    white_balance,
)


def test_black_level_becomes_zero_and_white_becomes_one():
    raw = np.array([[256, 4095]], np.uint16)
    result = subtract_black_level(raw, 256, 4095)
    assert result.dtype == np.float32
    assert result.tolist() == [[0.0, 1.0]]


def test_pixels_below_black_do_not_wrap_around():
    raw = np.array([[250, 0]], np.uint16)
    assert subtract_black_level(raw, 256, 4095).tolist() == [[0.0, 0.0]]


def test_bayer_masks_follow_the_rggb_pattern():
    red, green, blue = bayer_masks((4, 4))
    letters = np.select([red, green, blue], ["R", "G", "B"], "?")
    assert ["".join(row) for row in letters] == ["RGRG", "GBGB", "RGRG", "GBGB"]
    assert (red.astype(int) + green + blue == 1).all()


def test_white_balance_uses_the_gain_of_each_filter_and_clips():
    mosaic = np.full((2, 2), 0.25, np.float32)
    before = mosaic.copy()
    assert white_balance(mosaic, (2.0, 1.0, 1.5)).tolist() == [[0.5, 0.25], [0.25, 0.375]]
    assert np.array_equal(mosaic, before), "the input was changed"
    assert white_balance(mosaic, (8.0, 1.0, 1.0)).max() == 1.0


def test_demosaic_keeps_a_flat_color_flat():
    red, green, blue = bayer_masks((6, 8))
    mosaic = (0.8 * red + 0.5 * green + 0.2 * blue).astype(np.float32)
    picture = demosaic(mosaic)
    assert picture.shape == (6, 8, 3)
    assert picture == pytest.approx(np.full((6, 8, 3), (0.2, 0.5, 0.8)), abs=1e-5)


def test_demosaic_keeps_measured_values_and_averages_the_rest():
    mosaic = np.random.default_rng(0).random((8, 8), np.float32)
    picture = demosaic(mosaic)
    blue, green, red = 0, 1, 2
    assert picture[2, 2, red] == pytest.approx(mosaic[2, 2])
    assert picture[2, 3, green] == pytest.approx(mosaic[2, 3])
    assert picture[3, 3, blue] == pytest.approx(mosaic[3, 3])
    cross = (mosaic[1, 2] + mosaic[3, 2] + mosaic[2, 1] + mosaic[2, 3]) / 4
    corners = (mosaic[1, 1] + mosaic[1, 3] + mosaic[3, 1] + mosaic[3, 3]) / 4
    assert picture[2, 2, green] == pytest.approx(cross)
    assert picture[2, 2, blue] == pytest.approx(corners)


def test_gamma_keeps_the_ends_and_brightens_the_middle():
    result = encode_gamma(np.array([0.0, 0.18, 1.0], np.float32))
    assert result.dtype == np.uint8
    assert result.tolist() == [0, 117, 255]


def test_the_detector_works_on_the_developed_picture(target):
    raw = sim.simulate_raw()
    picture = develop(raw)
    assert np.abs(picture.astype(float) - sim.photo_with_chart()).mean() < 4
    x, y = detect_target(picture, target).center
    assert (x, y) == (pytest.approx(75, abs=4), pytest.approx(58, abs=4))
