# The wheel tells us more after a short roll

**Keep the built-in incremental reader and Hall inputs as a candidate. Require independent wiring evidence.** A brief simulated movement reduced the largest initial field error from 31.53° to 0.98° electrical on 128 matched starts. At rest the same sensors do not reveal that precise angle. A swap hidden from the voltage measurement defeated the movement check.

## Three sensors answer different questions

[ODrive lists](https://shop.odriverobotics.com/products/botwheels) two incremental signals and three Hall inputs on the BW0124_x2. Each count measures a small change. The Hall signals identify one of six magnetic sectors. Voltage generated at the open terminals reveals where the magnetic field actually lies as the wheel turns. The model adds three bipolar voltage measurements. It does not assume the commercial motor ships with them.

The [turn experiment](WHEEL-COUNT-TEST.md) used six marked revolutions per simulated device. Four taught it the electrical order, number of pole pairs, current-to-torque estimate, encoder direction, winding harmonics and Hall transition angles in both directions. Two unseen turns checked the fit. Each operating point used only voltage, time, Hall states, counts and an externally supplied direction. Assembly errors, wiring and torque truth stayed in the plant.

- On 16 challenge devices, all acquired 15 pole pairs. The largest unseen Hall edge error was 1.76° electrical. Direction-dependent edge shifts of 0.3–1.5° and placement errors up to 4° are test assumptions. The motor vendor does not specify these bounds here.
- On 262,144 starts covering both previous motion directions, initializing at the sector center produced an error up to 34.51°. All produced positive calculated initial torque per ampere. At 689 starts it was below 80% of nominal, as low as 75.16%. The comparison includes the synthetic phase harmonics. It omits current-loop dynamics.
- The fit refused all 16 devices in each of six injected conditions, including a cut signal, timing shift in the Hall pattern, incorrect count scale and single-run lead changes. Reversing all measured voltage signs gave a repeatable but backwards calibration. A separate polarity check caught 16/16 isolated inversions. It missed every one if its reference shared that reversal. A later two-sector change of the Hall harness produced **255,424 wrong-sign starts** under the old valid profile.

[Angle table](../../reve/evidence/hall_start-summary.csv) · [Calibrating the sectors](../../reve/controller/sectors.py) · [Grid and adversarial evaluator](../../reve/lab/hall_start.py)

## Require a crossing and compare the electrical field

The [short movement experiment](MARKED-TEST.md) used 16 different devices and eight starting points per device. A roll of 8 mechanical degrees spans 120 electrical degrees on this motor. During the 60 ms passive observation the controller subtracts the field rotation indicated by the count, averages the remaining voltage direction and corrects for the winding pattern. An electrical degree describes this angle. Fifteen electrical degrees correspond to one degree of actual travel here.

| Input at 8° | Consistent voltage and changes seen | Also require a timely crossing | Opposite initial fundamental torque among the second group |
|---|---:|---:|---:|
| Clean | 128 | 128 | 0 |
| Frozen Hall lines | 128 | 0 | 0 |
| One or two sectors late, separately | 0 each | 0 each | 0 |
| Cyclic phase change or two phases exchanged at the taps | 0 each | 0 each | 0 |
| Count direction, line polarity or direction mark changed alone | 0 each | 0 each | 0 |
| Corresponding phase and sector rotation | 80 | 80 | 0 |
| Two motor wires swapped beyond the taps | 128 | 128 | 65 |
| Shared voltage inversion or shared direction mistake | 128 each | 128 each | 128 each |

A 1° roll gave a deceptively good maximum phase error of 0.89° on clean devices. Sixteen swapped-phase cases still passed that voltage check. The explicit crossing rule refuses that short a roll. The coherent rotation can preserve initial torque while changing the association of individual Hall errors with their physical sectors. It still invalidates harness identity.

The verdict predicts consistency only. A witness must cover the same installed path that will carry torque. If a different connector can change between observation and drive, invalidate the evidence. Keep an independent movement sign and inhibit unconfirmed setups. A moving balance platform cannot count on a free roll each restart. A stationary alternative must independently establish sign and budget for coarse torque or add a known absolute reference. No external test hardware, procedure or energization is approved.

[11,648 generated records](../../reve/evidence/marked-roll.csv.gz) · [Summary](../../reve/evidence/marked-summary.csv) · [Estimator](../../reve/controller/witnessed.py) · [Fault regression](../../reve/tests/test_sectors.py)
