# Corrections for PACKAGE.md, ROBOTPACK.md and LEGRATIO.md

**The most urgent corrections: 15:1 has no bad-day margin to rely on, the 12:1 "8% to spare" needs more than our own 60 A setting, and nine cells is no longer the library's choice.** The final battery debate says plan on eight at 15:1, held to 10 rad/s, by two votes to one. Buy no pack yet.

Written 2026-12-23. The pages were compared with the library, and the lines that matter were checked again in the code or stored results. Nothing was run or measured. Corrected numbers marked "by hand" are estimates and do not replace a rerun. All project numbers are calculation or simulation. A second reader corrected this page on the same day; see the end.

## Words and classes

- **Bad day:** motor 10% weak, 30% more winding resistance, twice the gear friction.
- **Drag:** torque lost inside the motor itself, before the gear.
- **Easing:** lowering the motor torque after a stop until it only carries the load.
- **WRONG NOW:** the sentence is false, or our own sources contradict it.
- **NEEDS RERUN:** an input or a rule is wrong, and only a new run gives the right number.
- **WEAKER / STRONGER:** the evidence supports less, or more, than the sentence says.
- **STALE LINK:** a link or line reference no longer points to the right place.

Paths in the evidence column: library files are under `library/`, code is under `independent/commercial/`.

## Five causes behind most rows

**A. Motor drag is missing from the standing check.** `studies/package/sweep.py`, function `joint`, adds `iron` to `move` and not to `hold`. The motor-drag term is 0.1272 × 0.840 ÷ 0.646 = 0.165 N·m (`studies/gearing/catalog.py:21`).

- By hand, 15:1, two stages, bad day: (17.28 × 1.2377 + 1.217) ÷ 15 = 1.507 N·m now, 1.672 with drag. That needs 22.6 A. The winding allows 21.0 A. Winding margin **-7%**. The page prints +1%, which is the voltage margin; the winding margin without drag is +3.5%.
- Only 0.052 N·m of drag fits. Scaled from three measured motors the drag is 0.056, 0.110 or 0.165 N·m. That gives about 0, -4 or -7%.
- *Doubt:* the gear figure may already hold part of this drag. With 0.165 N·m the margin is then about -2%, and with the two smaller figures 15:1 passes. "No margin to rely on" is safe. "Misses by 7%" is the harsh end, not the result.
- Source: `code-studies/legratio.md` bug 1, upheld in `legratio-REVIEW.md`. Confidence: high on the missing term, medium on the sign, low on the size.
- **Eased rows do not move.** At rest, friction anywhere, the motor's own included, can help hold the load. Easing uses that.

**B. No ratio check uses our own 60 A setting.** The sweep checks the motor's 80 A and the drive's 120 A. `studies/package/spec.py` sets `i_max=60`. At 60 A the motor makes 0.083 × 60 ÷ (1 + (60 ÷ 258)²) = 4.72 N·m. **We chose the 60 A. It is not a limit of the motor or the drive.** So the cells below fail as the package is set, not by nature. A higher setting would bring some back, but the clamp, the stop card and the heat were sized around 60 A and must be checked again first.

- `studies/legratio/points.csv` stores 65.8 A for 12:1 and 62.1 A for 13:1 on the bad day. 14:1 needs 59.1 A and 15:1 needs 56.7 A.
- Source: `tests/package.md` hole 1, widened in `tests/package-REVIEW.md`. Confidence: high.

**C. The small drives' heat was worked out at the delivered current limits.** `studies/package/heat.py:18` uses 100 A (n1) and 20 A (c1). Our list sets 20 A and 5 A, and that makes the drive cut back earlier.

- By hand, n1 at 9.6 A: 40 + 4.1 × (1.603 + 0.107 × 9.6 + 0.01525 × 9.6²) = 56.5 °C. The drive allows 9.6 A at exactly that temperature.
- Source: `heat/drive.md` finding 5; `heat/SECOND.md` change 3 (3 of 3). Confidence: medium. With a double burst after the hold, the case behind the printed 13.8 A, the same rule gives about 7.4 A.

**D. Robots are scored too kindly.** `studies/robotpack/pack.cpp:86` calls it a fall only above 0.6 rad, 34.4 degrees. The run ends 2 s after the plan.

- Source: `code-studies/robotpack.md` bug 1, upheld. I read the stored tilts again. Confidence: high.

**E. Nine cells rests on a speed we invented.** Our example leg must turn at 12 rad/s. The simulated knee peaked at 3.75 rad/s in a fast crouch, and our stop board trips at 10.

- At 15:1 on a bad day, eight cells have 4% of voltage room at 10 rad/s and fall 10% short at 12, by hand.
- Eight cells do not cure cause A. That is winding heat.
- Source: `debates/battery-FINAL.md`, which replaces `battery-VERDICT.md`. Confidence: about 60%, in the judge's own words. The settings, clamp and diode values on PACKAGE all belong to nine cells and would change.

## PACKAGE.md

| Line | The sentence now | What is wrong | Evidence | Replacement | Class |
|---:|---|---|---|---|---|
| 3 | "The heavy joint, at the 15:1 you can buy, has about 9% to spare on expected values and about 1% on a bad day. Treat that 1% as zero" | Cause A | A | "The heavy joint, at the 15:1 you can buy, has about 9% to spare on expected values and none to rely on for a bad day. With the motor's own drag counted it misses by 0 to 7%, by hand, unless the torque is eased after a stop." | WRONG NOW |
| 3 | "With the friction of a real two-stage gear, 14:1 fails the bad day by 3%" | Cause A makes it larger | A; `code-studies/legratio.md` table, -13% | "With the friction of a real two-stage gear, 14:1 fails the bad day by 3%, and by 7 to 13% with the motor's own drag counted, by hand." | WEAKER |
| 3 | "One set of parts passes our sizing checks …: 9 cells" | Cause E. The checks pass at our invented 12 rad/s | E | "One set of parts passes our sizing checks for the example arm and leg on expected values, with 9 cells at 12 rad/s. For a real robot we now plan on 8 cells at 15:1 and at most 10 rad/s, and buy no pack yet." | WEAKER |
| 3, 23 | "The arm has room to spare", with an x1 and M8325s at the shoulder | Missed before. A straight, level arm with 1 kg loads the shoulder with 19.8 N·m. The heavy parts hold 24.8 at 14:1 on expected values, but 17.6 on a bad day (line 240), before drag | `followup/true-arm-REVIEW.md` section 3; `stretch.json` opened | Add: "The shoulder does not have that room: holding 1 kg on a straight, level arm for ever passes on expected values and fails the bad day, by hand." | WRONG NOW |
| 21 | "The only count that passes the bad day at every reading of friction at rest" | All 5 stored bad-day passes stop at 14 to 15:1 with 2 to 9% of standing heat margin (`studies/package/passes.csv`). By hand, with 0.165 N·m of drag: 14:1 -8%, 14.5:1 -5%, 15:1 -2%. With 0.110, 15:1 passes. With 0.056, 14.5:1 and 15:1 pass. No one-stage gear at these ratios was found | A | "The count with the most voltage for speed. It is no longer shown to pass the bad day at every reading of friction at rest, because the motor's own drag was left out." | NEEDS RERUN |
| 21, 226 | The choice of 9 cells | Cause E. The first reader used the first verdict; the final vote went the other way | `debates/battery-FINAL.md`, opened | "**Plan on 8 cells at 15:1, held to 10 rad/s, and buy no pack yet.** Nine is needed only if a real move passes 10 rad/s near peak torque. The tables on this page still use 9 cells and 12 rad/s." | WRONG NOW |
| 22 | "14:1 to 15:1 pass the bad day on every reading of friction with one-stage friction. With real two-stage gears 15:1 has about 1% left" | Cause A removes both | A | "No ratio is now shown to pass the bad day when the motor pays for all friction. Of the ratios on sale 15:1 comes closest, and it probably needs easing." | WRONG NOW |
| 23 | "Holding 1 kg still also passes the 13.8 A an n1 can hold" | 13.8 A belongs to a 100 A limit and leaves room for a double burst. With our 20 A it is about 7.4 A on the same rule, or 9.6 A with no burst | C | "Holding 1 kg still also passes what an n1 can hold: about 9.6 A for ever with our 20 A setting, by hand, and less if a burst must follow." The choice of an x1 gets stronger. | WRONG NOW |
| 24 | "Update the n1 to firmware 1.1 or newer" | The maker calls 1.1.0 and 1.1.1 erroneous. The gate fix is listed under 1.1.2 (`vendor/moteus/CHANGELOG.md`, opened). Dropped replies are fixed in 1.2.1 ([maker's current list](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md), read; our saved copy stops at 1.2.0) | `field/SECOND.md`, `open/SECOND.md`, both 3 of 3 | "Update the n1 to firmware 1.2.1 or newer with `moteus_tool` before it runs at this voltage. Never run one below 1.1.2. Release 1.2.1 can still misread small currents on an n1; that fix is not released yet." | WRONG NOW |
| 24 | The n1 row says nothing about light | The maker asks for a cover against light | `field/SECOND.md` finding 6 (3 of 3) | Add: "Cover every n1 against light without blocking its fan." | WEAKER |
| 26 | "Rate it for 1.8 kW and about 50 J in one hard stop, 72 J at 1.5 times job speed" | The clamp with the lowest threshold can take a whole slow stop: 154 J is stored at 14:1, plus 6 to 8% at 15:1 | `battery/SECOND.md` finding 3; [LATEST](../../topics/LATEST.md) line 107 | "Rate it for 1.8 kW and about 165 J in 0.2 s, because one clamp may take a whole stop alone. Whether 165 J is enough is still open." | WRONG NOW |
| 28 | "about 14 N·m at the shoulder" | A straight, level arm with 1 kg loads that joint with 2.016 kg·m × 9.81 = 19.8 N·m. 14 N·m holds only (14 + 0.609) ÷ 0.881 = 16.6 N·m, friction included. The brake needs 0.881 × 19.8 - 0.61 = 16.8 | `followup/true-arm-REVIEW.md` section 3 | "at least 17 N·m at the shoulder just to hold a straight, level arm with 1 kg, by hand, with friction helping and no margin. For 1.3 times that load it is about 22 with friction and 26 without. Not tested. 14 N·m was tested in one easier pose." | WRONG NOW |
| 28 | "37.8 N·m heavy" | The nominal torque holds up to 60 °C. Above that take off 10%, above 80 °C 20%, and from 100 to 120 °C 30% (mayr B.8981.EN p. 15, note 2, opened) | `fall/SECOND.md` change 4 | Add: "A 4 N·m brake gives 60 N·m at 15:1 up to 60 °C and 42 at 100 to 120 °C, before friction." | WEAKER |
| 29 | "3. Cut the supply 3 ms after the reset, never before" | "Never before" stands. For a robot on its feet the cut should come late | `switch/SECOND.md` change 2 (3 of 3); simulated for one leg only | "3. Never cut the supply before the reset. On a single joint on a stand, cut 3 ms after it. On a robot that must balance, keep the branch on while it steadies, then cut." | WEAKER |
| 35 | "a program that freezes while lowering lets the hand run 71 to 106 mm past its path, not 53" | Counted past the *end* of the path. The worst moment was not tried, and the 53 mm run went 116 mm further than a planned pause. The modelled arm is 17.6 kg at 0.10 m | `code-studies/guardpack.md` bug 4, upheld; `followup/true-arm.md` finding 5 | "a program that freezes while lowering let the hand run 71 to 106 mm past the end of its path, not 53, in six simulated joints. The worst moment was not tried and the arm was not a real shape, so expect more until this is rerun." | NEEDS RERUN |
| 36 | "It caught 9 of 9 at 1.28 m/s but 1 of 9 at 1.4 m/s" | True only for a brake at the maker's own speed. At 1.2 m/s and 14:1 it caught 1 of 9 at 24 ms and 0 of 9 at 28 and 32 ms. At 15:1, the ratio we now advise, it was 5, 0 and 0 | [REVENEW](../../topics/REVENEW.md) lines 75 to 86, opened | "With the maker's brake times it caught 9 of 9 at 1.28 m/s but 1 of 9 at 1.4 m/s. With the 24 to 32 ms we expect, it caught 0 or 1 of 9 even at 1.2 m/s at 14:1, and 5, 0 and 0 of 9 at 24, 28 and 32 ms at 15:1." | WEAKER |
| 48 | "1.23 Ω for the first row and 0.63 Ω for the second" | These are 14:1 values. At 15:1 one leg joint returns about 704 W | `switch/SECOND.md` change 8. By hand: 1,665 ÷ (2 × 704 + 59) = 1.13 | "At 15:1 the resistor must be below 1.13 Ω for the first row and 0.58 Ω for the second. At 14:1 it was 1.23 and 0.63." | WRONG NOW |
| 49 | "each heavy joint returning 647 W at once" | The same | same | "each heavy joint returning about 704 W at once at 15:1, 647 W at 14:1. That leaves the 1.0 Ω clamp 14% to spare." | WRONG NOW |
| 62, 75, 90 to 93 | "5 of 6,545" bad-day passes; "14:1 to 15:1, best 4%"; the friction-at-rest table | Cause A | A | Add above each table: "The motor's own drag is not in this check. With the study's own drag figure, by hand, none of the five bad-day passes survives when the motor pays for all friction. With the smallest figure 14.5:1 and 15:1 do." | NEEDS RERUN |
| 92, 95, 107 | "13% at 9 cells, 12.5:1"; "8 cells and 12:1 to 13:1 are not ruled out"; "Same, with 12.5:1: 25% / 13%" | Missed before. The 12.5:1 bad day needs more than 60 A and is 2% short, by hand: 4.33 N·m asked, 4.25 made | B; `tests/package-REVIEW.md` table; sum repeated | Add: "12.5:1 needs slightly more than our 60 A setting on the bad day, and 12:1 needs more still." In the 12.5:1 row write "fails by about 2% at 60 A, by hand". | WRONG NOW |
| 73 to 76 | "10:1 2%, 11:1 12%, 12:1 23%" at 9 cells | Low ratios are limited by standing heat, so drag hits them. By hand: about -6%, 2% and 11% | A | "With 0.165 N·m of motor drag, by hand, at 9 cells 10:1 fails, 11:1 keeps about 2% and 12:1 about 11%." | NEEDS RERUN |
| 81 | "698 N at 14:1, against 627 N at 12:1, 549 N at 10:1 and 466 N at 8:1" | The model ties the rotor rigidly to the leg. A springy gear lowers every figure | `code-studies/legratio.md` bug 3, upheld | "In our landing study with a rigid gear and the lighter rotor the hardest hit is 698 N at 14:1, against 627 N at 12:1, 549 N at 10:1 and 466 N at 8:1. A springy gear would lower all four. The order should stay." | NEEDS RERUN |
| 95 | "Nobody has tried it." | LEGRATIO tried easing in simulation | [LEGRATIO](../../topics/LEGRATIO.md) lines 147 to 187 | "[Leg ratio](../../topics/LEGRATIO.md) has tried it in simulation. Nobody has tried it on hardware." | WRONG NOW |
| 97 | "At 9 cells n1, x1 and r4.11 all pass on both days" | Cause C. At 20 A the n1 has about 0.7 °C left on the bad day. With the 10% our bad day takes off as well, the burst is cut from 16.5 to about 15.8 A | C; `heat/drive.md` finding 5 | "At 9 cells x1 and r4.11 pass on both days. The n1 passes the expected day. On the bad day, with our 20 A setting, it has no margin and may cut the burst by about 4%, by hand." | NEEDS RERUN |
| 105 to 111 | "As chosen: 15% / 2%" and the bad-day column | Cause A: "As chosen" becomes about -8%, by hand | A | Change the bad-day cell of "As chosen" to "fails by about 8% with motor drag, by hand" and mark the column "rerun needed". | NEEDS RERUN |
| 113 | "Motor loses torque like the small U8: 5%" | Needs about 67 A, so it is 4% short at 60 A | B; `tests/package-REVIEW.md` table | "fails by about 4% at our 60 A setting, by hand; passes from about 67 A, with 5% at the motor's 80 A" | WRONG NOW |
| 136 | "Just above the bad-day burst" | True for the motor at 14:1 and 15:1. But the heat tables behind the page used 120, 100 and 20 A | C | "Just above the bad-day burst at 14:1 and 15:1. The heat tables on this page were made with the delivered 120, 100 and 20 A and must be run again." | NEEDS RERUN |
| 139 | "A limit takes braking torque away just when it is needed" | The code leaves the braking current alone. The maker's comment says so (`vendor/moteus/fw/bldc_servo_structs.h:667-669`) | `followup/regen-limit.md` finding 1; `battery/SECOND.md` finding 10. Code opened | "As delivered. A limit leaves the braking order alone and adds a second current that only makes heat, about 130 W at 60 A. The two together can reach 85 A." | WRONG NOW |
| 140 | "20 ms stopped healthy arms when the computer paused" | The pause was planted, in 3 simulated arms. And this is not our 20 ms permission | `followup/permission-time.md` finding 8; `guesses/SECOND.md` | "Command lost for 50 ms: act. A planted 20 ms pause stopped 3 of 3 simulated arms at a 20 ms limit. Our own 20 ms permission is a separate limit and ends first." | WEAKER |
| 141 | "Then slow down and hold position" | It pulls to the last *ordered* angle at full stiffness and drops the extra torque. It kept 3 of 24 robots up at a carrying hip roll and 16 of 24 at a hip pitch | `code-studies/stepping-REVIEW.md` item A; `fall/SECOND.md` change 5 | "Then slow down and hold the last ordered position. The best of three modes, but do not count it as a stop for a carrying hip." | WEAKER |
| 142 | "100 rad/s² at the joint" | A real 4.4 kg arm at 0.4 m needs 89 N·m for that. 60 A gives about 70 | `followup/true-arm.md` finding 6, sums upheld | Add: "The bench arm with its weight at the hand can slow at only about 74 rad/s² with 60 A, by hand, and a straight shoulder arm at about 54." | WEAKER |
| 143 row and list | No rule against modes that ignore silence | Current, zero-velocity, PWM and voltage modes, or a position order without a timeout, never time out | `patches/SECOND.md` change 6 (2 of 3) | Add below the table: "Never use a mode that ignores silence: current, zero-velocity, PWM, voltage, or a position order without a timeout." | WEAKER |
| 152, 153 | "Our winding limit; starts cutting 20 C earlier" | The M8325s sensor has constant 3435. moteus fixes 4050 (`vendor/moteus/fw/thermistor.h:58`). A real 110 °C reads about 95 °C | `heat/SECOND.md` changes 1 and 2. By hand: 776 Ω, which reads 94 to 95 °C | "Our winding limit. On the M8325s also set `servo.motor_thermistor_ohm` to about 15,800 and prove it with resistors. Without that, by hand, the drive starts to cut late and stops near a real 127 °C, not 110. Do not copy 15,800 to the arm motor." | WRONG NOW |
| 152 | "1" for the arm's be8108 | No source confirms that this motor has a sensor | `heat/SECOND.md`, undecided | Add: "Whether the be8108 has a sensor is unverified. Without one this setting protects nothing." | WEAKER |
| 213 | "With them, at 15:1, the same slip left the heavy joint's hand at most 18 mm off its path" | The number is right. It hides that our angle-jump check cannot see any slip on this joint: its limit is 0.245 rad and half a turn is 0.157 | `code-studies/guardpack.md` bug 1, upheld | Add: "Our angle-jump check never fired on the heavy joint for these slips, because its limit was wider than any slip. The other checks did the work." | WEAKER |
| 226 | "8 passes on expected values, and on the bad day if the motor carries only the load at rest" | At the 15:1 you can buy, 8 cells fall 3% and 10% short at 12 rad/s. At 10 rad/s they have voltage to spare, 4% on a bad day | `debates/battery-FINAL.md`, `battery-VERDICT2.md` | "At 15:1 and 12 rad/s eight cells fall 3% short on expected values and 10% on the bad day. At 10 rad/s they have 4% of voltage room on the bad day, by hand. No cell count cures the winding heat." | WRONG NOW |
| 228 | "15:1 passes every reading, but only by about 1% with a two-stage gear. 14:1 passes every reading only with one-stage friction" | Cause A | A | "**Start at 15:1**, because no 14:1 gear was found and 15:1 comes closest. No ratio is shown to pass the bad day without easing." | WRONG NOW |
| 228 | "10:1 is the lowest that passes, with 2%" | Cause A: about -6% | A | "11:1 is about the lowest that passes on expected values, by hand." | NEEDS RERUN |
| 229 | "With the 21 to 25% seen on small motors it passes expected values by 5%" | Cause B | B | "With the 21 to 25% seen on small motors it fails even on expected values at our 60 A setting, by about 4% at 14:1 and 3% at 15:1, by hand. A higher setting could restore it, but not the bad day." | WRONG NOW |
| 240 | "24.8 / 17.6" | Cause A: about 22.7 / 15.7, by hand (the first reader wrote 22.9 / 15.8). Expected: ((1.970 - 0.165) × 14 - 0.41) ÷ 1.0965 = 22.7. The second is below the 17.28 needed | A | "About 23 / 16 with 0.165 N·m of motor drag, by hand; 24.8 / 17.6 without it" | NEEDS RERUN |
| 241, 243 | "67.4 / 56.0" and "181 / 144" | The search stopped at the drive's power limit, never at 60 A | B; `tests/package-REVIEW.md` | "At our 60 A setting, by hand: peak about 57 / 46 N·m, acceleration about 143 / 109 rad/s². Stopped by the set current." | WRONG NOW |
| 251 | "So the package can take harder pushes, but not longer standing loads" | Still true, by less | B | "So the package can take somewhat harder pushes, but not longer standing loads or much more speed in the legs." | WEAKER |
| 276 | "If its cooling is 20% worse, the bad day fails." | Right, but the test is too narrow. The same weight rule misses one measured motor by 34% | `blind/m8325s-COMPARE.md` | "If its cooling is 20% worse, the bad day fails. Our rule of thumb misses one measured motor by 34%, so 20% is not a worst case." | WEAKER |

`settings.csv` and `spec.json` also need care. They hold 14:1 values without naming a ratio. `spec.json` still says 20 ms for the brake and one stop order for every fault (`tests/package-REVIEW.md` holes 3 and 6).

## ROBOTPACK.md

| Line | The sentence now | What is wrong | Evidence | Replacement | Class |
|---:|---|---|---|---|---|
| 43, 139 | "**Choose about 14 N·m.**" | The load in that run was 12.5 N·m. The straight, level arm loads the joint with 19.8 | `followup/true-arm-REVIEW.md` section 3 | "**14 N·m held this pose. A straight, level arm with 1 kg needs at least 17 N·m, by hand, with no margin.** Choose the brake for that arm." | WRONG NOW |
| 42 | "One shared wire closes all. **Only for a robot that does not step**" | Right. The library adds that a braked robot is tipped by a bump of 10 N·s | `debates/stop-near-people-VERDICT.md` | Add: "A braked robot is also easier to tip: 24 of 24 fell at 10 N·s from at least one side." | STRONGER |
| 51 | "As recommended … 0 of 12" for the hung knee | In 4 of 12 runs (robots 40, 41, 42, 44) the false stop came before the fault at 0.5 s. I read the stored times: 0.386 to 0.494 s | `code-studies/robotpack-REVIEW.md` D | Add below the table: "In the first row, 4 of the 12 hung-knee runs were stopped falsely before the fault, so that cell tests the fault on 8 robots." | WEAKER |
| 71 | "The gear's catalogue stiffness: 0.021 rad" | From robot 11, which fell. The largest among runs that stayed up is 0.0195 (`results/twist-5.json`, opened) | `code-studies/robotpack-REVIEW.md` B | "The gear's catalogue stiffness: 0.0195 rad, or 0.021 counting a robot that fell" | WRONG NOW |
| 70 | "Nothing: the rule as it was: 0.051 rad" | The same robot. 0.045 among runs that stayed up | same | "0.045 rad, or 0.051 counting a robot that fell" | WRONG NOW |
| 65 | "Largest reading on 12 healthy robots" | 9 of the 180 runs ended in a fall, and the page does not say so | `code-studies/robotpack.md` bug 5 | "Largest reading on 12 robots without a planted fault. 9 of the 180 runs fell." | WRONG NOW |
| 77 | "The catalogue figure is not good enough for soft gears." | It leaves almost nothing, but did not pass the limit in a run that stayed up | same | "The catalogue figure leaves almost no room for soft gears: 0.0195 of 0.020 rad. So still measure each gear." | WEAKER |
| 105 | "With the recommended settings and no balance control, it survives 6 N·s from behind or in front and 9 N·s from the side" | The runs used the withdrawn wide limit, 0.08 rad. It is the default of the push function in `runs.py`; the stored push files do not name a limit. The nominal figures probably stand, because their largest reading is 0.018 rad | `code-studies/robotpack-REVIEW.md` C; `runs.py` opened | "With the wide 0.08 rad limit and no balance control, the nominal robot survives 6 N·s from behind or in front and 9 N·s from the side. In at least 7 of 12 push runs on varied robots the reading passed the recommended 0.020." | WRONG NOW |
| 133 to 137 | "Single faults" list | The same: all 72 stored runs in `frozen`, `hung`, `slip` and `link` say `"limits": "wide"` | same; files opened | Add under the heading: "These runs used the wide 0.08 rad limit, not the recommended one." | WRONG NOW |
| 114 | "7 of 12, 6 finished" | Some falls may be missed. Robot 38 fell only 0.33 s before its run ended | D | Add: "Runs end 2 s after the plan, so a slow fall can be missed." | NEEDS RERUN |
| 118, 129 | "Leg bus lost in a fast crouch: 6 of 12" | Two of the six leaned 33.3 and 29.1 degrees. A fall is counted from 34.4 | D; tilts read again in `fresh-36` to `fresh-47` | "3 to 6 of 12. Two of the six counted as standing leaned about 30 degrees." In line 129 the earlier "3" becomes "1 to 3". | WRONG NOW |
| 119 | "Knee angle sensor freezes while lowering: 9 of 12" | One of the nine reached 22.2 degrees | D | "8 or 9 of 12" | WEAKER |
| 150 | "As delivered, a drive that trips keeps driving for 9.6 ms" | True at 20 kHz. An x1 is delivered at 15 kHz: 192 ÷ 15,000 = 12.8 ms | `field/issues.md`; `bldc_servo_structs.h:505-511` opened | "At our 20 kHz, with the delivered 256 cycles, a drive that trips keeps driving for 9.6 ms. At the x1's delivered 15 kHz it is 12.8 ms." | WEAKER |
| 161 | "the package's worst 647 W for 40 ms" | 704 W at 15:1 | `switch/SECOND.md` change 8 | "the 14:1 package's worst 647 W for 40 ms. At 15:1 it is about 704 W, not run." | NEEDS RERUN |
| 165 | "Two heavy joints can draw 77 A … so four can draw about 154 A. The branch switch trips somewhere between 140 and 180 A." | 41 to 43 A per joint, 82 A per pair | `switch/SECOND.md` change 5 (3 of 3) | "Two heavy joints can draw 82 A on a bad day at an empty battery, so four can draw about 164 A. The branch switch trips somewhere between 140 and 180 A." | WRONG NOW |
| 181 | "It also passes the 13.8 A its drive can hold." | Cause C | C | "It also passes what its drive can hold, about 9.6 A with our 20 A setting and no burst, by hand." | WRONG NOW |
| 185 | "15:1 did as well as 14:1 here, and 12:1 did worse." | Joint damping was not equal: 14% low at 12:1 and 7% high at 15:1 against 14:1, or 10% and 4% against the package's own rule (`pack.py`, `kp` line, opened). 12:1 still fails on current: 62.6 A with the rotor, about 67 with saturation | `code-studies/robotpack.md` bug 2, upheld | "15:1 did as well as 14:1 here, and 12:1 did worse. The damping favoured 15:1 slightly. 12:1 also needs more than our 60 A in the fast crouch, so its failure should stand." | NEEDS RERUN |
| 185 | "The bad day is a motor 10% weaker with 30% more resistance" | The simulated drive was told the weaker values, so it corrected for them (`pack.py`, `tired`, opened) | bug 3, upheld | Add: "In these runs the drive knew its motor was weak. A real drive would not, and the knee would sag about 0.6 degrees more, by hand." | NEEDS RERUN |
| 190 | "finished" for 14:1 and 15:1 in the fast crouch | Stored peaks are 61.0 and 59.4 A against a 60 A limit | `code-studies/robotpack-REVIEW.md`, item 2 | Add: "Both came within about 1 A of the 60 A limit." | WEAKER |
| 191, 193 | "six fresh robots" | They are robots 36 to 41, already used in the tables above | bug 7, upheld | "the first six of the same twelve robots" | WRONG NOW |
| 216 | "a motor 10% weaker than the drive believes adds up to 0.003 rad, by hand" | Gear friction adds more. On a soft gear and a bad day the sum is 0.024 rad, over the 0.020 limit | `code-studies/robotpack-REVIEW.md`, item 3 | "a motor 10% weaker than the drive believes adds about 0.003 rad, and gear friction on a bad day 0.006, or 0.013 with a gear half as stiff. Then the sum passes the limit, by hand, so the false stop could return. This case was not run." | WEAKER |
| 216 | "The twist rule was not run for hours." | Also untested: errors of the joint sensor itself. Only 0.007 rad, 0.4 degrees, is left for them | `code-studies/robotpack.md`, assumption 1 | Add: "The joint sensor was almost perfect. Only 0.4 degrees is left for its real errors." | WEAKER |
| 221 | "20 ms brake time are estimates" | Our own circuit expects 24 to 32 ms, and no run here used it | [STOPBOARD](../../topics/STOPBOARD.md); `brakes/SECOND.md` | "Our stop board expects 24 to 32 ms, so the 20 ms used here is too kind." | WEAKER |

**Not on the page, but it affects its lost-bus and hung-drive rows:** when the host halts, the planned extra torque is not reduced (`pack.cpp`, `tick`, opened: only the speed is multiplied by `rate`). By hand about 11 N·m stays on. The direction of the effect is unknown.

## LEGRATIO.md

| Line | The sentence now | What is wrong | Evidence | Replacement | Class |
|---:|---|---|---|---|---|
| 3 | "It passes our example leg without help" | Cause A | A | "It passes our example leg on expected values. On a bad day it has no margin we can rely on, and it probably needs easing." | WRONG NOW |
| 5 | "with a small easing program it has 8% to spare on a bad day" | Needs 65.8 A | B | "with a small easing program it has 8% to spare on a bad day only if the drive may give 66 A. At our present 60 A setting it falls 8% short." | WRONG NOW |
| 36 | Easing at 15:1: "Not needed on paper" | Cause A | A; `legratio-REVIEW.md` | "Probably needed on a bad day" | WRONG NOW |
| 37 | "1%, treat as zero" and "8% eased, fails otherwise" | Causes A and B | A, B | "none without easing, 1% eased" and "fails at our 60 A setting; 8% eased if 66 A is allowed" | WRONG NOW |
| 35, 46 | "9 cells"; "Run on 8 or 10 cells on a bad day" | Missed before. Cause E. Eight cells miss 15:1 at 12 rad/s, not at 10 | E | Line 35: "9 cells here; we now plan on 8, held to 10 rad/s". Line 46: "Run on 8 cells on a bad day at 12 rad/s. At 10 rad/s eight have 4% of voltage room, by hand." | WEAKER |
| 37, 109 | The 1% itself | It rests on a guessed rotor. The rule's factor is 0.30, with a range of 0.25 to 0.43. Above about 0.36 the pass ends, and easing cannot help | `legratio-REVIEW.md` N2 | Add: "A rotor a fifth heavier than our guess also removes this 1%, and easing does not help with that." | WEAKER |
| 38, 102 to 110 | "853 N", "746 N", and the landing and gear-torque columns | Rigid gear. By hand at 12:1 with a springy gear: 30 to 82 N·m through the gear, not 95, and roughly 450 to 600 N at the foot | `code-studies/legratio.md` bug 3, upheld | Add: "The landing model has no gear spring, so these forces are probably too high. By hand the 12:1 gear sees 30 to 82 N·m, not 95." | NEEDS RERUN |
| 47 | "Its 5:1 stage is also weaker: it failed at 240 N·m, against 270 N·m for the 4:1." | In the maker's order the 5:1 sits at the motor and carries a third of the torque. The weakest part is then the output socket, 250 N·m, at both ratios | `gears/SECOND.md` change 6 (3 of 3) | "Land as softly. Build it in the maker's order: motor, 5:1, 3:1, output. The 5:1 stage then carries a third of the joint torque." | WRONG NOW |
| 34, 39 | "REV MAXPlanetary base kit" as the whole gear | The kit's aluminium output shaft may stay twisted from about 100 N·m. A brake stop can reach about 120, or 128 after a free fall, by hand. The first reader's 650 MPa leaves too little: the bar needs about 600 with no margin | `gears/SECOND.md` change 1 (3 of 3); `followup/steel-shaft-or-other-gear.md`, corrected later | Add: "Replace the output shaft with a short steel bar certified to at least 690 MPa (100 ksi) yield before any brake stop. Also check the small input key." | WEAKER |
| 51 | "Reach the 54 N·m that our robot's knee needs in a fast crouch, on a bad day." | At 60 A it does not reach it on expected values either, about 10% short | B; `tests/package.md` hole 1 | "Reach the 54 N·m that our robot's knee needs in a fast crouch at our 60 A setting, even on expected values." | WRONG NOW |
| 55 | "Neither has a published life or play." | Right for the maker. One user, not two, reports about 2° when new and 15° after about an hour near 75 N·m, on a kit with two 5:1 stages, which is not ours. The cause of the 15° is unknown | `gears/play.md` findings 1 and 2; `gears/SECOND-1.md` | "The maker publishes no life or play. One user of a similar kit reports about 2° of play when new and about 15° after an hour near 75 N·m, more than four times our steady load." | WEAKER |
| 59 | "that is 54 N·m at 15:1 and 43 N·m at 12:1, against the 37.8 the example leg needs" | Hot brake, above 100 °C: 4 × 0.7 × 12 = 33.6 N·m at 12:1 and 42 at 15:1 | mayr B.8981.EN p. 15, note 2, opened; `fall/SECOND.md` change 4 | Add: "From 100 to 120 °C the maker takes 30% off: 42 N·m at 15:1, and 34 at 12:1, which no longer covers 37.8." | WEAKER |
| 68 to 70 | Bad day, 15:1, no easing: "1%" | Causes A and B | A, B | 12:1 eased: "fails at 60 A". 15:1 no easing: "no margin; 0 to 7% short with motor drag". 12:1 expected: "about 8%". | NEEDS RERUN |
| 71 | "Example leg, motor loses torque like the small U8, expected: 14:1 3%, 15:1 3%" | Need about 70 and 64 A. At 60 A they are 6% and 3% short | B; `tests/package-REVIEW.md` | "fails" in both cells, with the note "3% if the drive may give 64 to 70 A" | WRONG NOW |
| 73 | "robot's 54 N·m peak, expected: 12:1 12%, 14:1 11%" | At 60 A, by hand: 12:1 fails by about 11%, 14:1 keeps about 3%. 15:1 keeps its 6% | B | "12:1 fails, 14:1 3%, 15:1 6%, 16:1 1%, at our 60 A setting" | WRONG NOW |
| 74 | "Robot's knee, stands in a half crouch: 15:1 3%, 16:1 10%" | Cause A: about -5% and 1% | `code-studies/legratio.md` table | "fails / fails / fails / about 1%, with motor drag, by hand" | NEEDS RERUN |
| 85 to 90 | Cooling table | 12:1 needs 65.8 A in every row. 15:1 without easing has no margin | A, B | Add: "The 12:1 column needs 66 A. The middle column leaves out motor drag and fails with it." | NEEDS RERUN |
| 82 to 90 | Tests cooling 10 and 20% worse | Our weight rule misses one measured motor by 34% | `blind/m8325s-COMPARE.md` | Add a 35% row at the rerun, and: "Our cooling rule misses one measured motor by 34%." | WEAKER |
| 104 to 107 | "11:1 9%, 12:1 19%, 13:1 21%", motor pays all friction, expected | Cause A: about 0, 8 and 16% | `code-studies/legratio.md` table | "With motor drag, by hand: 11:1 about 0%, 12:1 8%, 13:1 16%." | NEEDS RERUN |
| 103, 104 | "9:1 3%" and "10:1 14%", load only, expected | Stored currents are 66.1 and 60.5 A | B; `points.csv` opened | "fails at 60 A" in both cells | WRONG NOW |
| 107, 118 | "13:1 would be the best number." and its 11% | Bad day needs 62.1 A | B | "14:1 would be the best number at our 60 A setting: 6% eased. 13:1 needs 62 A. We found no 13:1 or 14:1 unit for sale." | WRONG NOW |
| 117 | "The guess for the second stage hardly matters: between 1 and 2.5 times one stage it misses by 2 to 7%." | That range does not reach the load loss. The catalogue supports 1% for a second stage; the model uses 2%; a second stage like the measured first one would add about 10% | `legratio-REVIEW.md` item 8; `studies/legratio/parts.py:9` opened | "The guess for the second stage's fixed friction hardly matters. Its load loss is also a guess, 1 to 10%, and was not varied." | WEAKER |
| 121 | "With a 60 kN/m foot, 12:1 drops from 746 to 428 N and all 20 landings still settle." | The floor's full damper acts on the soft foot. By hand 428 becomes about 460 N, and "all 20 settle" is at risk | `code-studies/legratio.md` bug 4, upheld | "With a 60 kN/m foot, 12:1 drops from 746 N to about 430 to 460 N. Whether all 20 landings still settle needs a rerun." | NEEDS RERUN |
| 125 | "the T-Motor U13II passes a bad day without easing at 16:1 and 8 cells, by 9%" | Causes A and B. The stored peaks are 77.8 and 87.0 A (`points.csv`, opened). By hand with drag: about -5%. The U15II at 10:1 goes from 10% to about -4% | `legratio-REVIEW.md` N1 | "the T-Motor U13II seemed to pass a bad day at 16:1 and 8 cells, by 9%. With its own drag, by hand, it fails by about 5%, and the U15II at 10:1 by about 4%. They also ask 78 and 87 A of the drive, more than our 60 A setting." | WRONG NOW |
| 125 | "The U15II … lands at 1,036 N" | Only 12 of 20 of those landings settled | `code-studies/legratio.md` bug 6 | Add: "Only 12 of its 20 landings settled." | WEAKER |
| 129 | "Without easing, a joint that stops after lifting rests near the top of its friction band." | True for slow lifts only. In the wider mix all 12 fast lifts ended at 0.09 of the band or lower | `code-studies/legratio.md` bug 5 | "Without easing, a joint that stops after a *slow* lift rests near the top of its friction band. After a fast lift it did not, in our simulation." | WRONG NOW |
| 145 | "the average heat matches 1.05 times the load at 12:1 on a bad day" | With drag: √(17.28² + 7.31²) ÷ 17.28 = 1.09, over the 1.083 limit | `legratio-REVIEW.md` N3 | "the average heat matches 1.05 times the load at 12:1 on a bad day, or 1.09 with motor drag, just over the limit." | WRONG NOW |
| 155 | "They had 1 to 2 times normal friction, extra sticking" | Sticking was added on top of friction: a label of 1.0 to 1.6 meant 2.0 to 2.6 (`ease.py:43` and `bench/plant.hpp`, both opened) | `code-studies/legratio.md` bug 2, upheld | Add: "By mistake the joints stuck about twice as hard as intended, which made holding still easier. These tests must be run again." | NEEDS RERUN |
| 162 | 15:1 row: "0 of 48, worst 1.08" | Two of these joints sank more than 10 mrad, the worst 10.7 (`ease.json`, opened). No un-eased 15:1 run exists to compare | `tests/package-REVIEW.md` hole 2 | Add: "At 15:1 two of 48 joints sank more than 10 mrad. We cannot say whether easing caused it." | WEAKER |
| 167 | "0 of 240 at 12:1 still allows a true rate of about 1% (95% confidence)." | Only slow lifts can exceed the limit. That is 60 joints | `code-studies/legratio.md` bug 5, upheld. By hand 3 ÷ 60 = 5% | "Only the 60 slow lifts could exceed the limit, so 0 of 60 still allows a true rate of about 5% (95% confidence). At 15:1 there were only 12, so there the true rate could be about 22%." | WRONG NOW |
| 175, 181 | "Worst sag 9.3 mrad" | One joint *rose* 35.3 mrad, with and without easing, and the score has no limit on a rise | `code-studies/legratio.md` bug 6 | Add: "One joint rose 35 mrad with and without easing. The table counts sinking only." | WEAKER |
| 177, 189 | "Searching for the slip: 0.71" | The low figure comes partly from the double sticking. By hand 0.87 | bug 2 | "Searching for the slip runs coolest, but its 0.71 is overstated; about 0.87 is likely. We do not advise it." | NEEDS RERUN |
| 182 | "winding heat fell from 15.8 to 12.3 W" | The sum includes the drive: 0.0271 Ω, of which 0.024 is winding | `code-studies/legratio.md`, smaller points | "winding and drive heat fell from 15.8 to 12.3 W, about 14.0 to 10.9 W of it in the winding" | WRONG NOW |
| 183 | "With normal friction and an estimate up to 50% wrong the motor ended at 0.87 to 1.07 times the load." | The bench has no motor drag. With it, about 1.17, over the limit | `legratio-REVIEW.md` N3 | "With normal friction and no motor drag … 0.87 to 1.07 times the load. With drag it could reach about 1.17, by hand, over the limit." | WRONG NOW |
| 199, 202 | REV and Neugart strengths in one column | REV's figures broke a part once. Neugart's may be repeated. Do not rank them | `gears/SECOND.md` change 7 | Add: "Do not compare REV's breaking loads with Neugart's permitted loads." | WEAKER |
| 199 | Play "unknown" | See line 55 | `gears/play.md` | "not published; one user reports about 2° new on a similar kit" | WEAKER |
| 202, 203 | "Too weak for our 8 kg landing" | A springy gear lowers the landing torque to about 64 N·m at 12:1 and 56 at 10:1, close to the limits. The brake stop is worse for the PLE060: about 109 N·m by hand, against 88 for emergencies | `code-studies/legratio.md` bug 3; `followup/steel-shaft-or-other-gear.md` sum 2, opened | "PLE060: too weak for a hard brake stop, about 109 N·m by hand at 12:1 against 88 allowed for emergencies. TG90: a strong brake holds 70 N·m against 78 momentary, before any overshoot." | WEAKER |
| 205 | Berkeley play "unknown" | At most 22.9 mrad on six new units | `gears/SECOND-1.md`, arXiv 2504.17249; source not opened by me | "at most 22.9 mrad when new" | WEAKER |
| 210 | "If the cheap gear wears or rattles, use the Neugart PLE080" | No limit is given | `gears/play.md`; `followup/steel-shaft-or-other-gear.md` | "If a new kit has more than 60 mrad of play, or gains more than 10 mrad in 30 hours, use the Neugart PLE080. These limits are our judgement." | WEAKER |
| 220 | "Measure torque against current … up to 60 A. This decides whether 12:1 is allowed at all." | It does not decide alone: 12:1 on a bad day also needs the drive set above 60 A. A 150 W bench supply cannot hold 60 A if the winding is 32 mΩ | B; `bench/unknowns.md` | "Measure torque against current on one M8325s, clamped, up to 50 A on a 150 W supply. 12:1 also needs a drive setting above 60 A, with heat and clamp checked again." | WRONG NOW |
| 229 to 238 | "Run it again" | Works as listed, but reproduces causes A and B and the double sticking | above | Add: "The next run must first add motor drag to `hold`, use the 60 A setting and correct the sticking in `ease.py`." | NEEDS RERUN |

**No stale links were found.** Every relative link on the three pages opens a file, and every section link has its heading. The moteus line references I opened still match, except as noted above.

## Checked claims that still stand

**PACKAGE**

- 47.8 V for x1 and n1: full battery + 10 V, 6.2 V below 54 V. The maker asks for at least 5 V (`electrical-setup.md:104`, opened). This belongs to nine cells. Eight would need 43.6 V by the same rule.
- `cooldown_cycles` 64: 192 periods at 20 kHz is 9.6 ms.
- Regeneration limit off. The setting is right; only its reason is wrong.
- 15:1 rescaling: 15/14 for turns, 0.87 for `kp` and `kd`.
- The trip level "measure first", and field weakening off with the current check (`patches/SECOND.md`).
- Position limit: 5 of 12 walks finished at 0.22 rad and 12 of 12 at 0.6 rad ([STEPPING](../../topics/STEPPING.md) lines 323 to 326).
- The wider limit missed nothing more in 96 paired runs on six joints.
- The 1.0 Ω clamp holds about 42.3 V at 15:1 too: a stored case with 1,593 W a branch gives 42.30 V.
- The diodes: 52.9 V warm, and too hot from an 85 °C start. With eight cells the warm figure is 47.5 V, but the diodes get as hot.
- "Brake first, reset at once or after the grip, never cut before the reset."
- 45 of 76 stepping robots fell when all brakes closed.
- The branch switch is unproven, and the fingers are open.
- No bought drive has our extra checks.

**ROBOTPACK**

- The false stop is real, and subtracting the gear's twist is the right cure (`gears/SECOND.md` change 4).
- The wide 0.08 rad limit hides a wrong gear ratio.
- 11 of 12 lifts, and 12 of 12 with a hung knee, with all changes.
- Zero of 12 for the hung knee with the twist rule alone, which has no early false stop.
- Finishers of the deep crouch had both knees above 1,270 N·m/rad. This is about twelve simulated robots, not a rule for the bench joint.
- The supply sum after its correction: signs, units and order were checked by two readers.
- Two branches for a leg. The verdict on switches agrees.
- 12:1 fails the half-second crouch on current.
- "Nobody within reach of a powered joint" and "do not trust a brake above you".
- At most 8 cells is the maker's advice for hard braking (`electrical-setup.md:108`, opened). The final battery vote now agrees.

**LEGRATIO**

- "Start at 15:1" stands, and causes B and E do not move it. It is the best of the ratios on sale, not a pass.
- "On the 43.5 kg robot, nothing passes a bad day."
- 12:1 lands softer than 15:1, in order if not in size.
- The landings are for 8 kg, not for our robot.
- Easing needs a good load estimate. The repair of the early-stop fault is real in the code.
- PLE080 and PLE060 ratings, and PLE080 as the fallback.
- Two planet wheels at 14:1, three at 12:1, by geometry.
- The shaft with an 8 mm key must be made. The key itself is now a weak point (about 270 to 330 MPa on its side, by hand).
- No open leg gear of this strength was found.

## What to run first

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Which ratios survive drag and 60 A? | It touches 30 or more rows above | Add drag of 0.05 to 0.17 N·m to `hold`. Limit the current to `servo.max_current_A` at 60, 70 and 80 A. Do it for 8 and 9 cells, at 8, 10 and 12 rad/s. Rebuild both pages' tables | No un-eased bad-day pass above 0.052 N·m of drag. 12:1 needs 66 A. Eight cells pass on voltage at 10 rad/s and fail at 12 | 15:1 passing at 0.11 N·m, or 12:1 passing at 60 A | light | 1 |
| Does the lost-bus row survive a strict score? | The weakest count in ROBOTPACK | Repeat the 12 runs, 5 s longer, storing the last tilt | 3 to 6 of 12 | All six end below 10 degrees | light | 2 |
| What drag does one M8325s have? | It settles cause A | Motor unpowered and clamped, no gear, small known weight on a short arm | 0.05 to 0.17 N·m | Below 0.05 N·m | hardware | 1 |

## What this check does not cover

- No corrected number was run. The drag rows rest on another motor's drag, scaled by weight.
- I did not reopen shop pages, prices or the servo logs.
- I did not recheck PACKAGE's finger rows (except the c1 at 13:1), field-weakening table or bench table against their stored runs.
- Library findings marked "undecided" were left out, except the be8108 sensor.

## Changed by the second reader

I read the three pages and the library pages behind the WRONG NOW and WEAKER rows. I reopened code or stored results for the ratio, current, battery and firmware rows, and repeated their main sums by hand. For the stored robot, easing and landing runs I relied on the earlier code reviews. Nothing was run.

| What | Before | Now | Why |
|---|---|---|---|
| Battery (new cause E, PACKAGE 3, 21, 226, LEGRATIO 35, 46) | Keep 9 cells | Plan on 8 at 15:1, held to 10 rad/s | The first reader stopped at the first verdict. The final vote was two to one for eight |
| 15:1 on a bad day | "Misses by 7%" | Misses by 0 to 7% | Three measured motors give 0, -4 and -7% |
| The five bad-day passes | None survives | None at 0.165 N·m of drag; two at 0.056 | Sum repeated |
| 60 A | A limit | Our own setting, which can be raised after checks | The motor's rating is 80 A and the drive's is 120 A |
| n1 hold | 9.6 A in place of 13.8 | 9.6 with no burst, 7.4 on the same rule as 13.8 | The two figures were not alike |
| n1 on the bad day | 0.7 °C left | No margin; burst cut by about 4% | The bad day's own 10% had been left out |
| Hold for ever with drag | 22.9 / 15.8 N·m | 22.7 / 15.7 | Slip in the sum |
| Steel shaft | 650 MPa | Certified 690 MPa | The later shaft page needs about 600 with no margin |
| Gear play | "One user … another" | The same user, on a different stage pair | `gears/play.md` |
| PLE060 in a brake stop | 84 N·m or more | About 109 | The later sum |
| Landing catch, PACKAGE 36 | STRONGER, 14:1 only | WEAKER, with 15:1 added | The evidence supports less than the page says |
| Twist sum, ROBOTPACK 216, and Berkeley play, LEGRATIO 205 | WRONG NOW | WEAKER | The first is true but incomplete; the second is a gap |

**Missed sentences added:** the shoulder fails the bad day with 1 kg on a straight arm (PACKAGE 3, 23). The c1 has no heat margin at 5 A without a fan (25, 64). The 12.5:1 rows need more than 60 A (92, 95, 107). The U13II and U15II ask 78 and 87 A (LEGRATIO 125).

**Still open:** the size of the motor's drag, the real top speed of the legs, and what else depends on 60 A. The compressed landing table and the shop pages were not opened.

*Hardware cards on this page are proposals. No hardware step here is approved; each needs the owner's decision first.*
