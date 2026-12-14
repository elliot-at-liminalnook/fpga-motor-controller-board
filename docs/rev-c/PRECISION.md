# The same current loop can resolve three ranges and miss a doubling of force-producing current

**Require a second check on the current scale.** In all three simulated drives, halving the sensor signal made the controller deliver twice the requested current without a fault. In the heavy drive it believed 60.006 A was 30.003 A. Neither the winding peak nor the digital channel limits detected the wrong scale. Correctly scaled feedback did reproduce small changes in both directions, including under electrical load.

## A full rotation removes the advantage of a favorable angle

The [234 settled intervals](../../revc/evidence/precision.csv) compare two axes moving in opposite directions and two stationary electrical angles. The controller applies voltage in response to the sensor signals. An independent speed fixture holds the joint still or turns it at a prescribed rate. This isolates current control from free acceleration or contact. All torque implications depend on the motor, transmission and load.

| Synthetic joint | Speed | Requested change | Mean changes during motion | Largest zero-region mean error | Largest average span inside each 50 µs cycle |
|---|---:|---:|---:|---:|---:|
| Finger | 2 rad/s | 5 mA | 4.88–4.97 mA | 0.11 mA | 0.014 A |
| Arm | 5 rad/s | 25 mA | 24.35–24.53 mA | 0.50 mA | 0.277 A |
| Heavy | 12 rad/s | 50 mA | 48.47–50.41 mA | 1.73 mA | 3.93 A |

The table uses the nominal moving cases. The arm increment is an engineering example. The change columns include positive and negative changes near zero and around 2, 10 and 30 A respectively on both axes. The largest average span includes loaded and unloaded cases. It describes fast ripple in the torque-producing component. It does not measure joint torque or show whether the motion feels smooth. At rest the finger increments ranged from 4.78 to 5.47 mA. The heavy joint ranged from 47.62 to 52.75 mA.

The [test script](../../revc/precision.py) requests zero, a small increase, zero, a small decrease and zero again. It then requests the loaded value, one increment above, the loaded value and one increment below. Ignore the first 5 ms of each plateau. Average the next complete electrical rotation, or 6 ms at rest. Use the previous zero or loaded interval as the baseline. The test catches reversed or implausibly scaled increments outside ±20%. This numerical regression check does not replace the owner's accuracy goals. The 0–100 Hz noise target needs a longer recording.

## A correct digital word can hide a wrong physical measurement

| Deliberate half-gain fault, stationary A | Received command | Reported current | Simulated current | Largest winding current |
|---|---:|---:|---:|---:|
| Finger | 2 A | 2.000 A | 3.999 A | 3.47 A |
| Arm | 10 A | 10.001 A | 20.003 A | 17.44 A |
| Heavy | 30 A | 30.003 A | 60.006 A | 52.85 A |

At this angle the current in the first winding is nearly zero. The other two each carry about 86.6% of the torque-producing current. In the heavy case 60 × √3/2 = 51.96 A before ripple. An overload switch above that peak cannot recognize a control error. Even summing all three currents gives zero if they all have the same incorrect gain.

With a 0.5% gain shift on all phases, one phase offset equal to the small command and uniform per-tick noise up to 20% of that command, the moving heavy test missed the loaded current by up to 149 mA. This is a deterministic synthetic stress case. A small average over a rotation can hide substantial position-dependent error.

## The output encoder detects a different class of mistake

The [fault log](../../revc/evidence/precision-stop.csv) reports both channels stopping with inconsistent rotor and output angles at 10.60 ms for the finger, 5.75 ms for the arm and 3.65 ms for the heavy fixture. Each test substituted an 8:1 ratio for 10:1 or vice versa. The delay includes the stationary start and speed ramp. No motion means little evidence about the ratio. With the correct ratio and a 3 ms imposed speed ramp, zero command still produced a 7.84 A winding peak on the heavy drive. The speed fixture imposed this acceleration.

## These are separate experiments on a common control core

[The generator](../../revc/ranges.py) adapts the [40 kHz C controller](CARRIER.md) for the [three motor profiles](../../revb/profiles.json). The precision and arm experiments use the integrated LMG2100R044 model. The heavy example uses the discrete EPC2361. The [power study](STAGES.md) records the parts, losses and unverified conditions.

| Joint | Bus | Nominal shunt | Signed full scale | Command ceiling | Ratio | Per-phase cable |
|---|---:|---:|---:|---:|---:|---:|
| Finger | 24 V | 5 mΩ | 8 A | 5 A | 10:1 | 10 mΩ |
| Arm | 36 V | 1 mΩ | 40 A | 30 A | 8:1 | 3 mΩ |
| Heavy | 48 V | 0.5 mΩ | 80 A | 60 A | 8:1 | 1 mΩ |

Each sensor produces 40 mV at the end of its control range. The converter model uses the same polarity on all three fixtures. A positive count represents the full scale divided by 32,768. At the finger this gives 0.244 mA per count, compared with 2.441 mA on the heavy drive. This is command resolution. Analog noise, calibration, switching and timing determine the usable resolution.

The [fixture](../../revc/plant/range.hpp) sets gains for each electrical plant. The [independent tests](../../revc/test/test_ranges.py) reconstruct the sampled resistance-inductance response and verify the two normalized coefficients within 0.0002. The [source record](../../revc/evidence/precision.json) identifies every input. The test changes the current gain and scale while retaining the previous converter filter approximation. Protection retains the old veto with a second ideal fixture limit at 90% of span for 12 ticks. Neither the scaled precision front end nor that extra limit is a qualified circuit. The code bypasses real calibration, analog tolerances outside the injected cases and an actual motor load.
