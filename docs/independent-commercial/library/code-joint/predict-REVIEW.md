# Attack on the desk review of `predict.py` and `run.py`

Code reading and hand sums, 2026-12-23. Nothing was run. Every joint number is our simulation or an estimate, never a measurement.
This page checks [predict.md](predict.md). Paths are inside `independent/commercial/joint/`.

## Verdict

- **Eight of the nine reported bugs are real. Bug 6 does not touch the locked numbers:** worked out in binary, the comparison comes out right at 0.75 s.
- **Bug 3 is real, but its size is less certain than the first review says.** Its cross-check left out the gear winding up. We would write "roughly 8 to 15 mm", not "10 to 17 mm".
- **The most useful new find: "hand moves" is the furthest point the hand reaches, not where it comes to rest.** Neither the prediction nor the page says so. Reading the resting place on a bench could give up to about 7 to 10 mm less.
- The locked file should stay as it is. A second prediction needs a new name, new definitions and a new pass mark.

## Each reported bug

| # | Claim | Verdict | Effect on locked numbers |
|---|---|---|---|
| 1 | "Two of ten outside means wrong" rejects good models | **Upheld** | none; the pass mark is wrong |
| 2 | Faults always strike at one clock tick | **Upheld** | three to five lines too narrow or shifted |
| 3 | Planned stop lacks the slow-down torque | **Upheld, size unclear** | planned stop too long, "beyond" too short |
| 4 | "Behind the plan" lost its sign | **Upheld** | meaning of one line |
| 5 | Input list incomplete | **Upheld** | none today |
| 6 | Stop message compared without a tolerance | **Refuted for this prediction**, a harmless weakness in the code | none |
| 7 | `smoke` and `all` can say "good" wrongly | **Upheld**, one part is a design choice | none |
| 8 | A bad run could enter unmarked | **Upheld as a gap** | none seen |
| 9 | `run all NAME` ignores the name | **Upheld** | none |

### 1. Pass mark: upheld

We recounted all 40 stored rows against the published limits.

- Outside twice or more: 104 (3 lines), 106 (3), 108 (2), 125 (2), 136 (2), 137 (5), 139 (6). That is 7 of 40 = 17.5 %.
- Outside at least once: those seven and 101, 114, 117, 118, 119, 121, 126. That is 14 of 40 = 35 %.
- The sums 26 %, 86 % and 43 % are right.

Three limits on the claim:

- 7 of 40 is a small count. By the normal approximation the true share could be about 6 to 29 %.
- The 26 % and 43 % assume ten independent lines that can all miss. In the simulation, the coil time and the silent time never miss. Use the counted 17.5 %, not those two.
- The count needs rounding. Six machines store 0.14999999999998 ms against a limit of 0.15. A strict program would call them outside.

Confidence: high.

### 2. One clock tick: upheld

- At 0.75 s the fault event runs before the robot computer's turn (`core.py`, step 1 before step 3). The order of tick 375 is therefore not sent.
- Last order: sent 0.7480 s, arrives 0.7483 s, permission ends 0.7683 s. That is 18.3 ms after the fault. The trace has a row each 0.25 ms, so it reads 18.5 ms.
- If the silence starts just after an order, the wait is 20.3 ms plus the same small steps.
- The extra distance is at most 2 ms × 4.69 rad/s × 0.4 m = 3.75 mm.
- The drive does run on at the last ordered speed until the permission ends. The orders use the maker's mode without its own path planner (`twin.cpp:31`, `adapter.cc`, `direct()`), so nothing slows the arm earlier.

One addition: "further than the planned stop" also moves, **down** by 0 to 3.75 mm, because the planned stop gets longer.
Confidence: high.

### 3. Slow-down torque: upheld, size unclear

- The code does set the acceleration to 0 during the stop (`host.py:40`), while ordinary moves send it.
- We looked for a rescue and found none. The maker's inertia feedforward is 0 by default (`bldc_servo_structs.h:619`) and `outside/data.py` does not set it.
- The torque sum is right: 0.308 kg m² × 100 rad/s² = 30.8 N.m.
- The response sum is right: 0.28 of 100 ÷ 36² gives 8.6 mm at 26 ms.

What is wrong is the cross-check "a perfect stop takes 44 mm, the file says 65, so the missing torque explains most of the gap".

- That 44 mm treats the gear as rigid. While the brake stops the arm, the gear carries the load plus the arm's own inertia.
- Median machine: 17.3 + 0.18 × 212 = 55.5 N.m, against 17.3 N.m before the stop.
- Extra twist: 38.2 N.m ÷ 1614 N.m/rad = 0.0237 rad = **9.5 mm**.
- So a perfect stop is nearer 53 mm. That leaves about 12 mm, not 21 mm, for the missing torque and everything else.

The second part of the first review's sum (6.4 mm) is an upper value by its own words. So 8.5 mm is supported and 15 mm is a ceiling. Only the paired run in its test table can settle it.
Confidence: high for the missing term, low to medium for the size.

### 4. Lost sign: upheld

- `abs()` is in the code, and the text says "behind".
- `place()` puts the motor ahead of the joint by twist plus half the play (`twin.cpp:36`). The robot computer then orders joint angle × 15 without that lead. The arm must sag.
- Nominal sag: 0.005 + 16.5 ÷ 1614 = 0.0152 rad = 6.1 mm. Upheld.
- There is also a true lag. Orders arrive 0.3 ms late, worth 0.56 mm at top speed. Friction adds up to 2.6 mm at the motor on the nominal machine. Both are above the plan while lowering, so they partly cancel the sag.

That last point strengthens the bug: one unsigned number mixes two errors of opposite sign. Whether sag is the larger one on most machines is not proven without a trace.
Confidence: high for the sign, medium for "mostly sag".

### 5. Input list: upheld

The stored list has no `circuits.py`, `seeds.json`, `bench/bm.py`, `openstack/twin/__init__.py` or `predict.py`. `walk.py`, which is listed, itself imports `circuits.py`, which is not. Confidence: high.

### 6. Missing tolerance: refuted for the locked numbers

The first review left this open ("needs one print"). It can be done by hand. Near 0.75 the computer stores numbers in units of 2⁻⁵³ s.

- **Clock.** 50 µs is stored 0.354 × 2⁻⁶⁷ s too large. Times 15,040 steps, that is 0.325 units. The exact 0.752 s is 6773413839565225.984 units. The sum ends in 226.309 and rounds to …226.
- **Limit.** 0.75 is exact, and 2 ms is stored with an error under 0.001 units. The sum ends in 225.984 and rounds to …226.
- **Start.** Step 15,000 is 0.324 units above 0.75 s and rounds to exactly 0.75 s, so the board's stop time is exact too.

Both sides are the same number, so "greater or equal" is true and the message is heard at 0.752 s, on the order tick. No machine lost 2 ms.
At other moments the comparison may be one 50 µs step late. That matters only when it falls on an order tick. Adding the tolerance is still good housekeeping.
Confidence: high.

### 7. False "good": upheld, with one distinction

- `smoke` judges only the checksum, and a missing prediction counts as good. Confirmed in `run.py:53`.
- Ending with 0 when inputs changed may be deliberate: the page says the check lists changed files. The fault is that `all` then prints "all parts ran" without repeating the warning.

Confidence: high.

### 8. Bad run unmarked: upheld as a gap

- `held`, `by` and the energy account are dropped. Confirmed.
- One feared path is closed: if the motor model gives up, `play.run` raises the error again, so `make` stops and writes nothing.
- All 40 frozen runs have a grip time, so their brakes did close. The same is not recorded for the silent and planned stops.

Confidence: high for the gap, low that it hid anything.

### 9. Ignored name: upheld

`run all selection` gives an empty list at `sys.argv[3:4]`, so `confirmation` is used. That is worse than lost time: `bench/seeds.json` keeps `confirmation` for final reports and asks for each opening to be logged. Confidence: high.

## New bugs

### N1. "Hand moves" is a peak, and the text does not say so

- **Where:** `cases/scoring.py:33` takes the largest distance from the start. `predict.py:16` calls it "hand movement". The page says "hand moves".
- **Why it matters:** the gear is wound up most when the motor shaft stops. The arm then swings back.
- **Hand sum:** median machine 9.5 mm, as in bug 3. With the nominal brake (about 147 rad/s²): 0.18 × 147 ÷ 1614 × 400 = 6.6 mm.
- **Compare:** the planned-stop range is 57.8 to 71.0 mm, so half its width is 6.6 mm. Measuring the resting place can push a good joint outside.
- **Lines affected:** planned, frozen and silent distance. "Further than the planned stop" is less affected, because both peaks shrink.
- **Fix:** write "furthest point reached" and store the resting place as a second number.
- **Confidence:** high for the definition, medium for the size. The sum ignores friction and swinging, which act in opposite directions.

### N2. `replay` ends with "good" when digits differ

- **Where:** `predict.py:56-59, 64`. It prints the rows and always exits with 0. It also never checks that the locked file is unedited.
- **Partly covered:** `tests/test_joint_all.py:36` fails later if the stored replay shows a difference.
- **Fix:** exit with an error on any difference, and check the checksum first.
- **Confidence:** high.

### N3. `run` accepts unknown words in silence

- **Where:** `run.py:50-58` has no last "else". `run smoek` does nothing and exits with 0.
- **Also:** `run one` never fails, whatever its result.
- **Fix:** print the help text and exit with an error, as `predict.py:66` does.
- **Confidence:** high.

### N4. The highest voltage is not only "while lowering"

- **Where:** `predict.py:21` lets the supply refuse current from 0.1 s. `outside/supply.py:41` keeps the highest voltage of the whole run. Lowering starts at 0.55 s.
- **Why it matters:** the simulated neighbour can return up to 200 W before the arm moves. The peak may belong to the neighbour.
- **Effect:** small. The value follows the clamp level either way. But the line does not show that *this joint's* braking was handled.
- **Fix:** take the peak from 0.55 s on, with the neighbour at rest, as on a one-joint bench.
- **Confidence:** high for the window, medium that it matters.

### N5. Bench readings are taken from the simulation's truth

- **Where:** `predict.py:23` uses the true motor current. The introduction says it can be read "from the drive's own answers".
- **Why it matters:** the drive's answer includes its own current-sensing error. The range has no allowance for it. We did not look up that error: unverified.
- **Fix:** record the drive's reported current, and add a sourced sensing error.
- **Confidence:** high for the code, unknown for the size.

## Final ranking: worth fixing

1. **Bug 2**, random fault moment. One line is almost sure to fail on a good joint.
2. **Bug 1**, pass mark. With bug 2 it would reject about a third of good joints.
3. **N1**, say "furthest point reached" and add the resting place. It is cheap and avoids a false alarm.
4. **Bug 3**, slow-down torque. Decide what a real robot computer will send, then predict that.
5. **Bug 4**, signed sag, lag and lead, and how the sensor is zeroed.
6. **Bug 5**, complete the input list before the next locked file.
7. **Bug 8**, refuse to write if a run did not end held.
8. **Bugs 7, 9, N2, N3**, exit codes and unknown words. One small change covers all four.
9. **N5**, then **N4**.
10. **Bug 6**, tolerance. Housekeeping only.

## Experiment cards

**A. What does the missing torque cost?**
- Why: it decides how far "beyond a planned stop" is wrong.
- Method: machines 100 to 109, planned stop with and without the slow-down torque. Record the peak and the resting place.
- Expected by hand: peak 8 to 15 mm shorter.
- Would change our mind: under 3 mm.
- Load: light. Priority: high.

**B. Peak against resting place.**
- Why: it decides how the bench reading must be taken.
- Method: the same runs, hand position 0.3 s after the stop against the furthest point.
- Expected by hand: 7 to 10 mm apart.
- Would change our mind: under 2 mm.
- Load: light, shared with A. Priority: high.

**C. Pass mark with random fault moments.**
- Why: bugs 1 and 2 act together.
- Method: 200 new machines, each with a random moment inside the 2 ms period. Count the misses against the locked ranges.
- Expected: the silent line fails on nearly all, and two or more lines fail on about a third.
- Would change our mind: under 10 % with two or more.
- Load: heavy. Priority: medium.

## Not covered

No trace was opened. The motor solver, the maker's control loop and the watcher program were read only where a question led there. The sums for bug 3 and N1 are quasi-static: they treat the twist as following the load at once.
