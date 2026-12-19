# Session 3: from RAW to a picture

**Goal:** turn the numbers from a color sensor into a picture that the Session 1 detector can use.

All the code goes in `src/autonomous_robot/perception/rgb_isp.py`. No camera is needed: the sensor
is simulated.

## See the problem

- [ ] Run `python scripts/view_pipeline.py rgb`. It shows every stage that is written so far.
      Only the RAW image is there. It is dark and has no color.

## Write the pipeline

After each step run `pytest -rs tests/test_rgb_isp.py` and look at the new picture.

- [ ] 1. `subtract_black_level`
- [ ] 2. `bayer_masks`
- [ ] 3. `white_balance`
- [ ] 4. `demosaic`
- [ ] 5. `encode_gamma`

Useful: `astype`, `np.clip`, slices with a step such as `a[0::2, 1::2]`, `cv2.filter2D`,
`np.dstack`.

## Questions

- Why does a sensor report 256 rather than 0 when no light reaches it?
- Why does the filter have twice as many green pixels as red or blue?
- Why clip after white balance? What would an overexposed cloud look like otherwise?
- Where do the false colors in the striped patch come from?
- Why does gamma come last?

## Further

Exercises 3A to 3E in [exercises.md](../exercises.md).
