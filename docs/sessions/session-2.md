# Session 2: driving to the object

**Goal:** the rover finds the green cube, drives up to it and stops.

| Observation | Response |
|---|---|
| Camera data unavailable | Stop |
| No object | Rotate slowly to search |
| Object large enough in the frame | Stop |
| Object on the left | Turn left |
| Object on the right | Turn right |
| Object centered | Drive forward |

## Write the behavior

- [ ] 1. `horizontal_offset` in `navigation/visual_seek.py`
- [ ] 2. `decide` in `navigation/visual_seek.py`
- [ ] 3. `wheel_speeds` in `control/differential_drive.py`

## Try it

- [ ] The rover searches, approaches and stops.
- [ ] Move the cube while it drives. It should search again when it loses sight of it.
- [ ] Click the 3D view and press **C** to switch the camera off. The rover must stop. Press
      **C** again to carry on.

## Questions

- Does the order of the checks in `decide` matter? Find two that cannot be swapped.
- What happens when `center_tolerance` is very small? Very large?
- The stop rule uses apparent size. What happens with a cube twice as big?
- The rover stops to turn and then drives straight. How could it do both at once? That is
  Module 2.
