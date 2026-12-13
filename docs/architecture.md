# Architecture

Perception, navigation and control do not know where images come from or what turns the wheels.

```mermaid
flowchart LR
    A[Webots camera] --> D[CameraSource]
    B[Recorded video] --> D
    C[Webcam] --> D
    D --> E[Perception] --> F[Navigation] --> G[Control] --> H[Drive]
    H --> I[Simulated motors]
    H --> J[Physical motors]
```

`seek_loop.py` runs one cycle: read a frame, detect the target, choose an action, set the wheels.
The Webots controller calls it once per simulation step.

`CameraSource.read()` returns `None` when there is no image. Lost camera data is therefore an
ordinary value that navigation has to handle, not an exception.

## Target system

```mermaid
flowchart TD
    A[RGB camera] --> C[RGB processing]
    B[Thermal camera] --> D[Thermal processing]
    C --> E[Calibration and synchronization]
    D --> E
    E --> F[Sensor fusion]
    C --> G[Visual detection]
    D --> H[Thermal detection]
    F --> I[Perception]
    G --> I
    H --> I
    I --> J[Environment model]
    K[IMU and distance sensors] --> J
    J --> L[Navigation and planning]
    L --> M[Motion controller]
    M --> S[Safety supervisor]
    K --> S
    S --> N[Motor drivers]
    N --> O[Robot]
    F --> P[Operator display]
```

## Image pipelines

| Pipeline | Used for |
|---|---|
| RGB | Object recognition, environment features, visual navigation |
| Thermal | Heat signatures, temperature differences, low light |
| Fused | Operator display and analysis that needs both |

The RGB and thermal pipelines are independent: either can fail without taking down the other.
Fusion depends on both, so it adds information but nothing essential relies on it.

Thermal frames keep temperatures in degrees Celsius as floating-point numbers. Color is applied
only for display, because a colorized picture cannot be turned back into accurate temperatures.

## Safety supervisor

Sits between the motion controller and the motors and can only slow or stop the robot. It reads
the distance sensors directly, so a mistake in perception or planning cannot override it. Planned
for Module 3 and required before the software drives real motors.
