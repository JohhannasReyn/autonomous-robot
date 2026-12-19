# Session 4: cleaning up a thermal image

**Goal:** turn a striped, speckled thermal frame into correct temperatures.

All the code goes in `src/autonomous_robot/perception/thermal_isp.py`. The sensor is simulated. It
gives 14-bit counts, about 40 per degree.

## See the problem

- [ ] Run `python scripts/view_pipeline.py thermal`. Something in the
      arena is hot. Find it. Could you say how hot it is?

## Write the cleanup

After each step run `pytest -rs tests/test_thermal_isp.py` and look at the new picture.

- [ ] 1. `nuc_coefficients`
- [ ] 2. `apply_nuc`
- [ ] 3. `find_bad_pixels`
- [ ] 4. `repair_bad_pixels`
- [ ] 5. `normalize`

Useful: `np.where`, `np.median`, `np.nanmedian`, `np.argwhere`, `np.percentile`.

## Questions

- Why are two reference temperatures needed? What could you correct with one?
- Why use the median of the reference images instead of the mean?
- Why correct non-uniformity before repairing bad pixels?
- Comparing anything with NaN gives False. Where does that matter here?
- Can you read a temperature from the normalized image?

## Further

Exercises 4A to 4C in [exercises.md](../exercises.md).
