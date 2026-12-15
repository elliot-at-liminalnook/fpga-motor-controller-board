# A reusable test fixture could remove one sensor from each drive

**Evaluate a shared voltage reference during commissioning.** When the simulation used one calibration table per drive, all 1,440 estimates of total resistance were within 1.67% of the simulated value. A table shared across drives missed by up to 17.26% after accounting for supply and commanded timing. This is a reason to test a factory fixture before paying for permanent precision phase-voltage measurement. Keep the separate bus and branch protection.

## A good fit can still give the wrong answer

The controller requests voltage by changing the time each switch conducts. It does not know the exact voltage that reaches the winding. During the short gap between switches the phase current can charge device capacitance or move through a diode. Assigning all those losses to copper made the nominal resistance estimate 30.7% high for P, 57.6% high for the arm and 55.5% high for H.

The [comparison](../../revc/evidence/identified.csv) has 1,440 fits per method. Each method sees three motor sizes, three phase choices, ten electrical conditions and 16 repeatable measurement errors. This is a test grid. It does not estimate manufacturing yield.

| Voltage information used in the fit | Worst resistance error | Worst inductance error | More than 5% wrong in either | Of those, less than 2% voltage error on unseen data |
|---|---:|---:|---:|---:|
| Command alone | 118.00% | 2.50% | 1,440 | 462 |
| Plus a fitted correction for current direction | 63.11% | 2.02% | 1,440 | 1,194 |
| One lookup per motor class | 51.07% | 1.52% | 789 | 348 |
| Same lookup scaled with supply and programmed gap | 17.26% | 1.00% | 405 | 198 |
| Per-drive lookup, also scaled | 1.67% | 1.00% | 0 | 0 |
| Synchronized terminal measurement | 2.10% | 0.66% | 0 | 0 |
| Same measurement two carrier periods late | 8.34% | 25.64% | 960 | 54 |

The 5% and 2% screens ask whether a small voltage residual proves accurate parameters. They are study thresholds. A controller could compensate a wrong resistance with a different loss term and predict voltage well on new samples. Check independently against a known impedance. Even a voltage reference needs time alignment. A 33.3 µs delay seriously biased inductance on H.

## The estimator separates hardware calibration from motor testing

1. The [three-leg switching plant](../../revc/tools/identify.cpp) holds the shaft fixed. Each 60 kHz cycle has three independently timed legs. A balanced voltage excites one phase against the other two. The test uses ten voltage levels in sequence. Each lasts approximately four nominal electrical time constants.
2. A separate reference specimen has 7% more winding resistance and 10% less inductance. The simulated reference measures current and integrated phase voltage at nominal bus voltage. Subtract that voltage and the nominal conducting switch drop from the command. Store the median difference in absolute current bins of 1/256 of span. Reuse odd symmetry for the other direction. The [resulting curves](../../revc/evidence/drive-error.csv) come from one phase and a separate noise seed.
3. The [estimator](../../revc/identify.py) can reuse the nominal curve or the curve for the simulated unit. It multiplies the lookup voltage by the bus ratio and programmed gap ratio. It scales the current coordinate by the gap ratio divided by the bus ratio. This approximation assumes the amount of charge to move is proportional to voltage. It uses the commanded timing. It cannot see an unreported change after calibration.
4. Sample current once per carrier boundary, then average adjacent endpoints. Sum over 64 periods for P, 24 for the arm and 8 for H. Fit average voltage to mean current times resistance plus change in current per second times inductance and a constant offset. Use the first six segments. Score the four remaining segments separately using root mean square voltage error divided by the root mean square reference. The target resistance includes winding, wire, shunt and conducting switch. A direct terminal measurement excludes the switch, so the estimator adds its nominal resistance.
5. The [instrument model](../../revc/identify.py) quantizes current to span divided by 1,638.4. It varies gain by ±0.25%, zero by ±0.25 code and adds Gaussian noise of 0.3 code standard deviation. Integrated voltage uses 0.5 mV steps, ±0.2% gain, ±1 mV offset and 2 mV standard deviation. These demanding assumptions need a fixture uncertainty budget, common-mode rejection and a measured delay. Neither the board acquisition nor a physical instrument has reproduced these samples.

The electrical cases include nominal conditions, two coupled changes in winding and bridge resistance and inductance, gaps of 6 and 15 instead of 10 motor clocks, 55% inductance, 80% supply, 70% and 130% effective capacitance and an unreported 12-clock gap. The last three represent stable unit differences present when learning the individual table. Later changes of the same size would threaten that method too. The study assumes constant capacitance per case, a balanced linear motor and known supply. It does not identify saturation, a hot harness separately from copper, or the two inductances of a salient rotor.

## Calibration can produce substantial force

The [129 plant runs](../../revc/evidence/identification.csv) include 90 motor trials, 12 reference calibrations, nine timing refinements and 18 stopped attempts. The following maxima cover the 90 motor trials, excluding the separate reference job. Energy includes electrical losses and the remaining stored field. Output torque is a model estimate on a clamped shaft.

| Job | Time for all ten segments on one phase | Highest phase current | Largest modeled reaction | Highest energy |
|---|---:|---:|---:|---:|
| P | 96 ms | 0.851 A | 0.103 N·m | 0.0260 J |
| Arm | 36 ms | 3.926 A | 1.088 N·m | 0.0470 J |
| H | 14.67 ms | 12.453 A | 6.212 N·m | 0.0768 J |

The simulation refuses missing authorization and terminates for a canceled run, motion, excessive current, energy or lost feedback. The full trial screens are 0.001 rad of motor travel, 80% of trial continuous current and 0.35 J. Two injected failures use tighter current and energy screens to exercise abort. The slip case includes the independent mechanical energy that set the fixture moving at 1 rad/s. The test stops integration when a screen trips. It cannot establish actual shutdown latency, decay, allowable test torque or physical support. Do not auto-start identification during a robot boot.

## Check the simulation before trusting the fit

- The [closed-form test](../../revc/test/test_identify.py) uses an exact exponential current response. A separate check integrates the simulated winding voltage with the true current mean in each interval. That isolates estimator error from sensing error. The latter check requires errors below 10⁻⁷ percent and a full-rank fit. The energy balance limit is 10 nJ.
- An early uniform grid sometimes left an entire switching gap inside one step. The [refined mesh](../../revc/evidence/identification-step.csv) now aligns to switch edges and divides the off intervals into at least 2, 4, 8 and 16 pieces. From 48 to 96 base steps the largest H change was 0.203 mA and 24.6 µV. From 96 to 192 it was 0.0515 mA and 6.24 µV. Require changes below 6% of one current code and of the assumed voltage noise, falling by at least 65% per doubling. Refinement covers the nominal phase-U cases.
- Compare the [waveforms](../../revc/evidence/identification-trace.csv), [source log](datasheet-log.md#measure-drive-error-outside-the-controller) and [build manifest](../../revc/evidence/identification.json). Run `python3 -B -m revc.identify`. The method addresses a subset of [V5 and V6](../../VERIFICATION.md). It does not certify motor identity, phase orientation or hardware readiness.
