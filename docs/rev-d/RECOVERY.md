# Catching a slip and settling the object are different problems

**Resist the urge to keep raising the peak command.** In a stress test on 96 simulated pinches with the two-stage spring, a stronger command held 64 objects above the height limit but only nine passed every recovery check. Thirty-nine exceeded the permitted force. Damping, which removes energy from the bouncing object, helped without increasing the command. The damping needed for the best results depends strongly on the object.

## A controlled change isolates the cause

[Experiment](../../revd/recovery.py) · [7,488 paired outcomes](../../revd/evidence/recovery.jsonl.gz) · [inherited thresholds](../rev-c/force/affordable/PROTOCOL.md)

At 2.2 seconds, the fixture reduces friction so a balanced grasp would need 4.7–5.9 N per side to support the weight. Cap the remaining fraction at one. This is a diagnostic challenge using seed 603715807. It differs from the fixed 55% friction test and must never replace it. Each initial object and unit stays paired across interventions. All controls receive exactly the same history before the event. The detector sees the combined measured shear force, a noisy reading of how hard the object pulls down. It has no access to the object's friction or the event time.

| Two-stage spring | True rescues | Held ≥18 mm | Over 7.5 N | Trips | Over 2 mm sliding |
|---|---:|---:|---:|---:|---:|
| Baseline | 13 | 45 | 2 | 7 | 44 |
| Faster alarm | 19 | 54 | 4 | 7 | 38 |
| Faster alarm, cap 6.2 N | 24 | 36 | 0 | 2 | 56 |
| Faster alarm, 7.2 N at 600 N/s | 9 | 64 | 39 | 29 | 29 |
| Baseline, extra damping | 41 | 45 | 2 | 7 | 44 |
| Extra damping, faster alarm at 440 N/s | 52 | 58 | 4 | 8 | 37 |
| Same with 0.20 A assist | 52 | 60 | 2 | 9 | 33 |

All rows have 96 starts and 94 actual slides exceeding 20 µm. The counts overlap. Rescues require detection, an unchanged control free of false alarms, sufficient height, ≤2 mm accumulated sliding, ≤7.5 N per side, ≤8 mm mechanism travel, no trip and object speed below 1 mm/s after the 250 ms recovery interval. Settled speed alone improved from 44 to 86 of 96 when changing only damping. Two of 96 were uneventful by the movement threshold. A separate variant with a split surface registered two detections without gross movement. Preserve that distinction.

The original 4.5 N pinch increases toward 6.9 N at 240 N/s on two consecutive samples below 88% of the tracked value, with 2 ms reading delay at 1 kHz. The faster path uses one sample below 94% and 1 ms delay. At twice the assumed 10 mN readout noise a related fast variant generated two false alarms. Extra damping changes each contact from 2 to 12 N·s/m, limited by available friction. Extra current ends after 10 ms or is gated off when the observed force reaches 5.6 N. This did not improve total successes and adds monitoring risk. Do not grant it independent authority. Five other mechanisms, response details, voltage-source energy, sensor noise, false alarms, heat budget and failures are retained in the archive. Maximum absolute vertical energy imbalance was below 1.6 × 10⁻¹¹ J. Energy closure checks arithmetic. The actual material law remains uncertain.

## Is 12 N·s/m physically plausible?

[Frequency analysis](../../revd/shear.py) · [impedance results](../../revd/evidence/shear.json)

Model the object as a mass between two parallel sideways springs. Angular frequency is the square root of total stiffness divided by mass. These 96 cases give 20, 30 and 40 Hz at the 10th, 50th and 90th percentiles. For one side with typical stiffness k and angular frequency ω, damping b needs a loss factor bω/k. The loss factor describes how much energy a material dissipates relative to what it stores. The median required here is **0.62**.

Zhang and colleagues measured Ecoflex-30 in **compression** at 25 °C and 0.5% oscillatory strain. [Supplement §4, Figure S7, pages 18–19](https://misseroni.dicam.unitn.it/wp-content/uploads/2025/09/2025_PNAS-Acustic-SI-Appendix.pdf#page=19) suggests roughly 0.13 at 30 Hz. Applying the plotted losses directly to our effective contact stiffness gives a median 2.48 N·s/m. These are approximate manual readings, not a tangential test. The [separate slow compression data](RUBBER.md) cannot verify rapid shear damping.

[Sorbothane data sheet 101, page 1](https://www.sorbothane.com/wp-content/uploads/101-sorbothane-material-properties.pdf) lists loss factors 0.80, 0.64 and 0.36 at 30 Hz for 30, 50 and 70 Shore 00. We fitted a spring plus seven relaxing elements with nonnegative stiffness to estimated complex Young's modulus. Use the listed dynamic modulus at 10% compression as magnitude and static stress at 10% divided by 0.1 as a provisional equilibrium modulus. Use 85 kPa as an extrapolation for silicone. The maximum relative fit error at the sampled points is 2.0%, 0.7%, 0.1% and 11.1% respectively for silicone, soft, medium and firm urethane. Treat the firm fit cautiously. These calculations do not establish material interchangeability, durability or combined tension and compression.

An incompressible bonded layer in simple shear has roughly a third of the tensile modulus. Its stiffness scales with area divided by thickness. Put the object and layer in series, adding their inverse complex stiffnesses. Evaluate the imaginary part of the result divided by ω at the original frequency to compare equivalent damping.

| Layer | Nominal area × depth | Estimated static shear strain at 1.77 N | Object as compliant as original interface | Object four times stiffer |
|---|---|---:|---:|---:|
| Silicone | 200 mm² × 2 mm | 31% | 0.60 | 1.59 |
| Soft urethane | 144 mm² × 3 mm | 59% | 2.74 | 12.31 |
| Soft urethane with 1,800 N/m guide | 100 mm² × 3 mm | 24% | 2.27 | 8.87 |
| Medium urethane | 100 mm² × 3 mm | 28% | 2.05 | 11.06 |
| Firm urethane | 100 mm² × 3 mm | 7% | 0.96 | 6.83 |

The last two columns are median estimates in N·s/m. The actual shear strains can be far outside small-amplitude measurements. The 59% case is a warning. A soft object can absorb most of the displacement, leaving the damping layer little to do. Keep the original model as one comparison. The proposed layer must sit on a floating shoe with a separate normal load path for the normal contact law to stay unchanged.

## A different contact law finds a numerical trap

**Hold the ranking until the switch from sticking to sliding converges.** The [alternate contact](../../revd/visco.hpp) puts an elastic object surface, a set of seven springs with viscous relaxation and a friction-limited interface in series. The time integrator records loss from discrete integration separately from interface work and viscous heat. It solves the two contact forces and object impulse together while the original motor, normal electronics and control still run at 20 kHz.

The [development test](../../revd/polymer.py) uses 96 new pairs (seed 801738613), the faster 440 N/s response and the same diagnostic friction schedule. It produced [2,412 completed cases](../../revd/evidence/polymer.jsonl.gz). With the original 50 µs time step, changing the nominal contact from a simple spring with 2 N·s/m damping to 12 N·s/m increased true rescues from 32 to 55. The medium urethane layer produced 46 with an object shear stiffness equal to the old total and 53 at four times that stiffness. The 200 mm² silicone layer produced 3 and 26 respectively. Neither test measured an actual pad.

At four substeps, 168 selected comparisons agreed on pass or fail but the worst sliding change was 0.753 mm. At 16 substeps three of 36 results changed, with up to 2.282 mm difference. Pair 10 changed in all three tested materials. For medium urethane the estimated minimum height crossed 18 mm from below. The artificially lost energy on pair 9 increased from 0.030 to 0.130 mJ as the step grew finer. This is an adverse result despite vertical energy residual below 2.2 × 10⁻¹⁰ J. An energy ledger can balance even with incorrect switching behavior.

## Resolve the sliding transition before ranking two good coatings

**A numerical transition was responsible for several apparent wins.** The [resolution experiment](../../revd/convergence.py) repeats the old switch and changes it separately from material stiffness, damping and control. Across [5,184 trials](../../revd/evidence/convergence.jsonl.gz), every vertical energy check passed. With the original discontinuous rule, six of 36 verdicts changed between one and 64 substeps. Pair 1 on silicone moved by an additional 18.73 mm at the coarse resolution. Even 16 versus 64 changed three verdicts. Using the same friction coefficient for sliding and sticking made the largest one-to-64 difference 0.00088 mm. This control omits plausible changes in friction.

The alternative tracks an interface strength between zero and one. A resting surface heals toward one. Sliding depletes strength in proportion to absolute sliding speed and inverse characteristic distance. Friction moves between the kinetic and static values with this strength. [Rubino, Rosakis and Lapusta](https://rosakis.caltech.edu/downloads/pubs/2017/192_Understanding_Rubino_Nature%20Comm.pdf) discuss slip weakening and rate effects in a different contact system. That motivates testing competing laws. The lengths and healing times below are our hypotheses for discrimination. None comes from measured fingertip contact.

| Slip length / recovery | Changed verdicts, 16 vs 64 of 36 | Worst slide change, mm | Rescues on silicone / medium / supported at 4× stiffness, each of 96 |
|---|---:|---:|---:|
| 5 µm / 30 ms | 0 | 0.00518 | 23 / 53 / 53 |
| 35 µm / 30 ms | 0 | 0.00081 | 23 / 54 / 54 |
| 150 µm / 100 ms | 0 | 0.00093 | 29 / 59 / 59 |
| 35 µm / 1 ms | 0 | 0.04590 | 29 / 77 / 76 |

Each material column uses four substeps on the larger sample and the diagnostic friction change. With the 35 µm / 30 ms law, changing from one to four substeps changed one of 288 verdicts at 4× stiffness and zero of 288 at the original stiffness. Preserve the loss of pair 18 on silicone despite only 0.0024 mm difference in sliding. The change to ordinary object stiffness brought silicone down to one success versus 47 and 48 for the other two. The trend is stronger than the difference between the two alternatives. The study varies vertical contact resolution only. It does not establish convergence of the 20 kHz normal contact or the split between the two models.
