# Good electrical angle still allowed large torque errors

**Use an optional, bounded field correction and investigate a faster way to observe speed.** In 432 matched cases nominal torque control met the torque targets 15 times. A shaped, derivative-compensated current command with a slow speed filter raised that to 190. It also produced the worst transient in the comparison, 171% error in one update. All 72 sudden slowdowns missed the target with this setting. Do not ship this rule.

## Distinguish rotor shape from cogging

The [passive recordings](COAST.md) describe changes in magnet-generated voltage and torque **per ampere**. Separate torque at zero current, such as the rotor's preference for certain positions, is missing. [ODrive's anticogging guide](https://docs.odriverobotics.com/v/latest/guides/anticogging.html) describes a different position correction, a default six-minute calibration and the stability penalty from inaccurate or delayed angle. A drive could need both corrections. Gravity, friction, stiction and load-side hysteresis add further terms.

[Phase current modulation by Jędryczka, Danielczyk and Szeląg](https://pmc.ncbi.nlm.nih.gov/articles/PMC7219577/) and [voltage compensation by Nakao and colleagues](https://www.jstage.jst.go.jp/article/ieejjia/advpub/0/advpub_20003337/_article/-char/en) provide relevant precedents. [Kasper and Golovakha](https://www.mdpi.com/1996-1073/13/23/6184) tested an alternative current transformation with a slotless wheel machine near 1.5 µH per phase and a gallium nitride bridge. The following work uses our own control law and different motors. It makes no comparison with those authors' measured performance.

A moving magnet generates a voltage that opposes the drive. Four additional spatial harmonics, signed orders −5, +7, −11 and +13, create a varying component H in the rotor coordinates. At 144 rad/s and twenty pole pairs the fundamental reaches 458 Hz. The first two extra terms produce six cycles of disturbance every electrical turn, or 2.75 kHz. A 1.1 kHz current-loop gain setting alone may be too slow.

- Predict voltage from measured speed and the fitted field. The extra feedforward vector is the nominal speed voltage times H.
- In the target option add a current change δ = I × (1/(1 + real(H)) − 1), clipped at ±20% of the nominal amplitude. Reserve this headroom before forming the command.
- Changing current by δ also needs voltage. Apply Rδ, L times the desired change per carrier divided by carrier duration, and a cross-axis rotation correction. The [implementation](../../reve/controller/field.h) uses a scalar tuning inductance. The plant retains unequal direct and transverse inductances.
- Heavy smoothing reduces voltage injected by encoder noise. It can leave the drive applying speed voltage long after an actual slowdown. Filter only that term for this comparison.

## Simulate the voltage the motor actually receives

The [selection run](FIELD-TEST.md) uses matched synthetic field, encoder and switching errors on six nominal parameter sets. Host C code executes [wire decoding, angle prediction, current acquisition, control, timer quantization and phase mapping](../../reve/controller/cycle.h). A C++ model delivers **individual timed pulses** to three leads. Gains and current scale use assumed nominal values. The comparison bypasses the previously studied amplifier nonlinearity and independent trip. This is a winding test with imposed speed, including vibration and braking. It cannot show stability with a flexible load.

| Winding profile | Supply | Requested amplitude | Peak screen | Maximum speed magnitude |
|---|---:|---:|---:|---:|
| M83 | 37.8 V | 15 A | 60 A | 144 rad/s |
| D50 | 42 V | 14 A | 60 A | 475 rad/s |
| MJ | 32 V | 8 A | 25 A | 450 rad/s |
| GBM | 24 V | 0.34 A | 1 A | 26 rad/s |
| BW | 24 V | 3 A | 10 A | 11 rad/s |
| N34 | 48 V | 8 A | 24 A | 240 rad/s |

The controller samples 75 times per 50 µs interval, ending before the last of three carriers. The two-pole amplifier model uses 1.0 µs lead and 1.2 and 0.15 µs poles. The average represents about 42.0 µs before the new pulse sequence. Each serial sample is associated with its request, never the time software got around to reading it. A 10 ms encoder-only prelude precedes the first command. A stationary electrically open shaft or a moving source that has drawn no current up to this point is an ideal initialization. It does not demonstrate safe acquisition of a spinning motor.

| Control choice | Torque passes / 432 | Passes on a 1 ms moving average | Median torque error | 95th percentile error | Worst tick |
|---|---:|---:|---:|---:|---:|
| Ordinary | 15 | 71 | 6.84% | 22.95% | 98.97% |
| Predict extra field voltage | 13 | 72 | 5.50% | 20.46% | 98.06% |
| Also change the target | 80 | 214 | 4.28% | 20.23% | 102.40% |
| Also predict voltage to change current | 97 | 225 | 3.31% | 20.19% | 90.30% |
| All corrections, speed filter 0.05 | 188 | 258 | 1.66% | 20.73% | 135.16% |
| All corrections, speed filter 0.0125 | 190 | 253 | 1.67% | 17.43% | 171.31% |
| Ordinary, ideal speed and angle | 36 | 142 | 4.54% | 16.47% | 53.76% |
| All corrections, ideal speed and angle, no filtering | 330 | 368 | 0.352% | 2.96% | 16.18% |

Errors compare the electromagnetic torque **delivered per 50 µs interval** with the physical command I × K identified at setup. A pass requires ≤2% root mean square and ≤5% peak deviation over 100 ms after 20 ms settling. Median and 95th percentile describe trial-level root mean square error. The moving average has its own screen. No method exceeded the current ceiling in these trials. Ninety slow-filter runs clipped a voltage or pulse request at some point including startup. The slow-filter method met 72/72 at rest, 82/144 in steady rotation, 24/72 in reversal, 12/72 during vibration and 0/72 in the imposed slowdown. The ideal-angle comparisons intentionally expose the cost of sensing errors and cannot be selected.

[All 4,752 comparisons](../../reve/evidence/torque-selection.csv) · [By motion](../../reve/evidence/torque-motions.csv) · [By motor](../../reve/evidence/torque-motors.csv) · [Full data](../../reve/evidence/torque-cases.csv.gz). The recorded `rms_observer` diagnostic compares different windows with a linear time shift and is unsuitable as an absolute current test. `mag_correction_pct` records the largest mean q amplitude as a percentage of requested current. A result above 120% indicates an actual deviation even if the control correction stayed inside its request bound.

## Check the switching model with different state variables

The [main motor](../../reve/lab/rotation.hpp) solves the rotating two-axis current equations by implicit midpoint between every conversion, switch edge and refinement point. It interpolates a separately generated phase field. Its quadratic energy identity alone cannot catch a wrong physical sign. The [other solver](../../reve/lab/phase_replay.cpp) includes no project headers. It integrates the winding fluxes of three physical phases with fourth-order Runge–Kutta, recalculates the moving inductance matrix and phase coefficients, subtracts neutral potential and obtains reluctance torque from the spatial derivative of coenergy. Only the physical assumptions, waveform parameters and applied timer counts are common inputs.

[112 comparisons](../../reve/evidence/replay-accuracy.csv) include both phase orders, six motions, eight motors, 220 updates each, 100 ns maximum steps with a 25 ns comparison during the slowdown and fourfold refinement of the main plant. Maximum mean-axis disagreement was 0.176 mA, peak phase disagreement 0.159 mA and mean torque disagreement 9.04 parts per million of the target magnitude. With refinement they fell to 0.0715 mA, 0.0708 mA and 6.77 parts per million. Retain numerical regression limits of 0.5 mA and 20 parts per million for these cases only. Work imbalance was below 2.0 × 10⁻¹⁵ J per update. No transistor output capacitance, dead time, nonlinear saturation, contact or thermal drift is validated by that replay.

[Source register](../../reve/reference/field.tsv) · [Reproduction](../../reve/README.md)
