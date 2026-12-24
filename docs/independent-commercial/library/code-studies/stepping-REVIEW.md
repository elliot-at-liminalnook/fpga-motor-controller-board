# Second reading: is the stepping review right?

**Verdict: most of it stands, but three of its nine bugs were overstated and it missed four problems.** Every line of code it quotes does what it says. Its headline for bug 7 is wrong, bug 4 is mostly a labelling matter, and one prediction in bug 2 is off by a factor of about eight.

**The most useful new finding:** the time-out setting we call "hold where it is" does not hold where the joint is. It pulls the joint to where the last order put it, about 15 times stiffer than the walk did. The maker's firmware reads the same way.

Desk review, 2026-12-23. Nothing was compiled or run. Every effect on a count is a prediction. All robot numbers are our simulation.

Reviewed: [stepping.md](stepping.md) against `independent/commercial/studies/stepping/`, `openstack/twin/joint.hpp`, `studies/robotstop/plant.cpp`, the saved results, and the moteus source in `vendor/moteus/fw/`.

Terms: **feed-forward** is torque sent with an order, on top of the pull to an angle. **Twist** is how far the motor side of a gear leads the joint under load. **Capture point** is the weight centre plus its speed divided by 3.7 per second; the feet must be able to push beyond it to stop the robot.

## The nine reported bugs

| # | Claim | Ruling |
|---|---|---|
| 1 | Freeze orders the wrong motor angle | **Upheld** |
| 2 | Lost-message table ran without the silent-drive rule | **Upheld**, but one predicted count is wrong |
| 3 | "Finished" ignores where the robot went | **Upheld** as a gap in the check |
| 4 | Ratio table changes friction too | **Code upheld, "wrong" refuted** |
| 5 | Gyro zero taken while settling | **Arithmetic upheld, cause unclear** |
| 6 | Tuning score uses the controller's belief | **Upheld**, low effect |
| 7 | A weak drive keeps its full peak torque | **Headline refuted**, a smaller fault remains |
| 8 | Two errors cancel in the 73 N·m sum | **Upheld** |
| 9 | Extra delay is one way | **Upheld**, a wording matter |

### 1. Freeze: upheld

- The sensor after the gear is the default (`__init__.py:32`), so `held = x.q` is a joint angle. `step.cpp:47` sends it as a motor angle. The normal path adds the twist (`walk.hpp:105`) and the frozen path returns before that line (`walk.hpp:73`).
- My sum at 30 N·m: 30 / 1614 = 18.6 mrad, plus half the play, 2.9 mrad, gives 21.5 mrad. Times 400 N·m/rad is 8.6 N·m. Same as the first reader.
- I tried to refute it through the feed-forward. It fails: feed-forward carries the load, so the motor settles at the ordered angle and the joint sits one twist lower.
- `plant.cpp:37` calls the same function, so ROBOTSTOP's "hold still" row has it too. There the arms get their weight torque back (`plant.cpp:42`) but not the twist.
- With the sensor on the motor there is no error. Only the default case is affected.
- Direction of the effect on counts: medium confidence at best. A freeze on one foot fails for other reasons.

### 2. Lost messages: upheld, with a corrected prediction

- `study.py:43` sets no rule, so `rule` is 0. Correct.
- The chance of a run reaching four is 0.05⁴ × 0.95 = 5.94 × 10⁻⁶ for each drive and cycle. Correct.
- **What the first reader missed:** an alarm in the first 2.5 s is used up and does nothing (new bug B below). So the walk continues and can finish, with no protection left.

By hand, 24 drives. Rest counts from 0.1 to 2.5 s. The walk runs 17.12 s to the last planned landing.

| 5% lost | Alarms expected in rest | Alarms expected in walk | Walks stopped early | Finish, out of 23 |
|---|---:|---:|---:|---:|
| 250 a second | 0.086 | 0.61 | 0.92 × 0.46 = 42% | about 13 (first reader: 11) |
| 1000 a second | 0.34 | 2.44 | 0.71 × 0.91 = 65% | about 8 (first reader: 1) |

- Once bug B is fixed, the 1000-a-second row drops to about 2.
- A limit in milliseconds instead of cycles is still the right advice.

### 3. "Finished": upheld as a gap

- `good()` checks standing, landings, stops and final tilt. It does not check position or heading.
- The page does define "finished" openly, so this is not a false statement. The headline "four forward steps of 100 mm" is what lacks the check.
- One robot is tested beyond 0.3 m (`test_stepping.py:74`).
- A bounce also counts as a landing (`lands >= planned`), so an extra bounce can hide a missed step. `tune.py:19` penalises a mismatch. `good()` does not.

### 4. Gear friction by ratio: the switch is real, "wrong" is not shown

- `__init__.py:89` does switch at a ratio of 10. Correct.
- The first reader says our parts list has 8:1 and 10:1 as two-stage gears. That is half the list. `studies/legratio/parts.py` also lists one-stage units: Neugart PLE080 at 5, 7, 8 and 10:1, and TG90-G10 at 10:1.
- So one-stage friction at 8:1 and 10:1 is a fair choice. The table should name it.
- The sums are right: 52.7 against 54.3 N·m, a gap of 3%. That is small next to the 50 to 60 N·m step between 10:1 and 12:1.

### 5. Gyro zero: sum right, cause not shown

- The zero is a plain mean over 1.3 to 2.5 s (`walk.hpp:51`). A real turn of 0.25° in 1.2 s gives 0.21°/s of false rate, and 0.21° of lean at 1 s of memory. Correct.
- The slow correction has a time constant of 1 / (0.004 × 1) = 250 s. Correct.
- Nobody has shown that the robot turns that much while resting. Neither reader has a trace. **Unclear** until logged.

### 6. Tuning score: upheld

- `step.cpp:67` stores `ctl.e`, the controller's own estimate. The comment at line 26 says "from the truth".
- The saved `mount` table supports it: median `ex` is 41.0, 40.4, 39.9, 39.3 and 39.9 mm from 0 to 1° of tilt, while finishers fall from 23 to 8.
- No published count uses it.

### 7. Weak drive: the headline is refuted

- The first reader says the torque ceiling stays at 59.8 N·m, so a weak drive keeps its peak.
- **That misses an earlier limit.** The controller cuts the feed-forward to ±59.8 N·m before sending it (`walk.hpp:98`). The error then scales that. At 30% low the feed-forward tops out at 0.7 × 59.8 = 41.8 N·m, as in a real weak drive.
- Only the pull to the angle is unscaled. For a carrying knee it is soft: 0.0665 × 400 = 26.6 N·m/rad.
- At 0.26 rad off, the pull is 7 N·m and should be 4.9. The model is 2 N·m too strong. Even at the 0.6 rad stop limit the gap is 0.3 × 16 = 4.8 N·m.
- The proposed test expects 59.8 N·m from a stalled joint. The present code should give about 41.8 plus the pull.
- Still worth fixing in one line. Expect the 20% and 30% rows to move little.

### 8. The 73 N·m sum: upheld

- Saturation: 1 + (60 / 258)² = 1.054, so 59.8 becomes 56.7 N·m (`catalog.py`, `front.py:35`).
- Friction acts on the gear's own torque (`joint.hpp:100`): (56.7 + 0.91) / (1 - 0.178) = 70.1 N·m. Correct.
- `peak()` says "with saturation" and leaves it out. Correct.

### 9. Extra delay: upheld, small

- Only the order is late (`step.cpp:47`). The table's own heading in `study.py:109` already says "on every order". The page's summary row says only "Extra delay". One word fixes it.

### The three reading notes

- **The 0.25° levelling need sits on top of 0.23° of built-in drift: upheld.** 0.0002 × 20 = 4 mg = 0.23°.
- **Energy figures come only from finishers: upheld** (`study.py:66`).
- **The 0.7 m/s landing comes mostly from foot placement: upheld as a correlation.** It is 0.67 m/s with placement and 0.38 without, in the saved table. The plan's own peak is 1.875 × 0.04 / 0.48 = 0.16 m/s.

I did not check the note on rotor inertia (1.67 times).

## What the first reader missed

### A. "Hold where it is" pulls the joint to its last order

- **Where:** `joint.hpp:79`, used by the `drop` and `dropconfirm` tables under the name "hold where it is (10)".
- **What happens after 50 ms of silence:** the target stays at the last *ordered* angle. The pull goes from 0.0665 to 1 times full stiffness for a carrying knee, and from 0.0315 to 1 for an ankle. The feed-forward drops to zero.
- **The maker's code does the same.** The time-out command has no position and zero feed-forward (`bldc_servo_control.h:1586-1603`). The stored target is replaced only if it is empty (`bldc_servo_position.h:687`), and time-out does not empty it (`bldc_servo_control.h:779-808`). The scale defaults to 1 (`bldc_servo_structs.h:371`). So the model is faithful. The name is wrong.
- **By hand, knee carrying 30 N·m:** the new hold balances 75 mrad away from the order (30 / 400). If the motor was 100 mrad off, it moves about 25 mrad. If it was 260 mrad off, the pull asks for 104 N·m, the drive gives its 57 N·m limit, and the joint is driven about 185 mrad.
- **Such errors happen.** With a stop limit of 0.26 rad, 7 of 12 walks failed in the saved `stops` table.
- **The controller cannot see it.** The silent drive no longer answers, so the balance sum keeps the old angle.
- **What it could explain:** part of the losses at the carrying hip roll (3 of 24) and hip pitch (16 of 24). Not proven.
- **What to change:** the page's wording now. Then try orders whose angle stays near the measured one, with the rest of the torque in the feed-forward.
- **Confidence:** high on both codes, by reading. Low on how many falls it causes.
- **Affects:** STEPPING, PACKAGE (`servo.timeout_mode` 10), and any firmware of our own.

### B. The silent-drive alarm works once, and can be used up before the walk

- **Where:** `walk.hpp:72` acts only while `gone < 0`, and sets `gone` first. `walk.hpp:113` then returns without doing anything if the robot is still resting (before 2.5 s).
- **Result:** a drive that misses four answers during the rest is noted, nothing is done, and no later silence is ever acted on. The robot still starts walking.
- **By hand:** at 5% loss this hits 8% of moteus walks and 29% at 1000 a second. At 1% loss, almost none.
- **Published counts:** none move, because no saved table combines losses with a rule.
- **Should do:** refuse to start the walk, and re-arm when the drive answers again.
- **Confidence:** high.

### C. The Revision E "one drive lets go" result covers 12 cases, not 24

- **Where:** `study.py:105`. Joint, step and moment are all picked from the same counter. All three repeat after 12.
- **Result:** robots 13 to 24 repeat the cases of robots 1 to 12. Each joint is tried at one moment only on each side. That is 12 of 96 possible cases (12 joints × 2 steps × 4 moments). Hip roll, knee and ankle roll are tried only in one step; hip yaw, hip pitch and ankle pitch only in the other.
- **The saved list shows it:** three of the surviving cases appear twice (left hip yaw, right hip yaw, right ankle roll).
- **How to read "8 of 24":** 12 cases, two robots each. It is not a fair draw of moments. The larger limp test, 111 of 288 (39%), agrees roughly with 33%.
- **Confidence:** high.

### D. "Stand still" stops the plan in one step while the robot is moving

- **Where:** `walk.hpp:75` and `:114` switch the plan's speed from 1 to 0, or to -1, in one cycle. Line 84 uses that speed in the capture point, so the error jumps.
- **By hand, finishing a step:** the plan stops at the middle of the weight shift, where the sideways speed peaks. Solving the pendulum for a 150 mm shift in 0.911 s gives 0.17 m/s there. The jump is 0.17 / 3.7 = 47 mm. The controller then asks for 2.36 × 47 = 111 mm of push point. The feet and the plan's limits allow about 63 + 28 = 91 mm.
- **By hand, undoing 0.23 s after that point:** speed 0.13 m/s, and it flips sign. The jump is 2 × 36 = 72 mm.
- **Why it still often works:** the capture point itself stays inside the feet. So this is a rough stop, not an impossible one.
- **What it could explain:** part of the losses with "always finish" during weight shifting (26 of 48).
- **Fix to try:** ramp the speed over 0.2 to 0.4 s. ROBOTSTOP already has such a ramp for the crouch (`plant.cpp:39`).
- **Confidence:** high on the jump, low on the gain.

### Smaller points

- **Mean power includes standing.** `watts` is filled from time zero (`step.cpp:62`), so about 2.5 of 21.6 s, 12%, is rest. The 118 W is a mean over rest and walk. RMS torque does leave the rest out.
- **Slip is never scored.** `slip` and `scrape` are declared in `step.cpp:27` and never filled. The floor model can slip, but the page cannot say whether a foot did.

## Bugs worth fixing, final order

| Rank | Bug | Why here | Size of fix |
|---|---|---|---|
| 1 | A. Time-out "hold" goes to the last order | Affects a real drive setting, not only the model | Wording now, one test |
| 2 | 1. Freeze leaves out the twist | Published rows in two pages | One line |
| 3 | B. Alarm used up before the walk | A lost protection with no warning | Two lines |
| 4 | 2. Loss table ran without the rule | The page recommends the rule | One scan, after B |
| 5 | C. The 24 cases are 12 | A published number reads as stronger than it is | Wording now, draw by lot later |
| 6 | 3. No distance, heading or slip in "finished" | Headline rests on one robot | A few lines |
| 7 | D. Plan stops in one step | May save more falls | One line, one scan |
| 8 | 5. Gyro zero while settling | Cheap to settle with one log | One trace |
| 9 | 8, 9, 4 and mean power | Wording | Text only |
| 10 | 6 and 7 | Small effect | One line each |

Do ranks 2 and 3 before running anything again. They change what the later runs mean.

## Experiment cards

| Question | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|
| Does the time-out hold move the joint? (A) | One joint, 30 N·m load, soft pull, motor 0.1 rad off its order. Stop the orders | Moves about 25 mrad toward the order after 50 ms | It stays put | light | high |
| Does it cause falls? (A) | `dropconfirm` with the target set to the measured angle at time-out, last torque kept | More survivors at carrying hip roll and hip pitch | Change under 5 of 288 | heavy | high |
| Is an early alarm lost? (B) | Controller alone. Drop four answers at 1 s, then silence a drive at 6 s | Present code never reacts | It reacts | light | high |
| Does loss stop walks? (2) | `loss` at 5% with rule 2, before and after fixing B | Before: about 13 and 8 of 24. After: about 12 and 2 | More than 18 in either row | heavy | medium |
| Does a soft stop help? (D) | `drop` with the plan speed ramped over 0.3 s | Better in "weight shifting" for "always finish" | No change | heavy | medium |
| Fair draw for the let-go test (C) | 96 cases, one robot each | About 35 to 40% stay up | Under 20 or over 55% | heavy | medium |

## What this review does not cover

I did not check the body model's equations, the plots, or the rotor inertia note. I re-derived the lean signs, the plan solver and the joint torque sum by reading and found no error. Reading cannot show that a predicted change in a count will happen.
