# Desk review: the joint sensors and the limit tuning

Written 2026-12-23. Read completely: `independent/commercial/joint/outside/sensors.py` and `tune.py`. Read in part: their callers.
**No code was run.** All numbers are hand arithmetic or are copied from saved results of our simulation. Nothing was measured on hardware.

## Verdict

**Units, signs, gear side and step order are right in both files. The model is too kind in two places, and both flatter published results.**

1. The joint sensor and the stop board tick in perfect step. Real chips have their own clocks. One repeated reading then looks like a 20 % speed error. By hand this can cause false stops in fast lifts, which the tables show as 0 of 28.
2. A "slipped" joint sensor jumps in an instant. The board catches the jump, not the wrong angle. All 16 published detections came from the rule "joint too fast". A slow slip of the same size could pass.

The tuning run also never visits the worst corner. By hand, the 0.065 rad limit then has almost no room left.
The other points are small or have not touched a published number.

Terms: a **tick** is one pass of the board's program, 1 ms here. **Windup** is the twist of the gear under load. **Play** is the free movement in the gear. **Cross** is the board's comparison of motor angle and joint angle.

## Suspected bugs and missing effects

### 1. Sensor and board share one perfect clock

- **Where:** `sensors.py:20` and `:26` (samples at exactly k x 1 ms, handed out 1 ms later). `boards.py:69-70` (the watcher runs at exactly 0, 1, 2 ms). `studies/watcher/watcher.c:37` (speed = five steps / 5 ms, with no time stamps).
- **What it does:** every tick gets exactly one new reading, and that reading is always exactly 1.000 ms old.
- **What it should do:** the chip runs on its own clock. The MA600 states 0.975 to 1.025 kHz at 25 C (MPS MA600 datasheet Rev. 1.0, p. 7, table "Absolute Output (PWM)"; saved from [this distributor copy](https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf); maker's specification). So the age should wander between about 1 and 2 ms. Now and then a tick should see the same reading twice, or miss one.
- **Hand example, slow chip:** period 1 / 0.975 kHz = 1.0256 ms. The chip loses 0.0256 ms a tick, so about every 1 / 0.025 = 40 ticks one reading repeats. The five-step window then holds four real steps. The speed reads 1/5 too low for five ticks.

| Move | Peak speed by hand | Error from one repeated reading | Left of the 1.5 rad/s limit |
|---|---:|---:|---:|
| `raise`, 1 rad in 0.4 s | 1.875 x 1 / 0.4 = 4.69 rad/s | 0.94 rad/s | 0.56 rad/s |
| `fast up`, 1 rad in 0.3 s | 1.875 x 1 / 0.3 = 6.25 rad/s | 1.25 rad/s | 0.25 rad/s |

- The largest healthy reading of this rule in tuning is 0.897 rad/s (`results/healthy-selection-10-10.json`). 0.90 + 0.94 = 1.84 rad/s, above 1.5. The two peaks need not coincide, so this is a worst case.
- The rule needs two bad ticks in a row. The error lasts five.
- **The size does not depend on the clock error.** A smaller error only makes it rarer: 25 times a second at 2.5 %, once a second at 0.1 %.
- **Direction matters.** The rule counts only when the speed error carries the joint further from its order (`watcher.c:42`). Lifting with a slow chip fits: the joint lags its order and seems slower still. Lowering mostly does not fit.
- **Published results that would move:** false stops in `fast up`, `hard work`, `raise` and `there and back`, up from 0 of 28 (`joint/cases/results/level1-confirmation.md`). Detection times of the watcher grow by 0 to 1 ms. At 4.7 rad/s and 0.4 m, 1 ms is 1.9 mm of hand travel.
- **Confidence:** high that the effect is missing. High on the 20 %. Medium that it causes false stops, because the other share of the reading at that moment is not known by hand.
- **Likely cure in the design:** the board already has a time stamp for each reading. `boards.py:111` divides by those stamps. The watcher should do the same.

### 2. A slipped sensor is played as an instant jump

- **Where:** `sensors.py:21` and `:32`. `offset` adds the whole value from one sample to the next.
- **What it should do as well:** creep to the same offset over tens of milliseconds or minutes, as a loose magnet or clamp may. No source for real slip speeds was looked for here: unverified.
- **Evidence from saved rows:** all 16 confirmation rows of "joint angle sensor slipped" have the first reason "joint too fast". They were noticed after 3.0 to 3.9 ms.
- **Hand check of one row:** slip 0.34 rad at 620.6 ms.
  - It is sampled at 621 ms and seen at 622 ms. That reading is refused as impossible.
  - At 623 ms a second reading agrees, so it is accepted: 0.34 / 0.005 = 68 rad/s, over the 10 rad/s limit.
  - At 624 ms it is over for the second time. 624 - 620.6 = 3.4 ms. The saved row says 3.402 ms.
- **Hand example of a miss:** a slip of 0.05 rad spread over 50 ms.
  - Seeming speed: 0.05 / 0.05 = 1 rad/s, under 1.5.
  - Cross: 0.05 rad, under 0.065, when it has the opposite sign to the windup.
  - No rule acts, and the joint angle stays wrong by 0.05 x 400 mm = 20 mm at the hand.
- **How many of the 16 rest on the jump:** five slips were 0.056 to 0.080 rad. For those the slow check can fail, depending on sign and windup. The other eleven were 0.118 rad or more. The slow check should catch them: 0.065 + about 0.045 of windup and play = 0.110 rad.
- **Published result that would move:** "joint angle sensor slipped, 16 of 16 stopped, noticed in 3.5 ms" (VIRTUALJOINT.md, level1-confirmation.md). Slow slips would be noticed later, and small ones not at all.
- **Confidence:** high on what the result rests on (16 of 16 rows). Medium on how often real slips are slow.

### 3. The tuning run misses the worst corner

- **Where:** `tune.py:13` (two jobs, no pushes) and `:25-26` (20 random machines a stream, largest reading kept).
- **What it does:** each machine draws stiffness and play separately. 20 draws rarely hit "softest gear and most play" together. The fast jobs and the pushes of `cases/work.py` are not used.
- **What it should do:** also play the corner machine by design, in every healthy job, and take the limit from that.
- **Hand example,** softest gear 0.5 x 1614 = 807 N.m/rad, play 30 mrad (half counts, because the model centres it: `openstack/twin/joint.hpp:99`):

| Share of the cross reading | `raise` | `fast up` |
|---|---:|---:|
| Windup: gear torque / 807 | 24.5 N.m (largest seen): 30 mrad | 17.3 + 0.18 x 64 = 28.8 N.m: 36 mrad |
| Half of the play | 15 mrad | 15 mrad |
| Reading 1 ms old | 5 mrad | 6 mrad |
| Sensor error 0.06 degree, half a step | 2 mrad | 2 mrad |
| **Sum** | **52 mrad** | **59 mrad** |
| Same with a reading 2 ms old (bug 1) | 57 mrad | 65 mrad |

- 64 rad/s² is the peak of the planned curve: 5.77 x 1 rad / (0.3 s)². The peaks of torque and speed do not fall together, so each sum is an upper bound.
- The largest cross reading in the saved runs is 42 mrad. The limit is 65 mrad.
- Zero trips in 20 machines allows a true rate of up to about 3 / 20 = 15 % (95 % confidence, rule of three).
- **Published result that would move:** the table "Limits of the watching board" in `outside/PARTS.md`. The margin on 0.065 rad would shrink from 23 mrad to somewhere between 0 and 13 mrad.
- The page already says that nobody pushed on the arm. It does not say that fast jobs and the corner are missing.
- **Confidence:** high that the corner is not played on purpose. Medium on the sum.

### 4. Three joints of the leg run have identical sensors

- **Where:** `data.py:36` (`angle_seed=1, force_seed=2`, `seed=1`) with `joint/leg.py:22`, which makes three nominal machines. Used by `sensors.py:18, 36, 41`.
- **What it does:** all three joints get the same noise, sample by sample, and the same bend and zero error.
- **What it should do:** give each joint its own seed, for instance machine seed plus joint number.
- **Hand example:** all three force sensors get the same zero error, somewhere in ±0.2 N.m. An average over three would keep all of it instead of about 1/1.7.
- **Published result that would move:** almost nothing in `joint/results/leg.json`. Noise is 0.26 mrad against a 65 mrad limit. That file already says "nominal machines, no statistic".
- Machines drawn with `heavy(unit)` get separate seeds and are not affected.
- **Confidence:** high on the code. High that it is harmless today.

### 5. "Freeze" does nothing if it starts before the first sample

- **Where:** `sensors.py:22-23`. With no earlier reading, `held` is None, so the live value passes. `held` is only stored when not frozen, so it stays None for ever.
- **What it should do:** hold the first value it sees.
- **Hand example:** freeze at t = 0. Core plays events before sensors (`core.py:55-61`), so the first sample is already "frozen". The joint moves from 0.5 to -0.5 rad and the sensor follows it all the way.
- **Published result that would move:** none found. The frozen cases strike at 0.2 s or later (`cases/play.py:13`).
- **Risk:** a future "frozen from power-up" case would look healthy.
- **Confidence:** high, by reading.

### 6. The first force sample is zero under load

- **Where:** `core.py:42` and `:61`. The first sample reads `gear_nm` before any step has been made. The default is 0 (`parts.py:25`).
- **What it should do:** read the load the gear was placed with.
- **Hand example:** at 0.5 rad the gear carries 17.28 x cos 0.5 = 15.2 N.m. The first sample says 0, and is on show from 1 to 2 ms.
- **Published result that would move:** none. The board does not look before it is armed, at 50 ms or later.
- **Confidence:** high.

### 7. One sensor can have only one fault

- **Where:** `sensors.py:32`. A second `inject` replaces the first. Ending either one clears both.
- **Hand example:** offset 0.1 rad, then freeze, then freeze ends. The sensor is healthy again and the slip is forgotten.
- **Published result that would move:** none. No case in `cases/faults.py` puts two faults on one sensor.
- **Confidence:** high.

## Hidden assumptions

| Assumption | Where | Why it matters | Size |
|---|---|---|---|
| Joint zero is perfect | `sensors.py:35-37` | No error is left between motor zero and joint zero. It adds straight to cross | 0.2 degree = 3.5 mrad of 65 |
| Magnet error is the typical value after calibration | `sensors.py:4, 36` | Page 7 gives 0.06 typical and 0.1 degree at most after calibration, 0.6 at most without. Tilt and offset of the magnet are not in it | 1.7 mrad at most calibrated, 10.5 mrad uncalibrated |
| The angle never wraps | `sensors.py:37` | A real pulse gives 0 to 360 degrees only. `watcher.c` handles the jump. The speed and "still moves" sums in `boards.py:111, 129` do not | Safe if the zero lies outside the joint's range |
| Pulse length is measured against its own period | `sensors.py:3` | Measured in plain microseconds, a 2.5 % clock error at half a turn is 0.025 x 3.14 = 79 mrad: more than the limit | Must be a rule in the board program |
| The chip is set to 1 kHz | `sensors.py:17` | At 250 Hz a reading is 4 ms old, and the board calls 3.5 ms dead. See `library/angle/sensors.md`, finding 3 | Fails to the safe side |
| Force sensor is infinitely stiff | `sensors.py:5, 42` | It sits in series with the gear. Its own twist adds to cross. The maker's stiffness was not found in our source table | Unknown |
| Force sensor has no loop, creep or drift with heat | `sensors.py:5` | The header admits the first only. Our table has 0.1 % each for loop and creep, and 0.005 % per degree (`studies/torquecell/sources.csv:22-27`) | About 0.1 N.m each; 0.2 N.m for 40 C |
| Force sensor survives everything | `sensors.py:42` | Clips at 150 N.m, then works as new. A real one may stay bent | PARTS.md gives 84 N.m in simulation and 105 by hand, so the clip should not be reached |

**Smaller points in `tune.py`:**

- The speed reading comes in steps of (6.2832 / 4096) / 0.005 = 0.307 rad/s. The largest speed is 5.2155 in all four files, which is exactly 17 steps. It shows the sensor's step, not a spread of machines.
- The same step sits in "faster than ordered". Up to about 0.3 of the 0.9 rad/s seen may be rounding.
- `amps` tests nothing: the largest seen is 13.4 A and the limit is 85 A.
- `gear` comes from a trace kept every 0.25 ms, so a shorter peak can be missed.
- The saved `limits` are the proposed ones. The run itself used 1e9. The file does not say so.
- The busy neighbour of each machine is on in tuning. The fault tables use a steady 12 W instead, except in two states.

## Right, and checked by hand

- **Units.** 0.015 degree becomes 0.262 mrad. 12 bits give 1.534 mrad. Both match the code.
- **Angle error shape.** The two waves can add to at most 0.06 degree: (0.06 / 1.4) x 1.4.
- **Force bend.** 4b x (T / 100) x (1 - T / 100) peaks at b when T = 50 N.m, with b at most 0.3 N.m. It has the same sign rule as `studies/torquecell/simulate.py:55`.
- **Side of the gear.** The angle is the link's. The torque is the gear's on the link, positive when it lifts.
- **Lateness.** A reading is stamped with the time it was taken and handed out 1 ms later. A dead sensor keeps its last stamp, so its age grows as it should.
- **Frozen sensor.** It keeps sending fresh stamps, so only the motion rules can catch it. That is the hard case, and it is right. At 4.69 rad/s the seeming speed falls by 0.94 a tick. It passes 1.5 on the second tick and trips on the third. The saved rows say 4.0 and 4.5 ms.
- **No forbidden knowledge.** The board gets readings only. The true state goes to the sensors and the scorer.
- **No energy effect.** The sensors only read. They cannot create or remove energy.
- **Random numbers.** Angle noise, force noise, error shape and force errors use separate streams in one machine. The extra noise in `cases/play.py:76` shares a stream label with `sensors.py:36`, but the seeds differ by one.
- **Tuning order.** The largest reading is a single one, while the rules need two in a row. That errs to the safe side. No run was cut short: `stopped` is 0 in all four files.
- **Clean split.** Limits were set on one group of machines and looked at once on another. The page admits that 0.060 became 0.065 after ten machines.

## Tests to add (described, not run)

| For | Test | Expected by hand | Would change our mind | Load | Priority |
|---|---|---|---|---|---|
| 1 | Give the sensor its own period (0.9756 to 1.0256 ms) and a random start. Constant 4.69 rad/s, no noise | Slow chip: the watcher's speed drops to 3.75 rad/s for five ticks, about every 40 ms. Fast chip: it rises to 5.63 | No drop: the watcher corrects for it somewhere we missed | light | 1 |
| 1 | Repeat the healthy table with that sensor, on development machines first | Some false stops in `fast up` and `hard work` with slow chips | 0 stops, and the largest reading under 1.2 rad/s | heavy | 1 |
| 1 | Same, with the watcher dividing by time stamps | Back to today's readings | Still false stops: the limit itself is too tight | heavy | 1 |
| 2 | Slip of 0.03 to 0.4 rad spread over 0, 10, 50, 500 ms | Instant: noticed in 3 to 4 ms. Slow and under about 0.05 rad: not noticed | All noticed: some other rule covers it | heavy | 1 |
| 3 | One machine with 807 N.m/rad and 30 mrad play, all healthy jobs, limits wide open | Largest cross 50 to 60 mrad | Under 45 mrad: the hand sum is too harsh | light | 2 |
| 4 | Build three nominal joints and compare their first ten readings at the same angle | Identical today, different after the fix | - | light | 3 |
| 5 | Freeze before the first sample, then move the true angle by 1 rad | The reading must not move. Today it follows | - | light | 3 |
| 6 | Read the first force sample of a joint at rest at 0.5 rad | 15.2 N.m within the sensor's own error. Today 0 | - | light | 3 |
| 7 | Offset, then freeze, then end the freeze | The offset must still be there | - | light | 3 |

## Not covered

- `boards.py`, `watcher.c` and `core.py` were read only where they touch the sensors.
- The motor's own angle sensor was not reviewed. It lives in the drive model.
- Whether an MA600 pulse shows the angle at its start or at its end was not found in the parts of the datasheet read: unverified.
