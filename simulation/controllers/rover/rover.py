"""Webots controller: connects the simulated rover to the robot software.

Press C in the Webots 3D view to switch the camera off and on.
"""

import argparse

from controller import Keyboard, Robot

from autonomous_robot.config import load_camera_config, load_robot_config
from autonomous_robot.display import annotate, describe, show
from autonomous_robot.hardware.webots import WebotsCamera, WebotsDrive
from autonomous_robot.seek_loop import SeekLoop

TELEMETRY_PERIOD_S = 0.5


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-display", action="store_true", help="do not open a camera window")
    args = parser.parse_args()

    robot = Robot()
    period_ms = int(robot.getBasicTimeStep())
    keyboard = Keyboard()
    keyboard.enable(period_ms)

    camera_config = load_camera_config()
    robot_config = load_robot_config()
    camera = WebotsCamera(robot, camera_config.device, period_ms)
    drive = WebotsDrive(robot, robot_config.drive)
    loop = SeekLoop(camera, drive, camera_config, robot_config)

    last_action = None
    next_report = 0.0
    while robot.step(period_ms) != -1:
        if keyboard.getKey() == ord("C"):
            camera.set_enabled(not camera.enabled)

        result = loop.step()

        now = robot.getTime()
        if now >= next_report or result.action != last_action:
            print(describe(now, result), flush=True)
            next_report = now + TELEMETRY_PERIOD_S
            last_action = result.action

        if not args.no_display and result.frame is not None:
            show("Rover camera", annotate(result.frame.image, result.detection))


if __name__ == "__main__":
    main()
