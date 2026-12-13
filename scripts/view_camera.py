"""Run the vision code on a webcam or a video file, with no simulator or motors.

Examples:
    python scripts/view_camera.py            # first webcam
    python scripts/view_camera.py clip.mp4   # recorded video
Press Q to quit.
"""

import argparse

from autonomous_robot.config import load_camera_config
from autonomous_robot.display import annotate, show
from autonomous_robot.perception.object_detection import detect_target
from autonomous_robot.perception.rgb_camera import VideoCamera


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", default="0", help="webcam index or video path")
    source = parser.parse_args().source

    target = load_camera_config().target
    camera = VideoCamera(int(source) if source.isdigit() else source)
    try:
        while (frame := camera.read()) is not None:
            try:
                detection = detect_target(frame.image, target)
            except NotImplementedError:
                detection = None
            if show("Camera", annotate(frame.image, detection)) == ord("q"):
                break
    finally:
        camera.close()


if __name__ == "__main__":
    main()
