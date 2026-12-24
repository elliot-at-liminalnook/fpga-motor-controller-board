# Attack on the code review of `studies/guardpack`

Desk check, 2026-12-23. Nothing was run. I read the code, did the sums by hand, and searched the saved result rows.
Every project number here is simulation or an estimate. The review under attack is [guardpack.md](guardpack.md). The page it judges is [GUARDPACK.md](../../topics/GUARDPACK.md).

## Verdict

**All seven reported bugs are real in the code. One piece of evidence for bug 1 is wrong, and bug 1 matters more than the first reader said.**

- **Bug 1 changes published numbers.** At rest, a 90° slip was stopped only after 16 to 49 ms, with the hand 28 to 37 mm off. A working jump check would act in about 0.5 ms.
- **The elbow rows do not support bug 1.** The maker's own rule stopped those runs after 0.11 to 0.19 ms. Our check needs 0.5 ms, so it never had its turn.
- **Bug 3's cause is confirmed.** The saved rows contain a natural experiment that the first reader did not use.
- **The proposed cure for bug 2 cannot be counted fairly yet.** A shortcut in the false-stop counter would use up about three quarters of its room (new bug A).
- **The false-stop count covers less than "all checks".** It leaves out the maker's own error rules and any fault of the motor's angle sensor (new bug B).

The advice to buy drives and add a card, a fault wire and a brake does not change.

Terms: a **slip** is the angle sensor jumping to a wrong value and staying wrong. **Electrical degrees** are shaft degrees times the number of magnet pairs, 20 on the M8325s. The **jump check** looks for such a step. The **winding check** compares applied voltage with what the motor should need. The **room** is how far a reading may be off before a check objects. **Dry** runs are those where checks should only take notes.

Paths are under `independent/commercial/studies/`. Rows are in `independent/commercial/build/guardpack/`.

## The seven reported bugs

### 1. Jump limit wider than any slip: UPHELD, evidence corrected

- **Sum redone.** `sim.py:59` gives 2.5 x 12 x 15 = 450 rad/s. The tenth miss needs a gap above 10 x 450 x 50 us + 0.02 = 0.245 rad. Half an electrical turn is 3.14 / 20 = 0.157 rad. The room passes that at step 7.
- **Movement does not rescue it.** At 6.1 rad/s at the joint the rotor adds 91.5 x 0.0005 = 0.046 rad. The total, 0.203 rad, is still below 0.245.
- **It holds for Revision E too.** Its adapter switches at 60 kHz but runs control every six half-periods (`adapters/reve/reve_adapter.c:46`). That is also 50 us.
- **"0 of 2,300" is true but flattering.** Half of those rows are acting runs with no jump note. There the jump check was never the first drive check to act. Most of the 2,300 have no slip at all. The fair number is moteus, dry, 90° and 180° slips: 0 of 60. The maker's own rule came after 12 ms or more in all 60, so our check had time.
- **The elbow row is refuted as evidence.** All 12 elbow runs were cut off by the maker's speed-error rule at 0.11 to 0.19 ms. This is bug 5 at work, not bug 1.
- **The elbow is blind only when nearly still.** Its limit is 0.151 rad and the slip is 0.150. Turning with the slip faster than about 3 rad/s at the motor closes that gap. One Revision E elbow run, lowering, did stop on the jump check.
- **What the first reader understated:** acting runs, holding, heavy joint, moteus:

| Slip | Stopped after, ms | Hand off its path, mm | With a working jump check, by hand |
|---|---:|---:|---:|
| 90° | 16 to 49 | 28 to 37 | about 0.5 ms |
| 180° | 7.7 to 14 | 15 to 18 | about 0.5 ms |

- **Confidence:** high. Code, sums and rows agree.

### 2. The code does not do what its comment says: UPHELD, with two limits

- **Code and comment differ.** `drivecheck.c:10` says the angle is carried on at the last good speed. Line 11 compares with `s->good` and adds no movement.
- **The size of the gain is plausible.** Movement 0.5 x 18,360 x 0.0005² = 0.0023 rad. Speed lag 18,360 x 0.0008 x 0.0005 = 0.0073 rad. One step of the simulated sensor is 0.0004 rad. The sum is about 0.010 rad, against a 46° slip of 0.040.
- **Limit 1: the sensor is ideal.** The model uses 0.0001 rad of noise. A real sensor on a real motor was not measured, so a room of 0.02 to 0.025 rad is a guess.
- **Limit 2: the false speed is not general.** On the arm the first step's room is 0.029 rad (shoulder) and 0.033 rad (elbow). A 46° slip is 0.040 and 0.038 rad there. It is refused at first, so it makes no false speed. On the heavy joint it is also refused if the rotor already turns with the slip at more than about 50 rad/s.
- **Confidence:** high on the mismatch, medium on the gain.

### 3. Old limit's catches at rest come from a false speed: UPHELD, cause now strong

- **The hand sum is only just enough.** The false voltage starts at 50.3 x 20 x 0.00277 = 2.8 V and fades with a 0.8 ms time constant. After the 150 Hz filter it peaks at 0.88 V near 0.9 ms. It stays above the 0.54 V room from about 0.3 to 2.15 ms. The check needs 2.0 ms in a row, so this alone falls slightly short. Dead-time error or the drive's own reaction must add a little.
- **The rows settle it.** If the winding mismatch were the cause, larger slips would be seen sooner. They are seen later:

| Slip while holding, heavy joint, moteus | Accepted at the first step? | Old limit's note, ms |
|---|---|---:|
| 23° | yes, half the false speed | 1 of 6, at 2.2 |
| 46° | yes | 5 of 6, at 2.0 to 2.2 |
| 90° | no, no false speed | 6 of 6, at 5.9 to 9.6 |
| 180° | no, no false speed | 6 of 6, at 3.7 to 5.4 |

- **The arm agrees.** Its joints refuse a 46° slip at first. The old limit noted 0 of 6 of them while holding.
- **"6 of 6 are holding runs" is right.** All 24 healthy moving runs carry an old-limit alarm. The page does not say that only holding runs remain.
- **Confidence:** high.

### 4. Frozen-drive distance: UPHELD on the worst moment, softened on "hidden"

- **The page does define its measure.** Its Terms say the heavy joint's distance is counted past the end of the path. So the 53 mm is not misreported.
- **It still misleads.** The same run went 116 mm further than a planned pause. That number is stored (`extra_mm`) and not shown.
- **The worst moment was not tried.** I redid the sum with 22.5 ms until the brake grips, 45 rad/s² of falling, and the first reader's 79 rad/s² of slowing:

| Freeze at, s | Speed, rad/s | Path left, mm | Past the end, 20 ms brake, mm | Past the end, 32 ms brake, mm |
|---:|---:|---:|---:|---:|
| 0.366 | 6.1 | 160 | 27 | 83 |
| 0.39 | 5.4 | 105 | 52 | 103 |
| 0.40 | 4.9 | 84 | 55 | 101 |
| 0.42 | 3.8 | 49 | 49 | not worked out |

- **Read the differences, not the levels.** The sum gives 27 mm where six machines gave 15 to 53. The worst moment adds about 25 mm at 20 ms and about 20 mm at 32 ms.
- **So the published range should rise.** 53 mm becomes roughly 75 to 80, and 106 mm roughly 125. These are estimates. [RECOMMENDATION.md](../../RECOMMENDATION.md) quotes 71 to 106 mm.
- **Confidence:** high that the peak is later than tested, medium on the size.

### 5. Dry runs are not dry after the drive's own fault: UPHELD, wider than reported

- **Code.** The `own_shorts` line in `joint.hpp` sets `dcfault` in dry runs too. The next line shorts the windings for 60 ms. All notes in the drive need `!dcfault`, so they stop.
- **Reach.** On the heavy joint, 47 of 460 dry Revision E runs hit their own fault: all 20 slips of 180°, all 20 flips of 180°, 6 slips of 90° and one open wire. On the arm it blanks all 12 elbow slips of 180°.
- **It misled the first reader.** The elbow "0 of 12" in bug 1 is such a blank, read as a miss.
- **Confidence:** high on the behaviour. I found no further wrong row on the page.

### 6. Lift and sideways moves share one moment: UPHELD, small

- `study.py:21` and `again.py:57` seed with the length of the motion's name. "lift" and "move" have four letters and share the time 0.34 s.
- The two motions carry different loads, so the runs are not copies. Only the random moment is shared.
- **Confidence:** high.

### 7. The false-stop count uses other settings: UPHELD, effect unclear

- `duty.cpp` has `jump_khz` 15 and caps the order's age at 0.02 s. `sim.py` has 20 kHz and 0.05 s.
- The card's `silent_n` looks different at first, 3 against 12. It is not: `duty.cpp:69` sets 12 for the arrangement used.
- **Confidence:** high on the mismatch, low on its effect.

## New bugs

### A. A shortcut in the counter feeds the jump check a false speed

- **Where:** `guardpack/snap/duty.cpp`, the `plain` test before `dc_judge`.
- **What it does:** when the rotor moves less than 0.02 rad in a millisecond, the check is called once for that whole millisecond. The check still believes 1/15 ms has passed.
- **Sum:** at 1 rad/s at the joint the rotor moves 0.015 rad per call. The check reads 0.015 x 15,000 = 225 rad/s. The truth is 15.
- **Today it is harmless.** The present jump test never uses that speed.
- **With the cure for bug 2 it is not.** When the shortcut ends, near 1.3 rad/s, the check believes about 300 rad/s instead of 20. One step later its prediction is 280 / 15,000 = 0.019 rad off. That uses three quarters of a 0.025 rad room, on a healthy joint.
- **What it should do:** always take the small steps, or hand the check the true time step.
- **What could follow:** one refused reading freezes the wrong speed, and the error then grows by 0.019 rad each step until the check fires. With sensor noise added, the recount could show false stops that no real drive has.
- **Confidence:** high on the shortcut, medium on the effect. Fix it before the recount.

### B. "All checks together" leaves out the maker's rules and the motor's own sensor

- **Where:** `guardpack/snap/duty.cpp` and `counting.py`.
- **What is missing:** the count holds our four checks and the card. It has no form of `servo.fault_velocity_error` or `servo.fault_position_error`, which the fault runs switch on.
- **Also missing:** the jump check gets the exact rotor angle, with no noise and no bad readings. The planted bad readings go only to the card's sensor.
- **Why it matters:** GUARDPACK.md itself says one reading 0.82 rad wrong stops moteus. [FALSESTOP.md](../../topics/FALSESTOP.md) says the rate of such stops "is not 0". The count cannot show any.
- **What it should do:** the page should say "our checks and the card", or the count should add a rate of bad motor readings.
- **Confidence:** high that they are absent. The size is unknown, because nobody has measured the bad-reading rate here.

### C. Random moves reuse the random numbers that made the machine

- **Where:** `again.py:35` seeds with `[stream, i, 5]`. `sim.py:33` seeds with `[stream, i, len(kind)]`, and "heavy" has five letters.
- **What it does:** both start the same number stream. The first random move's start angle comes from the same draw as the machine's mass error.
- **Results affected:** the random moves in the speed table and in the healthy margins that set each drive's own limits. Direction unknown, probably small.
- **Confidence:** high on the shared seed, low that a number moves.

### D. The speed table cannot tell a catch from an early stop

- **Where:** `again.py:69`. `speed` stores "stopped" for any stop at all. `score`, just above it, separates stops before the fault.
- **Why it probably does no harm:** 0 of 1,044 healthy margin runs stopped, on other machines but the same kinds of motion.
- **What it should do:** store the time, as `score` does.
- **Confidence:** high on the code, low that a count is wrong.

### E. The tests accept bug 1 as correct behaviour

- **Where:** `independent/commercial/tests/test_guardpack.py`. Its jump test (line 86) uses readings 1.5 rad wrong, about ten times the largest slip. Line 70 demands that a 46° slip at rest is missed.
- **Why it matters:** the first test proves the check works at a size no slip can have. The second will fail as soon as the check is repaired, and must then be turned round.
- **Confidence:** high.

### Tried and dropped

- **To-and-fro faults last equally long on both drives.** I suspected 50 readings meant different times. Both read every 50 us, so both get 2.5 ms.
- **Resistance and magnet faults do reach the motor model.** The plant recomputes both every half-period (`bench/plant.hpp:274-279`).
- **The 46° winding limit is right.** (1.5 + 0.10) / 0.00277 / 0.679 / 300 = 2.8 rad/s.

## Ranked list of bugs worth fixing

| Rank | Bug | Why here | Work |
|---:|---|---|---|
| 1 | 1 and 2 together: jump check blind to slips | Real firmware logic. Leaves 28 to 37 mm of hand travel at rest that need not happen | Small code change, then new fault runs |
| 2 | E: tests that accept the blind check | One must be reversed with the repair, and a slip-sized test would have caught bug 1 | Light |
| 3 | A: counter's shortcut | Fix before the repaired check is counted | Small, then a heavy recount |
| 4 | 4: worst freeze moment | A quoted safety distance is probably 20 to 25 mm low | Light runs, page edit |
| 5 | B: count leaves out the maker's rules | The page claims more than was counted | Page edit now, model later |
| 6 | 5: dry runs not dry | Blanks read as misses. It has already misled a reader | Small |
| 7 | 3: table does not say "holding only" | The reading is wrong, the counts are right | Page edit |
| 8 | 7: different rates and time-outs | Fix during the recount for rank 3 | Small |
| 9 | 6, C, D: seeds and a missing time | Little effect expected | Small |

## Experiment card

- **Question:** does a jump check with prediction catch 46° slips at rest without stopping healthy joints?
- **Why it matters:** it decides whether the page's main weakness is physics or a limit we set.
- **Method:** add good speed x elapsed time to the comparison, with a room of 0.025 rad. Remove the counter's shortcut. Plant slips of 23°, 46°, 90° and 180° while holding. Then recount healthy hours with sensor noise of 0.0001, 0.0005 and 0.002 rad.
- **Expected by hand:** 46° and larger caught in 0.5 ms. 23° (0.020 rad) missed. No healthy stops at 0.0001 rad of noise.
- **Would change our minds:** any healthy stop at 0.0005 rad of noise, or a 46° slip still missed.
- **Load:** light for the slips, heavy for the recount.
- **Priority:** high.

## What this check does not cover

- No code was run, so every "would" above is a hand estimate.
- I did not re-derive the winding rates in `falsestop/rates.py` or the energy checks in `arm.cpp`.
- I did not check the first reader's "Right, and checked" list in full. I redid the 46° limit, the resistance limit (6.1 times), the fault-wire sum and the per-branch rate. All four hold.
