"""RGB frames from a webcam or a recorded video file."""

import time

import cv2

from autonomous_robot.interfaces import Frame


class VideoCamera:
    """Reads from a webcam index (0, 1, ...) or a path to a video file."""

    def __init__(self, source: int | str) -> None:
        self._capture = cv2.VideoCapture(source)
        if not self._capture.isOpened():
            raise RuntimeError(f"Could not open video source: {source}")

    def read(self) -> Frame | None:
        ok, image = self._capture.read()
        return Frame(image, time.monotonic()) if ok else None

    def close(self) -> None:
        self._capture.release()
