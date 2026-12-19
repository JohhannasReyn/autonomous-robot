# Session 5: combining RGB and thermal

**Goal:** put the heat on top of the right object.

All the code goes in `src/autonomous_robot/perception/sensor_fusion.py`.

## See the problem

- [ ] Run `python scripts/view_pipeline.py fusion`. Stretching the thermal image to the size of the
      RGB image is not enough. Name three reasons why.

## Write the fusion

After each step run `pytest -rs tests/test_sensor_fusion.py` and look at the new picture.

- [ ] 1. `estimate_homography`
- [ ] 2. `reprojection_errors`
- [ ] 3. `align_thermal`
- [ ] 4. `blend`

Useful OpenCV functions: `findHomography`, `perspectiveTransform`, `warpPerspective`,
`addWeighted`.

## Questions

- Why at least four point pairs? Why collect more?
- One calibration point misses by 58 pixels. What happened, and why did the rest still fit?
- Why warp temperatures, and not the colorized picture?
- The cameras were calibrated at 2 m. What happens to an object at 0.5 m?
- What if the rover turns and the two frames were not taken at the same moment?

## Further

Exercises 5A to 5C and the capstone in [exercises.md](../exercises.md).
