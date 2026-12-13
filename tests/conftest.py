import numpy as np
import pytest

from autonomous_robot.config import load_camera_config, load_robot_config


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    """Report an exercise that has not been written yet as skipped, not failed."""
    try:
        return (yield)
    except NotImplementedError as missing:
        pytest.skip(f"not written yet: {missing}")


@pytest.fixture
def target():
    return load_camera_config().target


@pytest.fixture
def robot():
    return load_robot_config()


@pytest.fixture
def make_image():
    """Build a 320x240 gray image with colored rectangles: (x, y, width, height, BGR)."""

    def build(*rectangles):
        image = np.full((240, 320, 3), 128, np.uint8)
        for x, y, w, h, bgr in rectangles:
            image[y : y + h, x : x + w] = bgr
        return image

    return build
