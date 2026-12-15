# The model held the average force and lost the adjustment

**Change how the finger delivers small corrections before choosing the chip.** On the same simulated 4 N grip, the Arm processor and field-programmable gate array (FPGA) both missed essentially the entire ±2.04 gram-force adjustment once the drive settled. Removing only the modeled gearbox friction let both respond. With that obstacle gone the electronics made a measurable difference in simulation.

This test measures a moment on a clamped shaft. All fingertip numbers assume a fixed, perpendicular 35 mm lever and no other load. They describe a force equivalent, not a moving hand. At this lever one gram-force (gf) takes 343.23 µN·m. The [NIST conversion](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9) gives 9.80665 mN per gf.

## Extending the test reversed the apparent response

The original [Revision C test](../DYNO.md) asked the shaft to ramp up to 0.14 N·m. At 60 ms it began asking for ±0.0007 N·m at 50 cycles per second. It scored 80–160 ms. All 12 small-signal records across three motor models, two signs and two calculators reproduce the earlier errors, phase and amplitudes. The independent calculation uses a discrete Fourier transform and a separate reconstruction of the requested waveform.

| P model, first axis | Arm | FPGA |
|---|---:|---:|
| 80–160 ms, observed 50 Hz amplitude divided by requested amplitude | 0.631 | 0.567 |
| Same calculation with **no** sine command, same divisor | 1.089 | 1.070 |
| Half the difference between opposite input runs, same divisor | 0.633 | 0.650 |
| 720–800 ms, observed amplitude divided by requested amplitude | 0.000004 | 0.000113 |
| 720–800 ms, average error | +0.037 gf | +0.049 gf |
| 720–800 ms, root mean square (RMS) error | 1.44 gf | 1.44 gf |
| 720–800 ms, fraction of rotor samples at exactly zero speed | 99.81% | 94.19% |

Even a smooth rise has a component at the scoring frequency over a short window. For a linear 10 mN·m rise over four cycles, its projection is about 0.796 mN·m, already larger than the 0.7 mN·m command. The original 148° apparent delay mixes changing preload and response to the sine. Subtracting opposite input runs cancels the common rise. On axis A those early differences lag by 22.8° and 20.0°. That subtraction is a diagnostic across separate runs. The robot still experienced the full raw error.

After settling, an almost constant grip misses a perfect ±2.039 gf sine by 2.039/√2 = 1.442 gf RMS. That explains the attractive average error and the useless adjustment. The last 80 ms on all four axes delivered less than 0.012% of the desired fundamental amplitude. The simulation has a hard sticking threshold. The very small digits identify a failure to move and have no metrological significance.

## The friction law predicts a wide band in which nothing moves

For positive geared drive moment U and shaft load T, the [friction model](../../../revc/plant/servo.hpp) can oppose up to (1−η)(U+T)/(1+η). At rest it can absorb the entire difference when ηT ≤ U ≤ T/η. With the assumed efficiency η = 0.7 and T = 0.14 N·m this covers **0.098 to 0.200 N·m**, equivalent to 0.49 to 1.00 A through the ideal geared motor. The original [correction limits](../AUTHORITY.md) use these same endpoints for the requested torque. The settled positive-axis current request varies by less than 8 mA peak to peak.

This explains why gain alone may disappoint. It does not prove that any real gearbox has this much friction at rest. Efficiency under motion does not measure breakaway friction, elastic windup or memory near a reversal. Test those independently. At the modeled spring rate of 54.41 N·m/rad, one gf needs only 6.31 microradians of shaft twist. That is 0.041 of one motor encoder count after gearing. The position sensor cannot directly confirm that minute displacement.

## The electronics matter when the drive can move freely

We set just the transmission loss flag to zero. The spring, inertia, two sensor paths, commands, conversion delays and correction bounds stayed in place. Both axes kept running. This is a limiting case for diagnosis. The [separate original direct-drive angle trip](../DYNO.md) remains recorded.

| 720–800 ms, positive axis | Arm | FPGA |
|---|---:|---:|
| Delivered sine peak | 2.32 gf | 2.28 gf |
| Phase lag | 9.3° | 9.5° |
| Tracking error | 1.00 gf RMS | 0.312 gf RMS |
| Remaining ripple after removing mean and 50 Hz component | 0.952 gf RMS | 0.060 gf RMS |

The two solutions use different current measurement paths, arithmetic and pulse generation. This comparison does not isolate processor type. The [traces](../../../revc/force/evidence/settling.csv) give each half-millisecond block relative to the preload, including the range of 50 µs frame means. They omit electrical peaks within a frame.

## What ran

[Paired results](../../../revc/force/evidence/reference.csv) · [Friction removed](../../../revc/force/evidence/frictionless.csv) · [Reproduction](../../../revc/force/README.md)

Revision `e33eba8` supplied both inner current implementations. The test runs compiled Arm instructions in emulation and the existing FPGA logic in Verilator. A host calculation runs the same outer loop for both. It measures shaft torque through a modeled filter and uses a bounded correction. The load reaction comes from the plant. The processor axes run sequentially. The FPGA axes share an execution. These deterministic records reuse noise sequences and do not estimate yield. Both the original controller and the new tests remain simulations with [open protections](../../../VERIFICATION.md).

The new 0.8 s runs increase only the test length. A temporary Arm harness copy raises its 3,500-frame test-duration check to 16,000. The compiled control calculation stays unchanged. Every one of the original first 3,200 frames for each polarity, controller and axis must match byte for byte. The test suite also rejects changed trace hashes, a partial cycle, an unexpected stop and mismatched command scale. For a pure ramp, sine, offset and second harmonic it checks the expected projection and RMS decomposition.
