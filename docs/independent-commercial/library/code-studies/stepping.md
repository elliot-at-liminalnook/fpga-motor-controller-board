# Code review: the stepping robot (`studies/stepping`)

**Verdict: the walking core holds up. Several numbers around it need a correction or a note.** I found no sign, unit, axis or gear-side error in the balance controller. I found one clear bug in the "freeze" rule, and it also reaches [ROBOTSTOP](../../topics/ROBOTSTOP.md). I also found two tables whose test conditions differ from what the page suggests, and a score that cannot tell whether the robot went where it was told.

The tie between moteus and Revision E, the need for a stiff sole and the rule "put the foot down, then stand" are not overturned by anything here.

Desk review, 2026-12-23. Nothing was compiled or run, so every "would move" below is a prediction. Read in full: `walk.hpp`, `step.cpp`, `__init__.py`, `study.py`, `tune.py`. Also read: the short drive model `openstack/twin/joint.hpp`, the body model `openstack/robot/body.cpp`, `tests/test_stepping.py`, the saved results, and the parts of `studies/robotstop/plant.cpp` that reuse the controller. All robot numbers are our simulation.

Terms: **twist** is how far the motor side of a gear leads the joint under load. **Feed-forward** is torque sent with an order, on top of the pull to an angle. **1 sigma**: about two thirds of cases are closer than this.

## Suspected bugs, most important first

### 1. "Freeze every joint" orders the wrong motor angle

- **Where:** `walk.hpp:73` and `walk.hpp:112`.
- **What it does:** it stores the measured joint angle (`held = x.q`) and sends it to the drive as the motor's target. The sensor sits after the gear, so this leaves out the twist. The normal path adds it at `walk.hpp:105` (`wound`).
- **What it should do:** send `held + wound(tau)`, or hold the last motor angle.
- **By hand, knee at 30 N·m:** twist = 30 / 1614 + 0.00576 / 2 = 18.6 + 2.9 = 21.5 mrad. The pull is 400 N·m/rad at the joint. So the order to "hold" removes 400 × 0.0215 = 8.6 N·m of 30, and the joint settles about 21 mrad too low. At 14.4 N·m the ankle error is 11.8 mrad, which moves a weight centre 0.72 m up by 8.5 mm.
- **What would move:** "Freeze every joint", 8 of 192, probably up. In ROBOTSTOP, "the other drives hold still" (`plant.cpp:37` calls the same code): 8 of 80 falls in a crouch, 11 of 80 lifting, 56 and 61 of 76 stepping, probably down.
- **What should not move:** freezing on one foot is still wrong. The ankle roll holds with 100 N·m/rad and the robot needs about 310 to stand unsteered. All 8 saved survivors were hit while the weight was shifting, when both feet carry.
- **Confidence:** high that the code does this. Medium on the size of the change.

### 2. The lost-message table was run without the silent-drive rule

- **Where:** `study.py:43` leaves `rule` at 0 (carry on). The page recommends rule 2, which acts after four missing answers in a row (`walk.hpp:72`).
- **What it hides:** false alarms. With rule 2, one alarm ends the walk for good.
- **By hand, 5% lost:** four in a row has a chance of 0.05⁴ × 0.95 = 5.9 × 10⁻⁶ for each drive and cycle. About 19.6 s to the last landing × 250 × 24 drives = 117,600 chances, so 0.70 alarms per walk. About 50% of walks would stop early. At 1000 orders a second it is 2.8 alarms, or 94%.
- **At 1% lost:** 0.001 alarms per walk at 250 a second and 0.005 at 1000. No problem.
- **What would move:** the 5% rows, 23 of 24 each, to roughly 11 (moteus) and 1 (Revision E) under the page's own rule. The lower rows stay.
- **Also:** the limit counts cycles, not time. It is 16 ms at 250 a second and 4 ms at 1000. A limit in milliseconds would treat both drives alike.
- **Confidence:** high on the arithmetic. It assumes losses are independent, as the code does. Real bus errors come in bursts, which would raise the alarms at low loss rates.

### 3. "Finished" does not check where the robot went

- **Where:** `__init__.py:223-225`. It checks: upright, landings at least as many as planned, no drive stopped. It never checks distance, heading or foot slip. `study.py:59` does not save the final position.
- **Why it can matter:** foot placement may move each foot up to 80 mm along the walk, relative to the other foot's shift (`walk.hpp:86`), and the measured shift is allowed to reach 250 mm (`walk.hpp:80`). So a robot planned to go 400 mm could end near 150 or 650 mm and still count.
- **Heading:** the controller defines "forward" as wherever the trunk points (`walk.hpp:55`). It cannot see a slow turn, and nothing reports one.
- **What we do know:** one test robot is checked to pass 0.3 m (`test_stepping.py`, `Walks`).
- **What would move:** the headline "four forward steps of 100 mm" is checked on one robot, not on 22. Counts could only go down.
- **Confidence:** high on the missing check. Low on whether any counted robot fails it.

### 4. The gear ratio table changes the gear's friction as well

- **Where:** `__init__.py:89`. Two-stage friction is used only when the ratio is above 10. So 8:1 and 10:1 get one-stage friction, and 12:1 and 15:1 get two-stage.
- **Why it is wrong:** the project's own parts list has 8:1 and 10:1 as two-stage gears (`studies/legratio/parts.py:20-21`).
- **By hand at 10:1:** friction helps a joint that is giving way. Motor torque after saturation is 49.8 / 1.054 = 47.2 N·m. One stage holds (47.2 + 0.41) / (1 - 0.0965) = 52.7 N·m. Two stages hold (47.2 + 0.61) / (1 - 0.1189) = 54.3 N·m.
- **What would move:** 8:1 (2 of 12) and 10:1 (7 of 12), probably up a little. The page itself found that less friction loses robots. "Prefer 15:1" stands on power and current as well.
- **Confidence:** high on the switch, medium on the direction.

### 5. The gyro's zero is taken while the robot may still be settling, and never recovers

- **Where:** `walk.hpp:51-52`. The zero is the plain mean of the gyro from 1.3 to 2.5 s. Any real turn in that time is stored as sensor error.
- **By hand:** a trunk that turns 0.25° in those 1.2 s leaves a false rate of 0.21°/s. The filter then leans by rate × memory: 0.21° at 1 s, 0.83° at 4 s. The slow correction has a time constant of 1 / (0.004 × 1 s) = 250 s, so it does almost nothing in a 21 s walk.
- **Why it matters:** the page suspects this cause and did not prove it. The code supports the guess. At 1 s of memory the leftover error is as large as the 0.25° the page allows for sensor levelling.
- **Fix to try:** subtract the turn that the accelerometer saw between the start and end of the rest.
- **What would move:** the tilt-memory row and the 0.5° sensor row, both probably better.
- **Confidence:** high on the arithmetic. Medium that the robot really turns that much, because I did not see a trace.

### 6. The tuning score uses the controller's own belief

- **Where:** `step.cpp:67` fills `ex` and `ey` from `ctl.e`, the controller's estimate. The comment at `step.cpp:26` says the scores come "from the truth". `tune.py:19` gives 0.6 of its bonus points for them.
- **What it hides:** a wrong sensor makes the belief wrong and the score cannot see it. In the saved `mount` table the median `ex` is 41 mm with a level sensor and 40 mm at 1°, while finishers drop from 23 to 8.
- **What would move:** no published count, because counts use the true body. The chosen settings might differ, most likely the 3.4 Hz estimator corner.
- **Confidence:** high on the code, low on the effect.

### 7. A weak drive keeps its full peak torque

- **Where:** `step.cpp:47`. The torque-scale error multiplies only the feed-forward. It does not touch the pull to the angle or the torque ceiling.
- **By hand, scale 30% low:** a real drive with this fault tops out at 0.7 × 59.8 = 41.8 N·m. Here the ceiling stays 59.8, and the pull to the angle can fill the gap.
- **What would move:** the 20% row (8 of 12) and the 30% row (5 of 12), probably down. The peak-torque table gives 2 of 12 at 42 N·m. The 3% used everywhere else hardly matters.
- **Confidence:** high on the code, medium on the direction.

### 8. The page's hand sum for the 73 N·m knee has two errors that cancel

- **Where:** STEPPING.md, "Landing on the gears": 59.8 × 1.18 + 0.9 = 71.
- **Error one:** the motor's saturation is left out. At 60 A it gives 59.8 / 1.054 = 56.7 N·m.
- **Error two:** the gear friction grows with the gear's own torque (`joint.hpp:100`), so the factor is 1 / (1 - 0.178), not 1.178.
- **Correct sum:** (56.7 + 0.91) / 0.822 = 70.1 N·m. The simulation's 73.0 leaves 2.9 N·m for rotor inertia and motor drag.
- **Also:** the note on `peak()` (`__init__.py:229`) says "with saturation", but the code leaves it out. So "about 60 N·m" is torque asked for. The motor delivers about 57.
- **What would move:** only the explanation. **Confidence:** high.

### 9. "Extra delay" delays the orders only

- **Where:** `step.cpp:47-48`. The order is applied late, but the joint angle is still sampled on time and the answer arrives on time.
- **What it means:** the row covers late orders, not a slow bus in both directions. A 6 ms two-way delay is nearer to the 12 ms row (11 of 12), so the conclusion for this slow walk survives.
- **Confidence:** high.

## Findings that change how a published number should be read

- **The 0.25° levelling need comes on top of a drift already inside every run.** `__init__.py:193` gives each accelerometer axis 0.0002 g/K × 20 K = 4 mg, which is 0.23° (1 sigma). So the total that still worked is about √(0.25² + 0.23²) = 0.34° per axis. The page should say so, or a builder will count the drift twice. Confidence high.
- **Energy and load figures come only from robots that finished** (`study.py:66`, `ok`). The landing table says this. "None left the robot" does not. Falling robots may return more. Confidence high.
- **The 0.7 m/s landing is mostly not the plan.** The plan lowers the foot at up to 1.875 × 40 mm / 0.48 s = 0.16 m/s. The figure is total foot speed, sideways included (`step.cpp:66`). In the saved `measure` table it drops from 0.67 to 0.38 m/s with foot placement off, and all 12 robots still finish. Placement moves the target at up to 0.6 m/s with no ramp (`walk.hpp:86`). The exact cause needs a trace. Confidence medium.

## Hidden assumptions

1. **The foot lands when the plan says so.** Load moves to a foot by the clock, with no contact check (`walk.hpp:80`, `:89`). A late landing puts planned load on a foot in the air. This may be part of why soft floors fail.
2. **Link lengths, hip width and sole shape are exact.** Robots differ in mass, balance point, gears and sensors only (`__init__.py:180`, `:203`).
3. **The body sensor moves like the weight centre.** The speed estimate uses the trunk's acceleration directly (`walk.hpp:83`). A pitching trunk or a swinging leg breaks this. The joint angles pull it back at 3.4 Hz.
4. **A lost order and a lost answer are the same event** (`step.cpp:45-48`), and losses never come in bursts.
5. **The rotor inertia is the project's lower estimate.** [LEGRATIO](../../topics/LEGRATIO.md) uses one 1.67 times larger. Landing and reversal torques depend on it.
6. **The silent-drive trials lift one foot per table:** the left in `drop`, the right in `dropconfirm`. Each uses one forward step.

## What is right, and how I checked it

- **Tilt filter signs.** For a gyro reading too high by δ, the filter error is about δ × memory, and the correction term points along +δ. Correct.
- **Balance signs.** A push point wanted further forward gives a forward trunk moment and a smaller forward floor force. Worked through for both axes, including the sideways sign flip. Correct.
- **Joint torques.** Floor force plus the weight below each joint, taken about that joint. Correct.
- **Gear side.** Angles, speeds, feed-forward and torque limits are converted by the ratio in the right direction (`step.cpp:47-48`). Twist is added to orders and removed from motor-side readings with the right sign.
- **Coupling between gear spring and body.** For one spring and one mass, the step matrix has determinant (1 - a/2)² + a(1 - a/4) = 1. So this order of updates neither adds nor removes energy, for any stable step.
- **Body sensor.** Gravity, rotation, mounting tilt and noise scaling are correct.
- **Playing the plan backwards.** The pendulum equation is the same in reverse, and planned speeds are flipped with it.
- **Random numbers.** Each robot has its own seed, scans reuse the same robots, and scaling an error does not reshuffle the others. One flaw: turning losses on draws extra numbers (`step.cpp:45`), so those rows are not exact pairs with the loss-free row.
- **No hidden truth.** The controller gets joint answers and the body sensor only. The replay test covers this with rule 0, not with rules 1 to 4.
- **Robots are not contaminated by each other.** The robot file is read afresh each time, so changed masses do not carry over.
- **One weak check:** "the plan obeys the pendulum equation" tests the solver with its own height and equation. It does not test whether the robot behaves like a pendulum.

## Test proposals (described, not coded)

| For | Test | Expected by hand | Would change our mind | Load | Priority |
|---|---|---|---|---|---|
| 1 | One joint, 30 N·m load, rule 1. Read the joint angle after it settles | Now 21 mrad low; fixed under 2 mrad | No sag in the present code | light | high |
| 1 | Repeat `drop` with freeze, and ROBOTSTOP's "hold still" rows, after the fix | More survivors with both feet down, few on one foot | Survivors on one foot too | heavy | high |
| 2 | `loss` at 1 and 5% with rule 2, and once with bursts of 5 messages | About half the moteus walks stop early at 5%, almost all at 1000 a second | Few early stops | heavy | high |
| 3 | Save final position and heading for the 24 confirmation robots. Plant a robot that marches on the spot and require "not finished" | Within 50 mm and 5° for most | Any robot under 300 mm | heavy | high |
| 4 | 8:1 and 10:1 with two-stage friction | 0 to 2 more finishers | A change of 4 or more | heavy | medium |
| 5 | Log the true trunk turn from 1.3 to 2.5 s against the stored gyro zero | Stored error = turn / 1.2 s | Turn under 0.05° | light | medium |
| 6 | Score with the true weight centre, compare with `ex` at 1° of sensor tilt | True error about 0.72 m × 17 mrad = 13 mm larger | No gap | light | low |
| 7 | Apply the scale to total torque and ceiling. Check one stalled joint at 30% low | 41.8 N·m asked, not 59.8 | Same peak | light | low |
| 9 | Delay the answers as well as the orders, 6 ms each way | 11 or 12 of 12 | Under 9 of 12 | heavy | low |
