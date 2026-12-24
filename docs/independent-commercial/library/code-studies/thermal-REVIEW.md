# Second reading of the x1 heat study review

Written 2026-12-23 by a second desk reader, whose job was to refute the [first review](thermal.md). Reading and hand sums only. Nothing was run, built or measured. All temperatures and amps are our simulation or hand estimates, unless marked as the maker's.

## Verdict

**Seven of the eight reported problems are real in the code or the page. Three of the first reader's conclusions do not hold.**

1. **"The 55 A cut would vanish" is not shown.** Fitting the fan again takes back about half of the gain. Our sum lands at a guess of about 126.4 °C, still just above the 125.7 °C where cutting starts. "Undecided" is the right word.
2. **"The amps hardly move" (bug 3) is not proven.** The 30% mismatch at switch 0 can mean a junction that is too hot, or a thermistor that is too cold. In the second case the drive cuts earlier.
3. **"About 6%" of lost cooling (bug 6) is about 4.7%.**

**The most useful new result:** with our own 60 A setting, the page's "8.5:1 is enough" fails in the pessimistic case. The crossing moves to about 8.7:1. Starting at 15:1 is not affected.

| # | First reader's claim | Our ruling |
|---|---|---|
| 1 | The pessimistic cut is inside the cell-size error | Gap **upheld**. "Full 60 A" **unclear**, probably still a small cut |
| 2 | The cooling table hides hot junctions | **Upheld**, and wider than reported |
| 3 | "The hottest is within 1%" names the wrong switch | **Upheld**. Its stated effect is **unclear** |
| 4 | A pulse correction is added to endless holds | **Upheld** |
| 5 | The current limit is fixed at 120 A | **Upheld**, and it changes a published statement |
| 6 | The custom stage loses cooling area | Code **upheld**. Size corrected to 4.7% |
| 7 | Faults do not latch, only the last instant is scored | **Upheld**, no result moves |
| 8 | Saved models are not tied to code | **Upheld** as bookkeeping. For the plain fan, stored numbers argue against a stale model |

## Words

- **Junction**: the hot spot inside a power switch. **Switch 0** is the high-side switch of phase A, next to the thermistor.
- **Thermistor**: the board's one temperature sensor.
- **Guess**: the drive's own estimate of its hottest junction, computed by the maker's code.
- **Pessimistic**: 1.42 times the heat, plus 1.2 °C per watt at each junction.
- **Idle fit**: the study picks one air-cooling number, so that the simulated thermistor matches the maker's reading with no motor current.

Paths are relative to `independent/commercial/` unless they start with `docs/` or `topics/`.

## Bug by bug

### 1. Cell size and the 55 A cut: gap upheld, "vanishes" not shown

**What we confirmed**

- `studies/thermal/mesh.json` does show the thermistor going 29.47, 30.83, 29.60 K. The page prints only the junction change.
- The first reader's 127.2 °C for an uncut pulse is right. `results.json` holds the same case with the fault setting raised to 160 °C. It was not cut by 200 ms, and its guess there is **127.3 °C**.
- So the margin is 127.3 − 125.7 = **1.6 °C**.

**Where the argument breaks.** It lowers the thermistor by 4.0% but keeps the old air number. A finer grid needs a new idle fit, and that raises everything again. The first reader said this could cancel part of the change. We estimated how much.

1. The file gives two loads, one hot near the thermistor and one hot at the far end. Their thermistor changes are −1.23 K and −0.30 K.
2. Split the change into switch 0 (a) and all other sources (b), per watt:
   - near: 3.4a + 3.92b = −1.23
   - far: 0.4a + 6.92b = −0.30
   - result: a = −0.334 K/W, b = −0.024 K/W.
3. Idle heat puts 0.117 of each watt in switch 0 and 0.883 elsewhere. The idle reading falls by 0.117 × 0.334 + 0.883 × 0.024 = 0.060 K/W. That is 2.9% of 2.1 K/W.
4. The idle reading varies as the air number to the power −0.90 (8.1 to 2.1 K/W for 21.65 to 96.3). So the air number must fall by about 3.2%.
5. The thermistor in a stall at angle 0 varies less, to the power −0.66 (10.9 to 4.1 K per watt in the same two coolings). The new fit gives back 3.2 × 0.66 = 2.1%.
6. Net change: −4.0 + 2.1 = −1.9% of 49.5 K = **−0.9 K**.
7. Uncut guess: 127.3 − 0.9 = **126.4 °C**, above 125.7 °C. The limit there is 120 − 140 × (11.4 / 25) = **about 56 A**, or slightly more because cutting cools the junction.

**Limits of our sum.** Step 2 gives all other sources one shared value. Steps 4 and 5 use an average slope over a wide range. An error of 0.7 °C would flip the answer.

**A second reason for "undecided".** The factor 1.42 is set by a still-air row (36 V, 25 A: 82.6 against 82.1 K). With the fan at 37.8 V the matching factor is 1.403. `results.json` already holds that pulse, with the 1.2 K/W included: **56.4 A**, not 55.

**The expected case is safer than this suggests.** See new finding B. Its limiting switch is far from the thermistor, where the finest grid moves the reading by only 0.3 K.

**Confidence:** high on the gap, medium on 126.4 °C.

### 2. Hidden junction temperatures: upheld, and wider

- All the values the first reader lists match `results.json`. The hand sums for 145 °C at 34 A and 131 °C at 42 A also check.
- **More rows are affected:**
  - *Fan and pad, 40 °C housing, "47 / 46 A for ever".* At 30 A the pessimistic junction is 97.4 °C. Switch 0 goes from 3.60 W to about 6.96 W at 46 A. 40 + 57.4 × 6.96 / 3.60 = **about 151 °C**.
  - *The gear table, 10:1, "full / full" for 2 s.* The page prints 155 °C beside it without saying that this is above the part's 150 °C limit.
- **A fair defence:** the page says the pessimistic case is probably too harsh, because the maker says the true junction stays below 140 °C. A row marked "above 150 °C" still needs that note next to it.
- **Confidence:** high.

### 3. The wrong switch: upheld, but the effect can go the other way

- All 56 stalled rows have their hottest angle at 0. We counted them. Switch 0 is the hot one there, by the first reader's sum of 94.1 °C against 94.9 °C.
- So the "within 1%" switch is not the one that gets hottest, and the sentence is wrong.

**What we dispute.** The check compares "junction minus thermistor". Ours is 5.56 K/W at switch 0. The maker's is 4.3, or about 3.0 to 3.5 with its margin removed. The first reader puts the whole gap in our junction. The study cannot tell which end is wrong. The idle fit uses heat spread over the whole board, so it never tests the thermistor against heat in switch 0 alone.

- **The maker's code points at the thermistor.** Its comment says the thermistor sits on switch 0's pad, and its fit ties the two with 45 W/K (`vendor/moteus/fw/moteus_hw.cc`, x1 block). That is only 0.02 K per watt between them.
- **Ours puts most of the gap in the board.** Our junction to pad is at most 0.8 K/W (`parts.py:20`), so about 4.8 K/W lies between pad and thermistor.

**If the thermistor is what is wrong (about 2.3 K/W too cold):**

| Case, 37.8 V | Change at 30 A | Effect |
|---|---:|---|
| Expected | 3.59 W × 2.3 = +8 K | Switch 0's guess at 200 ms goes from about 111 to 120 °C. Still full |
| Pessimistic | 5.24 W × 2.3 = +12 K | Thermistor 89.5 becomes 101.6 °C. The board limit falls to 120 − 140 × 0.77 = 12 A, so **the 30 A hold itself is cut** |

- **Mild support:** the maker's comment gives 36 A held with a fan. Our expected case gives 41.7 A. A warmer thermistor would bring ours down. The comment gives no voltage or air temperature.
- **Confidence:** high that the study cannot separate the two. Low on which one is right.

### 4. The 1.2 K/W in endless holds: upheld

- The code adds it in both places (`drive.py:75` and `drive.py:106-109`).
- Our sum agrees: 3.69 × 1.42 × 1.2 = 6.3 °C.
- The size is reasonable for a pulse. The maker's junction stage at switch 0 gives 4.284 × (1 − e^(−200/128.6)) = 3.4 K/W, or 2.3 to 2.8 without margin. Ours gives 1.79 + 1.2 = 3.0.
- Amps move by about 0.8 A at 37.8 V (57.2 against 56.4 A in `results.json`).
- **Confidence:** high.

### 5. The fixed 120 A limit: upheld, and it changes a published line

- The formula matches the maker's `derate_current_A` line in `vendor/moteus/fw/bldc_servo_control.h`. The x1 defaults are 120 and −20 A. Our settings table uses 60 A (`topics/PACKAGE.md`, line 136).
- At a guess of 115.8 °C the limit is 60 − 80 × 0.032 = **57.4 A**. We agree.
- **The first reader missed the effect on gearing.** `topics/THERMAL.md` says 8.5:1 is enough for the drive's heat. That is at 120 A.

We scale the pessimistic guess at 200 ms from 8:1. Its rise is 87.3 K at 60 A and 48.5 K at 40 A, both stored, so it goes as current to the power 1.45.

| Gear | Pulse | Guess, uncut | Cutting starts, 120 A setting | Cutting starts, 60 A setting |
|---:|---:|---:|---:|---:|
| 8:1 | 60 A | 127.3 °C | 125.7 °C | 115.0 °C, **cut** |
| 8.5:1 | 56.5 A | 120.0 °C | 126.3 °C | 116.1 °C, **cut** |
| 9:1 | 53.3 A | 113.6 °C | 126.9 °C | 117.1 °C, passes |
| 10:1 | 48 A | 103.2 °C | 127.9 °C | 118.8 °C, passes |

- **Result that moves:** "8.5:1 is enough" becomes about 8.7:1, so use 9:1. In the expected case 8.5:1 still passes, at about 109 °C.
- At 15:1 the first reader's sum holds: about 98 °C against 121.8 °C, at 20 kHz.
- **Confidence:** high for the formula, medium for the 8.7.

### 6. The custom stage: code upheld, size corrected

- The 8 × 8 mm patch is removed for both parts (`parts.py:78`). Only the x1's switch puts all 64 mm² back (`parts.py:21, 76`). The custom part puts back 15 mm².
- The first reader divided by 1 / 2.1 = 0.48 W/K. That is the thermistor's figure, and the thermistor is warmer than the average board. The real sum of links to air is 2 × 3128 mm² × 96.3 W/(m²·K) = 0.60 W/K. The board outline is 56 × 56 mm in the maker's board file.
- The loss is 0.028 / 0.60 = **4.7%**, or about 2 °C of the 44 °C rise at 30 A.
- The fixed heat at 125 °C is confirmed in `docs/rev-c/CONTACT-HEAT.md`, line 7.
- **Confidence:** high for the code, medium for 2 °C.

### 7. Faults and scoring: upheld, nothing moves

- `firmware.cpp:43` returns 0 A without remembering the fault. `run.py:63` reads single instants.
- The highest guess we read is 130.4 °C at the 140 °C setting, and 166.2 °C at the 180 °C setting. The lowest scored current is 21.0 A. No row reaches a fault.
- **Confidence:** high.

### 8. Saved models: upheld as bookkeeping, unlikely to matter for the fan

- **The date evidence is weaker than it looks.** `run.py:80` copies the cached fan model each time. The date of `fan_model.npz` is the date of the copy. The cached model itself is older, 19:33.
- **Every saved cooling model is older than `parts.py`**, not only the fan (19:32 to 19:39 against 19:45).
- **The stored numbers agree with each other.** The pessimistic fan pulse at 37.8 V is 55.0 A, 45.8 A, 153.6 °C and 172.3 °C in five separately run parts: base, margin, cool1, settings and gear. That rules out a fan model that changed between those parts. It does not prove that today's code gives the same.
- **Confidence:** high for the bookkeeping, low that any number is wrong.

## What the first reader missed

### A. `results.json` has the same weakness, and most tables have no re-run test

- `run.py:73-74` merges each part into the old file. Rows from older code stay, with no mark.
- `run.py` was last changed at 19:48:06 and `results.json` at 19:48:22 on 2026-12-21. The eleven parts did not all run in those 16 seconds.
- `tests/test_thermal.py` recomputes some fan and custom-stage rows. It does **not** recompute the cooling, gear or fault-setting tables. The page test compares only the main table.
- **Result at risk:** the cooling and gear tables. We found no wrong number.
- **Fix:** store a hash of the code and the case inputs with each part. Recompute one row of each table in the tests. Load: light.
- **Confidence:** high.

### B. In the expected case, the limiting switch is not switch 0

- At 37.8 V and 30 A the highest guess is 94.7 °C. For switch 0 the guess is at most the hottest thermistor plus its junction stage: 74.1 + 4.284 × 3.6 = **89.5 °C**.
- So the 94.7 °C belongs to another switch at another angle. In the pessimistic case the same sum gives 89.5 + 15.6 = 105.1 °C, which is the stored value. There the limiting switch **is** switch 0.
- **Why it matters:** "hot switch beside the thermistor" describes only the pessimistic cut. The two cases are limited by different parts of the maker's model, so they are not two points on one scale.
- **Reporting gap:** `results.json` stores the hottest temperature and one angle, but not which switch, and not which switch set the guess.
- **Fix:** store both switch numbers for each row. Load: light.
- **Confidence:** high.

### C. The thermistor reading depends on a drawing rectangle

- `parts.py:111` averages the top-layer cells under the part's outline box. `extract.py:93` takes that box from the footprint drawing, which includes the clearance outline. For R23 that is about 0.9 × 1.9 mm, against a part of about 0.5 × 1.0 mm.
- The box starts about 1.3 mm from switch 0's drain land. That comes from the positions in the maker's board file. In our model about 17 K (4.8 K/W × 3.6 W) falls between that land and the thermistor.
- With 1 mm cells the box covers only about two cells. This is a likely reason why the thermistor does not settle in bug 1. It could also cause the mismatch in bug 3.
- **Fix:** read the thermistor at its two solder pads, then repeat the three grids. Load: light at 1 and 0.5 mm, heavy at 0.25 mm.
- **Confidence:** high for the code, medium for the effect.

## Checks we repeated

| Item | Result |
|---|---|
| Loss formula, Python against the maker's `Update()` | Same terms. Hand total at 30 A, 37.8 V: 8.3 W, file 8.29 W |
| Order of heat, shunt and scale in the pulse loop | Consistent with the steady code |
| Air films, edges and layer links in `conduct.py` | No error found |
| Heat store of the board | About 10.6 J/K of board plus the assumed 4.5 = 15.1, against the maker's 14.8 |
| Delay of the maker's temperature filter, not modelled | 100 Hz, about 1.6 ms. Too short to matter |
| Default switching rate for the x1 | 15 kHz, as the study assumes |
| Amps in the maker's 2025 heat table | The calculator feeds it the size of the d and q currents together (`vendor/moteus/docs/mpat.html`, lines 2477-2486). That is the peak of one phase, as the study assumes |

**Not checked:** the binary board files and the switch datasheet.

## Bugs worth fixing, in order

| Rank | Fix | Why | New run? |
|---:|---|---|---|
| 1 | Print the junction in every cooling and gear row, and mark above 150 °C (bug 2) | A reader could choose a cooler that hides about 176 °C | No |
| 2 | Make `servo.max_current_A` an input, and state which value 8.5:1 needs (bug 5) | Our own setting breaks a published line | Light |
| 3 | Correct the "within 1%" line, and say that the thermistor's response to switch 0 is untested (bugs 3 and C) | This is the largest unknown in the drive's cut | No |
| 4 | Write "55 to 60 A, undecided" at 37.8 V pessimistic (bug 1) | The margin is 1.6 °C and the known errors are about 1 °C | No for the text, heavy to settle |
| 5 | Tie saved models and result rows to their code, and re-run one row per table (bugs 8 and A) | It guards every other number | Light |
| 6 | Store the switch numbers for the hot spot and for the guess (B) | It would have prevented bug 3 | Light |
| 7 | Let the 1.2 K/W fade in long holds (bug 4) | Pessimistic holds are about 6 °C too hot | Light |
| 8 | Latch faults and score the lowest current (bug 7) | It matters only for hotter cases | Light |
| 9 | Give the custom part its lost cooling area (bug 6) | About 2 °C, on an old stage | Light |

## Experiment cards

**Card 1. Does the 37.8 V pessimistic cut survive a finer grid?**
- *Why:* the page's headline "55 A" depends on it.
- *Method:* build the fan case at 0.25 mm. Read the thermistor at its solder pads. Fit the air number again. Run the 36 pessimistic pulses.
- *Expected by hand:* a guess of about 126.4 °C if uncut, and 56 to 58 A left.
- *Would change our minds:* 60 A at every angle, or below 53 A.
- *Load:* heavy. *Priority:* medium, because 15:1 does not depend on it.

**Card 2. Is our thermistor too cold when only switch 0 is hot?**
- *Why:* it decides whether the pessimistic x1 can hold 30 A at all.
- *Method, desk first:* look for published readings from the maker's test fixture with one switch loaded, giving thermistor and camera temperatures together. We did not search for this.
- *Method, model:* move 2.3 K/W from the junction to the thermistor at switch 0, then repeat the fan table.
- *Expected by hand:* the expected case stays full at 200 ms. The pessimistic 30 A hold is cut to about 12 A.
- *Would change our minds:* a maker's record in which the thermistor rises about 4 K per watt of total board heat or less with the fan. That would support our model as it is.
- *Load:* light. *Priority:* high.
