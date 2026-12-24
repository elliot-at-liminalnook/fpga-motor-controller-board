# Second look 1: are the sources there?

*2026-12-23. Independent check of [REPORT](REPORT.md) by opening its sources. Reading and hand sums only. Nothing was built, run or measured. Project numbers are simulation or estimates.*

**"No joint switches now" holds. "Leave the branch on" is incomplete.** The project page the report cites for it, [WHOLELEG](../../topics/WHOLELEG.md), was saved at 17:05 today, the same minute as the report. It now says: leave the branch on, then **cut it one second after every reset**.

Every maker's number I looked up is in its data sheet. The corrections concern conditions, project line references and what a number may be used for.

## Verdicts

| No. | Change or claim | Verdict | My evidence |
|---|---|---|---|
| 1a | Our good fall counts need no joint switch | **Uphold** | `plant.cpp` 20–22: the bad joint is off at 3.5 or 12 ms, its cut comes at 13 or 21 ms |
| 1b | Normal joint stop: brake, reset, leave the branch on | **Uphold with correction** | WHOLELEG 223–225: leave it on for one second, then cut after any reset |
| 2 | Rewrite stop rule 4, not as a current test alone | **Uphold with correction** | Offset confirmed. The quoted rule is not in STOPBOARD 177. At our 0.25 mΩ the error is ±0.8 A, not ±0.4 A |
| 3 | A joint switch must conduct backwards | **Uphold with correction** | Path confirmed. Our drive setting trips at 47.8 V after about 0.8 ms, before the 54 V limit |
| 4 | A shorted drive may starve its neighbours: run card A first | **Uphold with correction** | Sum confirmed. The "4 of 12" is a different, triple fault |
| 5 | Specify the latch first. No driver chip is ready | **Uphold with correction** | Ratings confirmed. The 1 nF is our assumption. The eFuse row leaves out two facts |
| 6 | Size for about 43 A per heavy joint, 82 A per pair | **Uphold** | Recalculated: 40.9 A, 43.3 A and 82 A |
| 7 | End precharge by measured voltage | **Uphold with correction** | Holds, but 7.2 mF assumes six heavy drives |
| 8 | Two bought switches come close, neither is a proven stop | **Uphold with correction** | Ratings confirmed. The mjbots board is one switch for six outlets |
| 9 | No relay per joint | **Uphold** for this relay | Omron pp. 1–2 confirmed |
| 10 | No robot found with a tested switch per joint | **Uphold as "not found"** | Two more searches found none. Weak evidence |

## Details

### 1. The simulation claim is right, the stop rule needs its second half

- **Code reading, confidence high.** In `studies/robotstop/plant.cpp` line 21 a frozen drive is let go at 3.5 ms and the cut is queued for 13 ms. Line 22 gives 12 and 21 ms for a limp one. The wiring named "a switch per joint" gives every joint its own branch (`__init__.py`, `branches()`), so that cut reaches no other joint.
- **What the report misses.** WHOLELEG 71 names a fault that needs the cut: a weak wrong voltage, a drive that ignores "off", and a broken reset lead. The motor then pushes against its own brake with up to 33 A.
- WHOLELEG says the board cannot recognise this fault reliably. So it cuts after *every* reset, needed or not.
- **Corrected change 1:** brake, reset, keep the branch on for about one second while the robot gets its foot down, then cut. Cut at once if the clamp is on without cause (WHOLELEG 226).
- **Limit:** WHOLELEG shows this for one leg with half the body. ROBOTSTOP has the whole robot, but always a working reset. No run covers both. The one second is not proven for a whole robot.

### 2. The current test

- **Offset, maker's specification, confidence high.** SLUSEE5E p. 9: −200 to +200 µV, −40 to 125 °C, for 6 to 30 mV across the sense resistor.
- By hand: 200 µV / 0.5 mΩ = 0.4 A. STOPBOARD 228 gives the heavy branch **0.25 mΩ**, so today's board has ±0.8 A. That is four times the 0.21 A it would look for.
- 0.21 A confirmed: 17.28 / (15 × 0.083) = 13.9 A. 1.5 × 13.9² × 0.0271 = 7.9 W. 7.9 / 37.8 = 0.21 A.
- **Wrong reference.** STOPBOARD 177 cuts on *motion* or on a reset lead that did not go low. It uses current only to decide on the contactor. The quoted rule is a proposal in [failures](failures.md). WHOLELEG 130 is now a table row about false stops.
- The proposed readback and pulses stay untested. WHOLELEG 71 warns that a drive in reset sends no report. The timed cut in item 1 avoids the question.

### 3. The way back to the clamp

- SLPS414B p. 3: diode drop 0.8 V typical, 1 V at most, at 17 A and 25 °C. 704 W is about 17 to 19 A, so the condition fits.
- 54 V is the x1's "Abs Max Voltage" (moteus `hardware.md`). Our setting is 47.8 V (`data.py`, `servo.max_voltage`).
- By hand: ½ × 1.2 mF × (47.8² − 37.8²) = 0.51 J. 0.51 J / 704 W = 0.73 ms. With a working program the drive lets go there. The 1.3 ms applies to a frozen one.

### 4. The shorted drive

- 37.8 × 14 / 34 = 15.6 V. Correct. `data.py` 17 marks the 20 + 10 mΩ split as an estimate.
- 10 V is the maker's minimum supply. The firmware itself faults only below 4 V (`bldc_servo_control.h`, bus voltage check). Card A should report both levels.
- **The "4 of 12" does not support this finding.** WHOLELEG 217 (not 123) describes a knee drive frozen at full voltage, with a dead watchdog *and* a broken reset lead. It is not a drive shorted across the battery.

### 5. Driver chips

| Chip | Confirmed | Missing or to correct |
|---|---|---|
| TPS48111 | 60 V/µs (p. 7). 1.16 µs typical, 1.6 µs at most (p. 10). Latch by about 100 kΩ on the timer pin (p. 24) | A trip leaves the precharge output as it was (p. 23). The board must switch that off too |
| TPS4800 | No slew limit printed. 4 µs with the timer pin open (p. 7). Latch uses a capacitor (pp. 18–19) | TI prints no smallest capacitor. **1 nF, and so 18 µs and 1,150 A, is our choice** |
| TPS1685 | 214 ns typical. Output at most 0.3 V above input (p. 6) | **500 V/µs is the figure for opening on a short** (p. 7). 100 V/µs is for plugging in |
| TPS1689 | 214 ns typical. 100 V/µs (p. 7) | Same 0.3 V limit |

- **Both eFuses carry 20 A each** (p. 7 of both sheets). A 43 A joint needs three in parallel. This, with the 0.3 V limit, is a stronger reason against them than the slew limit.
- 196 V/µs is our *best* case, with ideal capacitors. SHORT 134–135 gives 1,500 to 10,500 V/µs with 5 nH. That breaks every printed limit here.
- The latch-first change stands. SLUSEE5E p. 23 describes automatic retry, and p. 24 the extra resistor that stops it.

### 6. Peak current

- `branch.py` 24–27: 0.083 × 56.9 / (1 + (56.9 / 258)²) = 4.504 N·m. × 180 rad/s = 810.7 W. Plus 151.5 W is 962 W. / 0.95 / 24.8 V = 40.8 to 40.9 A.
- At 60 A: 850 + 168 = 1,019 W, so 43.3 A. Two joints at the first figure: 82 A.
- 56.9 A is the older 14:1 input. `points.csv` has 56.7 A at 15:1. The difference is under 1%.

### 7. Precharge

- STOPBOARD 302 confirms 110 ms, 15 Ω, 2.4 mF. Six drives of 1.2 mF: 110 / 108 = 1.02 time constants, 64%.
- **Correction:** `data.py` gives 1.2 mF for *heavy* drives. `studies/faults/joints.py` uses 0.47 mF for an arm-size joint. RECOMMENDATION's leg has four heavy and two smaller ones: 4.8 + 0.94 = 5.7 mF.
- Then 110 ms reaches 72% and about 10.5 V is missing. Scaled from the report's 320 A, that is about 245 A, still above the 140 A trip. Three time constants take about 260 ms.
- Ending by measured voltage is right for either size. It also needs a time limit, or a shorted branch would heat the resistor with 37.8² / 15 = 95 W.

### 8. Bought switches

- mjpower-ss: the maker's post gives 10–54 V, a 100 A trip and 4,000 µF. The README gives 45 A steady and **90 A peak**.
- Its six outlets are wired in parallel behind one switch. It is a small branch switch, not a switch per joint. 4,000 µF is the total, so three heavy drives with our capacitors.
- MAB stage: 10–54 V, 50 A, 10 mF, bus command confirmed. The page also claims protection against reversed polarity down to −54 V. **It does not say whether returned current can pass.** Finding 3 makes that the first question for card E.
- Both pages were read through a page-to-text tool. Confidence: medium.

### 9. Relays

- 24 × 140 g = 3.4 kg. 24 × 5 W = 120 W. The 44.1 m/s² limit is printed for malfunction and for destruction, 5 to 200 Hz.
- This covers one relay model. Release takes up to 20 ms, against microseconds for a transistor.

### 10. Other robots

- The student report confirms a 3 A blade fuse per connection and a 30 A master fuse (printed p. 12).
- I tried two more searches and opened a stepper quadruped paper ([arXiv 2408.14125](https://arxiv.org/html/2408.14125v1)), a [quadruped power board](https://www.pcbway.com/project/sponsor/Quadruped_Power_Distribution_Board_73ea8a75.html) and a [biped power board](https://yicmwang.github.io/phat). None describes a switch per joint.

## What I could not check

- Whether TI has a newer sheet than the local copies of the TPS4800, TPS1685 and TPS1689. The TPS4811 sheet online is still revision E.
- The 5 nH, 0.5 µH and 20 + 10 mΩ values. All are our estimates, with no outside source.
- Whether any of these chips survives opening a real short in our circuit. No source shows it.
