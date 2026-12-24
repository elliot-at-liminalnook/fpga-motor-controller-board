# Attack on the holdarm code review

Written 2026-12-23 by a second desk reviewer. Reading, `grep` in stored result rows, and hand sums only. No code was run. Every number is simulation or estimate, not measurement.

The page attacked is [holdarm.md](holdarm.md). Read: `hold.py`, `study.py`, `parts.py`, `compare.py`, `report.py`, `tests/test_holdarm.py`, `joint/load.py`, `joint/host.py`, `joint/outside/boards.py`, `joint/outside/brake.py`, and the page topics/HOLDARM.md. Paths are relative to `independent/commercial/`.

## Verdict

**None of the eight bugs is refuted. Two need correcting.**

- **Bug 2 is bigger than reported.** The same false message stands in 15 stored runs, not 1. In 5 of them the coupling is broken, and the board still says "the drive keeps it".
- **Bug 1 is real, but its corrected numbers are a choice.** By the page's own definition of "fell", the correction goes the other way.

**The main advice still stands:** a second gear with its own brake, both brakes closed at the order. Its 9 bad runs of 180 do not change under any reading. The third advice row, "then the handover", is weaker than the page says.

**We found five more bugs.** One flatters every holder in the comparison table. One is not active today.

**Words.** *Handover:* the drive's torque is lowered slowly to see whether the brake carries the arm. *Beyond:* how much further the hand went than in a healthy stop. *Ringing:* the arm swinging on the spring of its gear.

## The eight reported bugs

| # | Bug | Verdict | Confidence |
|---|---|---|---|
| 1 | Dropped hanging arm counts as "held" | **Upheld** as an inconsistency. The corrected counts are **one of two** possible answers | high |
| 2 | False alarm of the test version not reported | **Upheld, and larger** | high |
| 3 | Small model: arms in the air count as "held" | **Upheld**. One supporting sentence is wrong | high |
| 4 | Dead brake can pass at small loads | **Upheld** by our own sum | medium |
| 5 | "Peak on the holder" is not the peak | **Upheld** | high |
| 6 | Fall back to the starting height scores 0 mm | **Upheld** as a rule. No effect shown | high for the rule |
| 7 | Slip friction has the wrong sign while the arm rises | **Upheld**, small | high for the sign |
| 8 | Yardstick runs do not notice changes in `hold.py` | **Upheld**. The gap is wider, see N5 | high |

### Bug 1: upheld, but the correction can go either way

**The rows are as reported.** Same machine, same dead brake, same end position, two labels (`results/hold-confirmation.jsonl`):

| Machine | Old board: beyond, movement in the last 0.1 s | Handover only |
|---|---|---|
| 1009 | 48.6 mm, 0.1 mm, held | 48.6 mm, 1.4 mm, falls |
| 1014 | 84.1 mm, 5.2 mm, held | 84.0 mm, 2.5 mm, falls |

**What the first reader missed.** The page defines "fell" as more than 100 mm beyond a healthy stop, or not at rest at the end. These arms stay under 100 mm. With the same settling time, both would be "held" by that definition.

**Machine 1009 really stands still.**
- It stops at -1.4 - 0.0486 / 0.4 = -1.522 rad.
- The load there is 17.28 x cos(1.522) = 0.85 N.m.
- The fixed gear friction in cold grease is 0.609 x 1.6 = 0.97 N.m, before this machine's own spread.
- So friction holds it, 20 mm above the lowest point. The page's words "swung to the bottom" are not exact for this machine.

**Two consistent corrections:**

| Rule | Brake does not grip, old board | Same, handover only | Headline, old board | Headline, software alone |
|---|---:|---:|---:|---:|
| Now, mixed | 18 of 20 | 5 of 20 | 132 of 180 | 98 of 180 |
| First reader: no brake and no drive means "fell" | 20 | 5 | 138 | 102 |
| The page's definition, watched long enough | 18 | 3 | 132 | 96 |

We checked the first reader's sums. 132 + 3 cells x 2 = 138, and 98 + 2 cells x 2 = 102. Both are right under that rule.

**Our advice:** use neither. Give these arms a third label, "not held, came to rest by itself", and print the distance. The danger to a person is the distance. The fault of the design is that nothing holds.

**The proposed test needs a change.** "Falls for any friction and any watching time" contradicts the page's definition. Test instead that the label does not depend on the watching time.

### Bug 2: upheld, and it is a fault of the rule, not one unlucky run

**Cause confirmed.** `hold.py:78` acts 180 ms after the ramp starts, and the ramp starts 180 ms after the brake closes. So this rule always speaks 360 to 361 ms after the order. Real sinking is caught earlier, by line 71. In the runs where both brakes are dead it came 285 to 319 ms after the order.

**We searched all runs of "both brakes, then the handover" for that time:**

| File | Runs with the message at 360 to 361 ms | What was true |
|---|---:|---|
| `stops-confirmation` | 1 (machine 1017) | Nothing broken |
| `hold-confirmation`, second holder does not close | 4 (1000, 1013, 1016, 1017) | The motor's brake was good |
| `hold-confirmation`, permission stuck | 2 (1000, 1017) | Both brakes were good |
| `during-confirmation`, coupling broken | 5 (1003, 1006, 1008, 1016, 1017) | The second brake held the arm. The drive was cut off from it |
| `during-confirmation`, gear slips | 2 (1017, 1019) | The second brake held the arm |
| `during-confirmation`, brake lets go | 1 (1008) | The second brake held the arm |

**Why it happens.** The ramp starts when the **motor** is still (`hold.py:62-64`). Nobody asks whether the **arm** is still. A ringing arm then breaks the "quiet" rule of 2.4 mm in 25 ms. "Handover only" does not use that rule (`h['tried'] == 0`), so it never shows this alarm.

**The message contradicts its own evidence.** Hand sum for a level arm at that moment:
1. The torque limit has been under 1.73 N.m for about 90 ms.
2. If nothing held the arm, the net torque would be at least 17.28 - 1.73 - 2.67 (gear friction) = 12.9 N.m.
3. Travel = 0.5 x 12.9 / 0.316 x 0.09^2 = 0.165 rad, or 66 mm.
4. Line 71 allows 0.070 rad, or 28 mm, and it had not spoken.

So for a heavy load, the brakes had already passed the test.

**The dangerous case is the broken coupling.** The board says "the arm sinks, the drive keeps it". The drive cannot keep it. Somebody who believes this and opens the second brake drops the arm. In one of the five runs (1016) the board cut the supply 120 ms later. In the other four the drive stayed on.

**One argument of the first reader does not hold.** "0.0 mm beyond, so the arm had not sunk" is not proof. The hand had moved 74 mm upwards in that stop, so a sink of 28 mm would also score 0. That is their own bug 6. The time of the message is the proof.

**What it should do:** wait until the arm is quiet before the ramp starts. If the arm still rings at the end, say "the arm does not come to rest". Never say who holds the arm unless the board knows it.

### Bug 3: upheld, confidence raised to high

`still` is true when the arm found no **new** lowest point in the last 0.1 s. "Nothing after the gears" shows how weak that is: `compare.json` says 300 of 300 arms "rest", and 0 of 300 stay within 100 mm.

**No other route explains the 28 and 9 arms.**
- An arm starting level or falling is far below 100 mm after 0.6 s.
- An arm of the job "hold hanging" with the counterweight is still moving: 63 mm at 0.5 s and 83 mm at 0.6 s. So it fails the 1 mm rule.
- Only arms still above their start are left. Both cells should be 0.

**Correction.** "Only 'fast up' reaches that" is wrong. The spring takes 80 % +-10 %, so 12 to 28 % of the load remains. At 12 % the arm slows by 17.28 x 0.12 / 0.18 = 11.5 rad/s2. Then 3.5 rad/s upwards is enough to stay in the air for 0.6 s. The job "raise" (4.7 rad/s) reaches that too, and "hard work" moves as fast as "fast up".

### Bug 4: upheld

- We get the same limit: 3.34 N.m. With the second gear's friction it is 4.5 N.m.
- We get the same travel: 40 x 0.040^3 / (6 x 0.308) = 0.0014 rad, against a limit of 0.004.
- We also tried a drive that carries 1.08 N.m less than the load before the ramp, because friction holds the rest. The travel is then about 0.0020 rad. The brake still passes.
- No job stands at such an angle, so no published number moves. A robot arm will.

### Bug 5: upheld

- `compare.py:57` takes the 95 % point. The table calls it the peak.
- In the full joint, the largest value in the stored rows is 89 N.m. The hand limit is 105 N.m.
- The label misleads most for the end stops. Their "100" is just the damper's constant. It cannot show whether a few arms hit the end of the stroke.

### Bugs 6, 7 and 8

- **6:** the code does what is reported. We found no hidden fall either. The rows do not store enough to exclude one.
- **7:** we repeat the sums: 52 and 140 rad/s2, and 29 and 11 ms. Falling arms have the right sign, so the effect stays small.
- **8:** `study.py:52` uses only `sha()`. Confirmed.

## New bugs

### N1. The small model's yardstick is too kind to falling arms

- **Where:** `compare.py:45`, `rest = min(q0, q0 + v0 * .05)`.
- **What it does:** an arm moving down gets 50 ms of its own speed for free, as the way a healthy stop would need.
- **Hand check:** the robot computer slows at 100 rad/s2 and hears of the stop 2 ms late (`joint/host.py`). The planned way is v^2 / 200 + 0.002 v.

| Speed down | Free way in the small model | Planned way | Difference |
|---:|---:|---:|---:|
| 3.18 rad/s | 64 mm | 23 mm | 41 mm |
| 4.69 rad/s | 94 mm | 48 mm | 46 mm |
| 6.25 rad/s | 125 mm | 83 mm | 42 mm |

- **What softens it:** a real stop also rings, by up to about 20 mm. Machine 1005 (3.18 rad/s down) moved 36 mm in its healthy stop with the handover, not 23.
- **So the gift is about 20 to 30 mm**, and only for arms that move down fast when the coupling breaks.
- **Published numbers:** "hand drops" and "held within 100 mm" in the comparison table, for every holder. The direction is known: all look slightly too good. The size needs a new run.
- **Confidence:** high for the rule, medium for the size.

### N2. An arm that sank 71 mm unseen is missing from the table

- **Where:** `report.py`, `label()` and `far()`.
- **Row:** machine 1002, "gear slips, joint angle sensor frozen", second gear, both brakes at once. The hand went 71 mm beyond a healthy stop. No message, drive still on.
- **What happens:** the label changes from "held" to "missed". "Missed" is not counted as fallen, and its distance is not in the "held" columns. The table says "9 of 20 fell, worst held 64 mm" and is silent about this arm.
- **What it should do:** add "and 1 sank 71 mm unnoticed".
- **Confidence:** high.

### N3. With a spring or counterweight the brake test uses the wrong load (not active today)

- **Where:** `hold.py:88` and `SET['load_nm']`. The board always believes in 17.28 N.m. `Rig` takes 80 % off the real load and does not tell the board.
- **Hand example, level arm, spring, dead brake:**
  1. The real load is 3.46 N.m. The board compares 17.28 with its limit of 6.0 and calls it a real test.
  2. Gear friction is 0.609 + 0.119 x 3.46 = 1.02 N.m. The arm starts to sink 29 ms into the ramp.
  3. The limit is under 1.73 N.m at 50 ms, and the drive lets go at 60 ms.
  4. Travel = 34.6 x 0.031^3 / (6 x 0.308) = 0.0006 rad. The limit is 0.004.
  5. The board says "the arm stays". The brake is dead.
- **Effect:** none on the page. No confirmation row uses these holders in the full joint. It matters as soon as somebody combines a spring with the handover.
- **Confidence:** high that the load is wrong, medium for the sum.

### N4. "It also saves the arm when both brakes are dead" is too strong

- **Where:** the third advice row of topics/HOLDARM.md.
- **Rows:** 2 of 20 fell and 1 more was let go and came to rest by itself. In 17 of 20 the **drive** holds the arm, and only while it has power.
- **What it should say:** "in 17 of 20 simulated machines the drive went on holding the arm".
- **Confidence:** high.

### N5. No stamp covers the scoring program

- **Where:** `study.py:38`. `mine()` covers `hold.py` and `parts.py`. The rules for "held" and "falls" are in `study.py`, which no stamp covers.
- **Why it matters now:** `study.py` was last changed at 16:59. The rows for holding, stops, during and work were written between 16:44 and 16:51. The test for old rows cannot notice this. We cannot tell what changed, because the folder is not in Git.
- **What it should do:** put `study.py` in the stamp, and both stamps in the yardstick's file name (bug 8).
- **Confidence:** high for the gap. We found no sign of a wrong row.

## Checked, and no bug found

- **Energy account** in `hold.py:147-148`: same distance and same signs as `load.py`.
- **"Gear slips" on machines 1009 and 1014:** those arms moved 0.0 mm. "Not fallen" is right.
- **The 9 of 20** for a slipping gear with a frozen sensor: we counted the rows. It is 9.
- **A program that freezes and is "off after 0 ms":** this comes from the drive's own watchdog in the model. The page's times depend on that added part.
- **Exact limits for 1 of 20:** 0.1 to 25 %. Correct.

## Final list, worst first

| Rank | Fix | From | Work |
|---|---|---|---|
| 1 | The "arm sinks, the drive keeps it" message at 360 ms: wait for a quiet arm, and correct the text. Report 19 of 20 | 2 | Rule and new scoring. The text and the count can change today |
| 2 | One label that does not depend on the watching time, with a third class for arms that nothing holds | 1 | New scoring |
| 3 | Small model: arms in the air, and the 50 ms yardstick | 3, N1 | One light run |
| 4 | Brake test: ask how far a dead brake would have let the motor turn, with the real load | 4, N3 | Rule and tests |
| 5 | Page words: "peak", "saves the arm", the 71 mm arm | 5, N2, N4 | Text only |
| 6 | Stamps for `study.py` and the yardstick | 8, N5 | Two lines |
| 7 | Largest fall after the highest point | 6 | One more stored number |
| 8 | Sign of the slip friction | 7 | One line, with the run of rank 3 |

## Experiment cards

**Card 1. Does a quiet arm end the false alarm?**
- *Why:* the third advice row depends on it.
- *Method:* start the ramp only when the arm moved less than 0.006 rad in 25 ms. Replay the 15 runs above, then score 20 new machines.
- *Expected:* no message at 360 ms in the 7 runs where the motor's brake and the coupling were good. With a broken coupling, no text that says the drive holds.
- *Would change our minds:* an arm that really sinks more than 28 mm in one of the 15.
- *Load:* light for the replay, heavy for the scoring. *Priority:* high.

**Card 2. How kind is the 50 ms yardstick?**
- *Why:* it touches every line of the comparison table.
- *Method:* replace it with v^2 / 200 + 0.002 v, plus 0.05 rad for ringing. Run the small model again with `still` also asking for an arm that does not move.
- *Expected:* spring and counterweight 0 of 300. The second gear a few below 279 of 300. The order of the holders stays.
- *Would change our minds:* a different order.
- *Load:* light. *Priority:* medium.

**Card 3. Can a dead brake pass at a small load?**
- *Why:* a robot arm will stop at angles that no job here uses.
- *Method:* a dead brake at 77, 70 and 63 degrees below level, and level with a spring that takes 80 %.
- *Expected:* "the arm stays" at 77 degrees and with the spring.
- *Would change our minds:* the board finds the dead brake in all four.
- *Load:* light. *Priority:* medium.
