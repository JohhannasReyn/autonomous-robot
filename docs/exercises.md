# Exercises

For working alone, between sessions. Each one reuses the functions from that session, so finish the
session first. Save each as a small script, for example `exercises/3a_gray_world.py`.

Try to predict the result before you run anything. The **check** tells you if you are right.

**Short of time?** Do 3A, 4A and 5A. They teach the most.

Everything below starts from simulated data:

```python
from autonomous_robot import simulated_sensors as sim

raw = sim.simulate_raw()  # Session 3: raw.mosaic, raw.black_level, raw.wb_gains ...
sensor = sim.ThermalSensor()  # Session 4: sensor.capture(...), sensor.reference(...)
rgb, thermal = sim.camera_pair()  # Session 5: a Frame and a ThermalFrame
```

## After Session 3

**3A. Guess the white balance.** The gains came with the RAW image. Estimate them instead, by
assuming that the scene averages out to gray: write `gray_world_gains(mosaic)`. Then set the red and
blue pixels in the lower half of the picture to 0.02 and the green ones to 0.25, like a lawn, and
try again.
*Check:* first about (2.1, 1.0, 1.5), close to the true (2.0, 1.0, 1.6). With the lawn the red gain
goes above 3. Why, and what color does the rest of the picture turn?

**3B. Skip a step.** Develop the picture with a black level of 0. Compare the average color of the
gray card, `picture[350:430, 50:130]`, with the correct version.
*Check:* the correct card is about (128, 128, 128). What color is the wrong one, and why are dark
areas affected more than bright ones?

**3C. Count the shades.** Make a smooth ramp of 10,000 values from 0 to 0.02. Round it to 8, 10, 12
and 14 bits, apply `encode_gamma`, and count the distinct results with `np.unique`.
*Check:* 8 bits leaves only 6 shades; 12 bits leaves 37. What would that look like in a dark sky?

**3D. Beat the stripes.** Compare your `demosaic` with OpenCV's `cv2.demosaicing` using
`COLOR_BAYER_RGGB2BGR` and `COLOR_BAYER_RGGB2BGR_EA` (edge-aware). It needs 16-bit input. Score each
against `sim.photo_with_chart()` with PSNR.
*Check:* your version ties with the first one. No version fixes the stripes. They repeat every 3
pixels: how often does the sensor sample red?

**3E. Use a real photo.** Run `pip install rawpy`, take a RAW (DNG) photo with a phone or camera, and
run `python scripts/view_pipeline.py rgb --raw photo.dng`. Photos may appear sideways. Files that are
already demosaiced, such as Apple ProRAW, are rejected. No RAW camera? Use this
[photo from the space station](https://raw.githubusercontent.com/letmaik/rawpy/main/test/iss030e122639.NEF).
*Check:* compare it with the camera's own JPEG. Name three things the camera did that you did not.

## After Session 4

**4A. The shutter click.** A thermal camera drifts as it warms up.
`sensor.capture(scene, warmed_up=True)` includes that drift. Correct it using one extra image,
`sensor.reference(25, warmed_up=True)`, and change only the offsets. Use
`sim.thermal_scene()` as the scene.
*Check:* the average error (RMS) is about 0.05 C when fresh, 1.2 C after drifting, and 0.05 C again
after your fix. Why is one image enough this time?

**4B. Find the hot one.** Use `find_largest_object` from Session 1 on the cleaned thermal frame to
box everything above 40 C, and print its highest temperature.
*Check:* about 45 C. It is the blue cube. Why is this easier than finding it by color?

**4C. Measure the noise.** Take 100 frames of an even 25 C surface. Find how much each pixel varies
over time, and convert that from counts to degrees.
*Check:* about 50 mK (0.05 C). Data sheets call this number NETD.

## After Session 5

**5A. Change the distance.** Calibrate at 2 m as in the session. `sim.true_homography(d)` gives the
exact matrix for a scene at `d` meters. Find how far the middle of the picture is misplaced at 0.5,
1, 4 and 10 m.
*Check:* about 45, 15, 8 and 12 pixels. Then derive it: the cameras are 5 cm apart and the RGB focal
length is 600 pixels.

**5B. Only show what matters.** Blending everything makes the picture muddy. Let the opacity depend on
temperature: 0 below 25 C, rising to 0.8 at 40 C.
*Check:* the floor looks normal, and only the blue cube and the wheels glow.

**5C. Borrow the edges.** Do the opposite: show the thermal picture and draw the RGB edges
(`cv2.Canny`) on top.
*Check:* you can see the red and green cubes, which are invisible in thermal alone.

## Capstone

Start from the two raw sensors and end with one picture: the RGB photo, the heat on top, and a box
around the hot object labelled with its temperature. Use `sim.simulate_raw()` for RGB and
`sensor.capture(thermal.celsius)` for thermal.
*Check:* a box on the blue cube that says 45 C.
