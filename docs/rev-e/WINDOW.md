# End the fast observation early and keep every sample elsewhere

**Twelve samples bought four more microseconds with one fewer torque pass in 1,008.** One or two central readings made raw current settling much worse. Keep all 25 observations per switching period for the angle observer and fault studies. Explore a second, shorter observation only for the fastest voltage decision. The [first processor replay](DISPATCH.md) still exceeds that time.

## The full-window motion score survives a shorter observation

This [new cohort](../../reve/evidence/windows_check.json) followed the [locked test](EARLY-TEST.md) after [the edge screen](WINDOW-TEST.md). All 16,896 attempts use 1.5 million simultaneous sets per second. Move the start and end of the short integration together. An even number puts its mean 333 ns later than the center of the switching period. Subtract that much time from the estimated lag. The 50 µs torque test uses the [same threshold and warmup](CARRIER.md). Count all limits and incomplete trials.

| Count and tuning | Latest midpoint to reload | Torque passes /1,008 | 95th percentile RMS error | Abrupt slowdown /144 | Light /144 | Full steps settled at 50 µs /48 | Settled every carrier /48 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 25, 2,070 Hz delayed | 17.00 µs | 770 | 3.06% | 42 | 80 | 20 | 18 |
| 25, 3,820 Hz | 0.33 µs | 968 | 1.68% | 144 | 104 | 13 | 12 |
| 16, 3,820 Hz | 3.00 µs | 964 | 1.65% | 144 | 100 | 12 | 12 |
| 12, 3,820 Hz | 4.33 µs | 967 | 1.56% | 144 | 103 | 13 | 12 |
| 12, 3,150 Hz | 4.33 µs | 967 | 1.58% | 144 | 103 | 14 | 13 |
| 8, 2,350 Hz | 5.67 µs | 952 | 2.01% | 144 | 89 | 18 | 17 |
| 2, 3,820 Hz | 7.67 µs | 933 | 2.50% | 144 | 69 | 4 | 0 |
| 1, 3,820 Hz | 8.33 µs | 856 | 12.21% | 144 | 18 | 0 | 0 |

The step test measures both the mean and endpoint after **each** upward and downward change. Require the error to stay within 2% of the change with at least 1 ms left to observe it, overshoot ≤15% and no limiting after the change. The step is 1 A or 35% of the nominal exercise, whichever is smaller. The table uses full size. For the 12-sample 3,820 Hz path, 12 of 48 full steps clipped. On the six extra 0.25 A wheel steps it still clipped all six. The delayed controller cleared all six. [Step details](../../reve/evidence/windows_check-details.csv) · [Summary](../../reve/evidence/windows_check-steps.csv).

At 12 samples and 3,820 Hz all 41 motion misses occurred at one tenth command. M83 passed only **1 of 18** light cases, MAD passed 5. Grading every switching period instead loses another nine nominal passes. The vibration sweep passed 48, 48, 48, 48, 36 and 24 of 48 at 105, 242, 417, 663, 1,000 and 1,660 Hz respectively. Under extra encoder lag of 90 µs it passed 24/48. At 4% command it passed 19. It missed all 48 after the resistance and magnet change, all with half-scale current, all with a frozen encoder and all with frozen current. Frozen angle reversed torque in every case with no current ceiling crossing. A stopped current reading exceeded the ceiling in every case, as early as the fourth 50 µs interval after injection. [By condition](../../reve/evidence/windows_check-duties.csv) · [By motor](../../reve/evidence/windows_check-motors.csv) · [Raw trials](../../reve/evidence/windows_check-trials.csv.gz).

## The dynamometer supplies the collision

The control loop tries to produce a steady positive torque on a moving shaft. A separate machine is implicitly imposing the speed. For example the mj5208 exercise slows from 450 to 67.5 rad/s. With [the MPAT model inertia](MOTORS.md) of 56 × 10⁻⁶ kg m² the rotor alone requires 14.28 N m of peak opposing torque to slow that quickly. The simulated drive commands only 0.218 N m in the **other** direction. The drive adds a median 5.53 J over the 120 ms trial. The rotor loses 5.54 J. An external fixture has to absorb 11.07 J including any mechanical losses. A clean torque trace here establishes useful disturbance rejection under forced motion. It cannot demonstrate a gentle collision.

| Winding | Reference torque | Inertia making peak slowdown torque equal that effort, kg m² × 10⁻⁶ | Inertial torque / reference at 417 Hz | At slowdown |
|---|---:|---:|---:|---:|
| mj5208 | 0.218 N m | 0.853 | 15.17 | 65.62 |
| GBM5208 | 0.110 N m | 7.48 | 1.73 | 7.48 |
| MAD 8318 | 0.758 N m | 9.91 | 13.65 | 59.03 |
| M8325s | 1.245 N m | 15.26 | unknown | unknown |
| D5065 | 0.434 N m | 1.61 | unknown | unknown |

Compute inertia times acceleration using the derivative of each speed curve. At abrupt slowdown the magnitude peaks at 0.425 times the initial rate divided by 750 µs. At vibration frequency f it reaches 0.05 times the full rate times 2πf. The first three ratios use model inertias only. For the other five motors the [load table](../../reve/evidence/imposed-loads.csv) gives a scale per 10⁻⁵ kg m². The [energy calculation](../../reve/evidence/imposed-work.csv) uses the actual integrated shaft work and the analytic change in kinetic energy. Rotor mass distribution, reflected arm inertia, elasticity, friction and contact must enter the next physical comparison. [Rebuild](../../reve/README.md#leave-time-to-use-the-current-measurement).
