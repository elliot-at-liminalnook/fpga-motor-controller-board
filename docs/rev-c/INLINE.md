# A delayed current reading can reverse a gentle command

**Choose the sensor and the sampling times together.** A −50 mA request at 12 rad/s produced **+32.3 mA** with a plausible model of the amplifier's response to switching. The emulated processor believed it delivered −51.1 mA. This rules out relying on [seven spread readings](SAMPLING.md) alone in the heavy drive. A [different trigger](TRIGGER.md) improves the nominal result. The response of the real electrical path remains unverified.

## The simulated amplifier sometimes reports an old value

A shunt is a low resistance in the motor lead. Its voltage gives a measure of phase current. Each end can also move by nearly the full supply voltage when the drive switches. The [INA241A data sheet, pp. 15–16](https://www.ti.com/lit/ds/symlink/ina241a.pdf) describes an output hold during this disturbance. The distinction matters even when the output looks clean.

The [electrical model](../../revc/plant/inline.hpp) follows each phase terminal through half the bus voltage. It tests no hold, a 1 µs held output with continued internal tracking, and a held internal state. Each new hold needs 3 µs or, separately, 4 µs since the previous hold began. These approximate behaviors bound specific questions. They omit recovery glitches, amplifier saturation, differential pickup, internal thresholds and dependence on edge slew. They cannot establish a worst case.

The [476 trials](../../revc/evidence/frontend.csv) run the [Arm current function](PROCESSOR.md) on emulated instructions. An imposed speed fixture drives a switched motor model. Each command uses the last electrical revolution after the initial 200 updates for a moving mean, or the final 260 updates at rest. The timing comparison starts at 38 electrical degrees. It uses an idealized angle and edge capture, 48 V, 16 µH, 12 rad/s, no added noise and zero transfer inductance. Current means refer to the rotating component that produces torque. They do not measure force at the output.

| Switching rate | +50 mA, seven groups, no hold | +50 mA, seven groups, output hold | −50 mA, seven groups, output hold | +50 mA, two groups per switching cycle exactly at the extrema |
|---|---:|---:|---:|---:|
| 60 kHz | +45.03 mA | +134.55 mA | +32.30 mA | −12.69 mA |
| 100 kHz | +57.46 mA | +132.08 mA | +34.06 mA | −17.78 mA |

At 60 kHz, 1,092 of 8,127 primary samples fell inside the hold in the positive seven-group trial. At 100 kHz the count rose to 1,625. Even without a hold, the 60 kHz current fluctuated by 0.639 A root mean square around its mean when including switching. The 50 µs averages fluctuated by 40 mA. Judge mechanical ripple and small-force repeatability separately. Repeating 12 cases with a maximum integration step of 6.94 ns instead of 27.78 ns preserved their grades. Changes were below 3.7 mA in the mean and 0.094 A in the phase peak.

## The voltage across a shunt also depends on how quickly current changes

An effective inductance L between the voltage taps adds L times the rate of change of current. Division by the resistance R gives an apparent current of `i + (L/R) di/dt`. Package inductance and the voltage seen by those taps can differ. The [component source log](datasheet-log.md#a-fast-current-change-can-imitate-extra-winding-current) records the parts behind these trials.

| Synthetic job | Bourns shunt, 1% | Rating at 70 °C terminals | Published inductance | Primary amplifier scale after division | Primary range screened |
|---|---|---:|---:|---:|---:|
| Finger P | CSS2H-3920K-3L00F, 3 mΩ | 5 W | below 5 nH | 150 mV/A | ±9.67 A |
| Arm | CSS2H-3920R-1L00F, 1 mΩ | 8 W | below 3 nH | 33 mV/A | ±46 A |
| Heavy H | CSS2H-3920R-L500F, 0.5 mΩ | 9 W | below 3 nH | 16.5 mV/A | ±92 A |

The INA241A3IDGKR gain is 50. The P case uses a 3.3 V supply. Arm and H use 5 V and a nominal 0.66 divider into a 3.3 V converter. The screen uses the smaller output margin about mid-supply. It flags excess range and leaves the nonlinear behavior beyond it unknown. All three trials use a first-order amplifier with a typical 1.1 MHz bandwidth. The [secondary sensor comparison](NOISE.md) adds independent noise, bias and a second sensing element.

## Two circuit solvers confirm the size of the effect

A 1 A/µs triangular test traverses 0, +2, −2 and 0 A. With 0.5 mΩ and 2.9 nH, the unfiltered peak looks like 7.786 A. The amplifier alone reports a 7.642 A peak. Inserting a mathematically matched 5.8 µs input filter yields 1.898 A after amplifier lag. Setting that filter 20% low leaves up to 0.480 A of extra error against the filtered true current.

The [80 linear checks](../../revc/evidence/kelvin.csv) cover ngspice and Xyce at 10 and 2.5 ns maximum steps. An ideal series inductor driven by an abrupt slope change failed in Xyce. The rerun uses a 0.5 Ω parallel resistance across the source and solves the resulting finite response separately. Against the analytical solution the largest source discrepancy was below 0.40 µA and the amplifier discrepancy below 4.1 µA. This validates the linear arithmetic. The ideal buffer assumes no input loading, gain penalty or common-mode conversion. Use a measured frequency response including the shunt taps, filter, amplifier and converter to qualify a real circuit.

Reproduce with `python3 -B -m revc.native inline`, `python3 -B -m revc.kelvin` and `python3 -B -m revc.frontend`. The [electrical check record](../../revc/evidence/kelvin.json) and [instruction and stimulus hashes](../../revc/evidence/frontend.json) identify the simulation inputs. No hardware was tested.
