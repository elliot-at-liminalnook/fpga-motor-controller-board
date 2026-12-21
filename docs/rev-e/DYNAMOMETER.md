# Close the current loop with an independent winding

**The [first closed-loop comparison](APERTURE.md) tests sensing at imposed rotor speed.** It executes the C current and voltage calculations on the host. The rotating machine is a separate numerical plant. A dynamometer is a load that can impose a known motion during a motor test. This simulated one supplies or absorbs whatever mechanical power the test demands. It cannot demonstrate stability of an unsupported joint.

## Keep observations separate from truth

- The [controller](../../reve/controller/current.h) receives phase observations, a q-axis direction, a rotation rate, a request and a voltage estimate. A proportional and integral loop corrects errors in both rotating axes. The direction of positive q follows positive back voltage. The orthogonal axis in the direction of increasing angle is u = −d. Reserve 8% of pulse width at each rail. Clip the voltage vector, freeze accumulation during clipping and discard stored timer fractions on a stop. Any invalid capture or setup leaves an invalid output and a latched fault. A separate system must veto every output lacking permission.
- In [the test adapter](../../reve/lab/dynamometer.hpp) only the most recent prefix of the latest frame and the matching earlier tail are visible for that computation. For the endpoint comparison an extra sample closes the interval. Only already issued widths are available. These are requested widths. The plant alone sees the injected timing errors. Fixed case profiles may use the same nominal catalog numbers on both sides. The altered settings are explicit. The encoder gives an ideal timestamped direction and speed in this comparison.
- The [winding](../../reve/lab/switched.hpp) is a linear, nonsalient sinusoidal permanent-magnet machine with floating neutral. Use a fixed rail and centered pulses. Split at all terminal transitions. Within each segment the stationary current is a constant plus a rotating component plus an exponential transient. Integrate all three exactly in the rotating frame to score actual average current, resistive loss, shaft work and stored magnetic energy. The phase peak is the maximum at segment boundaries. Interior extrema or unmodeled fast transients could be higher.
- [The amplifier](../../reve/lab/transducer.hpp) receives the current plus its derivative times the shunt time constant. It has optional input and gain poles, an output hold and an additive transient with exponential decay. Solve both poles analytically at each reading. Quantize the clamped signal with an optional channel error and pseudorandom noise. A shared clock triggers all three channels. This initial model omits finite acquisition time, jitter, recovery from overdrive, aperture skew, channel crosstalk and covariance of analog noise. Independent electrical cutoffs are absent here. Do not infer their coverage from the software latch.
- [The compiled test](../../reve/lab/feedback.cpp) starts at imposed speed with zero winding current. Use two zero-request voltage predictions to prime the acquisition buffer. This is an artificial initial condition. It cannot authorize a spinning start. Apply zero through tick 99. Step to the target, discard 15 ms for settling and score 2,000 updates. Retain the worst rolling 20 consecutive update means. Count a refusal as a miss. Keep refusals distinct from wrong signs.

## Fix the conditions of the first experiment

Use [aperture.py](../../reve/lab/aperture.py). The four speed settings below are shaft speeds in rad/s. Include ±50 mA and zero, or ±5 mA and zero on the small fixture. Resistance includes the modeled series path. The same 0.705 rad electrical starting phase is deliberate. Broader evaluation needs fresh device lots and angles.

| Case | Resistance | Inductance | Motor constant | Pole pairs | DC bus | Shaft speeds |
|---|---:|---:|---:|---:|---:|---|
| M83 | 29 mΩ | 9.9 µH | 0.083 N·m/A | 20 | 37.8 V | 0, ±96, 192 |
| M83-low | 36.2 mΩ | 5.445 µH | 0.0747 N·m/A | 20 | 50.4 V | 0, ±120, 240 |
| H | 44 mΩ | 16 µH | 0.08 N·m/A | 7 | 42 V | 0, ±96, 192 |
| H-low | 44 mΩ | 8.8 µH | 0.08 N·m/A | 7 | 42 V | 0, ±96, 192 |
| P | 365 mΩ | 900 µH | 0.02 N·m/A | 7 | 24 V | 0, ±20, 40 |
| D63 | 44 mΩ | 24 µH | 0.055 N·m/A | 7 | 37.8 V | 0, ±144, 288 |

For [catalog motors](MOTORS.md) add 5 mΩ per phase to the published values. M83-low combines 30% higher motor resistance, 55% inductance and 10% lower magnetic strength at a different reduction. H and P derive from [synthetic profiles](../../revb/profiles.json). P uses an added 15 mΩ. These are research alternatives. They do not establish permitted motor speed, support, current or voltage. The small and heavy measurement ranges are ±9.6 and ±96 A. The configured command ceilings are 5 and 60 A. Use proportional gain 2π × 1,100 Hz × L and integral increment gain 2π × 1,100 Hz × R × 50 µs. Repeat the long-filter comparison at 0, 12 and 24 fixture speed for all 16 feature flags on M83, H-low and P with zero, the positive fine request and 30 or 3 A respectively.

## Budget the time after acquisition

A 168 MHz timer gives 4,200 half-period counts at 20 kHz. Divide by 1, 2, 3 or 5 for the four carrier rates. Use 42 MHz as the candidate converter clock. A full window is 2,100 such clocks. At 20, 40, 60 and 100 kHz switching take respectively 75, 84, 75 and 100 samples on each channel. The pair method takes two per switching period. Use the start of a low interval and the center of the high pulse. For the endpoint method, take the first plus the matching endpoint in the next period. Calibrate the assumed sample offset to zero for ideal sensing, or six converter clocks for the assumed 0.15 µs amplifier lag. The latter is a schedule target including acquisition. The ADC trigger may lead the hold instant.

The effective center is 37.5–50 µs old at output. The oldest reading can be older. The last included sample precedes the latch by 16.52–25 µs. That difference must accommodate conversion, transfer, computation and update. It is **not** processor headroom. Converting, buffering and time-stamping these groups, enforcing valid deadlines and reading an independent set of channels need separate verification. See [ST DS12288, pp. 138–147](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=138), [errata ES0430](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) and [C timing](../rev-c/SAMPLING.md).

## Challenge one sensor behavior at a time

The ideal case uses 16-bit quantization. Other cases start with 12 bits, a shunt time constant of 1 µs, a matching low pass, the 0.15 µs amplifier and independent 0.6-code root mean square noise. A 0.5 nH transfer inductance over 0.5 mΩ gives 1 µs. Treat it as an example. Input filters 20% low and high test dependence on the match. The hold cases freeze the output for 1 µs, allow another capture after 3 µs and keep the internal state tracking. See [TI INA241A, pp. 15–16](https://www.ti.com/lit/ds/symlink/ina241a.pdf#page=15). The alternate tests apply the following changes separately.

- Misconfigure resistance −20%, inductance +10%, magnetic strength +2.5% and rail −2%.
- Increase noise to 2.4 codes and add a sinusoidal static error with amplitude 1.7 codes and phase differing by one radian per channel. The uncorrected offset is intentional.
- Delay U/V/W rises by 80/110/120 ns and falls by 100/80/105 ns. These prescribed transitions ignore current polarity, dead time and parasitic charge.
- Add an abrupt +2 A equivalent at every rise and −1.2 A at each fall, decaying in 0.2 µs. Scale to one tenth on P. This probes coherent interference. No particular amplifier is expected to reproduce it.

One row uses a development stream derived from the motor, motion, carrier, condition and request index. Match that seed across estimators. Different sample counts change the stream consumed per unit time. The comparison is deterministic. It does not describe manufacturing distributions.

## Verify numerics before drawing conclusions

The [independent test](../../reve/tests/physics_unit.cpp) integrates three phase currents and both filter states in 120 single-pulse cases. Fourth-order Runge–Kutta steps are ≤5 ns. The largest discrepancies were 3.27 × 10⁻¹¹ A in the winding, 6.83 × 10⁻¹⁰ A at the sensor and 1.25 × 10⁻¹⁵ J in energy. Across the 10,800 trials the maximum per-tick energy discrepancy was below 1.4 × 10⁻¹⁵ J. [Controller unit cases](../../reve/tests/current_unit.c) check rotation, accumulation range, timer carry and refusal latching. These tests validate implementation consistency. They cannot validate the assumed real sensor.
