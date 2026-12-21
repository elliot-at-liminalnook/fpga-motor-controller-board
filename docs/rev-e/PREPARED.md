# Move computation out of the last four microseconds

**Keep the fast current response and the full motion estimate.** On six new device draws the simplified 480 MHz candidate passed **965 of 1,008** imposed-motion tests. The original, more expensive calculation passed 973. The controller using an encoder and a simpler speed update passed only 862. [The schedule](SCHEDULING.md) gives one fast processor a plausible route to a single axis, subject to actual timing and independent fault containment.

## Save the part of the calculation that still needs new data

The [original implementation](DISPATCH.md) waited for a sample to start a long calculation. The [new C code](../../reve/controller/prepared.h) checks an immutable motor profile, builds 128 entries over one sixth of an electrical turn and interpolates the periodic field and current factors. It predicts the axes at sampling and actuation, prepares voltage and the charge needed to switch the transistors, then waits for current. It uses three signed sums. It drops the fast time moment, approximates the field over the shorter interval and uses a simpler speed gradient. Width quantization error carries into the next pulse. The charge calculation is checked against both edge delays over four assumed devices and 6,401 signed currents per voltage.

The 20 kHz update still needs all 75 sets of current measurements. The [second change](../../reve/controller/advance.h) moves voltage history, field projection and known terms of the filter into the time after the second voltage decision. The triangular observation uses the previous tail and two issued voltages. It cannot use the upcoming third decision. The encoder, fresh current change and new command still arrive at the normal boundary. A regression poisons the unused historical slot. Other tests break the stored sequence, remove permission, corrupt the state, skip steps and send invalid readings. A retry must stay inhibited. A streaming restart controller is outside this test.

## Compare unscheduled and scheduled results separately

[Declared comparison](SPLIT-TEST.md) · [Development](../../reve/evidence/prepared-modes.csv) · [Selection](../../reve/evidence/allocation-comparison.csv) · [Challenge](../../reve/evidence/held_cpu-modes.csv)

Selection used 224 motions per alternative on four separate devices (4200–4203). A method needed a full clean selection set, timing headroom, then good torque and raw step counts. Here clean means eligible without reversed mean torque. It cannot waive a fault test. Retain the highest ranked small-processor failure as a comparison. The challenge used device IDs 4380–4385, eight motors, three switch models and seven motions. It included another 23 conditions on rotating switch assignments. The simulator completed 10,560 attempts and 270 step tests across five configurations. It charges no automatic time penalty for a missed schedule. Those implementations are physically informative upper comparisons.

| Implementation | Timer clock | Short samples | Tuning | Torque /1,008 | RMS error p95 | Raw steps /48 | Every pulse /48 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 168 MHz | 12 | 3,820 Hz | 973 | 1.403% | 12 | 12 |
| Original | 672 MHz equivalent | 12 | 3,820 Hz | 973 | 1.371% | 22 | 19 |
| Prepared, simplified speed | 672 MHz equivalent | 8 | 3,820 Hz | 862 | 4.164% | 16 | 12 |
| Prepared, full observer | 480 MHz | 8 | 3,820 Hz | 958 | 1.952% | 18 | 12 |
| Prepared, full observer | 480 MHz | 12 | 3,150 Hz | 965 | 1.553% | 24 | 20 |

As in [the fast trial](CARRIER.md), grade mean electromagnetic torque per 50 µs against the calibrated target, require ≤2% root mean square (RMS) and ≤5% peak error after 20 ms, and count every refusal or current ceiling violation as a miss. The [raw step test](WINDOW.md) counts both mean and endpoint through both directions, overshoot and limiting. The 12-sample full observer limited 11 of 48 large steps and all six quarter-amp wheel tests. Results use the **same synthetic converter codes** including device and sampling errors. The cost of extra per-code calibration is a separate test. No credit here for improving converter linearity. The comparison changes timer, observation and law together. The first two rows isolate the timer.

## Freeze the signal while continuing to send packets

**There is still no fault containment in this trajectory test.** The last row passed all 720 steady, reverse, rest and abrupt slowdown trials. It missed two vibration cases and **41 of 144** one-tenth torque tests. At four percent command 4/48 trials reversed the mean torque at least once. It passed 24/48 at 1,660 Hz vibration and 26/48 with 90 µs extra lag. It missed all 48 for each of the warmer motor, half-scale current, frozen encoder and frozen current cases. Frozen encoder reversed torque every time without a ceiling crossing. Frozen current exceeded the ceiling every time. Neither a faster processor nor agreeing with the angle sensor establishes physical torque.

[Per condition](../../reve/evidence/held_cpu-tasks.csv) · [Motor groups](../../reve/evidence/held_cpu-motors.csv) · [Step details](../../reve/evidence/held_cpu-raw.csv) · [Full trial file](../../reve/evidence/held_cpu-cases.csv.gz) · [Manifest](../../reve/evidence/held_cpu.json) · [Rebuild](../../reve/README.md#schedule-the-prepared-current-loop)
