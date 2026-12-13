# Session 1: detecting a colored object

**Goal:** the camera window shows a box around the green cube and its center, and ignores the
other cubes.

All the code goes in `src/autonomous_robot/perception/object_detection.py`.

## See the robot

- [ ] Open `simulation/worlds/target_search.wbt` in Webots and press play.
- [ ] Find the **Rover camera** window and the telemetry in the Webots console.
- [ ] Drag the green cube in front of the rover (hold Shift and drag). The rover only starts
      turning in Session 2.

## Write the detection

After each step run `pytest -rs`. The tests for that step should go from skipped to passed.

- [ ] 1. `to_grayscale`
- [ ] 2. `to_hsv`
- [ ] 3. `color_mask`
- [ ] 4. `find_largest_object`
- [ ] 5. `Detection.center`
- [ ] 6. `draw_detection`

Useful OpenCV functions: `cvtColor`, `inRange`, `findContours`, `contourArea`, `boundingRect`,
`rectangle`, `circle`.

## Questions

- Why does OpenCV hold colors as blue, green, red? What happens if red and blue are swapped?
- Why is HSV easier than RGB for picking out a color when the lighting changes?
- OpenCV hue stops at 179. Why not 359?
- Why does red need two ranges?

## Further

- Make the red cube the target by editing only `config/camera.yaml`.
- Run `scripts/view_camera.py` on a webcam with a green object. What breaks, and why?
