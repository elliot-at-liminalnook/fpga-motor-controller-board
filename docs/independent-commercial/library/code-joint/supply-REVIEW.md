# Attack on the supply model review

**Checked:** every bug reported in [supply.md](supply.md), against `supply.py`, `native.py`, `part.c`, their callers, their tests and the stored result rows.
**Date:** 2026-12-23. Nothing was run. All numbers are **our simulation or hand sums**, not measurements. "Stored" means read from a result file in the project.

## Verdict

- **No reported bug falls.** Bugs 1, 2, 4 and 5 are upheld. Bug 3 is true but overstated, because unit tests cover most of it.
- **Bug 2 is stronger than reported.** Stored rows already show branches passing the drive's 47.8 V limit.
- **The first reader missed one that matters (A).** The board's slow "clamp stuck" rule would also fire on a *healthy* clamp that is doing its job. The model hides this.
- **One supporting sum in supply.md is wrong:** the overshoot of the 0.218 ohm short. No conclusion depends on it.

**Words used**

- **Branch:** the cable that feeds a few drives.
- **Clamp:** a 1 ohm resistor that a transistor switches across the branch to burn braking energy.
- **Chopping:** the clamp switching on at 40.8 V and off at 39.8 V, over and over.
- **Exchange step:** 50 us, after which all parts of the simulation swap values.
- **Extra current:** branch current that no drive accounts for. The board calculates it.

## The reported bugs

| Bug | Ruling | Size, by my own sum |
|---|---|---|
| 1. A stuck clamp shows itself through the gate wire | **Upheld** | 0.3 ms becomes about 20 ms for a shorted transistor |
| 2. The dead-clamp voltage is the diode value we typed in | **Upheld, stronger** | 7 of 16 stored rows pass 47.8 V |
| 3. The energy account cannot see a wrong part | **Upheld, overstated** | The account is blind, the unit tests are not |
| 4. Owed charge is stored as a current | **Upheld** | 0.5 V for one step, near the worst case |
| 5. Clamp heat is never reported | **Upheld** | 14 of 16 rows above 72 J |
| 6. Seven small points | **Upheld** | No effect today |

### 1. Stuck clamp: upheld

- `inject('clamp_stuck')` sets the clamp to 2. `part.c:21` then forces `gate`, and `pins()` reports it as the gate wire.
- The fast rule needs gate on and the branch under 40.8 - 1.5 = 39.3 V. The branch sits at 37.8 x 1 / 1.02 = 37.1 V, so it fires at the next 0.5 ms look. Stored: 0.003 to 0.48 ms, 16 of 16.
- With a shorted transistor and a quiet gate wire, only the slow rule is left: over 20 A extra for 20 ms.
- 37.1 A at a full battery and 28.2 A at 28.8 V both pass 20 A. The fault is still caught.
- **Energy:** 37.1 V x 37.1 A x 20 ms = 27 J. The branch opens about 4 ms later (`reset_to_cut_ms`), which adds 5.5 J. The capacitors add up to 1.6 J. Total **about 35 J**, still under the 50 J rating.
- STOPBOARD already says 20 ms. So the design page is right and the table row is too good.

### 2. Dead-clamp voltage: upheld, and stronger than reported

- The sum is right. 32 diodes share 0.661 ohm / 32 = 0.0207 ohm. 46.817 - 46.75 = 0.067 V, so 3.2 A.
- **Stored rows settle the open question for one joint.** In "neighbours brake, battery refuses, clamp dead", 7 of 16 peaks lie between 48.17 and 49.33 V. In exactly 7 rows the first to act is drive error 34, overvoltage. In 6 more the board acted first on "branch voltage too high".
- Those rows push constant power for 0.15 s. The three-joint run does not, so they do not prove that run would pass 47.8 V.
- **The three-joint run was not quiet either.** Its stored log shows "branch voltage too high" on both healthy joints 14.0 ms after the fault. The board's own check, at 45.8 V, had already been passed. "Only 1 V under the drive's limit" leaves that out.
- **It is one moment of three.** The same case peaks at 43.7 V and 44.6 V at the other two moments.
- **A second effect shapes the peak.** The maker's firmware starts flux braking (burning energy in the motor winding) 3.0 V below its voltage limit, so at 44.8 V. On hardware family 4 it is 2.5 V, so 45.3 V. At 46.8 V it asks for 2.0 V / 0.025 ohm = 80 A, before any current limit. So the peak is set by the diodes *and* the drives. A warm diode moves work to the motors, and only while those drives still run. I did not check which limit then caps the 80 A.

### 3. Energy account: upheld, but overstated

- The algebra holds. One step leaves v x h x (new owed - old owed), whatever the part values are.
- **But unit tests check the parts by hand:** battery resistance (`test_voltage_at_rest_by_hand`), clamp current (`test_stuck_parts`), diode level (`test_dead_clamp_ends_at_the_diodes`) and clamp heat within 12 % (`contract.py`).
- The example in supply.md, 0.2 instead of 0.02 ohm, would put 0.53 V where the test allows 0.053 +- 0.002 V. It would fail at once.
- Cable inductance is the weak spot. Its only test is loose: a trip within 1 ms.
- **Worth one sentence in `SPEC.md`, not new code.**

### 4. Owed current: upheld

- I repeated the sum for a 0.1 ohm short with a 5 us first step.
- Solver: 1 / (0.010 + 5 us / 1.2 mF) = 70.6 A/V. Exact formula: 1.2 mF x (1 - e^-0.417) / 5 us = 81.8 A/V.
- The branch falls to 35.34 V, a drop of 2.46 V. Owed: 2.46 x 11.2 = 27.6 A.
- Returned over 50 us instead of 5 us, the excess is 27.6 A x 45 us = 1.24 mC, or 0.52 V on 2.4 mF.
- **It is near the worst case.** With a 1 us step the two formulas differ by only 4 %, and the excess is about 0.35 mC (0.15 V).
- **Almost every fault run has a cut step.** Fault times are rounded to 0.1 us, so only about 1 in 500 falls on the 50 us grid. It is large only for sudden supply faults.
- **Trap in the fix:** `settle` *adds* to `owed`, and the solver has already used `owed`. So `owed` itself must be rescaled before the solve, not only the argument handed to C.

### 5. Clamp heat: upheld

- I read the 16 stored powers: 365 to 889 W. 14 are above 72 J / 0.15 s = 480 W, two of them by under 4 W.
- Largest: 889 W x 0.15 s = 133 J, less 0.3 J for the capacitors and less what our joint uses.
- The joint draws from the branch in many states, so "about 12 to 14 of 16" is the fair count.
- `heat` and `diode_j` are summed, and no row stores them. Storing them is two fields.
- The package study stores 26.8 J in one resistor for its hard stop (`studies/package/supply.json`). [PACKAGE](../../topics/PACKAGE.md) asks for a rating of about 50 J, and 72 J at 1.5 times job speed. So a 133 J pulse is our own harsh choice, as supply.md says.

### 6. Small points: upheld

- Stuck switch still trips, the 5 ns step, the diode value on repair, the short of 0 ohm, 8 drives at most, the rebuild by date: all read as reported.
- Add one: turning `clamp_stuck` or `clamp_dead` off always sets the clamp to "works", even on a branch built without one.

### A remark in supply.md that is wrong

- supply.md says the 0.218 ohm short at 31.6 V overshoots by at least 24 %, to 165 A or more.
- It left out the short's own damping. With it I get a damping ratio of 0.48 and an overshoot of about 18 %: 133 A x 1.18 = **157 A**, plus the load current.
- The trip is drawn between 140 and 180 A. So the stored trip is possible, not confirmed. **Unclear**, and nothing depends on it.

## New bugs

### A. The slow rule cannot tell a working clamp from a stuck one, and the model hides it

- **Where:** `studies/stopspec/walk.py:114`; `boards.py:133-136`; `supply.py:61`.
- **The rule:** over 20 A extra for 20 ms means "clamp on without cause". It does not look at the voltage.
- **What a real board would see:** the battery takes nothing and a neighbour returns W watts. Battery current is 0. The neighbour reports -W / v. So extra = W / v, all the time, chopping or not.
- **By hand:** 20 A x 40.3 V = **806 W**. More than that for 20 ms stops healthy joints, exactly when the clamp is needed.
- **Why the model does not show it:** `neighbour_a` is the current at the neighbour's plug, with its capacitor's current in it. While the clamp is off, half the returned current goes into our own drive's capacitor. The reading falls from about 31 A to 11 A at 889 W, and the 20 ms timer starts again. A drive reports torque times speed. It does not report its capacitor's current.
- **Which rows move:** 3 of the 16 in "battery refuses while neighbours brake" lie above 806 W (835, 876 and 889 W). They say "no effect" and could become false stops, unless our joint uses the difference.
- **In a robot:** one 650 W joint gives 16 A and is safe. Two together start at 1,300 W and fall to zero in 0.1 s. They stay above 806 W for 0.1 x (1 - 806 / 1300) = 38 ms. The rule fires. PACKAGE rates this clamp for 1.8 kW, so such stops are expected.
- **Fix:** judge extra current only while the branch is below the clamp's switch-off level, like the fast rule. A shorted transistor pulls the branch to 37 V, so it is still found. The model should also report the neighbour's power, not its plug current.
- **Confidence:** high for the rule and the sum. Medium for the three rows. Evidence: code reading.

### B. The fast rule has almost no room for tolerances

- **Where:** `walk.py:114`; `data.py`, `clamp_on` 40.4 to 41.2 V and `volts_err`.
- **By hand:** the lowest clamp switches off at 40.4 - 1 = 39.4 V. The rule fires under 39.3 V. That leaves 0.1 V.
- The board's voltage reading is drawn with a 0.3 % spread, which is 0.12 V at 39.4 V. A low clamp and a low reading together make a working clamp look stuck.
- **How often:** roughly 1 machine in 100 or fewer, and only while the clamp chops. None of the stored 16 did it.
- **Fix:** 2.0 V instead of 1.5 V below the switch-on level. The stuck clamp sits at 37.1 V, so it is still found.
- **Confidence:** high for the margin, low for the frequency.

### C. A cut step also spoils the forecast of the drive's current

- **Where:** `supply.py:38`; `core.py:57`.
- **What it does:** the solver assumes the bridge (the drive's six transistors) draws what it drew in the last step. The drive switches at 20 kHz, one period every 50 us. A full step averages one whole period. A 5 us piece sees a tenth of it, so either no current or the full phase current.
- **By hand:** holding 17.3 N.m takes 17.28 / 15 / 0.083 = 13.9 A in the motor. The supply gives only about 1.5 x 0.0295 ohm x 13.9^2 / 37.8 V = 0.23 A on average. If the short piece catches the 13.9 A, the forecast is 13.7 A too high for 50 us. That is 0.68 mC, or about 0.3 V on 2.4 mF.
- The debt is paid back in the next step, so no charge is lost.
- **Effect:** the same size and moment as bug 4. Fix both together: forecast from the last *full* step.
- **Confidence:** medium. Code reading. I did not trace the switching pattern inside a period.

### D. Smaller points

| Where | What it does | Effect today |
|---|---|---|
| `supply.py:36` | Gets each drive's resistance over the step and ignores it. It uses its own copy of the lead resistance. `SPEC.md` lists the handed value as the input | None: both come from the same number. A fault that changes a drive's lead would be missed |
| `supply.py:29`, `:41` | `top` is the peak since time 0, not since the fault | Stored `peak_v` can show a peak from before the fault |
| `supply.py:52`, `:61` | With a dead clamp the gate wire also reads "off". If only the transistor is dead, the gate would read "on" | None: no rule looks for a gate that is on without current. Such a rule would find a dead clamp |
| `part.c:19` | The neighbour's returned current is its power over at least 8 V, even into a dead short | Up to 650 / 8 = 81 A into a shorted branch. Pessimistic |

## What survives as "right"

- I re-derived the capacitor, battery and node equations, the argument order into C, the sign of the owed current and the 26 mJ of cable energy. They are right.
- The battery at 28.8 V is right. `cases/work.py` sets it for the "battery low" states, although `data.py` alone draws 31.5 to 37.8 V.

## Worth fixing, in order

| Rank | Bug | Why | Work |
|---:|---|---|---|
| 1 | **A** slow rule fires on a working clamp | A design fault in the board's program. Stops healthy joints during hard braking | One condition in the rule, one changed reading |
| 2 | **1** split "clamp stuck" in two | A published time is about 60 times too good for one of the two faults | One new fault name, one table row |
| 3 | **2** state a range for the dead-clamp voltage | A published margin of 1 V that stored rows contradict | Text now, a sweep later |
| 4 | **5** store clamp and diode energy | Needed to choose the resistor | Two fields |
| 5 | **B** widen the fast rule to 2 V | Cheap, and it removes a rare false stop | One number |
| 6 | **4 and C** charge and forecast after a cut step | Tenths of a volt for 0.1 ms | A few lines and one test |
| 7 | **3, 6, D** | No result moves | One sentence and small guards |

## Experiment cards

**A. Does a working clamp stop healthy joints?**
- Why it matters: it decides whether the rule in STOPBOARD can stay.
- Method: battery refuses, neighbours return 600, 800, 1000 and 1300 W for 0.15 s. Report the neighbour as power over voltage. Run the old rule and the new one, each also with a shorted clamp transistor.
- Expected by hand: the old rule stops everything above 806 W after 20 ms. The new rule never does, and still finds the shorted transistor after 20 ms.
- Would change our minds: no stop at 1000 W with the old rule.
- Load: light. Priority: high.

**B. How much room does the fast rule need?**
- Why it matters: a false stop during normal braking.
- Method: clamp switch-on 40.4 V, reading error 0, -0.3, -0.6 and -0.9 %, neighbours at 600 W, limit 1.5 V and 2.0 V.
- Expected by hand: at 1.5 V, stops begin between -0.3 and -0.9 %. At 2.0 V the rule fires under 38.8 V, and -0.9 % reads 39.05 V, so none.
- Would change our minds: no stop at -0.9 % with 1.5 V.
- Load: light. Priority: medium.

**C. Is the branch right after a cut step?**
- Why it matters: every fault run starts with one.
- Method: compare a first step of 1, 5, 20 and 50 us with a reference run in 1 us exchange steps. Once with a 0.1 ohm short, once while holding the arm.
- Expected by hand: 0.5 V too high for one step at 5 us with the short. Up to 0.3 V off while holding.
- Would change our minds: an error under 0.05 V in all cases.
- Load: light. Priority: low.

**Not covered:** the Vishay data sheet, the drive's own capacitor code and the switching pattern inside a period.
