# A position check prevented a 52 A surge but missed a shared calibration error

**Check both the recent motion and an independently calibrated rotor reading before using an angle.** At 6 rad/s the combined check stopped the [two previously missed faults](ACCELERATION.md). A controller that used two wrong references still applied almost −15 A when asked for +15 A. Establish the motor's direction, phase order and reference independently before enabling torque.

## What changes when the check runs first

The [experiment](../../revc/guarded.py) executed a separate Arm calculation ahead of the unchanged current calculation. Three deliberate bypasses preserved the original current, phase peak, measured angle and stop records on every frame. A veto prevents the current calculation from issuing the next pulse sequence. The simulator switches off at the next frame boundary. This does not implement an independent physical cutoff or demonstrate the response of the load support.

| Sensor failure | History alone | Separate reference alone | Both checks |
|---|---|---|---|
| Reflect the reading at 6 rad/s | 50 µs | 50 µs | 50 µs |
| Freeze the reading at 6 rad/s | 50 µs | 100 µs | 50 µs |
| Freeze both at 6 rad/s | 50 µs | Missed | 50 µs |
| Freeze one at 0.4 rad/s | Missed | 900 µs | 900 µs |
| Freeze both at 0.4 rad/s | Missed | Missed | Missed |
| Reverse incoming motion without a position jump at 0.4 rad/s | Missed | 500 µs | 500 µs |
| Wrong initial electrical angle on the primary only | Missed | 50 µs | 50 µs |
| Same wrong initial angle on both | Missed | Missed | Missed |

Times run from the start of the affected update to the first disabled update. The independent mechanical motion continues even after a stop. For the first two rows, the largest magnitude of the torque-producing current averaged over 50 µs during the following 5 ms fell to 39 mA with both checks active. The original results were 51.85 A and 15.06 A. During a slower freeze, 0.92 A still appeared before the second sensor caught it. A drift of one electrical count per update took 10.8 ms to disable. A permanent 64-count jump escaped and produced 1.46 A at a zero command.

## Two sensors can agree on the wrong direction

The 15 A test holds the rotor still. We injected a half electrical turn of phase error at startup. The motor has seven pole pairs. This is a mechanical offset of about 25.7° at the rotor. With the primary wrong and the other sensor correctly calibrated, the comparison inhibited before current rose. With the same erroneous phase origin on both, the motor experienced **−14.999 A** in the model's own coordinate system while the controller requested +15 A. Correct calibration gave +15.000 A. The history and reference checks both accepted the correlated error.

The simulated second sensor reads the same **motor shaft**, independently quantized to 4,096 positions. A second stream from the same sensor or a shared setup file can have the same fault. An output encoder after the gearbox may be valuable for load position but would need a separate budget for torsion, backlash, gearing and phase offset before it can serve this comparison. No second pickup has been selected. Require independent confirmation of electrical direction and signed output response during commissioning. Keep calibration provenance and invalidate it after changing the sensor, phase wiring or gear train.

## The proposed limits trade reaction time for tolerance of noise

The [first check](../../revc/m4/angle_guard.h) latches the first error. It verifies validity, sequence, sample-clock spacing and configuration continuity. The history test rejects an advance over 1,536 electrical counts in one 50 µs period or a change in advance over 64 counts. The comparison test rejects a difference over 256 counts. There are 65,536 counts per electrical turn, so the latter is about 0.201° at the rotor. It assumes the 12-bit and high-resolution positions refer to the same instant.

The [uncertainty calculation](../../revc/evidence/angle-bounds.csv) explores 504 cases. At 50 rad/s joint speed and up to 600 rad/s², an ideal 16-bit sensor with time error bounded by 0.3 µs, a second reading skewed by at most 1 µs and 0.1° relative static calibration error fits all three proposed limits. Raising timing error to 0.5 µs makes the worst-case change exceed the proposed threshold. A bound crossing means the calculation can no longer rule out a nuisance trip. The model omits speed-dependent angle distortion from the bound.

In an [executed example](../../revc/evidence/guarded.csv), misaligning the two readings by 50 µs during the 24 rad/s stress case triggered a stop. Delaying the matching reference by the same frame prevented it. Timing errors that alternate between +1 and −1 µs also caused a stop on that fast trial. Record the instant represented by each reading independently of when the message arrives.

## Sensor latency affects the processor choice

The [controller replay](../../revc/m4/guarded.cpp) counts instructions in both emulated functions. The [cycle model](SERVICE.md) then estimates a busy processor. It allows 256 clocks for data movement, reserves 300 clocks at the end, and assumes validation can overlap current conversion. The estimated spare clocks below take the minimum across the active cases that completed with both checks for each sampling schedule. These figures assume a 168 MHz processor.

| Data available after the common position instant | Six sample groups | Seven sample groups |
|---:|---:|---:|
| Within 16 µs | 1,152 clocks | 612 clocks |
| 24 µs | 463 clocks | 31 clocks |
| 32 µs | −881 clocks | −1,313 clocks |

The table varies arrival time with the measurement instant held fixed. It excludes protocol decoding and the full monitoring and software load. Negative margin misses the modeled deadline. Measure real input timing, service delays and completion before choosing a processor. The added check runs on the primary processor and shares its command path. Keep the separate [current monitor](ALIGNMENT.md), [stopped-clock response](CLOCK.md) and [load support](SUPPORT.md).

## Reproduce negative cases as well as successes

1. Run `python3 -B -m revc.accel` to regenerate baseline motion and fault traces.
2. Run `python3 -B -m revc.native angle_guard` for the [native boundary tests](../../revc/evidence/angle_guard-test.json). These cover wraparound at every starting word and selected displacement, acceleration and reference limits.
3. Run `python3 -B -m revc.angle_limits` then `python3 -B -m revc.guarded`. The [manifest](../../revc/evidence/guarded.json) records input and compiled hashes, compiler flags, cycle tables and raw results. A separate reader recomputes the decision from the recorded fields.

The 115 cases comprise three bypasses, 44 tracking runs without a stop, 42 detected injections, 14 missed injections and 12 stops in deliberately mismatched timing or calibration conditions. These include cases where the tested policy has no corresponding check. The counts describe test coverage. They cannot predict how frequently a robot will fail.
