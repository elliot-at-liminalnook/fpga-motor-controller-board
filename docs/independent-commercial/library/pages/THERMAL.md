# Page corrections: THERMAL, GEARING, EVIDENCE-MOTORS, EVIDENCE-MECHANICS

*2026-12-23, corrected by a second reader the same day. Reading and hand arithmetic only. Nothing was run, built or measured. The four pages were not edited. Project numbers are simulation or estimates.*

**Three sentences are wrong now: T1, G1 and C1. The most important rerun is motor drag at rest (G2).** None of the three bad-day "passes" in GEARING's table is safe when the motor pays all friction. They have room for only about 0.03 N·m of motor drag. Three measured motors, scaled to size, give 0.056 to 0.165.

**The second most important point is our own 60 A setting (T3, T17).** THERMAL's tables use the drive's delivered 120 A limit. With 60 A, several "full" entries at 8:1 become cuts.

The advice to start at 15:1, buy the drive and test one motor first does not change. What falls is the claim of a proven bad-day pass.

**Classes.** WRONG NOW: the source says otherwise. NEEDS RERUN: a known fault moves the number, and only a new run settles it. WEAKER / STRONGER: the sentence survives with less or more support. STALE LINK: none found.

**Words.** *Junction*: the hot spot inside a power switch. *Guess*: the drive's own estimate of it. *Thermistor*: the board's temperature sensor. *Motor drag*: torque lost inside the motor itself. *Bad day*: motor 10% weak, 30% more winding resistance, twice the gear friction. *Easing*: slowly lowering motor torque after a stop, until the motor carries only the load.

Library paths are relative to `library/`. Code paths are relative to `independent/commercial/`. "Library only" marks a value we did not trace back to its source.

## Order of work

1. Fix T1, G1 and C1. They need no run.
2. Say which current limit THERMAL's tables use (T3, T4, T5, T17). No run needed for the wording.
3. Add motor drag at rest to `studies/gearing/front.py` and `studies/package/sweep.py`, then rerun (T6, G2 to G5, G8, G9, M5).

## topics/THERMAL.md

| # | Line | Sentence now | What is wrong | Evidence, checked | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| T1 | 133 | "five of six within 11%, one 30% high. The hottest is within 1%" | The 1% belongs to switch 5. In all 56 stalled rows the hot angle is 0, where switch 0 is hottest. That is the one 30% high | `studies/thermal/blind.json`: 5.6 against 4.3 for switch 0; 14.7 against 14.6 for switch 5. `results.json`: `hot_angle` 0 in all 56. `code-studies/thermal.md` bug 3, upheld in its REVIEW | "five of six within 11%. The sixth, 30% high, is the switch beside the thermistor, and it is the hottest one in our stalls. We cannot tell whether its junction is too hot or our thermistor too cold" | WRONG NOW |
| T2 | 94, 95 | Fan and soft pad: "47 / 46 A, full / full, full / 59 A" and "42 / 41 A, full / full, 50 / 49 A" | The amps are as computed, but the rows hide a simulated junction above the part's 150 °C limit. The drive's guess there is only 126 to 128 °C | `results.json`, "fan and gap pad under board", 2 s, pessimistic: 176.1 °C (40 °C housing) and 175.9 °C (60 °C) | Add under the table: "In the pessimistic case, which is probably too harsh, both pad rows reach a simulated 176 °C after 2 s, and the plain fan 172 °C. The switch's limit is 150 °C. The finned sink with fan reaches 128 °C, and the tape to a 40 °C housing 108 °C. So the amps alone do not rank these coolers" | WEAKER |
| T3 | 3 | "It then gives 60 A for 200 ms in our expected case ... at 37.8 V the drive cuts to 55 A" | (a) True only at the delivered `servo.max_current_A` of 120 A. Our settings list says 60. (b) The 55 A rests on 1.6 °C, less than the known errors | (a) `vendor/moteus/fw/bldc_servo_control.h:1021-1030`; `topics/PACKAGE.md`, settings list. With 60 A the cut starts at a guess of 115 °C. Stored guesses at 200 ms, expected / pessimistic: 24 V 102.7 / 111.0; 33.6 V 111.8 / 122.3; 37.8 V 115.8 / 126.6. At 115.8 the limit is 60 − 80 × 0.8 / 25 = 57.4 A. (b) `mesh.json`: thermistor 30.83 K at 0.5 mm, 29.60 K at 0.25 mm; `code-studies/thermal-REVIEW.md` 1 | "At the delivered 120 A limit it then gives 60 A for 200 ms in our expected case. In our pessimistic case it still does so up to 33.6 V. At 37.8 V that case gives 55 to 60 A: undecided, because the margin is smaller than our cell-size error. With our own 60 A limit the drive cuts earlier. The full pulse then passes in both cases only at 24 V. At 37.8 V the expected case gives about 57 A, and the pessimistic case much less" | NEEDS RERUN |
| T4 | 5 | "For the drive's heat alone, 8.5:1 is enough." and "At 8.5:1 the 200 ms pulse passes in both cases" | With our 60 A limit the pessimistic case is cut at 8.5:1 | `code-studies/thermal-REVIEW.md` 5. Cutting starts at 115 + 25 × (60 − 56.5) / 80 = 116.1 °C; the guess is about 120 °C, scaled by hand from 8:1. Our sum puts the crossing near 8.75:1; the library says 8.7 | First sentence: "For the drive's heat in the 200 ms pulse, 8.5:1 is enough at the delivered 120 A limit. With our 60 A limit use 9:1." Second: "At 8.5:1 and the delivered limit, the 200 ms pulse passes in both cases" | NEEDS RERUN |
| T5 | 13 | "starts cutting 60 A at a guess of about 126 °C" | True as delivered, not with our setting | Delivered: 120 − 140 × f = 60 gives 125.7 °C. With 60 A the cut starts at 115 °C. Values: `bldc_servo_structs.h:555-559, 673-686` | "starts cutting 60 A at a guess of about 126 °C with its delivered 120 A limit, or at 115 °C with the 60 A limit on our settings list" | WEAKER |
| T6 | 5 | "15:1 on a bad day with a real two-stage gear, and then with only about 1% left ... On expected values 10:1 is enough" | The standing check leaves out the motor's own drag. The 10:1 also assumes one gear stage | `studies/package/sweep.py:76`: `iron` is in `move`, not in `hold`. `code-studies/legratio-REVIEW.md` 1: 15:1 has room for 0.052 N·m, and misses by 0 to 7% across three measured motors. For 10:1 see G4 | "15:1 had about 1% left on a bad day with a real two-stage gear, but that check left out the motor's own drag at rest. With it, 15:1 has no margin to rely on unless the torque is eased after a stop. On expected values 10:1 was enough with one-stage friction and no motor drag. By hand, with drag, it takes about 10.5:1 to 11:1 with one stage, or 11:1 to 11.5:1 with two" | NEEDS RERUN |
| T7 | 25 | 37.8 V, held for ever: "95 / 126 °C" | The pessimistic model adds a pulse correction to endless holds | `code-studies/thermal.md` 4, upheld. By hand 3.69 W × 1.42 × 1.2 K/W = 6.3 °C, so about 120 °C. The other pessimistic values in that column shift in the same way | Add under the table: "The pessimistic endless figures are probably about 6 °C too hot at 37.8 V, because a correction meant for short pulses is also added there" | NEEDS RERUN |
| T8 | 31 | "42 A expected, 34 A pessimistic. A comment in the maker's code mentions 36 A" | No junction is given, and the comment has a second figure. The hold also depends on the current limit | `vendor/moteus/fw/moteus_hw.cc:618-627`: 36 A falls to 32 A with a more cautious constant. `code-studies/thermal.md` 2: about 131 and 145 °C by hand. With a 60 A limit: about 39 and 32 A, our hand scaling | "**Longest stalled hold at 37.8 V: 42 A expected, 34 A pessimistic** at the delivered limit, with junctions near 131 and 145 °C by hand. With our 60 A limit, about 39 and 32 A by hand. A comment in the maker's code gives 36 A with a fan, or 32 A with a more cautious constant, but no voltage, switching rate or air temperature" | WEAKER |
| T9 | 59 | 10:1: "full / full", "155 °C" | 155 °C is above the 150 °C limit and is not marked | `results.json`, `gear_ratio_37V8`: 155.4 °C at 10:1, 139.3 at 11:1. The 8:1, 8.5:1 and 9:1 rows are also above 150 | Add under the table: "Pessimistic junctions above 150 °C pass the part's limit, although the drive allows the current. By this measure 11:1 is the first ratio here that stays below it for 2 s" | WEAKER |
| T10 | 101 | "At 30 A the example motor makes about 53 W" | Right for the project's older 39 mΩ motor, not for the M8325s now chosen | `revb/profiles.json`, H: 0.039 Ω. 1.5 × 0.039 × 900 = 53 W. M8325s, 24 mΩ ([maker](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html)): 32 W cold, 43 W at 110 °C | "At 30 A the project's older 39 mΩ motor makes about 53 W, and the M8325s about 32 W cold or 43 W hot, against 8 to 12 W in the drive" | WEAKER |
| T11 | 121 | "The junctions are only 3 °C apart, so most of the gap is the x1's cautious guess" | The custom stage loses cooling area in the model, and its heat is fixed at 125 °C | `code-studies/thermal-REVIEW.md` 6: 4.7% less cooling, about 2 °C at 30 A. Library only for the size | Add: "Our model also gave the custom stage about 5% too little cooling area, worth about 2 °C at 30 A" | NEEDS RERUN |
| T12 | 135 | "hottest junction under 0.5 °C higher" | True, but the thermistor sets the cut, and it moved more | `mesh.json`: 29.47, 30.83, 29.60 K at 1, 0.5 and 0.25 mm | "hottest junction under 0.5 °C higher; thermistor 1.2 °C lower, and it had not settled" | WEAKER |
| T13 | 145 | "because 1 mm cells hid the cut at 37.8 V" | For the thermistor, the finest grid sides with 1 mm | Same file | "because 1 mm cells showed no cut at 37.8 V. A 0.25 mm check puts the thermistor back near its 1 mm value, so the cut is undecided" | WEAKER |
| T14 | 154 | "A cut within 200 ms at 33.6 V, 15 kHz and 40 °C air would prove both our cases wrong" | Only at the delivered limit, and only after warm-up. At 60 A the pessimistic case itself is cut there | Pessimistic guess at 33.6 V is 122.3 °C, above 115. Hot start: `vendor/moteus/CHANGELOG.md` 1.2.0, about a minute | "For this test keep the delivered 120 A limit, and wait a few minutes after power-up. Then a cut within 200 ms at 33.6 V, 15 kHz and 40 °C air would prove both our cases wrong" | WEAKER |
| T15 | 158 | "Anything measured. We found no outside heat test of the x1." | Still right for third parties. The maker did test real boards | `vendor/moteus/fw/moteus_hw.cc:590-603`: locked-rotor pulses to 111 A, compared with a camera | "Anything measured by us. We found no third-party heat test of the x1. The maker reports locked-rotor pulses to 111 A on its test fixture, in code comments and without raw data" | STRONGER |
| T16 | 163 | "Which firmware a new x1 ships with, or whether it has this junction guess." | The version is known | `CHANGELOG.md`: estimator added in 1.2.0, 2026-11-09 | "Which firmware a new x1 ships with. The junction guess needs 1.2.0 or newer, and our figures apply only with it" | STRONGER |
| T17 | 21–27, 37–42, 83–95, 99 | "A finned sink under the fan passes 200 ms in both cases", and the tables around it | *Missed by the first reader.* All these tables use the 120 A limit. With 60 A the finned sink with fan is cut in both cases | `results.json`, guess at 200 ms and 37.8 V, expected / pessimistic. Finned sink with fan: 116.3 / 123.2. Fan and pad: 104.0 / 105.8 at a 40 °C housing, 121.2 / 123.0 at 60 °C. Tape to 40 °C: 106.5 / 109.0. The cut starts at 115 | Add under each table: "At the drive's delivered 120 A limit. With our 60 A setting the cut starts at a guess of 115 °C, not 126 °C." Line 99: "**At the delivered limit, a finned sink under the fan passes 200 ms in both cases** ... With our 60 A limit it is cut in both. Of the coolers here, only tape or a pad to a 40 °C housing then keeps the full pulse in both cases" | NEEDS RERUN |

**The 10:1 to 12:1 rows survive a 60 A limit, by hand.** The stored 12:1 guess after 2 s is 98.4 °C, pessimistic. Scaled, 11:1 gives about 106 °C against a cut at 120 °C, and 10:1 about 116 °C against 119 °C. At 9:1, "full" for 2 s in the expected case becomes a small cut: about 120 °C against 117 °C.

## topics/GEARING.md

**Hand method for G2 to G5 and G8,** from `studies/gearing/front.py`: winding temperature = 40 + 1.0585 k / (1 − 0.0039 k), with k = 1.5 × R × I² × heat factor × K/W. Without drag it gives 106.6 °C for the M8325s at 14:1 and 106 °C for the MAD8318 at 17:1. The page prints 107 and 106, so the method matches.

**How big is the drag?** The MAD8318's is measured by the drive maker: 0.127 N·m. For the M8325s, three measured motors scaled by weight give 0.056, 0.110 and 0.165 N·m. A student paper inferred 0.102 N·m for an M8325S from current. The study's own rule uses 0.165.

**The main doubt.** The gear friction comes from a whole actuator, so it already contains some motor drag. Adding all of the drag again may count part of it twice.

| # | Line | Sentence now | What is wrong | Evidence, checked | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| G1 | 106 | "The springy figure is the only stiffness measured on a real robot gearbox" | It was calculated, for a cable-driven leg | `studies/gearing/landing.py:34` uses 1,614. [1806.10632](https://ar5iv.labs.arxiv.org/html/1806.10632), section III: calculated from the cable maker's stiffness. Reopened by the second reader | "The springy figure, 1,614 N·m/rad, was calculated for a cable-driven leg, not measured on a gearbox. Printed planetary gears have measured 202 to 1,394. With it, 12:1 tracks 26% worse over a bus" | WRONG NOW |
| G2 | 36, 37, 39 | M8325s 14:1 "passes, 107 °C"; MAD8318 17:1 "passes, 106 °C" | The motor's own drag is missing from the hold. The limit is 110 °C | `front.py:94-100`: `iron` is added to the moving currents `im` and `il`, not to `ih`. Room left: 0.029 N·m (M8325s), 0.027 (MAD8318). M8325s with 0.056 / 0.102 / 0.165 N·m: about 113 / 119 / 127 °C. MAD8318 with its measured 0.127: about 125 °C. If the gear's whole fixed friction were really motor drag, the M8325s would pass below about 0.09 N·m, and the MAD8318 would still fail | M8325s rows: "passed at 107 °C without the motor's own drag; about 113 to 127 °C with it, by hand, so **probably fails** unless eased". MAD8318 row: "passed at 106 °C without the motor's own drag; about 125 °C with it, by hand, so **fails** unless eased" | NEEDS RERUN |
| G3 | 44 | "At 15:1 it passes by 1%, which counts as zero" | Same omission | See T6. With possible double counting, the 7% becomes about 2% (`code-studies/legratio-REVIEW.md` 1) | "At 15:1 it passed by 1% before the motor's own drag was counted. With drag it lands between about 0 and 7% short, by hand, unless the torque is eased" | NEEDS RERUN |
| G4 | 82, 83, 85 | Lowest ratio, factor 2: printed 10:1, bad day 14:1; "the harshest reading" | The same omission shifts the table. "Harshest" is not right while drag is left out | By hand, one-stage friction. Printed values, 0.165 N·m: 10:1 about 122 °C, 10.5:1 about 113, 11:1 about 106. With 0.102: 10:1 about 116, 10.5:1 about 108. Bad day, 0.165: 15:1 about 114, 15.5:1 about 109. With 0.102: 14.5:1 about 112, 15:1 about 107. Heat only | Under the table: "This table leaves out the motor's own drag at rest. By hand, drag moves the factor-2 column to about 10.5:1 to 11:1 on printed values and 15:1 to 15.5:1 on a bad day, for heat alone." In line 85, replace "the harshest reading" with "a harsh reading, though it omits the motor's own drag" | NEEDS RERUN |
| G5 | 9 | "Its passing range is 14:1 to 15:1 on a bad day with one-stage friction" | Same omission in `studies/package/sweep.py`. The eased range, 11.5:1 to 16:1, does not move, because the motor then carries no friction | By hand, 14:1 has room for 0.029 N·m of drag and 15:1 for 0.13. The old range already ended at 15:1 | "Its passing range was 14:1 to 15:1 on a bad day with one-stage friction, before the motor's own drag at rest was counted. With drag, by hand, only 15:1 may be left, and only if the drag is below about 0.13 N·m. It is 11.5:1 to 16:1 if the motor carries only the load at rest" | NEEDS RERUN |
| G6 | 76 | "We now use 2." | 2 is the safe end, not a value measured on this motor | `heat/similar.md` 4: 1.11 to 1.58 by a two-part model of other motors. RobStride's 1.97 is for a large metal plate. Library only | "We now use 2, the harsh end. A two-part heat model of other motors gives 1.1 to 1.6, and nearer 2 when the case is well cooled. Nobody has published it for this motor" | WEAKER |
| G7 | 148 | "Compared by torque per motor volume, we expect about 5% loss" | A second comparison points the same way. It is still a guess | `heat/magnets.md`. Our check, Lq × I / ψ: M8325s 0.21 at 60 A, or 0.31 with one user's 14.3 µH. MAD8318, which lost nothing, 0.51. The two that lost 23 and 25%: 1.02 and 1.58 | "Compared by torque per motor volume, and by how much field the current adds, we expect about 5% loss. That is a guess from four other motors, not a design input. A loss up to 25% is not excluded" | STRONGER |
| G8 | 74 | 8:1: "117 °C if ... 1.414 times more ... and 163 °C if it heats 2 times more" | *Missed by the first reader.* Same omission | By hand with 0.165 N·m: about 132 and 191 °C. The verdicts on 145 and 110 °C do not change | Add: "With the motor's own drag, by hand, these become up to about 132 and 191 °C" | NEEDS RERUN |
| G9 | 7, 114–120, 144, 146 | "passes" counts; "13:1 (18.5:1 on a bad day)"; "115 of 115 ... 80 of 81" | *Missed by the first reader.* All come from the same hold without drag | `front.py` feeds every one of these counts | Add once, in "What this does not show": "All pass counts leave out the motor's own drag at rest. Some joints would fail with it, for bought and perfect drives alike" | NEEDS RERUN |

## EVIDENCE-MOTORS.md

| # | Line | Sentence now | What is wrong | Evidence, checked | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| M1 | 5 | "we found no measurement of that motor" | Too broad now. No torque curve was found, but other readings exist | [Forum, posts 3, 8, 10](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819): 32.0 mΩ, 14.3 µH; 54 N·m with 32 A shown, 82 N·m at "around 40A", 25:1 gear. Torque per amp differs by about 20%. The first run had a 20 A torque limit set, so its current is unclear | "we found no torque-against-current curve for that motor. One user's rough geared runs disagree with each other by about 20%, so they do not settle it" | WEAKER |
| M2 | 44 | "If it behaved like the first two motors, that current would give about 26 to 27 N·m" | The sum stands. Those two motors are poor stand-ins | As G7: 0.21 to 0.30 against 1.02 and 1.58 at 57.83 A. Not excluded: a motor with thin teeth could already be near its limit | Add after it: "Relative to its magnets, current adds roughly 3 to 7 times less field in the M8325s than in those two, so a loss this large looks unlikely. Only a test can exclude it" | WEAKER |
| M3 | 126 | "Run `flux_half_a` at 91 to 102 A and again with no loss." | Fair as a stress case, too harsh as the expected motor | `studies/gearing/catalog.py`: the expected M8325s uses 258 A, an estimate | "Run `flux_half_a` at 91 to 102 A as a stress case, at our estimate of 258 A for the M8325s, and again with no loss" | WEAKER |
| M4 | 135 | "No M8325s, D6374 or other Revision E catalogue motor was measured." | True of these recordings only | [Student paper, 2023](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf), section 4.4.2 and Table 4.3: M8325S static friction 0.102 N·m, torque taken from current. Reopened by the second reader. Resistance as M1 | "No M8325s, D6374 or other Revision E catalogue motor appears in these recordings. Elsewhere, one student paper gives 0.102 N·m of static friction for an M8325S, inferred from current, and one user's drive read 32 mΩ against the maker's 24" | WEAKER |
| M5 | 44 | "[Package], sized at 14:1, passes with 5%, but fails its bad day with 21–25%" | *Missed by the first reader.* It implies a bad-day pass at 5% loss. That pass left out motor drag. GEARING line 148 says the same | As G2: 14:1 has room for 0.029 N·m | "[Package], sized at 14:1, passed with 5% before the motor's own drag at rest was counted, and fails its bad day with 21–25%" | NEEDS RERUN |

## EVIDENCE-MECHANICS.md

| # | Line | Sentence now | What is wrong | Evidence, checked | Exact replacement | Class |
|---|---:|---|---|---|---|---|
| C1 | 34 | "They name no separate test data and applied a 2 Hz filter, so live use would probably do worse." | They did run a separate moving test. The page's guess was right: it did worse | [2110.01562](https://ar5iv.labs.arxiv.org/html/2110.01562), section III-D, reopened by the second reader: moved by hand at 1 and 2 Hz, the first model missed by 0.28 N·m RMSE on a signal of 0.36. With reflected inertia fitted to the same trial: 0.061. For comparison, 0.39 at 95% is about 0.20 RMS, by the page's own line 50 | "That limit comes from the data used for the fit, after a 2 Hz filter. In a separate test, moved by hand at 1 and 2 Hz, the same model did worse: 0.28 N·m RMSE on a signal of only 0.36 N·m. Adding rotor inertia cut that to 0.061 N·m, but the inertia was fitted to that same test" | WRONG NOW |
| C2 | 100 | "Friction acts the same driving and back-driving: Supported for loaded, moving servos" | The AK80-9 law used on this page is not the same both ways | By hand from the paper's law: lifting divides by 0.912, lowering by 1.088, so lifting friction is 1.19 times larger at the same load | Verdict: "**Fair first rule** for loaded, moving servos". Add to evidence: "The AK80-9 law gives 16% less friction lowering than lifting" | WEAKER |
| C3 | 102 | "AK80-9 gives about 87% at 8.64 N·m" | Right, but it is one stage at half our load | By hand, two stages at 17.3 N·m: 17.3 / (17.3 + 0.609 + 0.1189 × 17.3) = 87%. The second stage is a guess. The blind estimate is library only (`blind/gear-friction-COMPARE.md`) | "AK80-9 gives about 87% at 8.64 N·m, one stage. Our two-stage estimate at 17.3 N·m is also 87%, and a blind estimate gave 90%" | STRONGER |
| C4 | 106 | "0.33° of play: Plausible" | Plausible for a finished actuator. The kit gear we would buy may have much more | [2404.05039](https://arxiv.org/html/2404.05039), II-D: 0.15° on an AK80-9, against the maker's 0.19°. Kit gear: about 2.0°, one forum user, no method given, library only (`gears/REPORT.md` 3) | Verdict: "**Plausible for a finished actuator, possibly far too small for a kit gear**". Add to evidence: "0.15° measured on an AK80-9; one user reports about 2.0° on new kit gears" | WEAKER |
| C5 | 107 | "243 N·m/rad printed planetary, 1,614 calculated for a cable leg" | Right. More gears now support the verdict, and 243 has a caveat | [2510.07197](https://arxiv.org/html/2510.07197v2), V-B: 243 and 202, plotted against commanded torque on gears only 60 to 80% efficient, so the true values may be lower. [2611.24142](https://arxiv.org/abs/2611.24142): 1,394 in the abstract; 822 library only | "202, 243, 822 and 1,394 N·m/rad on printed planetary gears, 1,614 calculated for a cable leg. The first two were plotted against commanded torque and may be too high. At 243 or 1,614 the same joint would resonate near 18 or 48 Hz" | STRONGER |

## Checked claims that still stand

**THERMAL**
- Lines 3 and 21 to 27: the expected and pessimistic amps and junctions match `results.json`, as a record of the delivered 120 A setting. See T3 and T7 for their limits.
- Line 33: 154 and 172 °C, and the maker's statement that the true junction stays below 140 °C.
- Lines 46 to 48: 1.38 and 1.40 times the heat; 48 A at a 50% idle share. All at the delivered limit.
- Lines 56 to 62: the gear table matches `gear_ratio_37V8`.
- Lines 83 to 95: the cooling table's amps match the results file.
- Line 100: the flat plate does almost nothing, 8.6 against 8.1 K/W.
- Lines 102 to 104: 60 s from cold, 95 °C against a guess of 128 °C, and 200 °C at the 160 °C setting.
- Line 113: rerun the custom-stage comparison before quoting the gap. T11 is one more reason.
- Line 160: at 30 A stalled the motor overheats first. By hand the M8325s passes 110 °C well before a steady state.

**GEARING**
- Lines 3 to 7: no joint needs a custom stage. Drag at rest is a motor limit, so it hits the perfect drive too. We expect no change, but the rerun must confirm it.
- Line 97: the 12:1 PLE060 allows 65 N·m repeatedly and 88 N·m in an emergency (Neugart PLE catalogue).
- Line 108: 0.00059 kg·m² for the MAD8318. The maker publishes no rotor inertia for the M8325s, so 0.00053 remains our estimate.
- Line 166: 5.9 kg at 0.3 m is 17.3 N·m. It suits a heat test. Its 0.53 kg·m² is too much to compare stops with.

**EVIDENCE-MOTORS**
- Line 42: 77%, 75% and 100% of torque kept. The library reads the same fits the same way.
- Line 86: 749 s in still air. Other motors give 486 to 1,216 s (library only).
- Line 98: −0.107% per kelvin. A magnet maker's −0.12% is close (library only).
- Line 106: 26 mN·m peak to peak with the drive off is in the maker's post. The 35 is printed on the second plot, according to our digitising script.

**EVIDENCE-MECHANICS**
- Lines 3 to 5: gear friction hides far more torque than a 2 to 20 mA current error. Nothing in the library disputes it.
- Line 32: 0.37 N·m plus 8.8%, so 1.24 N·m at 8.64 N·m. Do not carry it to the two-stage 15:1 joint, where our estimate is 2.67 N·m at 17.3 N·m.
- Line 66: under 0.4% error at steady load for the cable stage.
- Line 106: 0.25° for the XM540, from the maker's page.

**Links.** The first reader found that every link to a file in this repository leads to an existing file, and that these outside links open: all four Zenodo records, the Hugging Face set, the DLR record, the mjbots post, the XM540 page, and arXiv 2110.01562, 1806.10632, 2510.07197, 2611.05302 and 2607.11734. The TU Darmstadt file refused automated access (error 403), so it is unverified, not stale. The other outside links were not tried.

## What this check does not cover

- **No library finding exists** for the RobStride 04 tables, prices, cost repayment, landing forces in GEARING, servo and harmonic-drive fits, or the U8Lite and Paderborn analyses. We did not recheck them. They are neither confirmed nor corrected here.
- The M8325s drag at rest is not known. It is scaled from other motors, or inferred from current in one paper.
- The size of the effect of a finer grid (T3, T13) is a hand estimate in the library.
- The 60 A results (T3, T4, T8, T17) use guesses stored from 120 A runs. Whether a cut happens is clear. How many amps remain in a deep cut needs a run.

## Experiment cards

**1. Which ratios pass a bad day once the motor's own drag counts at rest?**
- **Why it matters:** T6, G2 to G5, G8, G9 and M5 all depend on it.
- **Method:** add `iron` at zero speed to the standing currents in `front.py` and `sweep.py`. Run with 0, 0.056, 0.102 and 0.165 N·m for the M8325s. Repeat with the gear's fixed friction removed, to bound double counting. Keep the old tables.
- **Expected by hand:** on a bad day, M8325s 14:1 near 113, 119 and 127 °C; MAD8318 17:1 near 125 °C. 15:1 with two stages misses by 0 to 7%.
- **Would change our minds:** 15:1 with two stages still passing the un-eased bad day at 0.102 N·m or more.
- **Load:** light, 2 to 4 minutes by GEARING's own note for its part. **Priority:** high.

**2. What do THERMAL's tables say with our own 60 A limit?**
- **Why it matters:** the page's numbers and our settings list do not describe the same drive (T3, T4, T5, T8, T17).
- **Method:** make `servo.max_current_A` an input in `studies/thermal/firmware.cpp` and `drive.py`. Repeat the main, gear and cooling tables at 60 A. First check that 120 A reproduces today's tables.
- **Expected by hand:** at 37.8 V and 8:1, about 57 A after 200 ms in the expected case. 9:1 passes 200 ms in both cases.
- **Would change our minds:** the full 60 A at 37.8 V in the pessimistic case, or a cut at 9:1.
- **Load:** light. **Priority:** medium, because 15:1 does not depend on it.

## Changed by the second reader

- **Upheld:** all three WRONG NOW rows. I reopened the data files, the code and both papers. C1 now says that the page's guess was right: the separate test did do worse.
- **T2:** line number corrected from 96 to 94, with line 95 added. The "probably too harsh" caveat is now beside the 176 °C.
- **T3:** the first version gave only the expected case at 60 A. At that setting the pessimistic case is also cut at 33.6 V.
- **T4:** the crossing is nearer 8.75:1 than 8.7:1 by our sum. The advice, 9:1, is the same.
- **T6, G4:** two-stage friction added for the expected case. The bad-day range narrowed from "15:1 to 16:1" to "15:1 to 15.5:1".
- **T7:** the quoted cell no longer includes "full / 55", which the fault does not move.
- **T8:** hand estimate for a 60 A limit added.
- **G2:** softened for the M8325s from one figure and "fails" to a range and "probably fails". The possible double counting is now stated. The MAD8318 fails either way.
- **G3:** the extra cooling argument was removed. It rested on a pass line that the heat report has withdrawn.
- **G5:** now says what is left of the range.
- **G6, G7, M2, C4:** wording that was too strong is reduced. M2's "5 to 7 times" is now "3 to 7".
- **Added:** T17, G8, G9, M5 and the second experiment card.
- **Not rechecked by me:** the "still stand" lines for the two EVIDENCE pages, the outside links other than those marked reopened, and values marked "library only".
