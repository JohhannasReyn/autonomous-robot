"""Session 4."""

import numpy as np
import pytest

from autonomous_robot import simulated_sensors as sim
from autonomous_robot.perception.thermal_isp import (
    apply_nuc,
    counts_to_celsius,
    find_bad_pixels,
    normalize,
    nuc_coefficients,
    repair_bad_pixels,
)


@pytest.fixture
def sensor():
    return sim.ThermalSensor()


def test_nuc_of_three_pixels_by_hand():
    cold = np.array([[100.0, 110.0, 90.0]])
    hot = np.array([[200.0, 190.0, 215.0]])
    gain, offset = nuc_coefficients(cold, hot)
    assert gain == pytest.approx(np.array([[1.0, 1.25, 0.8]]))
    assert offset == pytest.approx(np.array([[0.0, -37.5, 28.0]]))


def test_pixel_that_does_not_respond_has_no_gain():
    cold = np.array([[100.0, 100.0, 0.0, 100.0]])
    hot = np.array([[200.0, 200.0, 0.0, 200.0]])
    gain, _ = nuc_coefficients(cold, hot)
    assert np.isnan(gain).tolist() == [[False, False, True, False]]


def test_nuc_flattens_a_uniform_surface(sensor):
    gain, offset = nuc_coefficients(sensor.reference(15), sensor.reference(50))
    raw = sensor.capture(30.0)
    corrected = apply_nuc(raw, gain, offset)
    assert corrected.dtype == np.float32
    good = ~sensor.faulty
    assert raw[good].std() > 150
    assert corrected[good].std() < 5


def test_bad_pixels_are_the_dead_and_the_weak():
    gain = np.array([[1.0, 1.1, np.nan, 3.3, 0.5]])
    assert find_bad_pixels(gain, 0.3).tolist() == [[False, False, True, True, True]]


def test_every_faulty_pixel_is_found(sensor):
    gain, _ = nuc_coefficients(sensor.reference(15), sensor.reference(50))
    assert np.array_equal(find_bad_pixels(gain), sensor.faulty)


def test_repair_uses_only_good_neighbors():
    image = np.full((5, 5), 10.0, np.float32)
    image[2, 2], image[2, 3], image[0, 0] = 9999, np.nan, 0
    bad = np.zeros((5, 5), bool)
    bad[2, 2] = bad[2, 3] = bad[0, 0] = True
    before = image.copy()
    assert (repair_bad_pixels(image, bad) == 10).all()
    assert np.array_equal(image, before, equal_nan=True), "the input was changed"


def test_normalize_ignores_a_few_extreme_pixels():
    image = np.tile(np.linspace(100, 200, 100, dtype=np.float32), (100, 1))
    image[0, 0] = 16383
    result = normalize(image, 1, 99)
    assert result.dtype == np.uint8
    assert (result.min(), result.max()) == (0, 255)
    assert result[50, 50] == pytest.approx(128, abs=3)


def test_normalize_handles_an_even_image():
    assert normalize(np.full((4, 4), 7.0, np.float32)).tolist() == [[0] * 4] * 4


def test_cleaned_frame_gives_the_right_temperatures(sensor):
    cold, hot = sensor.reference(sim.COLD_C), sensor.reference(sim.HOT_C)
    gain, offset = nuc_coefficients(cold, hot)
    corrected = apply_nuc(sensor.capture(sim.thermal_scene()), gain, offset)
    repaired = repair_bad_pixels(corrected, find_bad_pixels(gain))
    celsius = counts_to_celsius(repaired, cold, hot, sim.COLD_C, sim.HOT_C)
    good = ~sensor.faulty
    assert celsius[good] == pytest.approx(sim.thermal_scene()[good], abs=0.5)
    assert celsius.max() == pytest.approx(45, abs=0.5)
