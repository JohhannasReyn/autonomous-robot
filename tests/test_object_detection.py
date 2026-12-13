"""Session 1."""

import numpy as np

from autonomous_robot.config import HsvRange
from autonomous_robot.perception.object_detection import (
    Detection,
    color_mask,
    detect_target,
    draw_detection,
    find_largest_object,
    to_grayscale,
    to_hsv,
)

GREEN = (30, 180, 20)
RED = (20, 20, 200)
BLUE = (200, 40, 20)


def test_grayscale_has_one_channel_and_weights_green_above_blue():
    image = np.array([[[255, 0, 0], [0, 255, 0]]], np.uint8)
    gray = to_grayscale(image)
    assert gray.shape == (1, 2)
    assert gray[0, 1] > gray[0, 0]


def test_hsv_hue_of_pure_colors():
    image = np.array([[[0, 0, 255], [0, 255, 0], [255, 0, 0]]], np.uint8)
    assert to_hsv(image)[0, :, 0].tolist() == [0, 60, 120]


def test_mask_combines_every_range():
    hsv = np.array([[[5, 200, 200], [60, 200, 200], [175, 200, 200]]], np.uint8)
    red = (HsvRange((0, 80, 40), (10, 255, 255)), HsvRange((170, 80, 40), (179, 255, 255)))
    assert color_mask(hsv, red).tolist() == [[255, 0, 255]]


def test_largest_region_wins():
    mask = np.zeros((240, 320), np.uint8)
    mask[10:20, 10:20] = 255
    mask[100:140, 200:260] = 255
    assert find_largest_object(mask, 50) == Detection(200, 100, 60, 40)


def test_small_and_empty_regions_are_ignored():
    mask = np.zeros((240, 320), np.uint8)
    assert find_largest_object(mask, 50) is None
    mask[10:13, 10:13] = 255
    assert find_largest_object(mask, 50) is None


def test_center():
    assert Detection(200, 100, 60, 40).center == (230, 120)


def test_drawing_leaves_the_original_untouched(make_image):
    image = make_image()
    before = image.copy()
    drawn = draw_detection(image, Detection(50, 60, 40, 30))
    assert np.array_equal(image, before)
    assert not np.array_equal(drawn, before)


def test_only_the_target_color_is_detected(make_image, target):
    image = make_image((20, 90, 80, 80, RED), (120, 90, 80, 80, BLUE), (240, 100, 40, 30, GREEN))
    assert detect_target(image, target) == Detection(240, 100, 40, 30)
    assert detect_target(make_image((20, 90, 80, 80, RED)), target) is None
