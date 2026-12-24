# Attack on the second virtual joint

**The arithmetic of the [spec](virtual-joint-two.md) is sound, but its planned stop does not work as written.** With the heavier arm and the gentler slow-down, a healthy planned stop can be cut short by our own board. That stop is also the yardstick for every other result. Repair points 1 to 4 below before step 2 of the ladder.

Written 2026-12-23. Code reading and hand sums only. **Nothing was run.** Every joint number is our simulation or an estimate. "Hand" means the arm with the load at the hand (0.705 kg m2). Code paths are relative to `independent/commercial/`.

Words: **mrad** is a thousandth of a radian. **Angle rule**: the board stops the joint when motor and joint angle differ by more than 65 mrad. **Stop wire**: the drive lets go when it opens. **Branch**: the cable that feeds several drives.

## Sequences that end badly

### 1. The stop became longer, the board's timers did not

- Requirement 13 lowers the slow-down from 100 to 60 rad/s2. From 4.69 rad/s that takes 2.3 + 4.69 / 60 = **about 80 ms**.
- The board still opens the stop wire **45 ms** after the brake order, without looking (`studies/stopspec/walk.py`, `brake_to_reset_ms`; [STOPBOARD](../../topics/STOPBOARD.md), stop rule 3).
- At that moment the arm still turns at 4.69 - 60 x 0.0427 = **2.1 rad/s**. The brake must finish alone.
- With a hot 2.8 N m brake it slows at 36.6 rad/s2, not 60. That adds about 0.024 rad, or 10 mm.
- **At top speed a healthy stop becomes a fault.** The job "fast down" peaks at 1.875 / 0.3 = 6.25 rad/s. The spec leaves it in the healthy list for the hand.
  1. At 45 ms the speed is 3.69 rad/s. At 60 ms it is about 2.78, with a nominal brake (60.7 rad/s2).
  2. From 60 ms on the arm may move only 50 mrad more (`joint/outside/boards.py`, lines 127 to 129). It still needs 2.78^2 / 121.4 = **64 mrad**.
  3. The board says "joint still moves after the stop" and resets the drive.
  4. By hand it still moves 9 ms later, so the branch is cut. The healthy joints of that branch are braked too.
- **No test sees this.** T14 keeps the brake open. The spec's 78 mm is the ordered path, not the stop the robot makes.
- **Repair:** make both times follow the ordered stop, or state that the brake finishes it. Add a test with the brake closing, at 4.69 and 6.25 rad/s, that also checks "no reset, no cut".
- Confidence: high on the timers (code read), medium on the 64 mrad (no ringing).

### 2. The angle rule can fire during a healthy planned stop

The table under requirement 22 lists three lifts. It leaves out the planned stop, which twists the gear as much.

| Healthy case | Gear torque | Gear | Old rule reads | New rule, at best | Limit |
|---|---:|---|---:|---:|---:|
| Hand, planned stop, drive slows the arm | 59.6 N m | softest | 109 mrad | **77** | 65 |
| Hand, "fast down" | 61.0 | softest | 111 | **79** | 65 |
| Bar, "hard work" | about 53 | softest | 99 | **67** | 65 |
| Hand, planned stop, strongest brake (105 N m) | 102.5 | nominal steel | 99 | **67** | 65 |
| Bar, planned stop, strongest brake | 95.7 | nominal steel | 93 | 61 | 65 |

- Sums: 17.28 + 0.705 x 60 = 59.6 N m. 59.6 / 651 = 91.5 mrad, plus 17.5 play, minus at most 32.
- Strongest brake: the arm slows at 121 rad/s2, so 17.28 + 0.705 x 121 = 102.5 N m. Over 1,090 that is 94 mrad, plus 5 of play.
- "At best" is generous. The rule subtracts the torque that the **drive** reports. The brake's torque is not in that report, so in rows 4 and 5 less is subtracted.
- **The board does not ignore the rule after a planned stop.** It ignores only "off its path" and "too fast" (`boards.py`, line 120). The angle rule brakes **and resets at once** (`studies/watcher/watcher.c`, `WT_NOW`).
- **Bad ending:** planned stop, twist, reset before the brake grips, and the hand falls freely. Later in the stop, the reset can still lead to a branch cut.
- **Repair:** add these rows to T21. Say what the rule does once a brake is ordered.
- Confidence: high on the code and the sums at rest. Medium on whether the twist builds up in time; only a run can tell.

### 3. The kit's shaft is allowed, but the rule is built for steel

- Requirement 14 keeps the kit's shaft (640 N m/rad), and an open question may put it on the bench first.
- Requirement 22 always divides by 1,090.
- Softest kit gear: 807 in series with a shaft of 1,060 gives 458 N m/rad. An ordinary lift with the hand (41.2 N m) then reads 90 + 17.5 - 32 = **75 mrad**. That is a false stop.
- **Repair:** the stiffness must be a stored setting for each gear, measured first. Add it to the board's checksum.
- Confidence: high on the sum, low on the real stiffness, which nobody has measured.

### 4. "Opening takes 70 ms" gives a false stop at 70 ms

- Requirement 25 tells the board 70 ms, and its check asks only for "no false stop 64 ms after release".
- The brake model feeds 24 V for **140 ms** (`joint/outside/brake.py`, `OVER_S`). By hand the coil current passes the 1.45 A limit at 64 ms and falls below it again only after **about 196 ms**.
- So a board that starts judging at 70 ms sees 1.54 A and closes the brake. The written check passes anyway.
- The design already has the right number: 600 ms ([STOPBOARD](../../topics/STOPBOARD.md), `brake_settle`).
- **Repair:** write 600 ms, and check the whole first second.
- **Second clash:** opening at 0.2 s plus 0.6 s is 0.8 s, but the jobs move at 0.55 s (`joint/cases/work.py`, `T0`). STOPBOARD forbids motion in those 0.6 s. By hand the coil is nearly settled by then, so the effect is small, but the state table and the jobs disagree.
- Confidence: high. The coil's inductance is itself an estimate.

### 5. A state that nobody has to leave: "held by the brake, motor still on"

- Requirement 8 counts this outcome. No requirement makes the board end it.
- **Example:** the joint holds still, the output stage is deaf, and the program freezes. The brake closes and the reset does nothing.
- The cut needs motion, returning pulses, a wrong reset voltage or a large current. A still joint with a small current gives none of them (`walk.py`, last rules; `watcher.c`, last rules).
- The drive then pushes against a closed brake without end, and the state table has no row for it.
- [FIXLIST](../code-joint/FIXLIST.md) card 3 expects the same: "motor stays on, board silent".
- **Repair:** add the row, and a decision: cut the branch, or report it and forbid a restart. Neither is free, because a cut also stops the neighbours.
- Confidence: medium. Code reading only, and it needs two faults together.

## Requirements that contradict each other

| Clash | Why it matters | Smallest repair |
|---|---|---|
| "Each step changes one kind of thing", but step 2 changes the arm **and** the planned stop | "Differences are the arm" is not true | Split step 2, or play the old arm once at 60 rad/s2 |
| New arm and gear come in steps 2 to 4, the matching angle rule only in step 5 | The old rule reads up to 111 mrad on healthy work. False stops would be booked as gear effects | Play steps 2 to 4 with that limit wide open **and** as built. Report both |
| "No brake opens before the motion rules are awake", but the 97 old faults keep 0.03 s | The main table breaks requirement 25 | Say that it holds for the second list only |
| Unnoticed runs are watched to 3 s, but there are no end stops | T12's drift of 169 mm in 0.45 s is 1.1 m at 3 s, or 2.8 rad | Stop the clock at a stated angle |
| 60 rad/s2 "has no margin in the worst corner", yet it is the value for all machines | The yardstick can hit the current limit | Settle the 50 rad/s2 question **before** step 2 |

## Checks that do not check

| Requirement | Its test | Problem |
|---|---|---|
| 15, 16: brake 19.4 to 31.85 ms, loss when hot | T17 | T17 uses one brake, 60 N m at 28 ms. It passes if the new ranges are missing. Test the lowest and highest draw, and one brake each at 59, 61, 81 and 101 C |
| 17, 18: torque per ampere, added drag | T18 | One nominal machine, anywhere from 11.4 to 15.6 A. It passes without either draw |
| 22: angle rule | T21 | Accepts 8 mrad of error where the claimed margin is 9 |
| 25: brake opening | "64 ms after release" | See point 4 |
| 28: pass mark | T24 | If the true share is exactly 5 %, more than 10 of 200 turn up in roughly 4 of 10 tries. Choose the count on one set, then test it on another |
| 28: pass mark | none | Nothing asks whether a **wrong** model would be caught. Wider draws make every model pass. Plant one, for example 30 % too little friction |
| 7: "motor off for good" | T10 | Known only up to the end of the run. Call it "off until the end of the run" |

## Numbers against their sources

**These hold.** I repeated them by hand: both arm inertias, the joint stiffness of 1,090 and 651, T1, T14, T17 (load at the hand), the 195 mm with a hot brake, the 60 A corner, N4's 149 and 223 mm, the stretch formulas of requirement 21, 6,058 s of computer time, and 59 machines for 5 %.

**These need a correction.**

- **"33.9 to 56.0 drawn" for a planned stop.** In the model the processor times a planned stop with a fixed 45 ms. The drawn value moves only the timer chips, which act for the stop button or a dead processor (`boards.py`, lines 82 to 88).
- **45 ms as the slow brake case.** The [brake count](../brakes/SECOND.md) gives 34 ms from the maker's table and **49 ms** from his text. So 45 does not cover the slower reading. Use 49, or say why not.
- **0.36 A of sensor noise.** It is an option in the drive maker's simulator, off by default ([guess check 1](../guesses/SECOND-1.md), row 6). The spec does not say so. Label it "vendor claim, not measured on our drive".

I did not check every row of the second fault list against its review.

## Cost and gaps

- **The size of the main run is not stated.** Two new arms and two gears make four machines. The main list alone takes 862 s each, so about 1 hour for all four, and four full reruns about 7 hours. The spec budgets one. **Name one arm and one gear for the full list** and give the others only the anchor set.
- **The flange can break in a run marked "stopped".** The spec quotes a safe limit of 120 N m and peaks of 95 to 160. Requirement 11 stores the torque but sets no mark. Flag every run above 120 N m.
- **The unchanged 65 mrad limit was tuned on the old gear.** Tune it on development machines before any fresh confirmation machine is opened. This is cheaper than using up fresh machines on a rule that fails.
- **Nearly every fault stop of a loaded joint also stops its branch.** VIRTUALJOINT lists this as open. The state table shows the cut but not that healthy neighbours are braked with it.

## Experiment cards

**Card 1: does a healthy planned stop survive its own board?**

- **Question:** does the board reset the drive or cut the branch during a healthy planned stop?
- **Why it matters:** this stop is the yardstick for all other distances.
- **Method:** load at the hand, 60 rad/s2, brake closing as built. Jobs "lower" and "fast down". Nominal gear, then softest gear, then strongest brake. Old and new angle rule.
- **Expected by hand:** "lower" on the nominal machine passes. "Fast down" is reset at about 85 ms and cut at about 94 ms. The softest gear trips the angle rule.
- **Would change our minds:** no reset and no cut in any of the runs. Then points 1 and 2 are only wording.
- **Load:** light, about 12 runs. **Priority:** first after repair F3 (the slow-down torque).

**Card 2: does the angle limit fit the new gear?**

- **Question:** how large is the biggest healthy difference between motor and joint angle?
- **Why it matters:** by hand, four healthy cases exceed 65 mrad even with the new rule.
- **Method:** `joint/outside/tune.py` on 20 development machines with the new arm and gear, limits wide open, all healthy jobs and planned stops.
- **Expected by hand:** up to about 80 mrad after subtraction.
- **Would change our minds:** under 55 mrad everywhere. Then 65 may stay.
- **Load:** light. **Priority:** before step 5.

## Limits of this page

- One reader, no runs. Twist is worked out for steady torque; ringing can make it larger or smaller.
- Other sessions edit the code. Check the line numbers again before use.
