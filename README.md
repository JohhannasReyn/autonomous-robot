# Autonomous Robot

[![CI](https://github.com/JohhannasReyn/autonomous-robot/actions/workflows/ci.yml/badge.svg)](https://github.com/JohhannasReyn/autonomous-robot/actions/workflows/ci.yml)

A mobile robot that finds its way using computer vision, developed in simulation first and
intended to run on an NVIDIA Jetson with RGB and thermal cameras.

![The rover in its arena with green, blue and red cubes](docs/images/target_search.png)

## Status

**Module 1, visual target acquisition, is in progress.** The rover should find the green cube,
drive up to it and stop, while ignoring the red and blue ones.

| Part | State |
|---|---|
| Simulated rover, arena, camera and motors | Done |
| Camera window, telemetry, stop on lost camera data | Done |
| Color detection | Session 1 |
| Search, steering, approach and stop | Session 2 |

**Sessions 3 to 5 cover the cameras themselves**, using simulated sensor data.

| Part | State |
|---|---|
| RAW to color picture (RGB ISP) | Session 3 |
| Thermal cleanup and temperatures | Session 4 |
| RGB and thermal alignment and blending | Session 5 |

Functions that are still to be written raise `NotImplementedError`. Their tests are skipped
until then, and the rover keeps its motors stopped.

## Getting started (Windows)

Install [Python 3.12](https://www.python.org/downloads/), [Git](https://git-scm.com/downloads)
and [Webots R2025a](https://cyberbotics.com/), then:

```powershell
git clone https://github.com/JohhannasReyn/autonomous-robot.git
cd autonomous-robot
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
```

Open `simulation/worlds/target_search.wbt` in Webots and press play. See
[docs/setup.md](docs/setup.md) for Linux, debugging and troubleshooting.

```powershell
.\.venv\Scripts\python.exe -m pytest -rs    # run the tests and list unwritten functions
.\.venv\Scripts\ruff.exe check .            # check code style
```

## Layout

| Path | Contents |
|---|---|
| `src/autonomous_robot/interfaces` | What a camera and a drive must provide |
| `src/autonomous_robot/perception` | RGB, thermal, detection and fusion |
| `src/autonomous_robot/navigation` | Choosing the next action |
| `src/autonomous_robot/control` | Turning an action into wheel speeds |
| `src/autonomous_robot/hardware` | Interface implementations for each platform |
| `simulation` | Webots world, rover model and controller |
| `config` | Target color, speeds and thresholds |
| `tests` | Run without Webots |

## Documentation

- [Setup](docs/setup.md)
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Open decisions](docs/open-decisions.md)
- [Session 1: detecting a colored object](docs/sessions/session-1.md)
- [Session 2: driving to it](docs/sessions/session-2.md)
- [Session 3: from RAW to a picture](docs/sessions/session-3.md)
- [Session 4: cleaning up a thermal image](docs/sessions/session-4.md)
- [Session 5: combining RGB and thermal](docs/sessions/session-5.md)
- [Exercises](docs/exercises.md)

## License

[MIT](LICENSE)
