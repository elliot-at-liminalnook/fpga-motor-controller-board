# Keep the fast stop independent and give normal motion more headroom

**A 46 A request retained 92.2% of the 49.9 A push torque and avoided the modeled nuisance threshold on 64 fresh motions. A mistimed electrical disturbance still defeats shutdown.** The result qualifies a research setting on one motor and one short source path. Do not offer it as a motor rating or a protective limit.

## The economical driver doubles estimated switching heat

[The test](SECONDS-TEST.md) fed the integral of each transition voltage back into the physical plant. For example, an edge that delivers less voltage than an ideal step is equivalent to a later step for the winding. The controller saw its ordinary current and angle inputs. Only the simulated plant used the measured-in-model delays. Separate energy tables charge the two power transistors for transitions. The winding cannot reproduce nanosecond pin spikes from these equivalent steps.

The three models share 38, 42 and 46 V rails, 125 °C and 69 signed current levels per voltage. Of [729 circuit calculations](../../reve/evidence/volt_seconds-attempts.csv.gz), 621 built the tables. Twelve additional points per model used two time steps and two solvers. [Interpolation](../../reve/evidence/volt_seconds-comparisons.csv) missed by at most 0.191 ns and 0.052 µJ per event against targets of 3 ns and 2 µJ. Numerical agreement tests implementation. It cannot validate the simplified output curves.

| Fresh 42 V cases at 49.9 A | Phase peak | Peak ripple | Bridge switching heat | Potential early stops |
|---|---:|---:|---:|---:|
| Earlier simple model | 60.37 A | 8.39 A | Unmodeled | 9/32 |
| Simple model with changed timing | 60.41 A | 8.42 A | Unmodeled | 9/32 |
| LMG1210 reference | 60.52 A | 8.70 A | 3.53–3.64 W | 9/32 |
| LMG1205, 11 Ω, upper supply 4.13 V | 60.63 A | 9.06 A | 6.86–7.05 W | 9/32 |
| Same, 5.25 V, gap 8 ns longer | 60.67 A | 9.19 A | 6.27–6.44 W | 9/32 |

The [344 runs](../../reve/evidence/area_drive-cases.csv.gz) include the earlier eight devices and eight fresh devices 12630–12637 at both signs of 24 rad/s and at 55% and 100% inductance. All five alternatives completed the ordinary source screen. The finer integration moved phase peaks by ≤0.020 A and switching heat by ≤0.00042 W. The source omits this heat, equivalent to up to 0.168 A at 42 V in the fresh group before supply losses. Add conduction, gate, sensor and conversion losses separately. The [multidrive source](PAIRS.md) has much less margin than one isolated drive.

## Limit the normal request before changing any detector

The [request sweep](REQUEST-TEST.md) kept the detector at its original setting and scored the central 15 ms of push. It retained the existing 30 A hold and braking, 8:1 M8325s, four ZU capacitors, short feeder and quarter current correction. The early threshold is 56.884 A. All 640 selection and 192 confirmation runs remain [available by request and inductance](../../reve/evidence/area_trim-limits.csv).

| New installations 12640–12655 | Early conflicts / 64 | Highest phase peak | Mean shaft torque | Relative torque |
|---|---:|---:|---:|---:|
| 49.9 A | 15 | 60.702 A | 4.145 N·m | 100% |
| 48 A | 4 | 58.598 A | 3.988 N·m | 96.2% |
| 46 A | 0 | 56.402 A | 3.822 N·m | 92.2% |

The 48 A setting cleared 32/32 at full inductance by only 73 mA. A low-current identification cannot establish the minimum inductance under load. Neither choice can be transferred to another motor or a shared feed without a new screen. Retention compares uninterrupted demands. The normal simulations flag possible stops without forcing the outputs off.

## A disturbance just before detection changes the answer

**Keep the electrical hold.** Use the [separate measured-in-model turn-off](RESISTOR.md) and the six erroneous bridge commands on the 32 fresh 49.9 A states. These are deliberately the stronger requests. Repeat each at the running rail and at 55 V. An independent continuous solution resolves threshold crossings, avoiding a change of verdict caused by rounding to a 5 ns grid. The [3,840 comparisons](../../reve/evidence/area_stop-exact.csv.gz) give these counts above 72 A while driven.

| Fault condition | 196 ns after comparison, out of 384 | 246 ns, out of 384 |
|---|---:|---:|
| Nominal disturbance assumptions | 0 | 0 |
| Sensor delay 500 ns | 38 | 57 |
| Double assumed noise | 6 | 29 |
| Differential inductance at 25% | 140 | 162 |
| Continuous adverse 200 mV shift | 384 | 384 |
| 1 µs disturbance at fault onset on nominal cases | 0 | 0 |
| Same pulse timed near detection | 197 | 210 |

The last two rows replay the nominal cases. They are timing variants, not separate independent samples. With 150 ns assumed sensing and 55 ns comparison, the total nominal delay is 401 ns. The [worst-slope bound](../../reve/evidence/area_stop-bounds.csv) reaches 71.433 A, leaving 52.6 ns. The longer case leaves only 2.6 ns. The simulated nominal powered peaks were 70.41 and 70.82 A. Passive continuation reached 70.45 and 70.86 A and less than 57 V for this isolated branch.

A disturbance at the initial edge can finish before the detector needs to react. One at the threshold can hide a dangerous rise. Measure the **signed** error at the comparator, its duration and common supply behavior over temperature and cable configurations before choosing filtering or a second diverse trip. Verify loaded inductance and simultaneous driver withdrawal. Reproduce deliberate late interference in a future separately authorized test. This model assumes working switches and a functioning veto. The [branch interruption](SHOCK.md), loss of support and welded switches remain separate failure paths.
