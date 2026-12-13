# Open decisions

Settle these before buying hardware.

| Question | What it affects |
|---|---|
| Indoor rover, outdoor all-terrain robot or research platform? | Chassis, motors, sensors, budget |
| Operating range and battery runtime? | Battery, motors, radio, Jetson power mode |
| What must be recognized, at what distance and how often per second? | Camera resolution, lens, Jetson model |
| Is thermal for viewing only, or for measuring temperature? | Thermal camera |

## Thermal camera

A camera meant for viewing may only output a colorized picture. Detection and fusion need a
**radiometric** camera, one that provides a temperature for every pixel. Check this, the frame
rate and Linux driver support before comparing resolution or price.

## Jetson

Each JetPack release is tied to one Ubuntu release, and ROS 2 Jazzy's packages are built for
Ubuntu 24.04. Check which JetPack versions support a given Jetson board before choosing it. If
they do not match, ROS 2 has to run in a container.
