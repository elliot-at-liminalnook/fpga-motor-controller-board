# Predicting rotor voltage helps fast moves and can amplify a bad encoder

**Keep pulse timing checks. Treat speed correction as optional until the drive can detect motion at startup and low speed.** Under a rapid imposed speed change the heavy motor's peak winding current at zero command fell from 7.84 A to 2.88 A. Reverse the encoder signal in motion and that same correction produced 57.66 A. The additional timing check caught this example. It still misses cases before enough pulses arrive.

## A moving magnet generates its own voltage

A spinning motor produces voltage that opposes the drive. The current controller needs time to notice the motion. Predicting the voltage lets it compensate sooner. The controller can also aim the next voltage at the angle the rotor will reach while the command is applied. This second correction alone did little for the acceleration error.

The [test platform](../../revc/advance.py) drives both [reference motors](PRECISION.md) in opposite directions. It runs 20 kHz current control and 40 kHz switching in Verilator. A virtual dynamometer imposes a speed ramp, a plateau, reversal, a second plateau and a stop. Each axis uses its own actual encoder inputs and feedback path. A 3 ms ramp to nominal speed stresses the circuit well beyond the proposed mechanical acceleration. No trial assumes that the motor could accelerate its full load that quickly.

| Motor and imposed motion | Worst winding peak without correction | With four intervals | Largest average torque-current error during reversal, before → after |
|---|---:|---:|---:|
| Finger, 0 to 2 rad/s | 35.8 mA | 9.6 mA | 35.8 → 7.5 mA |
| Arm, 0 to 5 rad/s | 0.72 A | 0.24 A | 0.652 → 0.192 A |
| Heavy, 0 to 12 rad/s | 7.84 A | 2.88 A | 6.67 → 1.20 A |
| Heavy, same ramp with +30 A command | 37.81 A | 32.27 A | 6.76 → 1.25 A |
| Heavy, 0 to 21.58 rad/s | 14.21 A | 4.06 A | 12.00 → 1.94 A |
| Heavy, 120 ms ramp to 12 rad/s | 1.89 A | 1.79 A | 0.291 → 0.357 A |

The [146 axis traces](../../revc/evidence/advance.csv) keep direction and current demand separate. The table uses axis A. Each row except the +30 A case commands zero throughout. Winding peak covers the whole test. Torque-current error is the greatest deviation of the 50 µs mean current in the rotating torque direction from its target. It is an electrical quantity. The last row approximates the proposed 100 rad/s² joint acceleration. It reverses the improvement in torque-current tracking, so the harsh test alone would lead to the wrong product decision.

## Timing a single encoder interval made steady current noisy

A 4,096-count motor encoder at 96 rad/s changes about every 575 clock ticks. Each tick lasts 1 / 36 MHz. Using the 8 to 1 gear and 0.08 N·m/A constant, a 12 rad/s joint speed predicts 0.08 × 96 / 1.5 = 5.12 V peak. The 1.5 factor relates three-phase electrical power to current amplitude. The next switching frame is centered 2,033 ticks after the rotor sample. Seven pole pairs give about 396 counts of electrical rotation in that time on the 16-bit angle scale.

The [new logic](../../revc/rtl/advance.sv) uses two consecutive restoring divisions in 48 clocks, or 1.33 µs. They share the arithmetic and finish before the control strobe. The input transformation still uses the sampled angle. Only the output angle advances. Across a complete electrical revolution at nominal speed the four-interval calculation gave 5.122 V and 395 counts. The [separate logic test](../../revc/evidence/advance-unit.json) includes both signs, rollover, clipping, expiry, movement during division and reset.

| Heavy motor with alternating 10% long and short encoder intervals | Root mean square of steady 50 µs torque-current error |
|---|---:|
| No correction | 33.5 mA |
| Correct from the last interval | 534.4 mA |
| Smooth successive corrections | 391.7 mA |
| Use the last two intervals | 36.1 mA |
| Use a complete four-interval line | 31.8 mA |

The [encoder fixture](../../revc/tools/advance.cpp) changes only the placement of the alternating transitions on A. It preserves average speed and the output sensor. A reciprocal of a short interval overstates speed by more than a long interval understates it. Aggregating time before dividing removes this error for a complete line at constant speed. A 30% mismatch still gave 80 mA in the four-interval version. Real eccentricity, missing edges, timing variations and magnet calibration need measurements.

## A frozen pulse train can no longer look like an instant stop at high speed

At 12 rad/s and zero demand, abruptly losing a valid correction removed roughly 5.12 V while the motor kept turning. When both position readings stopped together their agreement check stayed happy. The rotating motor still generated voltage. A reversed count could cause the wrong correction to add to it.

| Fault on A at 5 ms | Original peak after fault | With four-interval correction only | With correction and new pulse check | Withdrawal in last case |
|---|---:|---:|---:|---:|
| Motor count freezes | 6.54 A | 29.79 A | 1.51 A | 28.22 µs |
| Both readings freeze but serial tags keep advancing | 13.86 A | 29.79 A | 1.51 A | 28.22 µs |
| Motor angle sign reverses | 4.56 A | 57.66 A | 1.51 A | 12.14 µs |

The [timing check](../../revc/rtl/pulse_window.sv) uses the preceding four intervals to estimate the time T per count. After five consecutive same-direction edges it expects another forward count within 0.5 T to 2 T, allowing three extra clocks at each boundary. A missing, premature or reversed transition latches a fault until reset. The check votes against permission on that axis. It never grants permission. It shares the rotor signal and clock with the controller, so physical protection against a clock or power fault remains separate.

The [187 tests](../../revc/evidence/pulses.csv) include 108 trials with zero demand, 12 rad/s, three encoder spacing patterns, six injection times, three signal faults and correction enabled or disabled. The timing check latched in 94. The other 14 lost permission through existing checks first. All 108 stopped the affected output within 32.06 µs. The latest switching tick ended within 32.03 µs and the largest post-injection peak was 1.783 A. With ±30 A requested, the largest winding current after injection was 28.59 A in 12 additional trials. These tests only bound the sampled scenarios.

## A slower window needs a mechanical reason

The assumed acceleration limits determine how much the next pulse time could change. Let P be one motor pitch, 2π / 4096 rad, and A the maximum magnitude of motor acceleration. If four counts span exactly 4P, the speed at the fourth interval's end differs from P/T by at most 2AT. In the next 0.5 T the maximum travel is 0.5P + 1.125 AT². In the next 2 T the minimum is 2P − 6 AT². The [independent calculation](../../revc/test/test_pulses.py) checks both against the 0.7P to 1.3P pitch range. It also checks that a real reversal cannot occur within this interval under those assumptions.

- A maximum four-interval span of 6,800 ticks covers motion above about 4.06 rad/s at the heavy output. The inequalities hold through 7,200 rad/s² at that output. The test missed a freeze at 2.4 rad/s and saw 5.68 A peak.
- With a 15,360 tick span the same freeze triggered within 156.1 µs and the peak fell to 0.49 A. The bounds cover the 1,000 rad/s² example. At 4,000 and 7,192 rad/s² the check interrupted legitimate simulated reversals.
- At 1.2 rad/s neither span caught the freeze. At the 2 rad/s finger output only the longer span caught it. Three of eight heavy startup injections occurred before sufficient evidence arrived and let both frozen readings through. A max phase peak of 13.91 A followed. A real impact may violate the motion assumptions.

A loaded joint still needs [independent support](TRANSFER.md). Check slow motion and startup against an electrical or independently measured movement signal before claiming full fault coverage.

## Independent checks separate arithmetic from physical behavior

The [formal transition proof](../../revc/evidence/formal-window.json) checks arbitrary register combinations for reset, a persistent fault, tracking of intervals and the next-cycle response against separate wide arithmetic. Five altered circuits each produced a counterexample. This does not prove that the previous four intervals describe the actual shaft. The [clock tests](CLOCK.md) still apply.

The [advance index](../../revc/evidence/advance.json) and [fault index](../../revc/evidence/pulses.json) identify all stimulus and implementation versions. Fourfold electrical refinement changed the 28.22 µs frozen motor timing by zero clock ticks and its current peak by 0.011 A. Read the [commands](../../revc/README.md) for reproduction.
