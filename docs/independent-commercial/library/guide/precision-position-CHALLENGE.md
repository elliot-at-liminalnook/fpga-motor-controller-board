# Challenge to "Position precision": the direction holds, but four numbers need changing

Written 2026-12-23 by reading and hand sums only. Nothing was run or measured. This page attacks [precision-position.md](precision-position.md). Figures for our own joint are simulation inputs or estimates.

## The answer

**Keep the main advice:** aim for 1 mm repeatability, fix play first, put a sensor on the joint output, and sense at the target for anything finer. Nothing we opened overturns it.

**Change these four things:**

1. **"No serial arm with 0.1 mm absolute accuracy was found" is wrong as a general statement.** A KUKA KR30 reached 0.027 mm mean and 0.097 mm maximum error on held-out poses. The conditions were kind: one approach direction, warm robot, a box smaller than its reach.
2. **"Joint offsets alone give much of the gain" is not supported over the whole range.** In the cited thesis they removed 20% of the removable error there.
3. **Build B's 0.95 mm needs a drive setting that our joint does not have.** With our simulated gains (400 N·m/rad, no integral term), friction alone can leave about 2.7 mm. The page assumed 0.4 mm.
4. **The seven-joint plain sums are about twice too large, and that table leaves out link bending,** which is 2.5 mm for a 40 mm tube at 0.8 m.

## Verdicts

| Item | Verdict | Reason in brief |
|---|---|---|
| One-joint table, arithmetic | **Upheld** | All rows and totals redone. B is 0.94, not 0.95 |
| One-joint table, contents | **Corrected** | Control error too small; link geometry missing; old shaft used |
| Seven-joint table | **Corrected** | Roll joints counted at full reach; bending missing |
| 1 Printed arm (HELENE) | **Upheld, with a caveat** | 0.87 mm is an average; two of five poses exceed 1 mm |
| 2 Industrial arms out by millimetres | **Upheld** | But the "250 times" ratio compares different things |
| 3 Offsets give much of the gain | **Overturned for the whole range** | 20% there, 63% and 73% in two other tests |
| 4 Backlash beats geometry | **Weakened** | 1.53 against 1.39 mm: about equal |
| 5 Repeatability is one-directional | **Upheld** | But the test changed three things at once |
| 6 Low-ratio arms repeat worse | **Weakened** | Different statistics compared; bending was calculated |
| 7 Printed calibration tool | **Corrected** | Kinova test error is 2.66 mm; a KUKA result was left out |
| 8 Warm-up drift | **Upheld** | Numbers agree with the paper |
| 9 UR5 gives way under load | **Corrected** | Worst figure is 0.0229 mm/N, so 0.99 mm |
| 10 Output sensors reach 0.1 to 0.5 mm | **Weakened** | The robots differ in more than sensors |
| 11 Sensor figures | **Upheld for the sheets** | The 0.1° is not shown to be reachable on our joint |
| 12 Seeing replaces accuracy | **Weakened** | 25 tries, no position measured |
| 13 Two motors remove play | **Upheld; one figure not proven** | 0.05° is finer than the sensor used |
| 14 Other machines | **Mostly not rechecked** | PLE080 figures upheld |

## The four corrections

### 1. Absolute accuracy below 0.1 mm has been published

- **Claim:** a calibrated serial arm can be accurate to better than 0.1 mm over a large box.
- **Value:** full model 26.8 µm mean, 51 µm at the 95% point, 97.4 µm maximum. Geometry only: 102 µm mean, 384 µm maximum.
- **Conditions:** KUKA KR30, 2,033 mm reach, with a dead weight on the tool. 4,571 poses in a box of 1.2 × 0.7 × 0.9 m, tool turned at most 15° about each axis. Checked on data held back from the fit. Laser tracker.
- **Limits, stated by the authors:** every pose was approached from the same direction to remove backlash. The robot was warmed up. Behaviour in other heat states may be poor.
- **Source:** [arXiv 2601.16638](https://arxiv.org/pdf/2601.16638v1), section IV-A, Table I, section VIII-C. Read directly.
- **Type:** measured. **Confidence:** medium to high. One robot, one paper, a preprint, but with a proper hold-out test.
- **Support:** a comparison table in the page's own UR10 source lists calibrated means of 0.146 mm (ABB IRB 120) and 0.153 mm (FANUC LR Mate) ([Sensors 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7664413), Table 18, read by tool).

**What to write instead.** "0.1 mm absolute: shown on a stiff industrial arm, warm, from one direction, after a laser-tracker calibration with thousands of poses. Not shown on a low-cost arm."

**This does not bring 0.1 mm within our reach.** The KR30's second joint gives 3.87 × 10⁻⁶ rad per N·m, or about 258,000 N·m/rad (Table II). Our kit joint is modelled at 640 to 1,614 N·m/rad.

### 2. Joint zeros alone are a first step, not most of the job

The thesis reports several tests. The page used only its closing remark.

| Test, ABB IRB 1600 | Nominal | Joint zeros | 34 parameters | Share of gain from zeros |
|---|---:|---:|---:|---:|
| Whole range, 6 kg | 0.979 mm | 0.849 | 0.329 | 0.130 ÷ 0.650 = **20%** |
| ISO test, five points, 3 kg | 0.964 | 0.559 | 0.316 | 0.405 ÷ 0.648 = 63% |
| 1,000 poses, reduced to axis 6 | 0.969 | 0.428 | 0.223 | 0.541 ÷ 0.746 = 73% |

- **Source:** [thesis](https://espace.etsmtl.ca/909/2/NUBIOLA_Albert-web.pdf), abstract and Tables 7.1, 7.7, 7.8, 7.9. Read directly. All are mean position errors. The 0.329 is the abstract's figure; the thesis tables give 0.33 to 0.35 mm.
- **The model is also not "joint offsets only".** It fits the base, the tool and five joint offsets.
- **The author warns** that the five-point ISO test is not enough to validate a model.
- **Type:** measured. **Confidence:** high for the numbers, medium for other robots.
- **Our reading:** a home-built arm may have worse zeros, so zeros may matter more there. No source we opened measured this.

### 3. The holding error in the budget contradicts our own model

A drive without an integral term holds like a spring. **Resting error = unbalanced torque ÷ position gain.** An integral term slowly adds torque until the error is gone.

- Our simulated joint uses a gain of 400 N·m/rad and `ki` = 0 (`independent/commercial/joint/outside/data.py`, `KP` and the `conf` line).
- Its estimated friction is 0.609 + 0.119 × 17.28 = **2.66 N·m**. We take this as torque at the joint.
- Friction can hold the joint anywhere inside 2.66 ÷ 400 = 6.7 mrad. At 0.4 m that is **up to 2.7 mm** each way.
- A 3% error in the gravity correction adds 0.52 ÷ 400 = 1.3 mrad = 0.5 mm.
- With no gravity correction at all: 17.28 ÷ 400 = 43 mrad = 17 mm.

**Build B then becomes** √(0.89 − 0.16 + 2.7²) = **2.8 mm**, not 0.95 mm. The page's assumed 1 mrad would need 2,660 N·m/rad, or an integral term.

- **The maker agrees.** The moteus guide says that without an integral term the steady error "will never be zero" (`vendor/moteus/docs/guides/pid-tuning.md`, line 13). Its control-mode guide recommends a non-zero `ki` and `ilimit` for precise positioning ("Low Speed or Precise Positioning").
- **The cost:** the same guide says integral terms are hard to tune and hurt fast response. Combined with friction and play, one may also make the joint hunt slowly. That last point is general control knowledge; we opened no measurement of it.
- **Type:** code reading and estimate. **Confidence:** high for the settings and the formula, low for the friction figure, which comes from another gear.
- **Affects:** `topics/VIRTUALJOINT.md`, `topics/BENCHDAY.md`, build B and card E2.

### 4. The seven-joint table needs the right lever arms

**A joint whose axis points along the stretched arm does not move the hand.** The usual shoulder has two such cross axes and one roll axis. The usual wrist has the same.

- RSS for 1 mrad: √(2 × 0.8² + 0.4² + 2 × 0.15²) = √1.485 = **1.22 mm**, not 1.47.
- Plain sum: the up-down joints give 0.8 + 0.4 + 0.15 = 1.35 mm. The sideways joints give 0.8 + 0.15 = 0.95 mm. They act at right angles: √(1.35² + 0.95²) = **1.65 mm**, not 3.25.

| Error at every joint | Page: RSS / plain | Corrected: RSS / plain |
|---|---:|---:|
| Kit play, 17.5 mrad | 26 / 57 mm | 21 / 29 mm |
| PLE080 play, 1.31 mrad | 1.9 / 4.3 | 1.6 / 2.2 |
| MA600 calibrated limit, 1.75 mrad | 2.6 / 5.7 | 2.1 / 2.9 |
| AksIM-2, 0.35 mrad | 0.51 / 1.1 | 0.43 / 0.58 |

- For 1 mm the allowance becomes 0.82 mrad = 0.047° per joint, not 0.039°. The conclusion is unchanged: a calibrated MA600's limit is still about twice too coarse.
- The page puts *maximum* sensor errors into an RSS. That gives neither a typical value nor a worst case. Say which one is meant.

**Bending is the larger omission.** It grows with length cubed.

- 40 mm tube, 2 mm wall, 43.25 N at 0.8 m: 43.25 × 800³ ÷ (3 × 68,900 × 43,200) = **2.5 mm**.
- 60 mm tube: 43.25 × 800³ ÷ (3 × 68,900 × 153,400) = **0.70 mm**.
- A joint sensor sees none of this. So a load correction belongs in the 1 mm recipe, as the page already says elsewhere.

## Smaller corrections to the one-joint budget

- **Build A uses a shaft we have already advised against.** The [shaft page](../followup/steel-shaft-or-other-gear.md) recommends at most 40 mm of steel, giving 1,224 to 1,310 N·m/rad. Twist is then 17.3 ÷ 1,224 to 1,310 = 14.1 to 13.2 mrad = 5.7 to 5.3 mm. The headline "24 mm" becomes about 14 + 5.5 = **19 to 20 mm**.
- **The 14 mm of play is one user's report** on a gear with different stages. It should not stand in the headline without that label.
- **Link geometry is missing.** An axis tilted by 1 mrad over 0.4 m moves the hand 0.4 mm. A hole 0.2 mm out of place moves it 0.2 mm. These are our examples, not measurements. Findings 1 and 2 show that such errors dominate before calibration.
- **Build B's 0.1° assumes a good reference.** The MA600 sheet gives 0.1° after correction, at 25 °C only (Rev. 1.0, p. 7). moteus's correction script treats its reference encoder as perfect (`vendor/moteus/utils/compensate_encoder.py`, header).
  - If the motor sensor is the reference, its 1.2° ÷ 15 = 0.08° goes into the table.
  - Gear error and play go in as well, unless the teeth stay loaded one way.
- **Two more sensor errors are printed on the same page:** up to 0.007° per mT of field change and up to 0.3° per volt of supply change. A 0.1 V change is up to 0.03° = 0.2 mm at 0.4 m.
- **A nearby capacitor matters.** One placed 1.5 mm from the chip can add up to 0.2° of error (p. 13).
- **moteus's own MA600-on-axis recipe does not close the loop on the MA600.** It uses the motor sensor for position and the MA600 only to find the right turn, "assuming low backlash" (`dual-encoders.md`). Build B needs `motor_position.output.source 1`, shown there for the AksIM-2 and the off-axis MA600.

## Notes on the other findings

**1. HELENE.** Repeatability per pose was 0.34, 0.30, 0.18, 1.29 and 2.79 mm ([paper](https://mdpi.com/2813-6640/3/3/7), Table 5, read by tool). At the stretched pose, accuracy was only about 4 times worse than repeatability. So "reached 1 mm" is true on average and false at full stretch. This arm did calibrate its joint zeros, and still missed by 8.4 mm. That is further evidence against finding 3.

**2. The Meca500 ratio.** 1.272 mm was measured on a cell: arm, linear guide and tool changer, relative to a tank ([article](https://espace2.etsmtl.ca/31044/1/Bonev-I-2025-31044.pdf), read directly). Dividing it by the arm's 0.005 mm mixes two machines. Use the IRB 1600 instead: 0.979 ÷ about 0.03 = **about 30 times**, same robot, same author. The ABB sheet's 8 to 15 mm and 0.5 mm are confirmed.

**4. Backlash.** The abstract confirms every number. The robot already had ABB's accuracy option, so its geometry was better than usual. The full text is still unread.

**5. One direction or many.** The 0.043 to 0.162 mm test changed the order, the path type and the waiting time together. It shows that kind conditions flatter the result. It does not isolate backlash.

**6. Arm comparison.** ARMADA's 2.63 mm is the mean plus three standard deviations. Forte's 0.47 mm is a plain mean. Like for like:

| Arm | Mean deviation | Note |
|---|---:|---|
| Forte | 0.47 mm | 5 to 10 cycles per speed; no joint sensors described |
| ARMADA | 0.98 mm | 30 repeats |
| Blue | 2.6 mm | 133 motions; all within 3.7 mm |

- ARMADA is therefore about 2 times worse than Forte, not 6. By plain mean it sits just under 1 mm.
- Its 1.6 to 2.9 mm bending under 10 N is a computer calculation, not a test.
- Sources: [ARMADA](https://arxiv.org/html/2502.16908), [Forte](https://arxiv.org/html/2507.15693v1), [Blue](https://arxiv.org/html/1904.03815). Read by tool.

**7. Printed calibration tool.** On test poses the Kinova went from 5.99 to **2.66 mm**; "about 2 mm" is the authors' round figure. A KUKA iiwa went from 0.81 to 0.27 mm and should be listed ([paper](https://arxiv.org/html/2503.12584), Table I, read by tool). The Kinova is the closest match to a planetary-geared arm like ours. It supports "1 to 3 mm" only as agreement between poses, not as true accuracy.

**9. UR5.** 0.0199 mm/N is the *average* in its softest direction. The largest entry is 0.0229 mm/N at 50 N ([paper](https://www.mdpi.com/2076-3417/14/21/9845/html), Table 5, read by tool). At 43.25 N: **0.99 mm**.

**10. Milling robots.** One of the two also has paired motors on joints 1 to 3 to fight backlash, and it was calibrated just before the test. The path was a 400 × 400 mm square ([SAE paper](https://eprints.whiterose.ac.uk/id/eprint/209994/2/24ATC-0003.pdf), read directly). The RMS figures (0.147 and 0.119 mm) are right. The gain cannot be credited to the sensors alone.

**12. ALOHA.** 96% means 24 of 25 tries, with one training seed. The 95% range is roughly 80 to 100%. No hand position was measured and no battery clearance was given. The finding supports "cameras can help", not a figure in millimetres. The 20% result for the velcro tie belongs beside it.

**13. Two motors.** The 0.05° claim was made with an output encoder of 0.09° resolution ([paper](https://mdpi.com/2076-0825/13/8/291), read by tool). The true error could be larger. The 607 to 32 µm result is a linear rack under a disturbing force; returning from both directions, it repeated to 51.6 µm ([ICRA 2010](https://www-docs.b-tu.de/fg-regelungssysteme/public/Publications/Precise%20Robot%20Motions.pdf), read directly).

## What to do with the ten rules

| Rule | Verdict | Change |
|---|---|---|
| P1 Multiply before you buy | **Keep, strong** | None |
| P2 Repeatability is not accuracy | **Keep, strong** | "10 or more times" is typical, not fixed: HELENE's stretched pose gave 4 |
| P3 Measure from both sides | **Keep, strong** | None |
| P4 Order of fixes | **Keep, medium** | Add "resting error of the drive" after twist |
| P5 Sensor on the output | **Keep, medium** | Finding 10 does not isolate the sensor |
| P6 Approach from the loaded side | **Keep, now stronger** | The KR30 study did this to remove backlash error |
| P7 Zeros first, 30 poses | **Rewrite** | "Zeros first, then lengths and load. In one whole-range test, zeros alone gave only 20% of the gain of a full fit" |
| P8 Warm up first | **Keep, strong** | None |
| P9 Wide links | **Keep, strong** | Add: bending grows with length cubed |
| P10 Sense at the target | **Keep, medium** | Quote both 96% and 20% |

**Proposed new rule, P11. Resting error is unbalanced torque divided by position gain.**
- **Number:** 1 N·m left over at 400 N·m/rad is 2.5 mrad, or 1 mm at 0.4 m.
- **Why it works:** without an integral term, the drive makes torque only when there is an error.
- **When it fails:** with an integral term, which can remove the error but is harder to tune.
- **Strength:** strong for the formula; the moteus guide says the same in words.
- **Check:** ten minutes on paper, using each joint's friction and gain.

## Experiment card

**Does an integral term make build B work?**
- **Why it matters:** it decides whether 1 mm needs new hardware or only a setting.
- **Method:** in the simulated joint, stop the arm at 20 positions, approaching from both sides. Compare `ki` = 0 with a tuned `ki`, each with 2, 10 and 35 mrad of play. Record resting error and any slow swinging.
- **Expected by hand:** up to 2.7 mm at rest with `ki` = 0. Under 0.5 mm with `ki` when gravity loads the gear one way.
- **Would change our minds:** resting error under 0.5 mm with `ki` = 0. Our friction reading would then be wrong.
- **Load:** light. **Priority:** high, and it should run before card E2.

## What this check does not cover

- **Not opened again:** FARO, UR5e price, RoboDK, AZoM and the PLA figure's origin.
- **Read only through a summarising tool:** HELENE, ARMADA, Forte, Blue, the printed-tool paper, both 2024 MDPI papers, the KUKA KR6 and UR10 papers, ALOHA and the warm-up paper.
- **Not found:** a measured size of hunting on a geared robot joint with an output sensor, or a published position test of a moteus-driven arm. One or two searches each.
- **Not found:** an independent tracker test of the Meca500 arm alone. One search.
- **Earlier project pages:** the Revision C precision page concerns current, not hand position, as the original says. A keyword search of the Revision D pages and four of the affordable-hand pages found no hand-position accuracy figure.
