# A smoother shaft can overload the cable

**Include the supply in the calibration problem.** At matched 40 A and 49.9 A demands, the existing torque correction reduced the worst simulated **sixth harmonic** from 11.25% to 1.69% of mean torque. It also caused four crossings of the 36 A early branch alarm. A new table balancing power and torque held the maximum to 2.91% with **zero crossings** in those 264 jobs. Keep that profile for investigation below 50 A. No supply, motor or cooling permission follows.

[Resonance experiment](BEAT-TEST.md) · [design rule](TRADE-TEST.md) · [new devices](WEIGHT-TEST.md) · [inlet and earlier failures](INLET.md)

## The motor can excite the protective inductor

The [old failure](../../reve/evidence/inlet-motion.csv.gz) at device 10064 has its largest input peak **17.6 ms into** a 20 ms push. The command was already steady. At 24 rad/s and 8 to 1, a shaft turns 192 rad/s, about 1,833 rpm. The motor has 20 magnet pairs so its magnetic field cycles 611 times per second. A small departure from sinusoidal magnet voltage can vary torque and power six times per electrical cycle. A fifth harmonic rotating backwards passes the forward field six times. A seventh harmonic rotating forwards does the same.

At the 2.45 µH and 704 µF comparison, the cable and capacitors exchange energy at about 3,832 Hz. A 3,667 Hz current variation is close enough to excite it. In the [pulse record](../../reve/evidence/beat-pulse.csv.gz), a **3.72 A** alternating component at the bridge became **17.75 A** at the inlet. This rides on about 27.7 A average. Peak cable current reached 45.62 A. Slowing the command to 4 A per tick still gave 45.61 A. Repeating the simulation with identical fundamental magnet strength, manufacturing draw and sensing, removing magnetic harmonics and recollecting calibration, gave 28.04 A in steady motion.

An independent linear transfer from actual bridge current to cable current predicted a gain of 4.767. In complex notation use Zc divided by Zc + Zline, where Zc is capacitor impedance with series loss and Zline includes feed inductance and resistance. The [192 fine comparisons](../../reve/evidence/beat-tests.csv.gz) fit the magnitude and timing within 0.006 A of that calculation. Each used the first complete 10 ms of the steady probe and a tapered window. Capture storage ends after that window. This validates the modeled circuit relationship. Real magnets, cable impedance, capacitor frequency response and vibration remain unmeasured.

In 66 other 60 A runs per alternative at 12–27 rad/s, the original passed the line, rail and winding comparisons in 52. Halving the step also gave 52. Three capacitors gave 54 and five gave 55. Changing the capacitance moves the resonant speed. A remote lead reduced the steady peak to 32.74 A but its voltage drop contributed to 48 misses. All 98 full torque-correction attempts across the wider sweep stopped on the independent 20% command reserve. A 60 A request leaves no room. The harmonic distortion here is a **synthetic challenge** on a catalog M83. The actual motor requires measurement.

## Change one table, keep the fast code

Magnetic shape measured during [passive commissioning](COAST.md) predicts a periodic change in generated voltage and torque. To smooth torque, ask for more current where the magnets pull less. Current also changes winding heat and stored magnetic energy. The term from stored energy is largest where the current changes fastest. That is why the right correction to smooth torque can make supply ripple larger.

The [new local profile builder](../../reve/controller/tame.h) computes a compromise once, before operation. It estimates the size and timing of a correction that cancels the power variation using the [linearized winding balance](TRADE-TEST.md). It mixes this with the original magnetic shape before inverting the torque coefficient. **25% weight** means one quarter of the power correction and three quarters of the torque correction. This uses an explicit positive design point of 192 rad/s and 45 A. Reverse motion uses the same table. It adds no samples, extra table or periodic instructions. The original position estimator, voltage prediction, ±20% correction reserve and current authority stay intact. Tests compare each entry against separate complex arithmetic and check that no other part of the plan changes. The immutable profile must still be validated and protected on a device.

The [420 selection trials](../../reve/evidence/trade-runs.csv.gz) included two identical inverse programs as a check. At 40 and 49.9 A, 20–27 rad/s, on six new assemblies, the 25% program was the lowest power weight passing [all 60 combinations](../../reve/evidence/trade-cards.csv). The original implementation and the zero-weight program agreed. Keep 49.9 A below the 50 A mathematical boundary because finite command units can round 50 A above the permitted value.

## The quarter-weight choice survived movement in both directions

The [new panel](../../reve/evidence/weight-jobs.csv.gz) has twelve more assemblies, two directions and eleven speed, load, harness and capacitance combinations. The comparison measures the amplitude at six times electrical frequency relative to mean motor torque during the final 15 ms of the push. The following variation column covers the following −30 A command. Motion direction determines which command sends energy back. Worst values in different columns may occur in different jobs.

| Program | Push variation | Following variation | Peak line | Peak winding | Both criteria out of 264 |
|---|---:|---:|---:|---:|---:|
| Fixed torque-producing current | 11.25% | 11.32% | 35.46 A | 53.44 A | 170 |
| Inverse torque | 1.69% | 1.58% | 37.83 A | 59.29 A | 260 |
| 25% power | 2.91% | 2.99% | 35.01 A | 58.41 A | 264 |
| 50% power | 4.26% | 4.60% | 32.55 A | 57.56 A | 264 |

Both criteria cover the predeclared electrical comparisons and push torque, including <7.5% at this frequency and within 2% of matched mean torque. **Only 262** of the 264 passed the separate speed and calibration screen. The inverse program crossed 36 A on four positive moves at 28 rad/s. On the earlier failed device retested separately at 49.9 A, fixed current, inverse torque and 25% power reached 36.44, 38.54 and 34.70 A respectively.

The preferred correction reduced the standard deviation of actual modeled motor torque on every fresh push, with medians of 0.174 and 0.0366 N·m before and after. Mean change stayed within 0.19%. Resistive losses increased in every case by up to **1.67 W**. The sixth component of cable current increased in 25 cases. Use 50% when electrical headroom earns the extra torque variation. Keep constant current when the required force is high or identification is poor. None of this measures output torque after a transmission.

The [48 abrupt source faults](../../reve/evidence/weight-stops.csv.gz) interrupted without a premature stop. With the 2 µs assumption, peak opening current was 98.86 A and phase peak 57.96 A. The near-limit timing and [switch transient](INTERRUPT-TEST.md) remain blockers. At 60 A and outside the tested range this result offers no protection. Next vary the magnetic map independently from calibration and measure the actual input impedance. Investigate speed exclusion or a damped feed if the improvement disappears.
