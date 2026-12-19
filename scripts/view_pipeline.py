"""Show every stage of an image pipeline, up to the first one that is not written yet.

Examples:
    python scripts/view_pipeline.py rgb                  # Session 3
    python scripts/view_pipeline.py rgb --raw photo.dng  # Session 3, on a real RAW photo
    python scripts/view_pipeline.py thermal              # Session 4
    python scripts/view_pipeline.py fusion               # Session 5
Add --save picture.png to write a file instead of opening a window.
"""

import argparse
from collections.abc import Iterator

import cv2
import matplotlib.pyplot as plt
import numpy as np

from autonomous_robot import simulated_sensors as sim
from autonomous_robot.config import load_camera_config
from autonomous_robot.display import annotate
from autonomous_robot.perception import rgb_isp, sensor_fusion, thermal_isp
from autonomous_robot.perception.object_detection import detect_target
from autonomous_robot.perception.thermal_camera import ThermalFrame, colorize

Stage = tuple[str, np.ndarray]


def to_uint8(image: np.ndarray) -> np.ndarray:
    return (np.clip(image, 0, 1) * 255).astype(np.uint8)


def zoom_in_color(mosaic: np.ndarray) -> np.ndarray:
    """Enlarge a small square and show each pixel in the color of its filter."""
    red, green, blue = rgb_isp.bayer_masks(mosaic.shape)
    color = np.dstack([mosaic * blue, mosaic * green, mosaic * red])
    top, left = (
        2 * (int(size * share) // 2) for size, share in zip(mosaic.shape, (0.79, 0.19), strict=True)
    )
    return to_uint8(color[top : top + 16, left : left + 16] * 2)


def rgb_stages(raw: rgb_isp.RawImage) -> Iterator[Stage]:
    yield "RAW from the sensor", to_uint8(raw.mosaic / raw.white_level)
    mosaic = rgb_isp.subtract_black_level(raw.mosaic, raw.black_level, raw.white_level)
    yield "1. Black level subtracted", to_uint8(mosaic)
    yield "2. Color filters (16 x 16 pixels)", zoom_in_color(mosaic)
    balanced = rgb_isp.white_balance(mosaic, raw.wb_gains)
    yield "3. White balanced (same pixels)", zoom_in_color(balanced)
    linear = rgb_isp.demosaic(balanced)
    yield "4. Demosaiced, still linear", to_uint8(linear)
    picture = rgb_isp.encode_gamma(linear)
    detection = detect_target(picture, load_camera_config().target)
    yield "5. Gamma, and the Session 1 detector", annotate(picture, detection)


def thermal_stages() -> Iterator[Stage]:
    sensor = sim.ThermalSensor()
    cold, hot = sensor.reference(sim.COLD_C), sensor.reference(sim.HOT_C)
    raw = sensor.capture(sim.thermal_scene())
    # Fixed limits, so that the raw frame is not hidden by its own bad pixels.
    yield "Raw counts", to_uint8((raw - 6000.0) / 2400)
    gain, offset = thermal_isp.nuc_coefficients(cold, hot)
    yield "1. Gain of each pixel", to_uint8((np.nan_to_num(gain, nan=2.0) - 0.8) / 0.4)
    corrected = thermal_isp.apply_nuc(raw, gain, offset)
    yield "2. Corrected (bad pixels remain)", to_uint8((np.nan_to_num(corrected) - 6700) / 1200)
    bad = thermal_isp.find_bad_pixels(gain)
    yield f"3. Bad pixel map ({bad.sum()} pixels)", to_uint8(bad.astype(float))
    repaired = thermal_isp.repair_bad_pixels(corrected, bad)
    yield "4. Repaired", to_uint8((repaired - 6700) / 1200)
    yield "5. Normalized", thermal_isp.normalize(repaired)
    celsius = thermal_isp.counts_to_celsius(repaired, cold, hot, sim.COLD_C, sim.HOT_C)
    title = f"In degrees: {celsius.min():.1f} to {celsius.max():.1f} C"
    yield title, colorize(ThermalFrame(celsius, 0.0), 18, 46)


def fusion_stages() -> Iterator[Stage]:
    rgb, thermal = sim.camera_pair()
    yield "RGB camera", rgb.image
    heat = colorize(thermal, 18, 46)
    yield "Thermal camera (160 x 120)", heat
    stretched = cv2.resize(heat, (rgb.width, rgb.height))
    yield "Only stretched: misaligned", cv2.addWeighted(rgb.image, 0.5, stretched, 0.5, 0)

    thermal_points, rgb_points = sim.calibration_points()
    homography = sensor_fusion.estimate_homography(thermal_points, rgb_points)
    errors = sensor_fusion.reprojection_errors(thermal_points, rgb_points, homography)
    picture = rgb.image.copy()
    for (x, y), error in zip(rgb_points, errors, strict=True):
        color = (0, 160, 0) if error < 3 else (0, 0, 255)
        cv2.circle(picture, (round(x), round(y)), 8, color, -1)
        place = (round(x) - 30, round(y) + 32)
        cv2.putText(picture, f"{error:.1f}", place, cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    yield "1-2. Calibration error in pixels", picture
    aligned = sensor_fusion.align_thermal(thermal, rgb, homography)
    filled = ThermalFrame(np.nan_to_num(aligned.celsius, nan=0.0), 0.0)
    yield "3. Thermal aligned to RGB", colorize(filled, 18, 46)
    yield "4. Blended", sensor_fusion.blend(rgb.image, aligned, 18, 46)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("pipeline", choices=["rgb", "thermal", "fusion"])
    parser.add_argument("--raw", help="a RAW photo to use instead of the simulated sensor")
    parser.add_argument("--save", help="write the picture here instead of opening a window")
    args = parser.parse_args()

    if args.pipeline == "rgb":
        if args.raw:
            from autonomous_robot.perception.raw_file import load_raw

            stages = rgb_stages(load_raw(args.raw))
        else:
            stages = rgb_stages(sim.simulate_raw())
    else:
        stages = thermal_stages() if args.pipeline == "thermal" else fusion_stages()

    finished: list[Stage] = []
    try:
        finished.extend(stages)
    except NotImplementedError as missing:
        print(f"still to write: {missing}")

    columns = 4 if len(finished) > 6 else 3
    rows = -(-len(finished) // columns)
    figure, axes = plt.subplots(rows, columns, figsize=(4.6 * columns, 3.9 * rows), squeeze=False)
    for axis in axes.flat:
        axis.axis("off")
    for axis, (title, image) in zip(axes.flat, finished, strict=False):
        axis.set_title(title)
        if image.ndim == 2:
            axis.imshow(image, cmap="gray", vmin=0, vmax=255)
        else:
            axis.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    figure.tight_layout()
    if args.save:
        figure.savefig(args.save, dpi=80)
    else:
        plt.show()


if __name__ == "__main__":
    main()
