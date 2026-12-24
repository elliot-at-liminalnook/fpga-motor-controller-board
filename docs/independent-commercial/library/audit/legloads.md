# Citation audit: leg loads

*2026-12-23. Covers [REPORT](../legloads/REPORT.md) and [SOURCES](../legloads/SOURCES.md). Reading and hand arithmetic only.*

**The sources hold up, with four corrections. One matters for the design.** Finding 7 calls its landing study a one-leg landing. The people landed on both feet, and one foot was measured. The watts are right, but they are per leg. A true one-leg landing should load each joint more.

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 50 | 46 | 4 | 0 |

*One count is one place cited for one claim: a figure, a table, a section or a line. "Wrong" includes a right number with the wrong condition, place or label. Of the four, one is a wrong condition, one a missing place, one a false quotation and one a wrong label.*

**How it was read.** Fifteen PDFs were opened as text, with the cited figures viewed as page images where a claim rests on a graph. Exceptions are named in the table. Three web sources were read only through a page-reading tool: ODrive, Unitree and PMC2465350.

## The four to fix, with replacement wording

**1. REPORT finding 7, and SOURCES row "One-leg drop jumps" (row 16). Wrong condition.**
- *Problem:* the method in [PMC2465350](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/) says people landed "with both feet on the ground (one foot on the force plate)". The reading tool gave this wording in two separate requests. "Single leg" appears only for a squat test used to choose subjects.
- *By hand:* 43.5 kg × 9.81^1.5 × √0.70 m = 1,118 W. × 0.649 = 726 W and × 0.573 = 641 W. Drop: 0.30 × 0.70 / 1.01 = 0.21 m. The numbers stand.
- *Replace "Value" with:* "a 0.21 m drop, landing on both feet, scales to 726 W at each ankle and 640 W at each knee. Our clamp assumes 647 W for each heavy joint. Losses help, so that bound is unproven, not broken. Landing on one leg should be harder; this study did not measure it."
- *Replace "Type" with:* "measured motion of people, calculated power, scaled by us. Read through a page-reading tool."
- *In SOURCES, replace the link text with:* "Drop jumps landing on both feet, one foot measured".
- *Knock-on:* `recovery.md` lines 100, 103, 112 and 226, and `REVIEW.md` lines 46 and 99, repeat "one leg". [SECOND-1](../legloads/SECOND-1.md) found the same error.

**2. REPORT finding 6, "after two readings" (row 46). Missing place.**
- *Problem:* `boards.py` 26 gives the 10 rad/s limit but no count. Line 27 lists other counts; its "2" for fast ticks belongs to a different rule. The count for this rule is `over_n = 2` in `joint/outside/part.c` 7, used in `studies/watcher/watcher.c` 54.
- *Replace "Source" with:* "`joint/outside/boards.py` 26 (limit), `joint/outside/part.c` 7 (two readings in a row); findings 1, 4."
- *In SOURCES, add a row:* "`independent/commercial/joint/outside/part.c` | 7 | Overspeed needs two readings in a row | Citation auditor | Code reading".

**3. SOURCES, `topics/ROBOTPACK.md` 167 (row 38). False quotation.**
- *Problem:* "Never 12 rad/s" is in quotation marks, but the page does not say that. It limits the claim to a normal move, and rests it on an estimate of inertia at the hip.
- *Replace "Supports" with:* "The leg does not reach 12 rad/s in a normal move; estimated from 1.2 to 1.5 kg·m² at the hip".

**4. SOURCES, `topics/PACKAGE.md` 151 (row 36). Wrong label.**
- *Problem:* line 151 is `servo.fault_velocity_error`, 14 motor turns/s. It supports none of the three things listed, and REPORT does not use it. `recovery.md` 169 does.
- *Replace the row with:* "`topics/PACKAGE.md` | 21, 49, 136 | 9 cells, 647 W, 60 A | Repairer | Our calculation".

## Right, but the wording could mislead

These are not counted as wrong.

- **Finding 4, "peaking near 296 rad/s²".** The paper prints no acceleration. It is our half-sine sum: 13.2 × π / 0.14 s. *Suggested:* "which we work out as a peak near 296 rad/s²".
- **Finding 4, "the leg needs 46".** This is about 75 N·m read by eye, × 43.5 / 71.3. The 71.3 kg is the young group's mean, not the mass of the man in the trial. *Suggested:* add "using the group's mean mass".
- **Finding 5, "our simulated walk gave 24.4".** `STEPPING.md` 215 says this is the worst robot at 12:1. *Suggested:* "Our simulated walk gave 24.4, for the worst robot at 12:1."
- **Finding 8, "53.6 N·m".** `gear.json` holds this as the torque the plan asks for, beside a top speed of 3.75 rad/s. *Suggested:* "The plan asks for 53.6 N·m, which needs about 67 A".
- **Finding 2, TORO.** The robot pushed off with its rear toes. The authors' simulation without that gives 96% at the knee. *Suggested:* add "with a toe push-off".

## Every citation

### Outside sources used in the report

| # | Source and place | Claim checked | Result |
|---:|---|---|---|
| 1 | Adam Lite, [arXiv 2509.12858](https://arxiv.org/pdf/2509.12858), Fig. 9, p. 6 | Knee -129.4 to 46.1 N·m, up to 11.2 rad/s; ankle up to 13.3 | Right. Printed in the left-leg panels |
| 2 | Same, pp. 5, 6 | About 60 kg; 15 cm steps | Right |
| 3 | Same, Fig. 9 | Peak knee torque near 0.5 rad/s; about 15 N·m at top speed; ankle about 10 | Right by eye |
| 4 | Same, Fig. 8, full-size image | Hard knee push lasts about half a second per step | Right by eye. Four pushes, left knee |
| 5 | Same, Fig. 9 | Hip roll RMS about 45 N·m | Right. √(26.08² + 37.21²) = 45.4; right leg 43.7 |
| 6 | [Henze 2019](https://elib.dlr.de/127671/1/icra_2019_henze.pdf), III-B | 18 cm steps; knee 78% | Right. Text: knee 78%, hip 92% |
| 7 | Same, Fig. 8 | Labels suggest 92% for the knee; near peak about 10 s | Right by eye. The knee curve is the larger one |
| 8 | Same, III-B | 96% and 76% are simulation | Right |
| 9 | [TORO](https://elib.dlr.de/94529/1/TORO_Humanoids2014_FinalSubmission_copyright.pdf), Table I | Knee 130 N·m, 176°/s (3.1 rad/s) | Right |
| 10 | Same, text | 76.4 kg; torque sensors on the output side | Right |
| 11 | [ODrive](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV | 80 A for 3 s; 0.083 N·m/A; 24 mΩ; no rotor inertia | Right, page reader. Resistance is phase to neutral |
| 12 | [Madigan 2006](https://stacks.cdc.gov/view/cdc/185808/cdc_185808_DS1.pdf), Fig. 3, p. 191 | Knee -12.6 to +13.8 rad/s in 140 ms | Right by eye. One young man, 32% lean |
| 13 | Same | Above 10 rad/s for about 60 ms, twice | Right by eye |
| 14 | Same, Fig. 1 and Table 1, p. 189 | Power phases and peaks | Right |
| 15 | [PMC2465350](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/), Tables 1 to 3 | Ankle 0.649 and knee 0.573, healthy group, 30 cm | Right, page reader |
| 16 | Same, methods | "On one leg" | **Wrong**, see fix 1 |
| 17 | HRP-4, [arXiv 1809.07073](https://arxiv.org/pdf/1809.07073) | 18.5 cm, 40 kg, 1.5 m; supply cut-out; about 750 W | Right. The cut-out came from a 5 A supply setting |
| 18 | Unitree [actuator file](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_lab/main/source/unitree_rl_lab/unitree_rl_lab/assets/robots/unitree_actuators.py), N7520-22.5 | 111 N·m pushing, to 14.5 rad/s; 22.7 with no load | Right, page reader |

### Outside sources behind the first list, or read only

| # | Source and place | Claim checked | Result |
|---:|---|---|---|
| 19 | [Grimmer 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00013/pdf), Figs. 2, 4, 7 to 9 | Human torque and speed for hip and ankle | Right by eye. Pages 7 and 9 to 12 |
| 20 | Booster T1, [arXiv 2606.27813](https://arxiv.org/pdf/2606.27813), Fig. 7, Table II | Knee 8 to 9 at 0.6 m/s; no unit printed | Right by eye. Table II: knee 60 N·m, 12.57 rad/s |
| 21 | Duke, [arXiv 2409.19795](https://arxiv.org/pdf/2409.19795), Figs. 4, 5, 9 | Knee about 50 N·m; 30 kg | Right by eye. The 50 is the ordinary controller |
| 22 | HRP-5P, [arXiv 2207.12644](https://arxiv.org/pdf/2207.12644), Table I | 0.74 N·m/kg | Right. 76.3 / 103 kg |
| 23 | G1, [arXiv 2609.22795](https://arxiv.org/pdf/2609.22795), II-A, Fig. 3 | Simulated torque and speed | Right. Hip pitch and knee are pooled |
| 24 | Valkyrie, [arXiv 2002.02991](https://arxiv.org/pdf/2002.02991), Table V | Peaks in simulated pushes and drops | Right |
| 25 | BHR8-J1, [arXiv 2506.12314](https://arxiv.org/pdf/2506.12314) | 45 kg; 286 N·m, 15.5 rad/s | Right in the text. "Separate peaks" rests on Fig. 13, not viewed here |
| 26 | RH5, [arXiv 2101.10591](https://arxiv.org/pdf/2101.10591) | Slow knee | Right. 94 to 139°/s |
| 27 | ANYmal, [arXiv 2208.08373](https://arxiv.org/pdf/2208.08373) | Slow legs | Right. 7.5 rad/s limit on every joint |
| 28 | Atlas, [arXiv 2004.12083](https://arxiv.org/pdf/2004.12083) | Body path changes knee torque | Right. 591 to 478 N·m on a 31 cm step |

### Our own files

| # | File and place | Claim checked | Result |
|---:|---|---|---|
| 29 | `topics/LEGRATIO.md` 46 | 15:1 fails with 8 cells on a bad day | Right |
| 30 | `topics/LEGRATIO.md` 74 | 3% spare at 25 N·m, expected day | Right. The 25 N·m is defined above the table |
| 31 | `topics/LEGRATIO.md` 78 | Knee under 4 rad/s | Right |
| 32 | `topics/LEGRATIO.md` 109, ratio table | Rotor 0.120 kg·m² | Right |
| 33 | `topics/PACKAGE.md` 21 | Only 9 cells pass every bad day | Right. That page sizes the joint at 14:1 |
| 34 | `topics/PACKAGE.md` 49 | 647 W for each heavy joint | Right |
| 35 | `topics/PACKAGE.md` 136 | 60 A setting | Right |
| 36 | `topics/PACKAGE.md` 151 | 9 cells, 647 W, 60 A | **Wrong**, see fix 4 |
| 37 | `topics/STEPPING.md` 220 | Hip roll RMS 24.4 N·m | Right, at 12:1 |
| 38 | `topics/ROBOTPACK.md` 167 | "Never 12 rad/s" | **Wrong**, see fix 3 |
| 39 | `topics/NEEDS.md` 165 | 34.6 N·m for 0.2 s, up to 12 rad/s | Right |
| 40 | `library/debates/battery-VERDICT.md` 3 | Eight if legs stay below 9 rad/s | Right |
| 41 | `library/debates/battery-VERDICT2.md` 45 | One top speed, 10 rad/s | Right |
| 42 | `library/debates/battery-FINAL.md` 22 | At least 53% spare speed | Right |
| 43 | `studies/legratio/points.csv`, 15:1 M8325s rows | Rotor 0.1222 kg·m² at the joint | Right |
| 44 | `joint/outside/data.py` 21 | 0.18 + 5.69e-4 × 15² = 0.31 kg·m² | Right |
| 45 | `joint/outside/boards.py` 26 | 10 rad/s limit | Right |
| 46 | `joint/outside/boards.py` 26 | Two readings | **Wrong place**, see fix 2 |
| 47 | `studies/robotpack/results/gear.json` | 53.6 N·m, 3.75 rad/s | Right. 53.55 and 3.75 under "knee asked, crouch 0.5 s" |
| 48 | moteus `fw/moteus_hw.cc`, x1 block | 2,000 W to 36 V, 1,000 W at 44 V | Right. Scaling is in `bldc_servo.cc` 1031 to 1046 |
| 49 | [Gear review](../code-studies/legratio-REVIEW.md), bug 1 | Motor drag missing while standing | Right |
| 50 | [choice](../legloads/choice.md), bad-day curve | 12.7 rad/s at 11 N·m; 12.9 at 7 | Right, by drawing a line between its points |

## Other checks

- **Confidential marks:** none. A text search of all 15 PDFs for "confidential" and "not for distribution" found nothing. The three web pages were not searched word by word.
- **Quotes:** REPORT and SOURCES copy no passage from an outside source.
- **Private details:** a search of the `legloads` folder for home paths, email addresses and the owner's name found none.
- **Links:** every outside link in SOURCES opened. The local links checked point to files that exist.

## What this audit does not cover

- Whether scaling by mass is fair. That is a judgement, not a citation.
- The detail pages. `walking.md`, `recovery.md` and `choice.md` were opened only where the report leans on them.
- The "about 25 searches" behind "nobody has published this". They cannot be checked from the page.
- [SECOND-1](../legloads/SECOND-1.md) disputes the ankle's "3% short". The sum follows from `choice.md`, but this audit did not test that objection.
