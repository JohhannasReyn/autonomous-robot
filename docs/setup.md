# Setup

## Windows

`scripts\setup.ps1` creates `.venv`, installs the libraries, tells Webots which Python to use
and checks the result. It is safe to run again.

To check the computer at any time:

```powershell
.\.venv\Scripts\python.exe scripts\check_environment.py
```

## Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/configure_webots.py
.venv/bin/python scripts/check_environment.py
```

## Debugging the controller in VS Code

Normally Webots starts the controller. To use breakpoints, let VS Code start it:

1. Set the `WEBOTS_HOME` environment variable to the Webots folder and restart VS Code.
2. In Webots, change the Rover's `controller` field to `<extern>`.
3. Press play in Webots, then run **Debug rover in Webots** in VS Code.

Set the field back to `rover` afterwards.

## Troubleshooting

**Webots reports that `autonomous_robot` or `cv2` is missing.** It is using the system Python.
Run `configure_webots.py` with the virtual environment's Python.

**Webots closes as soon as the world loads.** Webots R2025a crashes if a controller's
`runtime.ini` holds a relative interpreter path. Run `configure_webots.py` to rewrite it. Also
run it again if the project folder moves.

## Phase 2: ROS 2 and Gazebo

These run on Ubuntu 24.04. On Windows, a separate WSL distribution keeps them apart from
everything else:

```powershell
wsl --install Ubuntu-24.04 --name robotics
```

Follow the [ROS 2 Jazzy instructions](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)
inside it, then:

```bash
sudo apt install ros-jazzy-desktop ros-jazzy-ros-gz ros-dev-tools
```

`ros-jazzy-ros-gz` brings in Gazebo Harmonic, the release paired with Jazzy.
