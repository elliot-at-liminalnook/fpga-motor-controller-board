# Page corrections: quiet hands, ripple, contact and fast loops

**No main conclusion falls. Four table rows are wrong now, twenty-one need softer or fuller words, two gain support, and one needs a rerun: the single case where the fast loop wins in FASTLOOP.** The most practical change is the buying order: the library's vote puts one padded fingertip button on the bench before the c1 noise test.

Written 2026-12-23 by reading only, then checked and corrected the same day by a second reader. The five pages were not edited and nothing was run. Project numbers are our simulation or estimates. "By hand" is arithmetic done here.

**Terms.** *Slow noise*: wobble in the current reading below 300 changes a second. *Torque axis*: the part of the three phase readings that turns the motor. *Dead time*: the short pause when both switches of a pair are off. *Drag*: the motor's own friction and iron loss when turning.

**Classes.** WRONG NOW: a source or a newer page of ours contradicts the sentence. NEEDS RERUN: an input changed, and a hand sum cannot replace the simulation. WEAKER or STRONGER: the substance can stay, but its support changed. No STALE LINK was found; the end says how far links were checked.

All pages are in `docs/independent-commercial/topics/`. "Checked" says what was opened.

## Do these first

| Page:line | Sentence now | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| QUIETHW:254, 256, 257 | "The motor and sensor now come after the noise test." "Buy one c1 and the noise-test kit ($298 in all), nothing else." "Buy the finger motor and the force sensor after that." | Advice, not a fact. Three reviewers of three want a button test; two of three want it before the c1. Change all three lines together, and with `RECOMMENDATION.md:41`, or the pages will disagree | [sensing/SECOND](../sensing/SECOND.md), change 1. Checked: the count | 254: "The motor now comes after the noise test; one force button comes before it." 256: "Bench-test one padded FSS005 button first, still and moving ($111–130). If gentle fingers still look worthwhile, buy one c1 and the noise-test kit ($298)." 257: "Buy the finger motor after that." | WEAKER |
| DISTURBANCE:139 | "First bench job: record the c1's current noise at rest." | Same advice, for fingers only | Same | "First bench jobs, if gentle fingers matter: test one padded force button, then record the c1's current noise at rest." | WEAKER |
| DISTURBANCE:137 | "Where gentle touch or slip matters, put a force sensor in the pad … $111–130 per small fingertip" | One button feels pressing only. Our simulated slip reflex reads a sideways channel | [sensing/SECOND](../sensing/SECOND.md), change 2. Checked: `studies/fingers/finger.c:99-101`; `prices.csv`: 2 × 82.07 + 3.35 + 17.81 + 8 = $193, and $230 with the $100.50 button | "Where gentle touch matters, put a force sensor in the pad: $111–130 per small fingertip for one button, which feels pressing only, or about $45 on a joint with more room. Slip needs a sideways channel. Our simulated two-button tip costs $193–230, and its sideways sensing is unproven." | WRONG NOW |
| FASTLOOP:6 | "One case does separate them." | The case used a rotor inertia of 3.1e-4 kg·m², a placeholder. Our present estimate is 5.33e-4 (4.4 to 7.6e-4). The page already says a rotor 1.5 times heavier removes the failure. So does one a third lighter, which the page counts but does not spell out | [guesses/rank](../guesses/rank.md), row 9 and finding 10. Checked: `studies/gearing/catalog.py`, `j_rule`; `fastloop/results.json`, "rotor x1.5" and "rotor x0.67": the 20 kHz loop does the job in both | "One case separates them, at the placeholder rotor inertia we used. At the one shake level where we changed it, a heavier or a lighter rotor removed the difference. It has not been rerun with our newer estimate, which is 1.7 times higher." | NEEDS RERUN |
| FASTLOOP:141 | "A common mass rule gives 1.5 times our M83 value, which removes the failure at 3.4 N·m." | The rule now used in the project gives 1.7 times, with a range of 1.4 to 2.5 | Same. By hand: 0.30 × 0.84 kg × (0.046 m)² = 5.33e-4; ÷ 3.1e-4 = 1.72 | "Our present mass rule gives 1.7 times our M83 value (1.4 to 2.5). We tried 1.5 times, at 3.4 N·m only, and the failure went away. Other shake levels are untested." | WEAKER |

## QUIETHW

| Line | Sentence now | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 19 | "even perfect current passed 0 of 24. No drive can fix that." | True for our limits of 5 to 20 mN. Published hands without a fingertip sensor are far coarser than that, but not useless | [sensing/fingers](../sensing/fingers.md), finding 1; upheld in [REVIEW](../sensing/REVIEW.md). These are errors of a fitted map from current and joint position, not proof of gentle control. Checked: those pages, not the papers | "With friction in the joint and no force sensor, even perfect current passed 0 of 24 at our limits of 5 to 20 mN. No drive can fix that. The best published hands we found without such a sensor judge force to about 0.1 to 0.2 N." | WEAKER |
| 51 | "Gearless, no force sensor: 22 of 24" | The model leaves 0.1 mN·m peak of magnet ripple. That equals the best of four published motors. The worst had 0.60 RMS, or 17 mN at the tip | [sensing/fingers](../sensing/fingers.md), finding 6. Checked: `studies/tasks/tasks.py:23`; 0.07 RMS × 1.41 = 0.10 peak | Add below the table: "The gearless row is a best case. It assumes the least leftover magnet ripple of four published motors." | WEAKER |
| 63 | "the c1's amplifier drifts by about 5 mA per °C (typical data-sheet value; no maximum is given)" | True for one phase. Drift that all three share makes no torque, but nobody knows how alike they drift. The firmware also cuts its stored zero down to a whole code at each start | [sensing/noise](../sensing/noise.md), findings 5 and 6. Checked: DRV8323, electrical characteristics, 10 µV/°C typical, ÷ 2 mΩ = 5 mA; `fw/bldc_servo.cc:1087-1113`. By hand: up to 2/3 of a code on the torque axis, 13 or 7 mA | "This matters because each c1 amplifier drifts by about 5 mA per °C (typical; no maximum is given). Only drift shared by all three phases cancels. The firmware's rounding of the zero adds a steady error of up to about 13 mA at setting 20, or 7 mA at setting 40, until the next start." | STRONGER |
| 65 | "We found no published figure for the c1. It must be measured." | Still true, but there is now an estimate, and it straddles this page's limits. Units differ: the limits are on the torque axis, the estimate is per phase | [sensing/noise](../sensing/noise.md), answer; [blind/c1-noise-COMPARE](../blind/c1-noise-COMPARE.md). Checked: `quiethw/sim.cpp:36` adds the wander to the true current. By hand: 0.82 × 2 to 11 mA = 1.6 to 9 mA if the phases are independent | "We found no published figure for the c1. Our paper estimate is 2 to 11 mA per phase below 300 Hz at setting 40, or about 1.6 to 9 mA on the torque axis. Most limits in this table are 1.25 to 5 mA, so it could go either way. It must be measured." | STRONGER |
| 214 | "The sensor that fits is the FSS005 button with a helper, about $111 to $130 per fingertip" | One button senses pressing only | [sensing/SECOND](../sensing/SECOND.md), change 2 | "The sensor that fits is the FSS005 button with a helper, about $111 to $130 per fingertip for one button, which senses pressing only. A two-button tip is $193 to $230, and its sideways sensing is unproven." | WEAKER |
| 250 | "A changed copy of the c1 is allowed by its Apache-2.0 licence, under another name." | Still true. But four connector drawings in the c1 files come from SnapEDA, whose own terms cover public files | [open/SECOND](../open/SECOND.md), change 6 (3 of 3); [open/licences](../open/licences.md), finding 8, medium confidence. Checked: four SnapEDA part links in `hw/c1/`. Legal effect not judged | Add: "Its files hold four SnapEDA connector drawings with terms of their own. Replace them, or ask SnapEDA, before publishing the files." | WEAKER |

## QUIETFW

| Line | Sentence now | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 35 | "40 is the INA240's, borrowed" | The INA240 cancels its own slow noise. Borrowing its figure hides the main risk | [sensing/noise](../sensing/noise.md), arithmetic and contradictions table. Checked: that page, not the INA240 sheet | "40 is the INA240's, borrowed. That part cancels its own slow noise; the c1's sheet does not say" | WEAKER |
| 36 | "Pickup from switching, slow drift: Not predictable from paper" | Pickup still is not. Slow noise can be bracketed, but only within a factor of about 20, and with other makers' parts | Same: 0.5 mA with an ordinary amplifier, about 9 mA with a poor one, more if the zero is hours old ([REVIEW](../sensing/REVIEW.md)) | "Pickup from switching: not predictable from paper. Slow amplifier noise: somewhere from 0.5 to 9 mA, judged from other parts. Drift: 5 mA per °C and phase, typical" | WEAKER |
| 138 | "The one measurement that would settle it" | A pass with no motor is needed but not enough. Real current and long wires add pickup | [procedures/current-noise](../procedures/current-noise.md), decision table | "The first measurement to make" | WEAKER |
| 140 | "Record raw current codes from one c1 for ten seconds" | Our own present procedure is five runs of 20 s at gain 20, then five at gain 40 | Checked: `topics/FIRSTJOINT.md:40` | "Record raw current codes from one c1, five runs of 20 seconds at gain 20 and five at gain 40, switching at zero volts, with no motor connected. A pass does not cover noise with a motor." | WRONG NOW |

## RIPPLE

| Line | Sentence now | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 25–27 | Drive heat of all three motors, for example M8325s "6.8 / 30.2 / 54.9 W" | The x1 formula uses a dead-time term of 0.7 µV·s. The maker fitted 0.33 to heat measurements, then raised it so the temperature guess errs high | [bench/unknowns](../bench/unknowns.md), finding 8. Checked: `fw/moteus_hw.cc:600-603, 653`; `studies/ripple/ripple.py`, `drive_loss`. By hand below | Add under the table: "Drive heat uses the maker's deliberately high dead-time figure. With the value he fitted it would be 10 to 15% lower by hand: M8325s 6.0 / 26.8 / 49.2 W, MAD 8318 5.1 / 22.8 / 41.8 W, mj5208 1.6 / 6.9 / 12.4 W." | WEAKER |
| 33–36 | Best rates, for example "M8325s, 14 kHz" | Same term, wherever the x1 is the board. The n1 and c1 terms were not raised. The effect is small: about 0.6 kHz at 14 kHz | Same. Checked: `fw/moteus_hw.cc:494, 567` | Add under the table: "Where the board is an x1, the best rate is about 4 to 5% higher than shown, by hand." | WEAKER |
| 42–49 | "Drag included" torque, for example MAD 8318 "0 / 0.43 / 0.68" | The column counts the heat of drag but does not take the drag's own torque off. The shaft gets less than the table says | **Missed by the first reader.** Checked: `studies/ripple/run.py:31-33`. By hand below | Add under the table: "'Drag included' counts drag as heat only. The shaft gets less by the drag torque itself: about 0.17 N·m on the MAD 8318, 0.02 on the mj5208." | WEAKER |
| 51 | "60 to 100 kHz adds 57% to the little that is left" | At the shaft it is about double, for the same reason | Same. By hand: (0.68 − 0.17) ÷ (0.43 − 0.17) = 2.0 | "60 to 100 kHz adds 57% to the winding torque that is left, and roughly doubles what reaches the shaft" | WEAKER |
| 46 | M8325s: "no drag data" | One student thesis fitted one motor: 0.102 N·m fixed, plus 0.000475 per rad/s (the unit is our reading). It measured only up to 10 rad/s. This row is at 96 rad/s | [heat/m8325s](../heat/m8325s.md), finding 7. Checked: [thesis](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf), section 4.4.2, Figure 4.7, Table 4.3. Torque there comes from motor current | "no drag data at this speed; one unit showed about 0.10 N·m below 10 rad/s" | WEAKER |
| 46 | M8325s: "2.97 / 3.16 / 3.20" | It rests on 40 A, checked with cooling of 1.3 K/W that is scaled by weight from another motor. Our scaling rule missed one measured motor by 34% | [blind/m8325s-COMPARE](../blind/m8325s-COMPARE.md). Checked: `studies/ripple/motors.json`, `rth_label` | Add below the table: "The M8325s cooling is scaled from another motor. The same kind of rule missed one measured motor by 34%." | WEAKER |
| 82 | "Even at gain 5 and 54 V, its absolute maximum" | 54 V is the limit of the n1 and x1. The c1, used in this page's control runs, stops at 51 V | Checked: `vendor/moteus/docs/reference/hardware.md:17-21` | "Even at gain 5 and 54 V, the absolute maximum of the n1 and x1 (the c1's is 51 V)" | WEAKER |
| 141 | "4.5 converter steps, close to the maker's own figure for x1" | The maker measured the sum of three phases, 0.62 A, and divided by √3. That is right only if the phases are independent | [sensing/noise](../sensing/noise.md), finding 4. Checked: `fw/test/simulation_fixture.h:195-201` | "'Noisy sensor' is 4.5 converter steps, close to a per-phase figure the maker worked out for x1 from the sum of three phases." | WEAKER |

**The dead-time sum.** The term is 12 × rate × constant × (peak current ÷ π). At 40 A and 15 kHz that is 12 × 15,000 × 0.7e-6 × 12.73 = 1.60 W of 6.8 W. Using 0.33e-6 removes 0.85 W at 15 kHz, 3.4 W at 60 kHz and 5.65 W at 100 kHz. For 34 A it removes 0.72, 2.9 and 4.8 W; for 13 A, 0.28, 1.1 and 1.8 W. The term goes in step with rate, so this hand sum is enough. No rerun is needed for the table.

**The drag sum.** MAD 8318 at 25 turns a second: 0.1272 + 0.001829 × 25 = 0.173 N·m, or 27 W. The winding budget is 1.5 × 0.0208 × 34² = 36 W. At 60 kHz, 36.1 − 7.7 − 27.2 = 1.2 W is left, so torque is √(1.2 ÷ 36.1) × 2.35 = 0.43 N·m. That matches the page, so nothing was taken off for drag. mj5208: 0.01289 + 0.0001469 × 33.3 = 0.018 N·m.

**Kept, with a note.** The 9.9 µH at line 25 is the maker's figure. One user's drive stored 14.3 µH and 32 mΩ ([heat/m8325s](../heat/m8325s.md), finding 3; the [post](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8) does not name the motor, but its 20 pole pairs and 0.0827 N·m/A match). At 14.3 µH ripple current falls by 31%. Its copper heat falls by about 35 to 50%, depending on which resistance is used. Faster switching would then be worth even less, so the page errs on the safe side.

## DISTURBANCE

| Line | Sentence now | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 63 | "For the x1 the maker states 0.36 A, about 4.5 steps, with no raw data" | Same as RIPPLE:141 | Same lines | "For the x1 the maker works out 0.36 A per phase, about 4.5 steps, from the sum of three phases, with no raw data. If the phases share that noise, it makes no torque" | WEAKER |
| 102 | "until a brake grips, which takes 24 to 32 ms with the brakes we chose" | It is an estimate from the maker's table and a coil model, with our fast clamp. 32 ms is not a limit | [blind/brake-time-COMPARE](../blind/brake-time-COMPARE.md); [brakes/SECOND](../brakes/SECOND.md), finding 3 (two votes of three for a 45 ms stress case). Checked: those pages | "until a brake grips. We estimate 24 to 32 ms with the brakes and clamp we chose. Nobody has measured it, and it could take longer" | WEAKER |
| 109 | "ISO/TS 15066 is a guide for robots working near people. We read reprints of its table [3][4], not the standard." | Its content has moved into ISO 10218-2:2025, and whether the limits changed is unknown. A free German insurers' sheet from 2017 prints the forces that ISO/TS 15066 took over | [standards/which](../standards/which.md), finding 2. Checked: [DGUV FB HM-080](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), Table A.2 and note 4: 140 N hand, 130 N lower leg. It covers industrial robots only | "ISO/TS 15066 is a guide for industrial robots working near people. Its content is now in ISO 10218-2:2025, which we have not read. We used reprints of the older table [3][4]; a free German insurers' sheet gives the same two forces." | WRONG NOW |
| 129 | "A published soft gripper … found slip within 100 ms [5]." | It missed some slips: recall, the share of real slips it caught, was 0.84. The 100 ms counts from the sensor's first change, for slips it did find | Checked: [arXiv 2506.18960v3](https://arxiv.org/html/2506.18960v3), Table II and sections IV-B, V-A, through a page-reading tool | "A published soft gripper with sensing in the fingers typically found slip within 100 ms, but missed about one slip in six [5]." | WEAKER |

## FASTLOOP

| Line | Sentence now | What is wrong or unsupported | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 6 and 141 | See "Do these first" | | | | |
| 128 | "n1 and x1 now carry the noise in the maker's plots: 2.06 and 4.5 converter codes" | The x1's 4.5 is not from a plot. It is worked out from a three-phase sum | As RIPPLE:141 | "n1 now carries the noise in the maker's plot, 2.06 converter codes. x1 carries 4.5, which the maker worked out from the sum of three phases." | WRONG NOW |

**What the rotor evidence allows.** The page changed the rotor at one shake level, 3.4 N·m. Both 1.5 times heavier and 0.67 times lighter removed the failure there. The failing band may simply move to other levels. So neither "the case is gone" nor "it needs a light rotor" is shown.

## Experiment cards

| | A. Fast loop with the newer rotor | B. x1 drive heat with the fitted term |
|---|---|---|
| Question | Does the 20 kHz loop still fail anywhere with a rotor of 5.33e-4 kg·m²? | Do the best rates move as little as the hand sum says? |
| Why it matters | It is the only case that favours the fast loop | It confirms a small correction |
| Method | Repeat the shake sweep on the light finger at 4.4, 5.33 and 7.6e-4, at every shake level. Add 1.0e-4, a community figure seen only in a search result and unverified | Change one constant for the x1 and rerun `studies.ripple.run` |
| Expected by hand | No failure at 3.4 N·m for 4.4e-4 and close to it. A failing band may appear at other levels | 6.0 / 26.8 / 49.2 W for the M8325s; best rate near 14.6 kHz |
| Would change our minds | Failures over a band as wide as today's four levels | A best rate above 20 kHz at rated current |
| Load, priority | Light to heavy, medium | Light, low |

## Facts the pages do not mention

- **The c1 re-trims its amplifiers at every start.** The maker stopped doing this on boards with the sister chip, because some units showed a step near zero current. His note does not name the c1. This matters for QUIETFW's recordings. Checked: `vendor/moteus/CHANGELOG.md`, Unreleased.
- **Release 1.2.1 still has that step on the n1** ([open/SECOND](../open/SECOND.md), change 2). FASTLOOP's n1 runs do not include it.
- **Tracking the zero while running is a different firmware change from averaging.** ODrive's open firmware does it. Nobody has shown it on a c1 ([sensing/noise](../sensing/noise.md), finding 7).
- **The button's supply voltage is an open question.** FORCESENSOR feeds it 2.8 V. The maker's table starts at 3.3 V (Honeywell FSS sheet, excitation row). Settle this before the button test at the top of this page.

## Checked claims that still stand

Marked (2) where the second reader opened the source again.

**QUIETHW**
- Lines 9 and 23: 34 of 36, 5 of 36 and none; 2 mΩ is the largest bare value that passed. They match [SHORT](../../topics/SHORT.md).
- Line 41: 0.02 × 10 ÷ 0.035 = 5.7 mN per mA (2).
- Lines 173–178: code sizes, drift per 10 °C and the sensing range agree with the data sheet and `fw/bldc_servo.cc:307-327`.
- Lines 181–183: 1.75 A × 0.95 = 1.66 A, or 9.5 N. Speed falls by 1 − 70 ÷ 82 = 15% (2).
- Line 184: the −5 V and ±3 V for 200 ns limits (DRV8323 p. 12). Defaults of 4 µs and 500 mV (`fw/drv8323.h:306, 331`). By hand 24 V × 4 µs ÷ 1 µH × 20 mΩ = 1.9 V (2).
- Line 260: a revised c1 stays a paper plan until the noise test. The [copy debate](../debates/drive-bought-or-copy-VERDICT.md) agrees.

**QUIETFW**
- Line 19: nobody has published a c1 noise figure. Two later searches found none.
- Line 35: the DRV8323 sheet gives no noise figure (pp. 16–17).
- Line 121: one zero, rounded down (`fw/bldc_servo.cc:1087-1113`) (2). The converter clock is the processor clock divided by two (`:578-584`), 85 MHz. The limit with all converters running is 52 MHz (DS12288, table 66).
- Line 142: debug bits 4 to 6 send the three raw codes (`fw/bldc_servo.cc:1151-1158`) (2). 7 bytes × 10 bits × 30,000 = 2.1 Mbit/s.
- Line 171: 8.0 and 5.4 mA match FIRSTJOINT.
- Line 173: "about 2%" matches EVIDENCE-DRIVES:35.
- Line 195: the DRV8353 settles in 1,000 ns at gain 20 (p. 14).

**RIPPLE**
- Line 134: 624 to 730 mA and 113 to 114 mA match CONTROLLERS, lines 78 and 79.
- Line 181: the M8325s iron loss is scaled from another motor. The thesis does not test it: at 10 rad/s its speed term is only 5% of the drag.
- Line 182: the heat formula was fitted at 15 and 60 kHz (`fw/moteus_hw.cc:595`) (2).

**DISTURBANCE**
- Line 7: nobody has published the c1's noise.
- Line 65: the 16-bit current register moves in 0.1 A steps (`docs/protocol/registers.md:18`).
- Line 101: detection frees nobody. The [standards count](../standards/SECOND.md), change 5, now asks for a written plan for a trapped person.
- Line 109: 140 N for a hand and 130 N for a lower leg (2).

**FASTLOOP**
- Line 130: no maker figure for the rotor. Later library searches found none.
- Line 136: 1.4 µs to spare, or 0.2 µs too late with busy memory, matches [REVENEW](../../topics/REVENEW.md), lines 104–110.
- Line 9: a rotor 1.5 times heavier passes at 3.4 N·m (`fastloop/results.json`) (2).
- Line 143: no noise figure for the c1.

## Not checked

- Pass counts that come only from our own runs were compared with nothing. The library has no review of these five studies or their tests.
- Claims about VESC, ODrive S1, Novanta, SimpleFOC and inductor parts and prices were not reopened. The library does not cover them for these pages.
- Main linked pages, result files and test files were listed and exist. Anchors were checked for FIRSTJOINT and FORCESENSOR only. Web links on the pages were not all opened.
- Whether FASTLOOP's spring results (line 122) change with the newer rotor.

## Changed by the second reader

- **Two reruns became one.** The x1 drive heat needs only a hand sum. Rows for the MAD 8318 and mj5208 were missing and are added. The best rate moves by about 0.6 kHz, not enough to hold back the page.
- **Buying order: WRONG NOW became WEAKER.** It is a vote about advice, not a contradicted fact. Line 254 also had to change.
- **FASTLOOP:6 was overstated the other way.** The first text said the case needs a light rotor. A lighter rotor removed it too. Line 141 was missed and is added.
- **RIPPLE "drag included" was missed.** The column leaves out the drag torque itself. Lines 42–49 and 51 are new rows.
- **RIPPLE:46 was overstated.** The thesis stops at 10 rad/s, so "0.15 N·m at 917 rpm" was a tenfold stretch. The claim that it backs our iron-loss figure is withdrawn.
- **QUIETHW:19 was overstated.** The 0.1 to 0.2 N figures are errors in judging force, not gentle work done.
- **QUIETHW:65** now compares like with like, on the torque axis.
- **Softened to WEAKER:** QUIETFW:36 and RIPPLE:82. **Raised to WRONG NOW:** DISTURBANCE:109, because the guide's content has moved.
- **Copper heat at 14.3 µH:** 35 to 50% lower, not "about half".
