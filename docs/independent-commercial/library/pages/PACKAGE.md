# Corrections for PACKAGE.md, ROBOTPACK.md and LEGRATIO.md

**Proposal only: needs the owner's yes. Nothing applied.**

**Three things matter most. A 15:1 gear has no bad-day margin to rely on. The 12:1 "8% to spare" needs more current than our own 60 A setting. The arm cannot hold 1 kg straight out for ever with the parts as listed.** The library's last vote also prefers eight cells to nine, by two to one.

*2026-12-23. Third version, repaired after [a review](PACKAGE-REVIEW.md). Reading and hand sums only: nothing was run, built or measured. All project numbers are simulation or estimates.*

## How to apply

- **Old / New:** replace the exact old text. **After / Add:** keep the first text and put the new text directly behind it.
- **Note under a table:** a new paragraph after the `<!-- end -->` that closes the named table. Tests compare those cells with stored results, so the cells stay until a rerun.
- Search for the text, never a line number. Links in the new text are written for the `topics/` folder.
- **Order:** first the [edit cards](../guide/apply/README.md) the owner accepts (3, 6, 10, 12, 13, 15), then this page. No proposal here needs a text that those cards change.
- **Then run:** `test_package`, `test_robotpack`, `test_legratio`, `test_guardpack`, `test_first_steps`, `test_documents`. I read the tests that check these three pages and expect a pass. I did not run them.

**Words.** *Bad day*: motor 10% weak, 30% more winding resistance, twice the gear friction. *Drag*: torque lost inside the motor itself. *Easing*: lowering the motor torque after a stop until it only carries the load.

Source paths: `library/` files are given without that word. Code paths start at `independent/commercial/`.

## The causes behind most proposals

**A. Motor drag is missing from the standing check.** `studies/package/sweep.py`, function `joint`, adds `iron` to `move` but not to `hold`. I opened it.

- The study's own figure is 0.1272 × 0.840 ÷ 0.646 = 0.165 N·m (`studies/gearing/catalog.py`, `m`).
- By hand at 15:1 on a bad day the motor needs 1.507 N·m without drag and 1.672 with it. The winding allows 1.559. That is **7% short**.
- Scaled from the smallest of three measured motors, drag is 0.056 N·m, and the margin is about 0%.
- *Doubt:* the gear friction figure may already contain some motor drag. Then 15:1 is 2% short at the largest drag and passes at the two smaller ones. So "no margin to rely on" is safe, and "misses by 7%" is the harsh end.
- Source: `code-studies/legratio-REVIEW.md`, bug 1. Confidence: high for the missing term, medium for the sign, low for the size.

**B. The sweep never checks our own 60 A setting.** It checks the motor's 80 A and the drive's 120 A.

- At 60 A the motor makes 0.083 × 60 ÷ (1 + (60 ÷ 258)²) = 4.72 N·m, or 4.25 on a bad day.
- Stored bad-day peaks with a two-stage gear: 65.8 A at 12:1, 62.1 at 13:1, 59.1 at 14:1, 56.7 at 15:1 (`studies/legratio/points.csv`, opened).
- **60 A is our choice, not a limit of the parts.** Raising it means checking heat, clamp and stop board again.
- Source: `tests/package-REVIEW.md`, hole 1. Confidence: high.

**C. The small drives' heat was worked out at the delivered current limits,** not at our 20 and 5 A. Source: `heat/SECOND.md`, change 3 (3 of 3 votes). Confidence: medium.

## 1. Changes to what someone would buy, set or trust

### P1. PACKAGE, headline: the bad-day margin

- **Old:** `The heavy joint, at the 15:1 you can buy, has about 9% to spare on expected values and about 1% on a bad day. Treat that 1% as zero until the motor is measured.`
- **New:** `The heavy joint, at the 15:1 you can buy, has about 9% to spare on expected values and none to rely on for a bad day. With the motor's own drag counted it may miss by up to 7%, by hand, unless the torque is eased after a stop. If the motor cools worse than we guess, it could miss by far more.`
- **Why:** cause A. Cooling like one maker's flat motor would leave it 31% short.
- **Source:** cause A; `guide/prior-3.md`, table of heat paths. [STATUS](../../STATUS.md), "passes a bad day by about 1%", must change with it.

### P2. LEGRATIO, headline: 15:1

- **Old:** `It passes our example leg without help, and of the ratios we could find for sale it suits our 43.5 kg simulated robot better than 12:1.`
- **New:** `It passes our example leg on expected values. On a bad day it has no margin we can rely on, and it probably needs easing. Of the ratios we could find for sale it suits our 43.5 kg simulated robot better than 12:1.`
- **Why and source:** cause A.

### P3. LEGRATIO, headline: 12:1

- **Old:** `with a small easing program it has 8% to spare on a bad day. Treat that 8% as zero until a winding is measured`
- **New:** `with a small easing program it has 8% to spare on a bad day, but only if the drive may give 66 A. At our present 60 A setting it falls 8% short. Treat the 8% as zero until a winding is measured`
- **Why:** 4.25 N·m available against 4.62 needed.
- **Source:** cause B.

### P4. PACKAGE, headline: the arm

- **Old:** `The arm has room to spare.`
- **New:** `For the example job the arm has room to spare. Holding 1 kg for ever on a straight, level arm is harder, by hand. The shoulder then passes on expected values and fails the bad day. The light elbow fails both.`
- **Why, shoulder:** 2.016 kg·m × 9.81 = 19.8 N·m. The heavy parts hold 24.8 at 14:1 on expected values and 17.6 on a bad day, before drag.
- **Why, elbow (new here):** the same arm loads it with about 8 to 9 N·m. The light parts hold 6.2 and 4.1.
- **Source:** masses in `studies/robotpack/pack.py`, repeated in `guide/apply/win-03.md`; `cost/SECOND.md`, changes 1 and 3; "What the package can stretch to" on the page itself. Confidence: medium, the masses are estimates.

### P5. PACKAGE, headline and parts list: eight cells, three edits

**The owner decides this one.** The vote was two to one, and the judges put their confidence at about 60%.

1. **After:** `One set of parts passes our sizing checks for the example arm and leg` **Add:** ` on expected values`
2. **After:** `and the fingers are not decided.` **Add:** ` For a real robot we now plan on 8 cells at 15:1, held to 10 rad/s, and buy no pack yet.`
3. In the Battery row:
   - **Old:** `9 lithium cells in series: 37.8 V full, 24.8 V empty and sagging`
   - **New:** `**Plan on 8 lithium cells in series, 33.6 V full, at 15:1 and held to 10 rad/s. Buy no pack yet.** Nine only if a real move passes 10 rad/s near peak torque. This page was worked out for 9 cells: 37.8 V full, 24.8 V empty and sagging`

- **Why:** the ninth cell serves a joint speed of 12 rad/s that we invented. At 10 rad/s and 15:1, eight have 4% of voltage room on a bad day: 11.20 V against 10.78.
- **The case against:** one simulated walk of another robot reaches 47 N·m at 12 rad/s. Nine just manage that and eight miss it by 14%.
- **Source:** `debates/battery-FINAL.md`. Edit 3 keeps the words that card 6 searches for.

### P6. PACKAGE, Battery row: settings that belong to nine cells

- **Old:** `The only count that passes the bad day at every reading of friction at rest. 8 cells also passes the bad day if the motor carries only the load at rest`
- **New:** `Nine had the largest margin at 14:1 and 15:1 in our tables. It is no longer shown to pass the bad day, because the motor's own drag was left out. The clamp, diode and voltage settings on this page belong to nine cells. Change them together, never one alone`
- **Why:** cause A, and a pack change that leaves `servo.max_voltage` or the clamp behind would break the order of the voltages.
- **Source:** cause A; `CONFLICTS.md`, conflict 5. If P5 is refused, still apply this.

### P7. PACKAGE, contradictions table: voltage

- **Old:** `**9 cells**, as the choice with the most room. 8 passes on expected values, and on the bad day if the motor carries only the load at rest. PROTECTION's 42 V fails the bad day`
- **New:** `**Plan on 8 cells at 15:1, held to 10 rad/s. Buy no pack yet.** At 12 rad/s eight fall about 3% short on expected values and 10% on the bad day. At 10 rad/s they have 4% of voltage room on the bad day, by hand. No cell count cures the winding heat. PROTECTION's 42 V fails the bad day`
- **Source:** `debates/battery-FINAL.md`; `debates/battery-VERDICT2.md`. Goes with P5.

### P8. PACKAGE, heavy-joint row: no ratio passes the bad day

- **Old:** `14:1 to 15:1 pass the bad day on every reading of friction with one-stage friction. With real two-stage gears 15:1 has about 1% left, so treat it as zero ([leg ratio](LEGRATIO.md))`
- **New:** `With this motor no ratio is shown to pass the bad day when the motor pays for all friction. Of the ratios on sale 15:1 comes closest, and it probably needs easing ([leg ratio](LEGRATIO.md))`
- **Source:** cause A.

### P9. PACKAGE, n1 row: firmware and light

- **Old:** ``**Update the n1 to firmware 1.1 or newer with `moteus_tool` before it runs at this voltage**``
- **New:** ``**Update the n1 to firmware 1.2.1 or newer with `moteus_tool` before it runs at this voltage. Never run one below 1.1.2.** A drive with our own patches stays on our pinned source: write down its git hash. Release 1.2.1 can still misread small currents on an n1. Cover every n1 against light without blocking its fan``
- **Why:** the maker marks 1.1.0 and 1.1.1 as erroneous. The n1 gate setting was corrected in 1.1.2. Dropped replies were repaired in 1.2.1, of 2026-12-04. The small-current repair is still under "Unreleased".
- **Source:** [maker's change list](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md), read today; `field/SECOND.md`, changes 1 and 6 (3 of 3). Confidence: high.

### P10. PACKAGE, shoulder row: what an n1 can hold

- **Old:** `Holding 1 kg still also passes the 13.8 A an n1 can hold ([ROBOTPACK](ROBOTPACK.md))`
- **New:** `Holding 1 kg takes 15.2 A in our simulated pose. An n1 holds only about 8 to 9.6 A with our 20 A setting and a fan, by hand ([ROBOTPACK](ROBOTPACK.md))`
- **Why:** 13.8 A belongs to the delivered 100 A limit. 8 A is for a joint held still, 9.6 for a turning motor.
- **Source:** cause C; `followup/drive-heat-again.md`; `cost/SECOND.md`, change 2.

### P11. ROBOTPACK, heat over minutes: the same, and the shoulder roll joints

1. **Old:** `It also passes the 13.8 A its drive can hold.` **New:** `It also needs more than its drive can hold, about 8 to 9.6 A with our 20 A setting, by hand.`
2. **Old:** `The smallest cure for the arm is heavy parts at the two shoulder pitch joints.` **New:** `The smallest cure we simulated for the arm is heavy parts at the two shoulder pitch joints. By hand the two shoulder roll joints need them too: an empty arm held sideways takes about 18 A.`

- **Source:** as P10; `CONFLICTS.md`, row 35 (3 votes).

### P12. PACKAGE, stop order: when to cut the supply

- **Old:** `3. Cut the supply 3 ms after the reset, never before`
- **New:** `3. Do not cut the supply as a routine step. Cut the branch at once on a short, or if the reset lead did not go low. Otherwise never cut before the reset. Whether a late cut follows every reset is not decided`
- **Why:** an early cut also takes power from healthy neighbours. The last judges did not agree on a waiting time.
- **Source:** `CONFLICTS.md`, conflict 3; `debates/switch-per-FINAL.md`. The bench runs on this page did use 3 ms.

### P13. PACKAGE and ROBOTPACK: clamp energy

1. PACKAGE. **Old:** `Rate it for 1.8 kW and about 50 J in one hard stop, 72 J at 1.5 times job speed` **New:** `Rate it for 1.8 kW and about 170 J in one stop of about 0.2 s, because one clamp may take a whole stop alone. Whether that is enough is still open`
2. ROBOTPACK. **Old:** `PACKAGE sized each for about 50 J.` **New:** `PACKAGE first sized each for about 50 J. It now asks for about 170, because one clamp may take a whole stop.`

- **Why:** the clamp with the lowest threshold switches first. A slow stop stores 154 J at 14:1, plus 6 to 8% at 15:1, so about 163 to 166 J.
- **Source:** [LATEST](../../topics/LATEST.md), "Clamps do not share evenly"; `battery/SECOND.md`, change 3; `blind/clamp-energy-COMPARE.md`.

### P14. PACKAGE, "Which clamp": resistor limits at 15:1

1. **Old:** `1.23 Ω for the first row and 0.63 Ω for the second.` **New:** `at 15:1, 1.13 Ω for the first row and 0.58 Ω for the second. At 14:1 it was 1.23 and 0.63.`
2. **Old:** `each heavy joint returning 647 W at once.` **New:** `each heavy joint returning about 704 W at once at 15:1, or 647 W at 14:1.`

- **Why:** 40.8² = 1,665. Then 1,665 ÷ (2 × 704 + 59) = 1.13 and 1,665 ÷ (4 × 704 + 59) = 0.58. The listed 1.0 and 0.5 Ω still fit, with less room.
- **Source:** `switch/SECOND.md`, change 8.

### P15. PACKAGE, "Which clamp": a whole leg

- **Old:** `| 0.5 Ω, or two branches | 0.5 Ω reaches 45.9 V. Use two branches |`
- **New:** `| Two branches: the three hip joints on one, knee and ankle on the other. 0.5 Ω if it must be one | 0.5 Ω reaches 45.9 V. Use two branches |`
- **Why:** four heavy joints can draw about 164 A, and the branch switch may trip from 140.
- **Source:** `debates/switch-per-FINAL.md` (3 of 3); `switch/SECOND.md`, change 5.

### P16. LEGRATIO, "The two choices": the output shaft

- **After:** `It drives through a ring of M3 screws on a 31 mm circle (ODrive shop page).`
- **Add, as a new paragraph:** `**The kit's aluminium output shaft is a second weak part.** It may stay twisted from about 100 N·m, so do no brake stop on it. It needs a short steel bar, but order none yet: choose the test speed first. By hand, with a real arm, a brake stop puts about 100 N·m on the shaft at 2 rad/s and up to 165 at 4.7. Steel certified to 690 MPa starts to bend at about 147 to 154. Also check the small input key.`
- **Source:** `CONFLICTS.md`, conflict 31; `gears/SECOND.md`, change 1; `followup/steel-shaft-or-other-gear.md`. Confidence: medium, hand sums.

### P17. PACKAGE, "What the brake cannot do": two bullets

1. **Old:** `lets the hand run 71 to 106 mm past its path, not 53 ([GUARDPACK](GUARDPACK.md)).` **New:** `let the hand run 71 to 106 mm past the end of its path, not 53, in simulation ([GUARDPACK](GUARDPACK.md)). The worst moment was not tried and the arm was lighter than a real one, so expect more until this is rerun.`
2. **Old:** `It caught 9 of 9 at 1.28 m/s but 1 of 9 at 1.4 m/s ([landing test](REVENEW.md)).` **New:** `With 8 kg on the leg, a 4 N·m brake with the maker's times caught 9 of 9 at 1.28 m/s but 1 of 9 at 1.4 m/s. With grips at 24, 28 and 32 ms, as we expect, it caught 1, 0 and 0 of 9 at 1.2 m/s and 14:1, and 5, 0 and 0 at 15:1 ([landing test](REVENEW.md)).`

- **Source:** `code-studies/guardpack.md`, bug 4; `followup/true-arm.md`, finding 5; [REVENEW](../../topics/REVENEW.md), brake tables, opened.

### P18. PACKAGE, contradictions table: gear ratio, two edits

1. **Old:** `**Start at 15:1**, because no 14:1 gear was found. 15:1 passes every reading, but only by about 1% with a two-stage gear. 14:1 passes every reading only with one-stage friction.` **New:** `**Start at 15:1**, because no 14:1 gear was found and 15:1 comes closest. With this motor no ratio is shown to pass the bad day without easing.`
2. **Old:** `10:1 is the lowest that passes, with 2%.` **New:** `10:1 was the lowest that passed, with 2%. With motor drag counted it is about 11:1, by hand.`

- **Source:** cause A.

### P19. PACKAGE, contradictions table: torque lost at high current

- **Old:** `With 5% loss the package passes. With the 21 to 25% seen on small motors it passes expected values by 5% and fails the bad day.`
- **New:** `Before motor drag is counted, the package passes with 5% loss. With the 21 to 25% seen on small motors it fails even on expected values at our 60 A setting, by hand: by 4% at 14:1 with a one-stage gear, and with a two-stage gear by 6% at 14:1 and 3% at 15:1. A higher setting could restore that, but not the bad day.`
- **Why:** those cases need about 67, 70 and 64 A.
- **Source:** `tests/package-REVIEW.md`, table under hole 1.

### P20. LEGRATIO, "The two choices" table: three rows

1. **Old:** `| Easing program | Not needed on paper | **Needed on a bad day** |` **New:** `| Easing program | Probably needed on a bad day | **Needed on a bad day** |`
2. **Old:** `| Bad-day margin, example leg | 1%, treat as zero | 8% eased, fails otherwise |` **New:** `| Bad-day margin, example leg | None without easing, 1% eased | Fails at our 60 A setting. 8% eased if 66 A is allowed |`
3. **Old:** `moteus x1 with 12 V fan at 20 kHz, 9 cells | The same |` **New:** `moteus x1 with 12 V fan at 20 kHz, 9 cells here. We now plan on 8, held to 10 rad/s | The same |` *(only with P5)*

- **Source:** causes A and B.

### P21. LEGRATIO, what 15:1 and 12:1 cannot do: three edits

1. **Old:** `- Run on 8 or 10 cells on a bad day.` **New:** `- Run on 8 cells at 12 rad/s, or on 10 cells, on a bad day. At 10 rad/s eight have about 4% of voltage room, by hand.`
2. **Old:** `- Land as softly. Its 5:1 stage is also weaker: it failed at 240 N·m, against 270 N·m for the 4:1.` **New:** `- Land as softly. Build it in the maker's order: motor, 5:1, 3:1, output. The 5:1 stage then carries a third of the joint torque.`
3. **Old:** `needs in a fast crouch, on a bad day.` **New:** `needs in a fast crouch at our 60 A setting, even on expected values.`

- **Source:** 1: `debates/battery-FINAL.md`. 2: `gears/SECOND.md`, change 6 (3 of 3). 3: cause B, about 10% short.

### P22. LEGRATIO, "The two choices": brake when hot

- **After:** `against the 37.8 the example leg needs.`
- **Add:** ` That is for a brake up to 60 °C. From 100 to 120 °C the maker takes 30% off. The same sum then gives 38 N·m at 15:1, which is no margin, and 30 at 12:1, which is too little.`
- **Why:** 4 × 0.7 × 15 × 0.9 = 37.8 and 4 × 0.7 × 12 × 0.9 = 30.2. The 0.9 is the 10% this paragraph already takes off for the gear.
- **Source:** mayr B.8981.EN, 23/11/2023, p. 15, as opened for `guide/apply/win-03.md`.

### P23. LEGRATIO, "What each ratio gives": 13:1 is not the best at 60 A

- **Old:** `**13:1 would be the best number.** We found no 13:1 or 14:1 unit for sale.`
- **New:** `**14:1 would be the best number at our 60 A setting:** 6% on a bad day if eased. 13:1 needs 62 A. We found no 13:1 or 14:1 unit for sale.`
- **Source:** cause B.

### P24. LEGRATIO, other motors

- **Old:** `the T-Motor U13II passes a bad day without easing at 16:1 and 8 cells, by 9%. It costs $380 and lands harder: 929 N already at 15:1. The U15II passes at 10:1 by 10%, costs $690, and lands at 1,036 N.`
- **New:** `the T-Motor U13II seemed to pass a bad day without easing at 16:1 and 8 cells, by 9%, and the U15II at 10:1, by 10%. With their own drag, by hand, they miss by about 5 and 4%. They also ask 78 and 87 A of the drive, more than our 60 A setting. The U13II costs $380 and lands harder: 929 N already at 15:1. The U15II costs $690 and lands at 1,036 N, and only 12 of its 20 landings settled.`
- **Source:** `code-studies/legratio-REVIEW.md`, N1; `code-studies/legratio.md`, bug 6; stored peaks 77.8 and 87.0 A in `points.csv`, opened.

### P25. LEGRATIO, "What to do first", step 1

- **Old:** `clamped, up to 60 A. This decides whether 12:1 is allowed at all.`
- **New:** `clamped, up to 50 A if the supply gives 150 W. This alone does not allow 12:1. That also needs a drive setting above 60 A, with heat and clamp checked again.`
- **Why:** three-phase heat is 1.5 × 50² × 0.032 = 120 W before drive losses. At 60 A it is 173 W. The winding may be 24 or 32 mΩ.
- **Source:** `bench/unknowns.md`, row 2 and the 50 A sum; cause B. No hardware step is approved by this page.

### P26. LEGRATIO, when to give up the cheap gear

- **Old:** `**If the cheap gear wears or rattles, use the Neugart PLE080**, sold at 12:1 and 15:1.`
- **New:** `**If a new kit has more than 60 mrad of play, or gains more than 10 mrad in 30 hours, use the Neugart PLE080**, sold at 12:1 and 15:1. These limits are our judgement. One reviewer would reject a gear above 45.`
- **Source:** `gears/play.md`, experiment cards; `followup/steel-shaft-or-other-gear.md`.

## 2. Wrong or incomplete numbers

### P27. PACKAGE, "What passes": drag, said once

- **After:** `Which one happens depends on how the joint arrived and on the controller.`
- **Add, as a new paragraph:** `**The motor's own drag is not in the standing-heat check behind any table on this page.** By hand, with the 0.165 N·m this study uses elsewhere, none of the five bad-day passes survives when the motor pays for all friction. With the smallest of three measured motors, scaled to ours, 14.5:1 and 15:1 do. Rerun needed.`
- **Why:** 0.165 N·m gives -8, -5 and -2% at 14, 14.5 and 15:1. 0.056 N·m gives about -2, +2 and +5% on heat.
- **Source:** cause A; `studies/package/passes.csv`, opened.

### P28. PACKAGE, below the ratio table

- **After:** `- Low ratios fail on winding heat.`
- **Add:** ` With 0.165 N·m of motor drag, by hand, at 9 cells 10:1 fails, 11:1 keeps about 2% and 12:1 about 11%.`
- **Source:** cause A.

### P29. PACKAGE, 12:1 to 13:1 and easing

- **Old:** `So 8 cells and 12:1 to 13:1 are not ruled out. A controller that eases its torque after stopping, until the joint just holds, could earn that room. Nobody has tried it.`
- **New:** `So heat does not rule out 8 cells or 12:1 to 13:1. But at our 60 A setting 12:1 and 12.5:1 fall short on the bad day, and 13:1 just fits only with a one-stage gear, by hand. A controller that eases its torque after stopping, until the joint just holds, could earn the heat room. [Leg ratio](LEGRATIO.md) has tried it in simulation, nobody on hardware.`
- **Why:** 12.5:1 asks 4.34 N·m and the motor makes 4.25.
- **Source:** cause B; `tests/package-REVIEW.md`; LEGRATIO, "The easing program".

### P30. PACKAGE, "Smallest changes": three cells

1. **Old:** `| As chosen | 15% | 2% |` **New:** `| As chosen | 15% | 2%. About 8% short with motor drag, by hand |`
2. **Old:** `| Same, with 12.5:1 | 25% | 13% |` **New:** `| Same, with 12.5:1 | 25% | 13%. About 2% short at our 60 A setting, by hand |`
3. **Old:** `| Motor loses torque like the small U8 | 5% |` **New:** `| Motor loses torque like the small U8 | 5% at the motor's 80 A. About 4% short at our 60 A setting, by hand |`

- **Also, after:** `A bigger drive does not help.` **Add:** ` The bad-day column leaves out motor drag, so it needs a rerun.`
- **Source:** causes A and B.

### P31. PACKAGE, "What the package can stretch to": three rows and the summary

1. **Old:** `| 24.8 / 17.6 | Winding heat |` **New:** `| 24.8 / 17.6. About 23 / 16 with 0.165 N·m of motor drag, by hand | Winding heat |`
2. **Old:** `| 67.4 / 56.0 | Drive power |` **New:** `| About 57 / 46 at our 60 A setting, by hand. 67.4 / 56.0 without it | Our current setting, then drive power |`
3. **Old:** `| 181 / 144 | Drive power |` **New:** `| About 143 / 109 at our 60 A setting, by hand. 181 / 144 without it | Our current setting, then drive power |`
4. **Old:** `So the package can take harder pushes,` **New:** `So the package can take somewhat harder pushes,`

- **Why:** with drag the first row is 22.7 / 15.7, and the bad-day figure falls below the 17.28 needed. The search never looked at 60 A.
- **Source:** cause A; `tests/package-REVIEW.md`, second table.

### P32. PACKAGE, settings: current limit

- **Old:** `| Just above the bad-day burst | structs.h:673 |`
- **New:** `| Just above the bad-day burst of the example job at 14:1 and 15:1. No room for our robot's half-second crouch, which peaked at 59 to 61 A. Braking and heating current are limited separately, so the total can reach 85 A. The heat tables on this page used the delivered 120, 100 and 20 A and must be run again | structs.h:673 |`
- **Source:** cause C; `followup/regen-limit-COUNT.md` (3 votes); `code-studies/robotpack-REVIEW.md`, item 2.

### P33. PACKAGE, settings: regeneration limit

- **Old:** `As delivered. A limit takes braking torque away just when it is needed`
- **New:** `As delivered. A limit leaves the braking order alone and adds winding heat. In a hard stop it saves little or nothing`
- **Source:** `followup/regen-limit-COUNT.md` (3 votes, from the maker's code). The value stays.

### P34. PACKAGE, settings: silence and slowing, three reasons

1. **Old:** `Command lost for 50 ms: act. 20 ms stopped healthy arms when the computer paused (CAPSTONE)` **New:** `Command lost for 50 ms: act. With a 20 ms limit, a planted 20 ms pause stopped 3 of 3 simulated arms (CAPSTONE). Our own 20 ms permission is a separate limit and ends first`
2. **Old:** `Then slow down and hold position. 0 drops` **New:** `Then slow down and hold the last ordered position. The best of three modes, but do not count it as a stop for a carrying hip: 3 of 24 simulated robots stood at the roll joint and 16 of 24 at the pitch joint. 0 drops`
3. **Old:** `100 rad/s2 at the joint. The delivered 50` **New:** `100 rad/s2 at the joint. By hand 60 A can slow a real bench arm at only about 74, and a straight shoulder arm at about 54. The delivered 50`

- **Source:** 1: `followup/permission-time.md`, finding 8. 2: `fall/SECOND.md`, change 5. 3: `followup/true-arm.md`, finding 6.

### P35. PACKAGE, settings: modes that ignore silence

- **After:** `Values without a maker's source are our choices.`
- **Add:** ` **Never use a mode that ignores silence:** current, zero-velocity, PWM or voltage mode, or a position order without a timeout.`
- **Source:** `patches/SECOND.md`, change 6 (2 of 3 votes), from `bldc_servo_control.h:1805-1808`.

### P36. PACKAGE, landing forces

- **Old:** `In our landing study the hardest hit is 698 N at 14:1, against 627 N at 12:1, 549 N at 10:1 and 466 N at 8:1 ([landing test](REVENEW.md)).`
- **New:** `In our landing study, with 8 kg on the leg, a rigid gear and the lighter rotor, the hardest hit is 698 N at 14:1, against 627 N at 12:1, 549 N at 10:1 and 466 N at 8:1 ([landing test](REVENEW.md)). A springy gear would probably lower all four. The order should stay.`
- **Source:** `code-studies/legratio.md`, bug 3.

### P37. PACKAGE, arm joint: the n1 on the bad day

- **Old:** `At 9 cells n1, x1 and r4.11 all pass on both days with the 1.0 Ω clamp.`
- **New:** `At 9 cells, with the 1.0 Ω clamp, x1 and r4.11 pass on both days. The n1 passes the expected day. On the bad day, with our 20 A setting, it has no margin and may cut the burst by about 4%, by hand.`
- **Source:** cause C; `heat/drive.md`, finding 5.

### P38. PACKAGE, Finger row

- **Old:** `A moteus c1 fits the example motor from 13:1`
- **New:** `A moteus c1 fits the example motor from 13:1 in our tables. Without a fan, in 40 °C air and with our 5 A setting, it has no margin there: the burst asks 3.6 A and the drive allows 3.64, by hand`
- **Source:** `heat/drive.md`, finding 7.

### P39. PACKAGE, slip result at 15:1

- **After:** `and not off it at all while lowering ([GUARDPACK](GUARDPACK.md)).`
- **Add:** ` Our angle-jump check never fired on the heavy joint for these slips, because its limit was wider than they were. The other checks did the work.`
- **Why:** the limit is 0.245 rad. Half an electrical turn is 0.157.
- **Source:** `code-studies/guardpack.md`, bug 1.

### P40. PACKAGE, limits: cooling

- **Old:** `If its cooling is 20% worse, the bad day fails.`
- **New:** `If its cooling is 20% worse, the bad day fails. That is not a worst case: our rule misses one measured motor by 34%. If this motor cooled like one maker's flat motor, 15:1 would miss the bad day by 31%, or 38% with motor drag, by hand.`
- **Source:** `blind/m8325s-COMPARE.md`; `guide/prior-3.md`.

### P41. ROBOTPACK, twist table: heading and note

1. **Old:** `Largest reading on 12 healthy robots, in two crouches, three lifts and two pushes each:` **New:** `Largest reading on 12 robots without a planted fault, in two crouches, three lifts and two pushes each. 9 of the 180 runs ended in a fall:`
2. **Note under table `twist`:** `The 0.051 and 0.021 rad come from one robot that fell. Among runs that stayed up the largest were 0.045 and 0.0195 rad.`
3. **Old:** `The catalogue figure is not good enough for soft gears.` **New:** `The catalogue figure leaves almost no room for soft gears: 0.0195 of 0.020 rad.`

- **Source:** `code-studies/robotpack.md`, bug 5; `code-studies/robotpack-REVIEW.md`, B; readings 0.0511, 0.0451, 0.0206 and 0.0195 seen in `results/twist-5.json`.

### P42. ROBOTPACK, `cures` table

- **Note under the table:** `In the first row, 4 of the 12 hung-knee runs were stopped falsely before the fault, so that cell tests the fault on 8 robots.`
- **Source:** `code-studies/robotpack-REVIEW.md`, D. The conclusion stands: the second row has no false stop and also gives 0 of 12.

### P43. ROBOTPACK, `faults` table and the lost leg bus

1. **Note under table `faults`:** `Runs end 2 s after the plan, and a fall counts only from 34 degrees, so a slow fall can be missed. Two of the six counted as standing after the lost leg bus leaned 33 and 29 degrees, so read 3 to 6 of 12. One of the nine with the frozen knee sensor leaned 22 degrees, so read 8 or 9.`
2. **Old:** `with the ankles at 600 and the wide limit, it was 3.` **New:** `with the ankles at 600 and the wide limit, it was 3, and those three leaned 9 to 11 degrees when their runs ended.`

- **Source:** `code-studies/robotpack.md`, bug 1, upheld in its review. For the earlier 3 I read 10.2, 9.4 and 10.5 degrees in `results/lostbus-2.json` and `lostbus-3.json`. A test needs the words up to "it was 3"; they stay.

### P44. ROBOTPACK, pushes and single faults used the wide limit

1. **Old:** `With the recommended settings and no balance control, it survives 6 N·s` **New:** `With the wide 0.08 rad limit and no balance control, the nominal robot survives 6 N·s`
2. **After:** `The watcher made no difference.` **Add:** ` On varied robots, at least 7 of 12 push runs passed the recommended 0.020 rad, so the recommended watcher would probably have stopped them.`
3. **After the heading** `## Single faults`, **add a paragraph:** `The runs of one nominal robot behind the first three points below used the wide 0.08 rad limit, not the recommended one. So did the leg-bus runs just above.`

- **Source:** `code-studies/robotpack-REVIEW.md`, C. All 72 runs in `frozen`, `hung`, `slip` and `link` say `"limits": "wide"`; I counted them.

### P45. ROBOTPACK, supply: three figures

1. **Old:** `As delivered, a drive that trips keeps driving for 9.6 ms and goes on returning power.` **New:** `As delivered, a drive that trips keeps driving for 192 control periods and goes on returning power: 9.6 ms at our 20 kHz, 12.8 ms at the x1's delivered 15 kHz.`
2. **Old:** `we let every heavy joint return the package's worst 647 W for 40 ms.` **New:** `we let every heavy joint return the 14:1 package's worst 647 W for 40 ms. At 15:1 it is about 704 W, which was not run.`
3. **Old:** `Two heavy joints can draw 77 A at an empty battery ([SHORT](SHORT.md)), so four can draw about 154 A.` **New:** `Two heavy joints can draw 82 A at an empty battery ([SHORT](SHORT.md) first gave 77), so four can draw about 164 A.`

- **Source:** 1: 192 ÷ 15,000 = 12.8 ms; `field/issues.md`. 2 and 3: `switch/SECOND.md`, changes 8 and 5 (3 of 3).

### P46. ROBOTPACK, "12:1, 14:1 or 15:1": text, note and row names

1. **After:** `**15:1 did as well as 14:1 here, and 12:1 did worse.**` **Add:** ` The damping favoured 15:1 slightly. 12:1 also needs more than our 60 A in the fast crouch, so its failure should stand.`
2. **After:** `and doubled friction, on every heavy joint.` **Add:** ` In these runs the drive knew its motor was weak. A real drive would not, and the knee would sag about 0.6 degrees more, by hand.`
3. **Note under table `gears`:** `In the fast crouch the stored peaks were 61.0 A at 14:1 and 59.4 A at 15:1, against a 60 A limit. Neither has room. The six robots are the first six of the same twelve used above, so they are not fresh.`

- **Why a note for the row names:** it keeps the correction in one place.
- **Source:** `code-studies/robotpack.md`, bugs 2, 3 and 7; its review, item 2.

### P47. ROBOTPACK, limits: three additions

1. **Old:** `a motor 10% weaker than the drive believes adds up to 0.003 rad, by hand.` **New:** `a motor 10% weaker than the drive believes adds about 0.003 rad, by hand, and gear friction on a bad day about 0.006. With a gear half as stiff both double. The sum is then 0.024 rad, over the 0.020 limit, so the false stop could return. That case was not run.`
2. **After:** `It lives in our test program, not yet in the watcher itself.` **Add:** ` The joint sensor was almost perfect: only 0.4 degrees is left for its real errors.`
3. **Old:** `brake torque and 20 ms brake time are estimates.` **New:** `brake torque and 20 ms brake time are estimates. Our stop board expects 24 to 32 ms, so 20 ms is too kind.`

- **Source:** `code-studies/robotpack-REVIEW.md`, table of the twist sum; `code-studies/robotpack.md`, assumption 1; [STOPBOARD](../../topics/STOPBOARD.md).

### P48. ROBOTPACK, brakes: a braked robot tips more easily

- **After:** `closing every brake while stepping felled 45 of 76 robots in a later study ([ROBOTSTOP](ROBOTSTOP.md))`
- **Add:** `. A braked robot is also easier to tip: at a push of 10 N·s, 24 of 24 fell from at least one side`
- **Source:** `debates/stop-near-people-VERDICT.md`. Simulation.

### P49. LEGRATIO, note under table `conditions`

- **Add:** `These cells leave out motor drag and our 60 A setting. By hand, with 0.165 N·m of drag and 60 A: the example leg on expected values keeps about 8% at 12:1. On the bad day 12:1 fails even when eased, and 15:1 without easing is up to 7% short. With torque loss like the small U8, 14:1 and 15:1 fail. For the robot's 54 N·m peak 12:1 fails, 14:1 keeps about 3%, 15:1 6% and 16:1 1%. Standing in a half crouch, 15:1 fails and 16:1 keeps about 1%.`
- **Source:** `code-studies/legratio.md`, table under bug 1; `tests/package-REVIEW.md`, first table.

### P50. LEGRATIO, note under table `cooling`

- **Add:** `The 12:1 column needs 66 A, more than our 60 A setting. The middle column leaves out motor drag. Our cooling rule misses one measured motor by 34%, so 20% is not a worst case.`
- **Source:** causes A and B; `blind/m8325s-COMPARE.md`. A 35% row has to wait for the rerun, because a test wants exactly four rows.

### P51. LEGRATIO, note under table `ratio`

- **Add:** `Three warnings. With 0.165 N·m of motor drag, by hand, the first column becomes about 0% at 11:1, 8% at 12:1 and 16% at 13:1. In the second column 9:1 needs 66 A and 10:1 needs 60.5 A, so both fail at our 60 A setting. The 1% at 15:1 also rests on a guessed rotor: one a fifth heavier removes it, and easing does not help with that.`
- **Then a second paragraph:** `The landing model has no gear spring, so its forces are probably too high. By hand the gears see 30 to 82 N·m at 12:1, not 95.`
- **Source:** `code-studies/legratio.md`, bugs 1 and 3; its review, bug 3 and N2; `points.csv`, opened.

### P52. LEGRATIO, second gear stage

- **Old:** `The guess for the second stage hardly matters: between 1 and 2.5 times one stage it misses by 2 to 7%.`
- **New:** `The guess for the second stage's fixed friction hardly matters: between 1 and 2.5 times one stage it misses by 2 to 7%. Its load loss is also a guess, somewhere between 1 and 10%, and was not varied.`
- **Source:** `code-studies/legratio-REVIEW.md`, bug 8.

### P53. LEGRATIO, soft foot

- **Old:** `With a 60 kN/m foot, 12:1 drops from 746 to 428 N and all 20 landings still settle.`
- **New:** `With a 60 kN/m foot, 12:1 drops from 746 N to about 430 to 460 N. Whether all 20 landings still settle needs a rerun, because the soft foot kept the bare floor's damping.`
- **Source:** `code-studies/legratio.md`, bug 4.

### P54. LEGRATIO, friction reading and swaying leg

1. **Old:** `Without easing, a joint that stops after lifting rests near the top of its friction band.` **New:** `Without easing, a joint that stops after a slow lift rests near the top of its friction band. After a fast lift it did not, in our simulation.`
2. **Old:** `the average heat matches 1.05 times the load at 12:1 on a bad day.` **New:** `the average heat matches 1.05 times the load at 12:1 on a bad day, or 1.09 with motor drag, just over the 1.083 limit.`

- **Why:** √(17.28² + 7.31²) ÷ 17.28 = 1.09.
- **Source:** `code-studies/legratio.md`, bug 5; its review, N3.

### P55. LEGRATIO, the easing tests: five edits

1. **Old:** `**Then we ran it once on fresh joints.** They had` **New:** `**Then we ran it once on fresh joints.** *Rerun needed:* by mistake they stuck about twice as hard as intended, which made holding still easier. They had`
2. **Note under table `confirm`:** `At 15:1 two of the 48 joints sank more than 10 mrad. No 15:1 run without easing exists, so we cannot say whether easing caused it.`
3. **Old:** `- 0 of 240 at 12:1 still allows a true rate of about 1% (95% confidence).` **New:** `- Only the 60 slow lifts at 12:1 could pass the limit. 0 of 60 still allows a true rate of about 5% (95% confidence). At 15:1 there were 12, which allows about 22%.`
4. **Note under table `check`:** `The table counts sinking only. One joint rose 35 mrad, with and without easing.`
5. **Old:** `**Searching for the slip runs coolest, but we do not advise it.**` **New:** `**Searching for the slip runs coolest, but we do not advise it.** Its 0.71 is too good, because the joints stuck too hard by mistake. About 0.87 is likely, by hand.`

- **Why, 3:** 3 ÷ 60 = 5%, and 1 - 0.05^(1/12) = 22%.
- **Source:** 1 and 5: `code-studies/legratio.md`, bug 2. 2: `tests/package-REVIEW.md`, hole 2. 3: bug 5. 4: bug 6.

### P56. LEGRATIO, heat figures of the easing tests

1. **Old:** `After a slow lift at 12:1, winding heat fell from 15.8 to 12.3 W.` **New:** `After a slow lift at 12:1, winding and drive heat together fell from 15.8 to 12.3 W, about 14.0 to 10.9 W of it in the winding.`
2. **Old:** `With normal friction and an estimate up to 50% wrong the motor ended at 0.87 to 1.07 times the load.` **New:** `With normal friction, no motor drag and an estimate up to 50% wrong the motor ended at 0.87 to 1.07 times the load. With drag it could reach about 1.17, by hand, over the limit.`

- **Source:** `code-studies/legratio.md`, smaller points (0.024 of 0.0271 Ω is winding); its review, N3.

### P57. LEGRATIO, "Run it again"

- **After:** ``The landing model is a copy of `studies/revenew/plant.py` as it stood on 2026-12-22, 02:11 local time.``
- **Add, as a new paragraph:** `**Before the next run,** add motor drag to the standing torque, use the 60 A setting and correct the sticking in the easing program. The commands above still repeat all three faults.`
- **Source:** causes A and B; `code-studies/legratio.md`, bug 2.

## 3. Wording about gears

### P58. LEGRATIO, play and strength

1. **Old:** `Neither has a published life or play.` **New:** `The maker publishes no life or play. One user of a similar kit reports about 2° of play when new and about 15° after an hour near 75 N·m, more than four times our steady load.`
2. **Old:** `output socket at 250 ([ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings)) | unknown |` **New:** `output socket at 250 ([ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings)) | not published; one user reports about 2° new on a similar kit |`
3. **After:** `is a still load that broke the part once, not a rating.` **Add:** ` So do not compare it with Neugart's permitted loads.`
4. **Old:** `| tested to 20 N·m. **Too weak** | unknown |` **New:** `| tested to 20 N·m. **Too weak** | at most 22.9 mrad when new |`

- **Source:** 1 and 2: `gears/play.md`, findings 1 and 2. 3: `gears/SECOND.md`, change 7. 4: `gears/SECOND-1.md`, from [arXiv 2504.17249](https://arxiv.org/html/2504.17249), six new units. I did not open the paper.

### P59. LEGRATIO, why the small gears are too weak

1. **Old:** `12:1: 32 / 65 / 88 N·m. **Too weak for our 8 kg landing**` **New:** `12:1: 32 / 65 / 88 N·m. **Too weak for a hard brake stop:** about 109 N·m, by hand`
2. **Old:** `39 N·m running, 78 momentary. **Too weak for our 8 kg landing**` **New:** `39 N·m running, 78 momentary. **Too weak:** a strong brake alone holds 70 N·m, before any overshoot`

- **Why:** the landing figure came from a rigid gear. With a springy one it is near the limits. The brake stop is the firmer reason.
- **Source:** `followup/steel-shaft-or-other-gear.md`, sum 2, opened. 7 N·m × 10 = 70.

## Dropped

**Left to an edit card, so that no line gets two texts:**

- PACKAGE, brake torques at shoulder and knee: card 3.
- ROBOTPACK, "Choose about 14 N·m" and the shoulder-brake row: card 3.
- PACKAGE, `servo.motor_fault_temperature` and the 15,800 Ω sensor setting: card 12.
- PACKAGE, whether the be8108 has a sensor: card 12.

**Dropped or merged for other reasons:**

- All new cells in the tables `twist`, `faults`, `ratio`, `conditions`: they would fail a test. Notes replace them.
- "Cut the supply once the robot is steady": the last verdict leaves that open. P12 replaces it.
- "Certified 690 MPa steel is enough": not at 165 N·m. P16 replaces it.
- PACKAGE, "14:1 fails the bad day by 3%": still true as printed. Cause A makes it about 7 to 13%, and P1 and P8 carry the message.
- LEGRATIO, note beside "853 N" and "746 N": P51 says it once.
- LEGRATIO, "13:1" cell of 11%: tested cell. P23 covers it.
- ROBOTPACK, "six fresh robots" in two row names: P46 says it once.
- "Wait for the brake before resetting a silent drive": `CONFLICTS.md`, conflict 6, is undecided. No text until it is simulated.

## Follow-ups outside these three pages

- [STATUS](../../STATUS.md) says 15:1 passes a bad day by about 1%. Change it with P1.
- Card 3's clamp sum uses the 14:1 figure. At 15:1 it is 2 × 704 + 4 × 29 = 1,524 W, so below 1.09 Ω, not 1.18. The 1.0 Ω still fits.
- `studies/package/settings.csv` and `spec.json` repeat some of the reasons in P32 to P34. The regeneration-limit reason is in `spec.py`, so change it there and regenerate both.
- In ROBOTPACK's lost-bus runs a halted plan keeps about 11 N·m of motion torque (`code-studies/robotpack-REVIEW.md`, A). The direction of the effect is unknown.

## What to run first

Expected results are hand sums.

| Question | Why it matters | Method | Expected | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Which ratios survive drag and 60 A? | About half the proposals rest on it | Add 0.05 to 0.17 N·m to `hold`. Limit current to 60, 70 and 80 A. Do 8 and 9 cells at 8, 10 and 12 rad/s | No un-eased bad-day pass at 15:1 above 0.052 N·m. 12:1 needs 66 A. Eight cells pass on voltage at 10 rad/s and fail at 12 | 15:1 passes at 0.11 N·m, or 12:1 passes at 60 A | light, 1 |
| What drag does one M8325s have? | Settles cause A | Motor unpowered and clamped, no gear, small known weight on a short arm | 0.05 to 0.17 N·m | Below 0.05 N·m | hardware, 1. Not approved |
| Does the lost-bus row survive a strict score? | Weakest count in ROBOTPACK | Repeat the 12 runs, 5 s longer, and store the last tilt | 3 to 6 of 12 | All six end below 10 degrees | light, 2 |

## What this page does not cover

- **No corrected number was run.** The drag figures are another motor's, scaled by weight.
- **What I opened myself:** the three pages, their tests, the edit cards 3, 6 and 12, `sweep.py`, `points.csv`, `passes.csv`, part of the robot results and the maker's change list. For landing, easing and gear rows I rely on the library's earlier reviews.
- **I did not reopen** shop pages, prices, the mayr sheet or the servo logs.
- **Votes are advice.** Readers who agree on a hand sum have still measured nothing.
