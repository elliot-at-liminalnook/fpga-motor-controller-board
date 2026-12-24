# Similar outrunner motors: measured heat limits

*Written 2026-12-23. Reading and hand arithmetic only. We measured nothing and ran nothing.*

*Corrected on 2026-12-23. Where this page and [REPORT](REPORT.md) differ, use REPORT. The maxon motor in finding 11 is missing from the 1.3 to 2.7 K/W range below. Scaled the same way, its rating gives about 5.7.*

## The answer

**Published tests make holding our load at 15:1 likely on expected values, with an open or metal-cased motor. The bad day is unproven, and a closed plastic case fails it.** All of them are on other motors. We found none on a motor of the M8325s's 840 g that separates winding from case.

**Our motor heat model has two guesses that err in opposite directions.**

1. **Cooling by weight is probably too kind.** We scale the path to air from one 646 g motor. On a 240 g motor, the same rule gives 2.9 K/W. The test gave 4.7.
2. **The standstill factor of 2 is probably too harsh in still air.** It assumes no heat is shared between the three windings. Published two-part models suggest 1.1 to 1.4, by our calculation.

Together they nearly cancel. For the M8325s, our model gives 2.55 K of rise per watt in the hottest winding. The published spread, scaled by us, gives 1.3 to 2.7.

**One number now decides the hold at 15:1.** The hottest winding may rise at most **2.7 K per watt on a bad day**, or 5.6 K per watt on expected values (our estimate, 40 °C air, 110 °C limit).

| Question | Best published answer | How sure |
|---|---|---|
| Winding to case, 240 g outrunner | 0.5 K/W bare, 1.1 K/W in a thin aluminium housing | Medium |
| Case to still air, same motor | 4.2 and 3.5 K/W | Medium |
| Whole motor or joint, time constant | 8 to 20 minutes | High |
| Winding alone, time constant | 13 to 65 s, poorly pinned down | Low |
| Air blown through or over the motor | Cuts total resistance 1.2 to 10 times | High that it helps, low on how much for us |
| Hottest single winding at standstill | **No published table found** | See finding 4 |

## Terms

- **Thermal resistance, K/W:** degrees of rise for each watt of heat. Lower is better.
- **Time constant:** the time to finish 63% of a temperature change.
- **Outrunner:** a motor whose outside turns. The windings sit on the still part in the middle.
- **Standstill factor:** how much hotter the worst winding runs when held still than the average winding would.
- **Bad day:** our pessimistic case, with a weak motor, 30% more winding resistance and twice the gear friction.

## What it would change in our design

- **Cool the motor, not only the drive.** The present fan is chosen for the moteus x1. The two forced-air gains in finding 8 are 1.42 and 1.20 times, or about 30% and 17% less resistance. `topics/PACKAGE.md:110` needs 30% for 13:1, so the weaker one is not enough.
- **Do not close the motor in a printed plastic case without airflow.** One such actuator measured 7.77 K/W. That is 2.3 times our weight rule. Scaled to our motor, it fails the bad day (hand check below).
- **Bolt the motor's still side to metal.** A thin aluminium housing lowered one U8 winding by 6 °C. A mounting plate with electronics lowered another by 9 °C.
- **Do not trust one winding sensor at standstill.** It may touch a cool winding. We estimate it could then read 4 to 18 °C low.
- **Do not spend the "too harsh" factor alone.** Lowering 2.0 to 1.2 without raising the cooling guess would be wrong.
- **Pulses are not the motor's problem.** We estimate under 2 °C for 200 ms at 46 A. Long holds are.

## Findings

**1. T-Motor U8 KV100, bare: 0.5 K/W winding to case, 4.2 K/W case to air.**
- *Conditions:* 240 g, 87 mm. 8 A of direct current through two leads for 65 minutes. The winding settled at 102.7 °C.
- *Time constants:* 12.9 s for the winding, 548.5 s for the motor.
- *Source:* [Lee, Pan and Rouse, "Empirical Characterization"](https://par.nsf.gov/servlets/purl/10297861), section II-C, Table I, Fig. 5.
- *Type:* measured, then fitted. *Confidence:* medium for the resistances. **Low for 12.9 s:** the camera recorded once a minute, so it could not follow a 13 s change.
- *Check:* heat is 8² × 0.186 Ω × 1.30 (hot copper) = 15.5 W. A rise of about 78 °C gives 5.0 K/W, against 4.7 published. We assumed 25 °C air.
- *Affects:* `studies/gearing/catalog.py:27`.

**2. The same motor in a thin aluminium housing: 1.1 and 3.5 K/W.**
- *Conditions:* same test, 230 g, 17 mm thick instead of 26 mm. The winding settled at 96.9 °C.
- *Time constants:* 65.0 s and 670.6 s.
- *Source, type:* as finding 1. *Confidence:* medium.
- *Meaning:* the housing doubled the inner resistance and lowered the outer one. The total barely moved: 4.6 against 4.7 K/W.
- *Also:* the fits imply winding heat stores of 26 and 59 J/K (time constant divided by resistance). The paper calls the two motors electromagnetically identical. So this part of the fit is not reliable.
- *Affects:* `studies/robotpack/pack.py:82`.

**3. The U8 inside a prosthetic knee: 3.9 K/W in total.**
- *Conditions:* 8 A through two leads for 70 minutes, 25 °C air, knee otherwise complete. With the mounting plate for its electronics, the winding reached 83 °C and the case 64 °C. Without it the winding reached 92 °C.
- *Source:* [Azocar and others, open-source bionic leg](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510), Results and Methods, "Benchtop testing", Fig. 3e–f. A [project poster](https://cps-vo.org/sites/cps-vo.org/files/cpsvo_file_nodes/An_Open-Source_Robotic_Leg_Platform_that_Lowers_the_Barrier_for_Advanced_Prosthetics_Research_0.pdf) adds a 486 s time constant.
- *Type:* measured. *Confidence:* high for the temperatures, medium for the poster's figure.
- *Arithmetic:* (83 − 25) / 3.9 = 14.9 W. The gap to the case is 19 / 14.9 = 1.3 K/W.
- *Meaning:* a real joint cooled this motor slightly better than a bare bench did. The knee used the U8-16 version, so this is not an exact comparison.
- *Affects:* `topics/PACKAGE.md`, `topics/LEGRATIO.md`.

**4. One hot winding: seen in published images, but not tabulated.**
- *Claim:* findings 1 to 3 already used uneven heating. Direct current through two leads of a delta motor gives one winding twice the current of the others.
- *Meaning:* its heat splits 4 : 1 : 1. That is the same split as our worst standstill angle. The thermal images show clearly hotter coils.
- *What is missing:* the papers report one weighted average, not the hot coil alone.
- *Sources:* finding 1, footnote 1 and Fig. 5; finding 3, Methods.
- *Type:* measured images; the factors below are our estimate. *Confidence:* medium.
- *Affects:* `topics/GEARING.md`, `studies/gearing/front.py:19`.

Our calculation: two thirds of the heat enters one third of the winding. That winding rises 2 × R(winding–case) + R(case–air). The average winding rises 1 × R(winding–case) + R(case–air).

| Motor | Winding–case | Case–air | Our standstill factor |
|---|---:|---:|---:|
| U8, bare | 0.5 | 4.2 | 1.11 |
| RI50 in plastic, no fan | 1.09 | 6.68 | 1.14 |
| U8, thin housing | 1.1 | 3.5 | 1.24 |
| U8 in the knee | 1.3 | 2.6 | 1.33 |
| RI50 in plastic, fans | 0.83 | 1.44 | 1.37 |
| maxon EC 90 flat, 90 W | 2.6 | 1.91 | 1.58 |

**The better the case is cooled, the closer the factor gets to 2.** That could explain why RobStride's ratings, taken on a large metal plate, imply 1.97. This model assumes the case is one temperature and ignores hot spots inside a coil. If the papers' average favours the hot winding, the true factors are lower still.

**5. A 0.77 kg actuator held almost exactly our load, and was still warming after 15 minutes.**
- *Claim:* 17.5 N·m at standstill, 7.5 A, 8:1 gear. The sensor in the stator read about 83 °C after 15 minutes. The shell's hottest point was 62.7 °C.
- *Conditions:* 22 °C air, no added cooling. At 9 A and 21 N·m it reached 100 °C in roughly 8 minutes.
- *Source:* [Quasi-direct-drive hip exoskeleton](https://arxiv.org/pdf/2004.00467), section VI-A, Fig. 10, Table III.
- *Type:* measured. *Confidence:* high for 62.7 °C. Medium for the others, which we read from the graph by eye.
- *Caution:* the paper calls 7.5 A nominal, but its curve had not levelled off. In our 40 °C air it would run at least 18 °C hotter.
- *Affects:* `topics/PACKAGE.md`: the 17.28 N·m hold is realistic, but not easy.

**6. moteus's maker measured three outrunners. Our weight rule fits only some.**
- *Source:* `vendor/moteus/docs/mpat.html:2767-2880` at `dfd74db6`, dated April 2025.
- *Type:* maker's measurement. *Confidence:* medium. The file does not say how the heat was applied or how the motor was mounted.

| Motor | Mass | Still air | Large desk fan | Time constant, still air | Our rule | Measured / rule |
|---|---:|---:|---:|---:|---:|---:|
| MAD8318 | 646 g | 1.516 | 0.311 | 1,115 s | 1.52 | 1.00 (fitted here) |
| be8108 | 230 g | 2.74 | 0.27 | 578 s | 3.02 | 0.91 |
| mj5208 | 192 g | 4.55 | 0.48 | 749 s | 3.40 | 1.34 |
| U8 thin housing (finding 2) | 230 g | 4.6 | – | 671 s | 3.02 | 1.52 |
| U8 bare (finding 1) | 240 g | 4.7 | – | 549 s | 2.93 | 1.60 |

- *Meaning:* two motors of about 230 g differ by 1.7 times. **Mass alone cannot predict this.** For the M8325s our 1.27 K/W could be 1.16 to 2.04.
- *Affects:* `studies/gearing/catalog.py:27`.

**7. A closed plastic actuator: 7.77 K/W, or 2.27 with two small fans.**
- *Conditions:* T-Motor RI50 (193 g) in a 482 g printed actuator. Its rotor is on the inside, so it is not an outrunner. Two 30 × 10 mm fans blow through ducts. Random voltages were applied to two leads for an hour.
- *Parts:* 1.09 + 6.68 K/W without fans; 0.828 + 1.44 with them. The winding's time constant is 20 s or 13 s, by our multiplication.
- *Source:* [Urs and others](https://arxiv.org/pdf/2202.12395), sections 2.3, 3.3 and 4.3, Tables 2 and 3.
- *Type:* measured, then fitted. *Confidence:* medium to high.
- *The authors add:* passive heatsinks were not enough, and legged joints need separate fans because they often push without turning.
- *Affects:* `topics/PACKAGE.md`.

**8. Two metal housings: fans gave 1.42 and 1.20 times better cooling at standstill.**
- *Claim, finned housing:* 1.25 W/K without fans and 1.77 W/K with 4.2 W of fans, or 0.80 and 0.56 K/W. Continuous standstill current was projected to rise 33% over the maker's rating.
- *Claim, lighter housing without the large fins:* 1.51 W/K without fans and 1.81 W/K with 4 W of fans.
- *Conditions:* a large frameless motor rated 6.55 N·m, 21 to 23 °C air. Most of the gain came with the first 1.4 W of fan power.
- *Source:* [Mazumdar and others, Sandia, 2016](https://www.osti.gov/servlets/purl/1369514), "Basic motor performance", Figs. 7 and 8.
- *Type:* measured; the 33% is a projection. *Confidence:* high for that motor, low for transfer to ours.
- *Affects:* `topics/PACKAGE.md:110`.

**9. In real arms, the structure sets the cooling.**
- *Claim:* four similar upper-arm actuators measured 1.09, 1.55, 1.58 and 1.26 K/W in one arm. Forearm units measured 2.54 to 2.96.
- *Time constants:* 832 to 1,216 s, by our multiplication.
- *Conditions:* constant current, 20 °C air, no fans, one-part model, 80 °C limit.
- *Source:* [RAIPAL arm](https://arxiv.org/pdf/2611.04334), section III-B, Table IV.
- *Type:* measured, then fitted. *Confidence:* medium. The motor type is not clear to us, and the temperature is not stated to be the hottest winding.
- *Meaning:* the same actuator varied by 1.45 times with its place in the arm. Measure ours in the joint, not only on a bench.
- *Affects:* `topics/ROBOTPACK.md`.

**10. A small actuator warmed 1.7 times slower with fans while moving.**
- *Claim:* 30 to 80 °C took 300 s without fans and 520 s with them, at 1.5 N·m.
- *Conditions:* moving slowly to heat all windings evenly, 23 °C air, sensor on the stator.
- *Source:* [Esser and others](https://arxiv.org/pdf/2504.17736), "Thermal Cooling" in Methods and Results.
- *Type:* measured. *Confidence:* high for the times. No K/W is given.
- *Meaning:* at its rated torque, without airflow, it reached the test's 80 °C stop in five minutes. The authors chose that stop to protect a plastic case. Do not use a rated figure without its cooling conditions.
- *Affects:* `topics/PACKAGE.md`.

**11. A maker's sheet with the split we need: maxon EC 90 flat, 90 W.**
- *Claim:* 2.6 K/W winding to housing, 1.91 housing to air; 46 s and 283 s. Mass 600 g.
- *Source:* [maxon catalogue page, copy on a chip maker's forum](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/EC-90-BLDC-MOTOR-SPEC.pdf), lines 17 to 20 and 31.
- *Type:* maker's specification, May 2017 edition. *Confidence:* high for that edition.
- *Meaning:* the inner resistance can be the larger part. Then a fan on the case helps less.
- *Affects:* `studies/robotpack/pack.py:82`, which assumes 0.3 K/W.

**12. Fans on a U8 bought short bursts, not a new continuous rating.**
- *Claim:* with fan cooling the motor ran at 142% of its rated current for up to 56 s before its temperature limit.
- *Source:* [Chen, MIT thesis, 2017](https://dspace.mit.edu/entities/publication/16e7da72-f2ee-4ad5-823c-6c0a63b54c99), **abstract only**.
- *Type:* measured. *Confidence:* low. The record prints the limit as 550 °C, which we think is a typing error. We could not open the thesis.
- *Affects:* nothing directly.

## Hand check for our joint at 15:1

Heat is 1.5 × R × I² with R at 25 °C. Copper gains 0.39% per °C. Air is 40 °C. Currents come from `studies/legratio/points.csv`, with the motor paying all friction. *All rows are our estimates.*

- Expected: 1.5 × 0.024 Ω × (16.1 A)² = 9.33 W.
- Bad day: 1.5 × 0.0312 Ω × (20.3 A)² = 19.3 W.
- Limit: 70 °C of rise with copper 1.33 times more resistive. Bad day: 70 / (19.3 × 1.33) = **2.73 K/W**. Expected: 70 / (9.33 × 1.33) = **5.63 K/W**.

| Hottest-winding path | K/W | Expected | Bad day |
|---|---:|---:|---:|
| Kindest published mix: 1.16 × 1.11 | 1.29 | 53 °C | 69 °C |
| Our model now: 1.27 × 2.0 | 2.55 | 68 °C | 104 °C |
| Harshest mix of U8 figures: 2.04 × 1.33 | 2.71 | 70 °C | 110 °C, no room |
| Closed plastic case: 1.27 × 2.29 × 1.14 | 3.32 | 77 °C | **130 °C, fails** |
| Our model, with finding 8's fan gain | 1.79 | – | 82 °C |

Two extra checks:

- **Scaling the inner part.** The U8's 0.5 and 1.1 K/W, scaled by surface to 840 g, become 0.22 and 0.46. Our 0.3 lies between them.
- **Sensor on a cool winding.** The hot and cool windings differ by 1.5 × R(winding–case) × heat. That is 4 to 7 °C at 10.7 W and 8 to 18 °C at 25.7 W.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `studies/gearing/catalog.py:27-31` | Cooling scales with mass from the MAD8318 | The U8 is 1.5 to 1.6 times worse than the rule (findings 1, 2) |
| `topics/GEARING.md:76` | Use a standstill factor of 2 | 1.1 to 1.4 for robot motors in still air, by our calculation. Near 2 only with a well-cooled case (finding 4) |
| `topics/PACKAGE.md:111` | "Winding cooled 20% worse" is the bad cooling case | Published spread reaches 60% worse than the rule, before counting the kinder standstill factor |
| `topics/PACKAGE.md:153` | A winding sensor with a 110 °C stop guards long holds | At standstill it may read 4 to 18 °C low, besides the sensor-constant error in [the M8325s page](m8325s.md) |
| `topics/ROBOTPACK.md:171` | Gives a low and a high winding temperature | The truth lies between them. In still air it should be nearer the low one |
| `studies/robotpack/pack.py:82` | Winding stores 255 J/K per kg of motor | Published fits give about 30 (maxon), 107 and 257 (U8). Ours is at the kind end for bursts |
| `EVIDENCE-MOTORS.md:86` | One whole-motor time constant, 749 s | Consistent. Others give 486 to 1,216 s |

## What remains unknown

- Any thermal resistance measured on the M8325s, in or out of a joint.
- The hottest winding alone, as a number, for any outrunner held still. We searched for standstill, stall, hot-phase and per-phase tests of robot and vehicle motors. A [vehicle patent](https://patents.google.com/patent/US7839108) models each phase separately but prints no values.
- How our bracket, gearbox and brake would carry or add heat. The brake coil makes heat too.
- The same outrunner with one variable changed at a time: open, closed, metal, plastic, fan. No source we opened does this.
- Moving against standstill on one outrunner at equal heat. A [small-motor test](http://bdml.stanford.edu/twiki/pub/Rise/RisePublications/ICRA09_Trujillo.pdf) found no difference beyond ±1 °C, but that was a 117 g coreless brushed motor.
- Magnet temperature during a long hold.

*Limit of the search:* the shared search budget ran out near the end. A paper naming its motor only in the body could have been missed.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**A. The hottest winding of the M8325s, held still**
- *Question:* how many degrees per watt does it rise?
- *Why it matters:* it replaces both guesses. At 15:1 it must be under 2.7 K/W.
- *Method:* bare motor on a bench, no gear, arm or drive. Feed direct current into one lead and return it through the other two joined together. This gives our worst split, 4 : 1 : 1. Put a small sensor on each phase, and one on the case. Record every second at first. Run about 90 minutes, or until steady.
- *Expected by hand:* 20 A makes 14.4 W cold. In 25 °C air our model predicts a 43 °C rise. The published spread predicts 20 to 46 °C.
- *Would change our minds:* above 2.7 K/W, 15:1 fails the bad day. Below 1.8 K/W, 13:1 deserves another look.
- *Load:* hardware. *Priority:* high.

**B. The same motor in its real bracket**
- *Question:* what do the metal mount, a cover and a fan each change?
- *Why it matters:* published installations differ by more than our whole margin.
- *Method:* repeat card A four times: open, on the metal bracket, covered, and covered with the drive's fan blowing through.
- *Expected by hand:* bracket up to 20% better; closed plastic cover about 2 times worse; fan about 1.2 to 1.4 times better.
- *Would change our minds:* a fan gain below 1.2 times removes the case for ducting it.
- *Load:* hardware. *Priority:* high.

**C. Separate the two guesses in our sizing code**
- *Question:* which ratios pass if the rise is 2 × inner + outer, instead of 2 × everything?
- *Why it matters:* the present factor hides a cooling error behind a pessimistic one.
- *Method:* replace the single factor with two resistances. Sweep inner 0.2 to 0.5 K/W and outer 0.9 to 2.5.
- *Expected by hand:* 15:1 passes the bad day whenever 2 × inner + outer is below 2.73 K/W.
- *Would change our minds:* 12:1 passing over most of the range without easing.
- *Load:* light. *Priority:* high, before any motor is bought.

**D. Where does the motor's own sensor sit?**
- *Question:* does it follow the hot winding at standstill?
- *Why it matters:* the drive's motor protection depends on it.
- *Method:* during card A, move the single feed to each lead in turn. Compare the built-in sensor with the three added ones.
- *Expected by hand:* 3 to 7 °C between best and worst lead at about 10 W.
- *Would change our minds:* over 15 °C needs a lower limit or a current-based heat estimate in firmware.
- *Load:* hardware. *Priority:* medium.

## Sources

**Opened and read**

| Source | What we read |
|---|---|
| [Lee, Pan, Rouse](https://par.nsf.gov/servlets/purl/10297861) | Thermal method, results, discussion, Table I, Figs. 4 and 5 |
| [Azocar and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510) | Thermal parts of Results, Methods, Table 1, through a page-reading tool. Not the supplement, which holds the separate resistances |
| [Open-source leg poster](https://cps-vo.org/sites/cps-vo.org/files/cpsvo_file_nodes/An_Open-Source_Robotic_Leg_Platform_that_Lowers_the_Barrier_for_Advanced_Prosthetics_Research_0.pdf) | Two thermal lines |
| [Urs and others, printed actuators](https://arxiv.org/pdf/2202.12395) | Thermal design, model, results, Tables 2 and 3. It lists 1.23 K/W for the Mini Cheetah actuator, second-hand |
| [Urs and others, motor metrics](https://arxiv.org/pdf/2202.12365) | Motor comparison and thermal image. No thermal resistance is given |
| [Hip exoskeleton](https://arxiv.org/pdf/2004.00467) | Section VI-A, Tables II and III, Fig. 10 |
| [Knee orthosis](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670722/) | Thermal sections, through a page-reading tool. A custom potted outrunner reached about 80 °C after 30 minutes at 18 A, turning slowly. No K/W is given |
| [Mazumdar and others](https://www.osti.gov/servlets/purl/1369514) | Test method, basic housing, fan results |
| [RAIPAL](https://arxiv.org/pdf/2611.04334) | Section III-B, Table IV |
| [Esser and others](https://arxiv.org/pdf/2504.17736) | Fan test, method and results |
| [Trujillo and Cutkosky](http://bdml.stanford.edu/twiki/pub/Rise/RisePublications/ICRA09_Trujillo.pdf) | Thermal model, Table I, still against moving test |
| [Song and others, humanoid](https://embodied-ai.org/papers/2026/25_Towards_Thermal_Aware_Human.pdf) | Results. About 10 K/W winding to case, for small servos. Not similar enough to use |
| [maxon EC 90 flat](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/EC-90-BLDC-MOTOR-SPEC.pdf) | Thermal lines and mass |
| [Winding temperature patent US7839108](https://patents.google.com/patent/US7839108) | Phase model, through a page-reading tool. The last part was not read |
| [U8Lite efficiency study](https://www.mdpi.com/2076-0825/12/8/318) | Through a page-reading tool. 3.5 s tests only, no thermal resistance |
| [MIT Cheetah actuator paper](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf) | Searched for heat terms. No usable resistance found |
| [REV NEO locked-rotor page](https://docs.revrobotics.com/brushless/neo/locked-rotor-testing) | Through a page-reading tool. The motor type is not stated, so not used |
| [A1 quadruped thermal policy](https://arxiv.org/pdf/2605.27046) and [its predecessor](https://arxiv.org/pdf/2603.01631) | Searched for parameters. They cite another paper for the values |
| `vendor/moteus/docs/mpat.html` | Motor thermal constants and formulas |

**Could not open, or did not use**

- Katz's MIT thesis on the Mini Cheetah actuator, and the full Chen thesis: the site refused the files.
- maxon's current catalogue page for the 600 W EC 90 flat: maxon's site refused a direct download. A copy fetched by another tool was not read or used.
- Portescap's outer-rotor paper: refused.
- A 2026 wheeled-robot overdrive paper (Wiley), a low-speed winding estimation paper, a 2018 joint-motor heat paper, a Farnell maxon sheet and the Doncen outrunner catalogue: not reachable. Search summaries showed numbers from some of them. We did not use those.
