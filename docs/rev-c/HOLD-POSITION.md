# Compensation near a stop reduced position error but could increase force ripple

**Use a smooth change of gearbox compensation as a trial option for loaded motion.** With a 1 milliradian transition, 24 of 32 loaded outputs settled within the proposed time and position tolerance, up from 14. It reduced the final position error on 28. Only 18 had less variation in the torque transmitted through the gear. Keep the original case and measure motion and force together. A powered position loop cannot hold a joint that has lost its power.

## The original law assumes forward motion at rest

At the end of a return stroke, the supporting motor may be slowing a descending load. An instant later its target velocity is zero. The [old position task](../../revc/plant/servo.hpp) then assumes it must overcome full forward friction. A transmission that resists movement can balance a range of input torques while the joint is stationary. Choosing one edge of that range leaves the controller biased toward one direction.

The [new option](../../revc/plant/friction.hpp) still uses the output encoder decoded by the FPGA. It adds position error to requested velocity divided by the position loop's angular frequency. This gives a distance representing the intended direction near the stop. At a 12 Hz setting and zero position error, 0.0754 rad/s spans a 1 mrad band.

- At positive mechanical power, divide the requested torque by the transmission efficiency. When absorbing power, multiply by efficiency. Reach those factors at opposite edges of the band.
- Within the band, interpolate to a factor of one at zero distance. Retain the original current limit. Use no additional history or integral of past position errors.
- This calculation executes in the simulated 2 kHz software task. [The FPGA and the two-body plant](GEARBOX.md) still control and respond to current. A physical processor schedule, friction map, absolute position calibration and sensor noise remain unverified.

For 17.28 N·m, 90% efficiency and 8 to 1 reduction, the previous stationary request was 30 A at zero error. The new one is 27 A. In the rigid static model, a stationary shaft can support the load with ideal output torque between 15.552 and 19.2 N·m. With 1,137 N·m/rad of position stiffness the old task can rest 2.89 mrad past target. Solving the two friction boundaries with the correction gives −0.618 to +0.613 mrad of error. The [288 equilibrium calculations](../../revc/evidence/hold-position-static.csv) also vary efficiency, extra drag and calibration.

## A narrower transition trades residual error for controller activity

The first output returns from a 4.59° move against a 17.28 N·m gravity load. Position error is root mean square over the last 10 ms of the 220 ms trial. Command range and simulated shaft torque range are maximum minus minimum during that interval. A milliradian (mrad) is about 0.057°. Settling requires at least 10 ms inside ±1.60 mrad and remaining there through the last sample.

| Reduction | Transition | Position error | Command range | Torque range | Settling after return |
|---|---:|---:|---:|---:|---:|
| 8 to 1 | Original | 2.247 mrad | 3.835 A | 1.109 N·m | Miss |
| 8 to 1 | 0.5 mrad | 0.336 mrad | 2.229 A | 1.032 N·m | 13.8 ms |
| 8 to 1 | 1.0 mrad | 0.552 mrad | 0.147 A | 0.250 N·m | 13.4 ms |
| 8 to 1 | 2.0 mrad | 0.817 mrad | 1.925 A | 0.414 N·m | 13.4 ms |
| 12 to 1 | Original | 2.122 mrad | 1.739 A | 1.400 N·m | Miss |
| 12 to 1 | 0.5 mrad | 0.333 mrad | 1.650 A | 2.011 N·m | 13.15 ms |
| 12 to 1 | 1.0 mrad | 0.509 mrad | 1.499 A | 0.726 N·m | 12.4 ms |
| 12 to 1 | 2.0 mrad | 0.811 mrad | 1.435 A | 0.596 N·m | 12.85 ms |

The paired comparison covers two outputs, two ratios and eight conditions. These are the original and slower loaded strokes, efficiencies of 80% and 98% with the controller still assuming 90%, a quarter load, extra friction, and a 15% error in either direction in the estimated gravity torque. The remaining [96-output table](../../revc/evidence/hold-position-trial.csv) entries include the other bands, small movements, contact and lost commands.

- At 80% efficiency the 8 to 1 final error was 2.02 mrad after the correction. The simulated torque range increased from 0.27 to 1.20 N·m. A better angle can conceal worse contact behavior.
- Underestimating gravity made the original bias partly compensate for missing torque. The correction increased final error in all four such outputs. Overestimating gravity still missed the required window with both laws.
- Both versions withdrew the affected command 4.5 ms after the omitted renewal. The other output remained active. The independent support is absent from this exercise. A held target does not prevent a fall.

## Check the matched reference before interpreting any difference

Run `python3 -B -m revc.native friction` then `python3 -B -m revc.hold_position` after the gearbox tests. The [native checks](../../revc/test/friction.cpp) compare 16,040 combinations against the model's independent friction law, sign symmetry, bounds and motor current limiting. [The stationary checks](../../revc/test/test_gearbox.py) verify both equilibrium endpoints. With the correction disabled, eight repeated traces match the original exercise byte for byte. [The manifest](../../revc/evidence/hold-position.json) records inputs and trace hashes. These are short simulation windows. Verify long holds, impacts, wear, friction and sensor drift before using a correction in a joint.
