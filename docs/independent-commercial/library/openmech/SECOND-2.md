# Second review 2 of openmech: physics and engineering

**The main advice holds: keep the bought steel gear and bought brake for the first joint.** Three pieces need correcting before anyone acts on them:

1. The ratchet sum leaves out the 20 ms our board needs to notice the fall. With it, a pawl that lands after 60 ms fails by hand already.
2. The missing Twente part is one housing ring, and the published script draws its outline.
3. The ROMOMO module misses our leg's *peak* at full speed on a low battery by about 4 V. It does not merely lack margin.

Written 2026-12-23. Reading and hand sums only. Project loads are simulation or estimates; nothing was built or measured. I did not read the other second reviews.

## Verdicts

| Finding | Change to our design | Verdict | My evidence |
|---|---|---|---|
| 1 | Leg: keep steel gears | **Uphold** | Paper VI-E read. 0.34 × 2,220 s = 755 and 0.34 × 2,700 s = 918 cycles. Our 34.56 N·m peak is 1.23 times the 28 that stripped them |
| 2 | Elbow: test the Twente gear beside the Berkeley gear | **Uphold with correction** | Load and size fit. The wear forecast is weak, and "1,390 cycles" hides about 11,000 load peaks (A) |
| 3 | Plan with the pinwheel version only | **Uphold with correction** | Only the ring is missing, and it can be redrawn (B) |
| 4 | None; ranking note only | **Uphold** | 12 × 13 = 156. I did not open the thesis |
| Change 3 | No motor brake behind a printed gear | **Uphold with correction** | Right for our 4 N·m brake. Too broad as a rule (C) |
| 5 | None; ROMOMO stays a comparison | **Uphold with correction** | 13.7 rad/s is right. The loaded sum used the holding torque, not the peak (D) |
| 6 | Mark the ratchet row "assumes 10 to 25 ms" | **Uphold, and go further** | `parts.py` line 37 gives no source for the time. The sum in card B is wrong (E) |
| 7 | None | **Could not check** | I did not open either source. It changes nothing |
| 8 | None; does not fit | **Uphold** | The web page gives 6.13 rad/s, half of our 12. The paper confirms the 45 mm belt and 98.4 N·m |
| 9 | Write the load beside "60 h" | **Uphold** | 0.5 Hz × 216,000 s = 108,000. 0.5 kg × 9.81 × 0.5 m = 2.5 N·m. Test conditions taken from `printed.md` |
| Table, belt | 45 mm reaches 1.24 times working tension | **Uphold** as a sum | 95 ÷ 34.56 × 0.81 × 25.4 ÷ 45 = 1.26. It assumes the same pitch and pulley. The tested belt had 3 mm pitch, ours 5 |

## A. The Twente gear in an elbow (finding 2)

*Our elbow job:* hold 3.2 N·m, peak 9.6 N·m, 5 rad/s, arm inertia 0.045 kg·m² (`studies/gearing/catalog.py` line 129).

**The torque fits.**
- Gravity in their test: 2.66 × 9.81 × 0.5 = 13.0 N·m.
- Acceleration adds up to 0.59 × 3 = 1.8. Friction adds about 0.6. Together 15.4, which matches "over 15".
- So the test load was 1.4 to 1.6 times our peak.

**The test was harder than "1,390 cycles" suggests.**
- The [test script](https://raw.githubusercontent.com/geez0x1/2023-cycloidal-drive-nonpinwheel/HEAD/validation_and_testing/experiment_code/endurance_test.py) moves the pendulum 0, π, 2π, π, 0, then back and forth in eight quarter turns.
- It passes or stops at level 8 times a cycle. That is 1,390 × 8 = 11,120 load peaks.
- The path is 8π = 25.1 rad a cycle, or about 5,600 output turns.
- Evidence: code reading through an extractor. Confidence: medium that the tested script is this one.

**The 70 to 90 hours in card A is not a prediction.**
- The sum is right: (35 − 4.4) ÷ 0.44 = 70 h, and (35 − 3.5) ÷ 0.35 = 90 h.
- But it draws a straight line through two points, at another load and duty.
- The authors blame a raised printed edge that wore off. If so, wear slows. Nobody has shown that.
- Card A should therefore record load peaks and angle travelled, not only hours.

**The torque scale may be about 15% high.**
- 36.4 N·m is 11 × 0.0827 × 40 A. It assumes no loss and a perfect motor constant.
- A comment in the same test script says 40 A "tops out at around 31 Nm". It does not say how, or on which gear.
- If 31 is right, stiffness is about 1,271 × 31 ÷ 36.4 = 1,080 N·m/rad. Twist at 9.6 N·m is then 8.9 mrad, not 7.6. That is still harmless against our 65 mrad limit.
- Use a force sensor in card A.

**Card A misses the steady hold.** Our elbow holds 3.2 N·m for a long time, and plastic creeps. Add the creep test from `printed.md`, card B.

## B. The missing file is one ring (finding 3)

- The only rotor file is named R = 4.15, N = 12, Rr = 0.45. In centimetres these are the values in the paper's Table I.
- The paper uses one disc equation for **both** types (equation 2). The ring of the non-pinwheel type is then derived from that disc.
- The non-pinwheel [Fusion script](https://raw.githubusercontent.com/geez0x1/2023-cycloidal-drive-nonpinwheel/HEAD/design_tools/nonpinwheel/cycloidal_nonpinwheel_Fusion360.py) sets R 41.5 mm, N 12, Rr 4.5 mm, E about 2.03 mm. It draws a rotor and a housing outline.
- So the rotor file probably suits both types. What must be made is a housing with that inner outline and a fitting clearance.
- The user's request of December 2024 has no written answer. That part is upheld.
- **Corrected change:** test the pinwheel first because its files are complete. Do not call the other version unavailable. It has about 15% more stiffness and costs €65 against €98 in parts.
- Confidence: medium. I opened no CAD. The clearance used in the prototype is not known to me.

## C. Which brake may sit behind a printed gear (change 3)

**The sums are right:** 4 × 11 = 44 N·m, and 4 × 1.75 × 11 = 77.

**But the gear does not always feel the whole brake torque.** During a stop, part of it slows the motor's own rotor.
- Rotor and brake at the joint: 5.69e-4 × 11² = 0.069 kg·m². Arm: 0.045.
- Strongest brake: (77 − 3.2) ÷ 0.114 = 647 rad/s². The gear carries 3.2 + 0.045 × 647 = **32 N·m** if rigid. A springy gear can nearly double that.
- An outside push can load the gear up to the full 77, because the brake slips only there.

**A smaller brake changes the answer.**
- Holding 9.6 N·m with 1.5 to spare needs 14.4 ÷ 11 = 1.3 N·m at the motor.
- At +75% it slips at 25 N·m. In a stop the rigid sum gives 3.2 + 0.045 × (25 − 3.2) ÷ 0.114 = 12 N·m. I kept the same rotor inertia.
- That is near the 15 N·m the gear was endurance-tested at.

**Corrected change:** do not put *our 4 N·m brake* behind this gear. If an elbow gets one, choose about 1.3 N·m, and test repeated stops first. No source tests a brake stop on a printed gear. I did not look for such a brake.

The comparison with 36.4 N·m is also weak: that is a calculated short load, not a proven strength.

## D. ROMOMO on our battery (finding 5)

I read the sheet itself: 7.3 V per 1,000 rpm, 0.163 Ω and 0.34 mH between lines, 10 pole pairs, 20:1, 1.6 N·m/A.

- If 7.3 is line-to-line RMS, its peak is 10.32 V. Torque per amp is 1.5 × 0.0569 × 20 = 1.71 N·m/A. Upheld.
- Unloaded at 27 V: 27 ÷ 10.32 ÷ 20 × 1,000 = 131 rpm = 13.7 rad/s. Upheld.

| At 12 rad/s (240 rad/s at the motor) | 17.28 N·m | 34.56 N·m |
|---|---:|---:|
| Current, 1.6 N·m/A | 10.8 A | 21.6 A |
| Back-EMF, phase peak | 13.7 V | 13.7 V |
| Resistance, 0.0815 Ω | 0.9 V | 1.8 V |
| Inductance, 0.17 mH at 2,400 rad/s | 4.4 V | 8.8 V |
| Phase voltage | 15.2 V | 17.8 V |
| **Battery needed, no margin** | **26.3 V** | **30.8 V** |

- Our example leg must *reach 34.56 N·m at 12 rad/s* (`topics/GEARING.md` line 29). The report checked only 17.28.
- So the module needs about 31 V plus the drive's own margin, or 3.4 V a cell on nine cells. At 27 V it misses. It passes on a full 37.8 V.
- The sheet's no-load speed is 155 rpm at 48 V, but the same constant predicts 232. Either a limit is set or the constant means something else. If speed really scales from 155, it is 9.1 rad/s at 27 V.
- Assumed: 20 °C winding, constant inductance, no field weakening (extra current that buys speed).
- **Effect:** still a comparison part. The case against buying it first gets stronger.

## E. The ratchet row (finding 6)

**The label is needed.** `parts.py` line 37 says 10 to 25 ms, and its source line covers only strength and weight.

**Card B's "2, 12, 13, 69, 267 mm" start from a wrong moment.** They assume the pawl is released when the coupling breaks. Our board first has to see it.
- Acceleration: 17.28 ÷ 0.18 = 96 rad/s².
- The rule fires at 1.5 rad/s: 1.5 ÷ 96 = 15.6 ms. Two readings add 4.5 ms. Total 20.1 ms. The stored run says 20.9.
- Hand drop before the pawl lands: ½ × 96 × 0.4 × (0.0201 + t)².

| Pawl lands after | Report, mm | With detection, mm | Plus half / a whole tooth (25 / 50 mm) |
|---:|---:|---:|---:|
| 10 ms | 2 | 17 | 42 / 67 |
| 25 ms | 12 | 39 | 64 / 89 |
| 26 ms | 13 | 41 | 66 / 91 |
| 60 ms | 69 | 123 | 148 / 173 |
| 118 ms | 267 | 366 | 391 / 416 |

**Check against our own simulation:** for 10 to 25 ms I expect about 53 mm in the middle. The stored result is 59. The report's sum would give about 31.

**What this decides.**
- "Held" means under 100 mm. For a whole tooth of bad luck: √(0.050 ÷ 19.2) = 51 ms, less 20 = **31 ms**.
- For half a tooth: √(0.075 ÷ 19.2) = 62.5 ms, less 20 = **42 ms**.
- So a pawl must land within about 31 ms on a level arm. At 60 ms I expect most arms to fail. Arms that are not level fall slower, so some will hold.
- The impact grows too. After 173 mm the arm turns at √(2 × 96 × 0.43) = 9.1 rad/s. The study's own formula gives 9.1 × √(3,000 × 0.18) = 212 N·m, plus 17 for the load. That is the 229 N·m rating.
- **Corrected change:** label the row, and add "useful only if the pawl lands within about 30 ms". The rerun is still cheap, but its likely answer is known.

**The published 118 ms does not settle it.** I read the Kendrion sheet: 118 ms, 2.8 mm, 5 N, falls in when unpowered. It does not name the movement. The 26 ms knee clutch is listed under design specifications, locks when powered, and is not a drop time.

**All these drops are pessimistic for a real arm.**
- 17.28 N·m with only 0.18 kg·m² needs at least 17 kg with its centre within 0.10 m of the joint. (Inertia is at least mass × distance², and mass × distance is 17.28 ÷ 9.81 = 1.76 kg·m.)
- The hand then starts down at 96 × 0.4 = 38 m/s², nearly 4 times gravity. A plain uniform bar gives 1.5 times.
- An 8.8 kg uniform bar, 0.4 m long, has the same load and 0.47 kg·m². It would drop about 2.6 times less in the same time after release, but the board would notice it later.
- This belongs to the project's example job, not to this report. It affects every hand-drop figure in `topics/HOLDARM.md`. I did not find it stated in the lines I searched.

## Limits of this review

- Not opened: the Berkeley, Michigan and C-QDD papers, the WPI thesis, the ROMOMO test report, any CAD.
- The Twente scripts and the issue page were read through a page extractor.
- One slip against the task rules: I made one `curl` request to a maker's home page and saved nothing. The rule allows `curl` only for datasheets.
