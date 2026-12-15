# Accurate position readings need an independent validity check

**A plausible but wrong encoder angle produced 51.85 A in a zero-current test.** The emulated current controller trusted the angle and remained active. An independent check must reject corrupt motion estimates before they can change a motor pulse. A valid connector signal or an extra bit of resolution cannot establish the angle's correctness.

## A false angle can command a large voltage

The controller estimates how fast the rotor is moving. It uses that estimate to counter the voltage that the moving magnets generate in the windings. The estimate also helps aim the next voltage pulse. A bad measurement affects both calculations. Readings must be fresh, correctly timed, plausible and calibrated against the mechanism.

The [56 trials](../../revc/evidence/accel.csv) include six damaged inputs. The 16-bit position case mirrored the reported angle during motion. The last valid reading was 63,915 and the next was 1,446 out of 65,536 electrical counts. Across the wrap that looks like a 3,067-count advance. The previous four-period displacement limit of 24,576 counts did not catch it. The modeled torque-producing current peaked at 51.85 A averaged over one 50 µs update. One phase reached 56.55 A. The one-millisecond average reached 25.90 A in magnitude. Freezing the angle instead produced 15.06 A and 8.35 A on those two averaging intervals. The separate modeled high-current trip did not intervene.

The pulse-timing reader stopped on a deliberately illegal three-count jump and on a frozen stream at 6 rad/s. That jump is different from an absolute angle reflected across zero. Both feedback paths stopped on an explicit invalid signal. These are six diagnostic examples. They cannot rank failure rates. The [pulse reader](CAPTURE.md) still cannot distinguish very slow movement from some frozen streams.

## Finer readings improved motion most between 12 and 16 bits

The motor test fixture imposed a change from +6 to −6 rad/s in 80 ms. At 0.2 kg m² the 150 rad/s² ramp corresponds to 30 N m before friction and external load. The synthetic heavy motor could in principle produce that acceleration for a short time. In this test the motor received a zero command throughout. The imposed motion represents an external load driving the shaft.

| Method | Largest magnitude of a 50 µs mean | Largest magnitude of a 1 ms mean | Root mean square of 50 µs means |
|---|---:|---:|---:|
| No speed correction | 376 mA | 292 mA | 250 mA |
| Time four intervals of a 4,096-count sensor | 511 mA | 336 mA | 72 mA |
| Difference of two 12-bit positions | 2,448 mA | 461 mA | 612 mA |
| 14-bit positions | 641 mA | 102 mA | 157 mA |
| 16-bit positions | 238 mA | 50 mA | 55 mA |
| 18-bit positions | 147 mA | 44 mA | 45 mA |

The phase-timing reader did well at a steady 6 rad/s. Its one-millisecond peak was 25 mA. It waited for a reliable estimate on 49 frames during reversal. Disabling speed correction reduced the largest instantaneous error in this test but left a sustained bias of 245 mA over the ramp.

The [original motion comparison](EDGE-CONTROL.md) also includes a much more violent 4,000 rad/s² disturbance. The present cases use 10, 75, 150 and 600 rad/s² with the same timing for the speed changes. The last case needs external effort or less inertia. All 50 runs without a deliberate fault remained active. Most of the speed change cases still exceed 20 mA on some one-millisecond intervals. The proposed settled target does not define an acceptable motion disturbance.

## Timing and calibration can overwhelm extra resolution

The four-position-interval calculation compares readings taken 200 µs apart. Moving one endpoint by a single 12-bit position count changes the estimated motor speed by 7.67 rad/s. In the synthetic winding that produces a voltage correction of 409 mV. Solving the winding equation with only that disturbance for 50 µs gives 1.20 A at the end. The [same calculation](../../revc/evidence/angle-pitch.csv) gives 75 mA at 16 bits and 19 mA at 18 bits before rounding the electrical angle. This example isolates one error source. It has no subsequent feedback.

Giving the 16-bit case an extra 50 or 100 µs of position delay raised its largest one-millisecond reversal current to 54 or 61 mA. A separate challenge added 5 milliradians of once-per-turn position error and 0.5 milliradians at 16 cycles per motor revolution, plus 50 µs delay. It produced 70 mA at 16 bits and 82 mA at 18 bits. Those errors are assumed. Require timing and calibrated angle error data before paying for more nominal bits.

## The test separates executable logic and sensor assumptions

The [test program](../../revc/m4/accel_fixture.hpp) uses the same compiled current routine as the [reduced switching plant](EDGE-CONTROL.md). It drives the 125 °C transistor model's voltage integrals at 48 V. The timed option also executes the compiled [capture arithmetic](../../revc/m4/collect.c). A host-side fixture supplies time stamps and encoder counts. The high-resolution alternatives quantize the motor angle before multiplying by seven pole pairs. The controller receives a 16-bit electrical angle. These trials omit serial transport, oscillator drift, magnetic alignment and actual circuit delays except where explicitly injected.

Each 160 ms trial starts at rest. Speed increases from 5 to 45 ms, holds until 60 ms, reverses by 140 ms, then holds for another 20 ms. The [scorer](../../revc/accel.py) checks the integrated position and speed against exact piecewise motion. Maximum position discrepancy was 0.331 microradians. Reducing the motor integration step by four changed the 16-bit one-millisecond peak from 49.6 to 51.0 mA. The individual frame peak changed from 238 to 194 mA. Small timing changes move quantized transitions between frames. Check the distributions across starting angles and speeds when comparing controllers.

Run `python3 -B -m revc.accel` after the [switching and motor checks](EDGE-CONTROL.md). Then run `python3 -B -m revc.angle_limits` for the [one-count calculations](../../revc/angle_limits.py). The [motion manifest](../../revc/evidence/accel.json) identifies the source, emulated code and traces. The original defective cases remain in this experiment.
