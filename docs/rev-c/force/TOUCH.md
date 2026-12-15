# The force controller has to account for motion

**Count the force that moves the finger before deciding how much harder to press.** This change cut the worst initial overshoot on a lightly damped finger from 8.60 to 0.27 gram-force (gf) in 24 paired simulations. It kept the rest of the force law, sensing and motor control the same. A hard contact still exposes ripple. These tests omit dry friction and start already touching the object.

## The finger can deliver a good average and still shake the object

From first contact, request 0.1 N (10.20 gf) for 220 ms, add 1 gf for 130 ms and return for 130 ms. Each trial starts with no current, motion or preload. Use the last 45 ms of each interval for scoring. A step passes if **both** mean changes are within 0.25 gf of 1 gf. A hold passes only when every 50 μs interval average in all three windows lies within 0.25 gf of its requested level. These are working tests of precision. The owner has not specified a force tolerance.

| Test of the same controller | Mean steps passing / 24 | Holds passing / 24 | Worst initial overshoot in gf | Largest hold fluctuation in gf, standard deviation |
|---|---:|---:|---:|---:|
| Light drag of 0.2 N s/m | 24 | 24 | 0.27 | 0.114 |
| Light drag with 60 ns switch gap estimate | 24 | 24 | 0.26 | 0.113 |
| Magnetic torque down 10%, winding 0.93 Ω | 24 | 24 | 1.05 | 0.101 |
| Unlearned periodic torque of 0.07 mN m RMS | 24 | 24 | 0.58 | 0.110 |
| Unlearned periodic torque of 0.60 mN m RMS | 22 | 19 | 6.18 | 0.820 |
| Stiff, 2,500 N/m | 24 | 1 | 1.32 | 0.343 |
| Hard, 20,000 N/m | 24 | 0 | 5.18 | 0.692 |
| Higher drag of 8 N s/m | 17 | 16 | 2.78 | 0.122 |
| Softer object, 3 mm at 1 N and 8 N s/m drag | 0 | 0 | 1.56 | 0.267 |

[All 2,160 trials summarized by controller and condition](../../../revc/force/evidence/first_touch.csv). Rows above use `lead`. Each group uses 24 starting angles spaced 15° apart with a different noise seed per angle. Count these as comparisons across a planned grid. They do not predict probabilities for real hands. The two residual cases add synthetic torque concentrated at 7, 13, 29, 43 and 84 cycles per turn. Their sizes come from [external measurements on other motors](DETENT.md#why-real-motors-could-perform-worse). They model an independent disturbance in addition to the remaining effects in this drive. They deliberately do not reconstruct those motors.

## What changed in the controller

1. **Cancel predictable magnetic pull.** Apply a learned [angle map](DETENT.md) and estimate speed from both encoder position and the difference between motor effort and measured pad force. Integrating that difference predicts motion. Correct the prediction whenever a new reading becomes available.
2. **Estimate persistent errors.** With two estimated states, position and speed, the model can interpret a steady error in motor torque as persistent motion. In the changed motor test, the worst 45 ms mean error reached 4.54 gf. Estimating a third quantity, the acceleration bias, reduced that to 0.077 gf. At a fixed encoder reading the new estimator can report zero velocity even when the motor model is wrong.
3. **Keep motion out of the sustained correction.** A conventional proportional and integral (PI) loop adds a term proportional to the force error and a term that accumulates that error over time. During approach, some of the apparent deficit is accelerating the finger. The ordinary accumulator keeps this extra demand after landing. The new law accounts for the change of momentum and damping force. In the table's first scenario the worst first overshoot fell from 8.60 gf for `fusion_pi` to 0.27 gf for `lead`. Worst time to settle for the latter was 144.15 ms. Speed remains a problem.
4. **Respond to a rapid force rise.** Use a filtered derivative with a 2 ms coefficient. On the hard object this reduced first overshoot from 13.53 to 5.18 gf and worst standard deviation from 1.40 to 0.69 gf. Stronger filtering can add damaging delay.

For readers reproducing the controller, let `e` be requested minus estimated force, `v` the estimated velocity, `B` the commanded braking force including the derivative and `m,b` the assumed mass and drag. Use `p = 0.65`, `i = 70/s`, `w = i/(1+p)`. Integrate `z' = i e − w[B + (b − w m)v]`. Request the original force plus `p e + z − w m v − B`, then add magnetic compensation in current units. With ideal tracking, exact mechanics, no saturation and `v` known, the derivative of `z − w m v` is `w` times the difference between sustained resistance and its estimate. This is a one-axis momentum calculation. The [actual code](../../../revc/force/bench/control.hpp) adds sample delay, filtering and limits. The force sensor's own bias is indistinguishable from a real sustained offset in this loop.

## Failure cases worth keeping

- **An apparently successful servo lost contact.** A PI loop with magnetic compensation and no active braking (`map_pi`) traveled beyond 5 mm on every light-drag trial. The current checks stayed quiet. The model allows unlimited joint travel. Treat the first loss of control as the failure. Later impacts are outside the assumed finger geometry.
- **Electrical damping depended on the driver.** A voltage command lets the opposing voltage generated by a moving motor reduce current. For the sinusoidal model the equivalent damping equals the square of 3.761 N/A divided by 1.5 × 0.790 Ω, or 11.94 N s/m. A prescribed-speed check agrees to 0.2%. With a 60 ns equivalent switch gap, the worst mean force error jumped from 0.43 to 7.30 gf. No physical dead-time measurement supports this assumed voltage error at low current. [Prior haptics experiments](SOURCES.md#damping-and-force-estimation) tested different damping circuits.
- **A lying sensor can hide a whole gram.** A +1 gf simulated bridge bias shifted delivered force by approximately −1 gf while the estimate stayed near the request. The ascending and descending increments still looked good. See the [counterexamples](../../../revc/force/tests/test_balance.py).

## What actually ran

The [bench](../../../revc/force/bench/bench.cpp) executes [Revision C’s current function](../../../revc/m4/step.c) compiled natively and the alternative [pulse rounding](../../../revc/force/carry.inc). It models a balanced three-phase winding in stationary axes, rotor voltage and torque, reflected mass, an elastic pad, delayed encoder, five current measurements, and a [bridge converter filter](../../../revc/plant/loadcell.hpp). The controller reads completed observations only. Contact force is available independently to the recorder.

- The 12 V model uses 0.765 Ω, 165 μH per winding and 0.025 Ω of extra series resistance. It commands 60 kHz pulse-width modulation from a 20 kHz task with 1,400 half-period codes. It integrates mean phase voltages. It omits individual switching edges, current ripple inside the carrier period and a detailed power source. The optional switch error scales with current up to 35 mA.
- Six 12-bit phase samples per update have ±0.5 code uniform dither. They reserve one sample for calculation. The final reading precedes the next pulse frame by 12.5 μs. The 14-bit encoder supplies 10,000 readings per second with 100 μs delay, fixed angle distortion and 0.06° simulated root mean square noise.
- The direct pad channel assumes a 5 kg-force bridge with 5 mV span, 0.37 μV RMS converter noise, 7,200 outputs per second and 20 μs delivery. Baseline calibration is perfect. This is an electrical sensitivity example. No evidence places a 55 mm [consumer cell](SCALES.md) inside the modeled finger. The sensor feedback task, travel stops and independent protection have no hardware implementation claim here.
- [Reproducing the initial jump](../../../revc/force/evidence/preload.csv) uses an explicit supporting current at time zero on a preloaded finger. The independent [continuous-time calculation](../../../revc/force/snap.py) and the numerical bench agree within 0.001 gf for ideal drive. Real current dynamics in the model change the timing of that jump by enough to give a 24 gf instantaneous difference. The final rise remains about 62 gf. Under delayed calibration the native control gives 0.966 gf. Trip logic in this averaged bench substitutes zero line voltage after a digital fault. It cannot predict a physical stop.

[Rebuild instructions](../../../revc/force/README.md#drive-the-moving-finger) · [Analytical and fault checks](../../../revc/force/tests/test_finger.py) · [Methods and trials](../../../revc/force/touch.py)
