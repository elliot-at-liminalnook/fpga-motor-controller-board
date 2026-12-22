# A spinning load can overpower a current controller

**Set separate voltage and speed requirements for the move and for unexpected motion.** A 12 to 1 gearbox reduces winding heat at the same output effort. It also spins the generator 50% faster than an 8 to 1 gearbox at the same joint speed. At 36 rad/s output and 42 V, the [M83](MOTORS.md) simulations with the higher ratio reached **86.31, 99.74 and 101.09 A**. Each first crossed 72 A during the 35 ms acceleration with zero current requested. The last two stopped with a sample fault. Active current control alone cannot guarantee this limit.

[Protocol](OVERRUN-TEST.md) · [drive data](../../reve/evidence/overrun-runs.csv.gz) · [C decisions](../../reve/evidence/overrun-veto.csv.gz) · [stops](../../reve/evidence/overrun-stop.csv.gz) · [current traces](../../reve/evidence/overrun-signals.csv.gz) · [fresh challenge](ENVELOPE-TEST.md)

## Give the motor room to change the current

When the motor rotates it induces a voltage. The switches need enough voltage to oppose that generator **and** change current through the winding. Reserve 16% of the supply span for the existing pulse restrictions. On device 9790 at 12 to 1, the [host calculation](../../reve/controller/rotor_room.py) proposed up to 25.09 rad/s at the joint for the 40 A job and 28.25 rad/s with no effort. At 8 to 1, the corresponding 60 A and unloaded estimates were 35.40 and 42.37 rad/s. A smaller pulley or different motor can be a better answer than field weakening. These values depend on a specific calibration.

For each pair of windings the host projects the calibrated [generator voltage](COAST.md), phase resistance times current and rotating inductive voltage onto the line joining the phases. It checks both directions of motion, both signs of requested effort and the end points of the current and inductance intervals. The maximum of the absolute linear expression on each interval occurs at an end point. Between 720 sampled angles it allows for the maximum derivative times half a step, including the measured harmonics. It adds the unresolved counter-rotating fundamental to the uncertainty. Tests independently evaluate all three individual phase voltages and compare an ideal sinusoid to the quadratic solution. This steady calculation assumes zero direct-axis current and bounded data. It excludes current ramp, sampling, saturation changes, gear strength and thermal permission.

## The simpler approximation looked good until the winding changed

All 54 [gate supply](FLOATING.md) stress drives reproduced with identical sample counts, peaks, clipping and reasons. On another 456 runs using six new device draws (9800–9805), 33.6 or 42 V and four motors, 241 completed within the current and tracking criteria. The others include 131 crossings of 72 A and 113 early stops, with overlap. Assuming a perfect sine admitted 222 of the 241 successful cases and none of the failures. Adding the magnetic profile, voltage reserve and winding margins reduced this to 170 of 241. This first sample alone favors the simpler estimate.

The [second experiment](../../reve/evidence/envelope-groups.csv) used eight new profiles (9820–9827) at 42 V near the transition, with actual magnet and winding changes **after** calibration. In each entry the first number gives admitted drives, the second gives those admitted that would fail without a veto. Failure includes an early stop, more than 72 A in a phase, or root mean square current error above 1 A or 10% of demand, whichever is larger, after 2 ms in a steady segment.

| Admission model | Original, 108 usable of 136 | Warm, 80 of 112 | Strong, 101 of 136 | Outside, 5 of 112 |
|---|---:|---:|---:|---:|
| Nominal sine | 103 / 0 | 87 / 10 | 103 / 3 | 87 / 82 |
| Fitted wave only | 95 / 0 | 79 / 6 | 95 / 0 | 79 / 74 |
| Fitted and high resistance and inductance | 90 / 0 | 74 / 4 | 90 / 0 | 74 / 69 |
| Fitted with reserves | 78 / 0 | 62 / 2 | 78 / 0 | 62 / 57 |
| Add every worst magnitude | 39 / 0 | 31 / 0 | 39 / 0 | 31 / 26 |

The reserved case assumes 41.75 V minimum at the drive, 0.5 V withheld for correction, 1.30 times nominal winding resistance, 1.15 times inductance and an additional 5% of nominal magnetic strength. Warm uses 1.30, 0.55 and 0.95 respectively. Strong uses 1.30, 1.15 and 1.05. Outside uses 0.90, 0.55 and 1.20. The controller receives the original estimates in every case. Warm and outside target M83 only. Original and strong also include H, D50 and D63. At the reserved setting, no original, warm or strong admission crossed 72 A. Two outside admissions did. The warm misses came from a **tracking** problem, even without clipping in the scoring intervals. [Two independent runs](REBASE.md) examined this. Preserve the refused good cases as the cost of the proposal.

## Recognize excess motion even if the host is gone

The [local C check](../../reve/controller/speed_window.h) inspects eight 50 µs intervals of raw 14-bit rotation, rounds the threshold down and latches after three consecutive excesses. The replay adds a final complete 50 µs tick before removal. At the stricter limit it caught all 131 peak faults at least 3.30 ms early, but also stopped 14 of the 170 admitted requests. With the reserved unloaded limit, it still caught all 131 at least 2.35 ms early, and left the 170 alone. It stopped 23 other moves that did not exceed the unloaded speed. With the latter check, **zero additional stops** occurred on admitted original, warm or strong moves in the second experiment. One missing packet stopped every case. A shared frozen value fooled every speed check. Preserve [independent movement monitoring](RIM.md), bus and current cutoffs, and an external load support path. This test runs the decision over captured inputs. It assumes correct transfer and action.

## Earlier removal reduced the extra voltage from trapped current

The [post-stop model](WITHDRAWAL.md) continues the external speed ramp through the target and observes another 4 ms. The 250 ns steps preserve the actual rotating current at exit and include winding energy, generator input and capacitor charge. In the 456 fresh runs, the unloaded rule made 250 cuts. Highest current after a cut was 20.48 A. Highest terminal voltage reached 62.59 V with 47 µF and 62.03 V with 470 µF. Waiting through the first tick above 72 A, then switching off, left up to 74.63 A and drove **12 of 131** cases past 65 V with 47 µF. The highest terminal voltage was 72.30 V. With 470 µF no such event appeared in this panel. A 62.5 ns refinement of 42 traces changed the peak terminal voltage by up to 0.160 V and phase peak by 1.41 mA. The energy residual stayed under 0.000000000001 J. This analysis omits fast wiring and switch spikes and assumes the local capacitor remains isolated. Forced motion can keep generating beyond the observation.

The next [supply test](SAG.md) is decisive. A correct speed can become excessive as the bus falls. A drive limited to zero torque can also generate. A host veto cannot keep an external load from accelerating an unpowered shaft.
