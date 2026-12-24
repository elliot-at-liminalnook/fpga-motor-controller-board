# Desk review of the robot-stop code (studies/robotstop)

## Verdict

**The main advice stands. Several numbers around it should be corrected.** Put the foot down, stop the plan, keep balancing, and cut only the bad joint: no bug we found reverses that. The best row (2 of 76 robots fell) does not change.

**The scoring is kinder than it looks in three places.**

- The clock stops 4 s after the stop, so robots still toppling at that moment count as standing. At least one belongs in the headline: 22 of 76 should be 23.
- Hand speeds are recorded only up to the start of a fall.
- Pushed-in energy is recorded during the fall as well, so that column mostly measures falling.

**The "other drives hold still" rule was not given a fair trial.** Its hold target is wrong by the twist of the gear.

Read by eye on 2026-12-23: `plant.cpp`, `study.py`, `__init__.py`, `hand.py`, `stepping/step.cpp`, `stepping/walk.hpp`, `openstack/twin/joint.hpp`, `openstack/robot/body.cpp`, the tests, and rows of the saved results. **Nothing was compiled or run.** Every robot number here is our simulation or a hand estimate. Nothing was measured.

File names without a folder are in `independent/commercial/studies/robotstop/`.

## Suspected bugs

### 1. Robots still falling when the clock stops count as standing

- **Where:** `study.py:12` (4 s watched), `study.py:28-34`, `stepping/step.cpp:68`.
- **What it does:** a fall is a lean over 0.6 rad (34 degrees), a low trunk, or a part other than a foot on the floor. After 4 s the run ends. Any robot below 0.6 rad is a success.
- **What it should do:** go on until the robot is still, or report "still moving" as a third outcome.
- **By hand:** repeat robot 1, stepping, "foot down, then stand", whole limb cut. The saved row ends at 0.414 rad with the weight centre moving at 0.54 m/s. Gravity's lean grows by a factor e in about 0.36 s (the page's own figure). At that rate 0.6 rad is 0.13 s away, or 0.24 s if it only kept its speed (0.54 / 0.71 = 0.76 rad/s).
- **Second sign:** one "lower hands" run was counted as a fall at 3.995 s, 5 ms before the end.

Rows saved as "not fallen" that end above 0.25 rad and faster than 0.3 m/s:

| Table and row | Page says | With these rows |
|---|---:|---:|
| Stepping, foot down then stand, whole limb | 22 of 76 | 23 of 76 |
| Stepping, foot down then stand, only the bad joint | 2 of 76 | 2 of 76 |
| Lifting, then lower the hands | 19 of 80 | 22 of 80 |
| Stepping, then lower the hands, whole limb | 22 of 76 | 23 of 76 |
| Stepping, carry on, whole limb | 65 of 76 | 67 of 76 |
| Stepping, carry on, only the bad joint | 24 of 76 | 25 of 76 |
| Stepping, hold still, only the bad joint | 61 of 76 | 62 of 76 |
| Wiring table, a branch per limb | 23 of 39 | 24 of 39 |
| News after 20 ms, a branch per limb | 19 of 35 | 20 of 35 |

- **Also moves:** "a whole leg cut with a foot in the air" goes from 94 to 96 of 173. Two runs in the selection group (`choose`, "settle very fast") end at 0.35 and 0.42 rad, still moving at 0.44 and 0.28 m/s. The control runs do not.
- **Limit:** a robot can recover from 0.26 rad in principle. We count these as probable falls.
- **Confidence: high** that the runs were cut short, medium on each single count.

### 2. "Hold still" gives the motor the joint's angle

- **Where:** `stepping/walk.hpp:112` stores the measured angles, `walk.hpp:73` sends them as targets, `plant.cpp:37` switches it on.
- **What it does:** the measured angle comes from the sensor **after** the gear (`stepping/__init__.py:32`, `step.cpp:48`). The drive compares its target with the **motor** angle (`step.cpp:47`). A loaded gear twists, so the two differ. The normal path adds that twist (`walk.hpp:105`). The hold path leaves it out.
- **What it should do:** add the twist, or let each drive hold its own motor angle, as `own()` does at `plant.cpp:16`.
- **By hand:** 40 N·m on a hip-roll joint, gear stiffness 1,614 N·m/rad, play 5.76 mrad. Twist = 40 / 1,614 + 5.76 / 2 mrad = 24.8 + 2.9 = 27.7 mrad. The torque order is already right, so the motor settles on its target and the joint sags by 27.7 mrad. About 0.65 m above, the body shifts 18 mm. The sole's half width is 35 mm.
- **Would move:** the "hold still" row down (56 and 61 of 76 stepping, 11 of 80 lifting, 8 of 80 crouching). "Foot down, then stand" does not use this code.
- **Confidence:** high on the code, low on how many falls it explains. See the first hidden assumption: this hold is also too soft.

### 3. Hand scores stop at the fall, energy does not

- **Where:** `plant.cpp:51` (hand speed, drop and body speed only while not fallen), `plant.cpp:49` (energy and leg torque always).
- **What it does:** a falling robot's hands are never scored after 0.6 rad. Its thrashing legs are scored for another 1.2 s.
- **What it should do:** use one rule for all scores, and give fallen and standing runs separately.
- **Evidence, energy:** stepping, "foot down, then stand", whole limb. No standing run pushed in more than 16.1 J. The fallen runs pushed in 50 to 208 J, except one that crossed the line in the last 0.2 s. So the page's "101 J, 95% of runs below" describes robots on the floor.
- **Evidence, hands:** the same row says 0.9 m/s. In those falls the head point reached 5.1 to 6.7 m/s, apart from the one run cut short. The hands' landing speed was never recorded.
- **Would move:** the energy column down, to 16 J or less for standing runs of our rule. The hand columns up for every rule with falls.
- **Confidence: high.**

### 4. Impact speed is taken at the wrong point

- **Where:** `plant.cpp:53`.
- **What it does:** it saves the speed of the touching link's **origin**. For the trunk that is hip height. The trunk touches with its head ball, 0.5 m higher up.
- **What it should do:** add the turning part, as `plant.cpp:26` and `:52` do for hands and head: speed = v + w x r.
- **By hand:** a stiff robot tips about its feet at 4 rad/s. The trunk's origin is 0.77 m up and moves at 3.1 m/s. The head ball's centre is 1.27 m up and moves at 5.1 m/s. The score reads 40% low.
- **Would move:** "the first part to reach the floor moved at up to 4 m/s" goes up. The largest saved value is 3.97 m/s, or 4.23 with a robot that also falls when nothing stops. If that part was the head, 3.97 x 1.27 / 0.77 = 6.5 m/s. If it was a hand, less. The page's 7.4 m/s for the head point is worked out correctly, so its safety distance does not rest on this error.
- **Confidence: high** on the code, medium on the new number.

### 5. The page's "about 0.2 s" for a cut leg does not match its own hand sum

- **Where:** `hand.py:36` and `:44` against ROBOTSTOP.md, "By hand".
- **By hand:** six drives of 1.2 mF from 37.8 V down to 8 V hold 6 x 0.5 x 1.2 mF x (1,429 - 64) V² = 4.91 J. The script divides by 60 W: **0.082 s**. 0.2 s needs about 25 W, which fits a robot crouching on two legs (the test uses 27 W of copper heat).
- **On one foot (estimate):** 40, 36 and 13 N·m at hip roll, knee and ankle pitch give about 37 + 30 + 4 = 71 W of copper heat, so 0.069 s. The drives must last 0.045 s. The margin is about 1.5 times, not 4.
- **Would move:** only the sentence. The simulation tracks this energy (`plant.cpp:32`).
- **Confidence: high** on the mismatch, medium on 71 W.

### 6. A cut branch has the wrong voltage ceiling, and its drives never see its voltage

- **Where:** `plant.cpp:32`; the drive model keeps its own supply (`joint.hpp:95`, `cut` is never set here).
- **What it does:** braking joints refill the branch up to 24 x 1.2 mF x 900 V², whatever the number of drives. The drives still work as if they had 37.8 V until the energy falls to the 8 V level.
- **What it should do:** use the branch's own count, and give the falling or rising voltage to the drives.
- **By hand:** 25.9 J on six drives is sqrt(2 x 25.9 / 7.2 mF) = 85 V. The intended ceiling is sqrt(2 x 900) = 42.4 V. The package's drive limit is 47.8 V. In the other direction, 71 W for 45 ms leaves 1.9 J of the full 5.14 J, about 23 V, which limits a fast joint.
- **Would move:** rows with a shared branch, slightly up. "A switch per joint" does not change.
- **Confidence:** high on the code, low that it changed a fall.

### 7. The version stamp misses files that change results

- **Where:** `__init__.py:154`, `study.py:111-114`.
- **What it does:** saved pieces are reused if the stamp matches. The stamp covers `plant.cpp`, this `__init__.py` and six C++ files. It leaves out `study.py`, and `stepping/__init__.py` with the balance gains, spreads and motor settings. The motor catalogue and package settings are missing too.
- **Example:** change the balance gain `k` from 1.36 to 1.0 and run again. The stamp stays the same and the old falls come back.
- **Would move:** no published result that we know of. It is a trap for the next change.
- **Confidence: high.**

## Hidden assumptions

- **"Hold still" is a soft hold.** The drives hold with 400 N·m/rad (`stepping/__init__.py:81`). In line with the gear's 1,614 that is 320. By the page's own method, two feet then give 1 / (1/1,296 + 3 / (2 x 320)) = 183 N·m/rad forward, against gravity's 317. Only friction keeps such a robot up. The row says little about stiffer drives.
- **Healthy drives on a cut branch freeze at once.** At the moment of the cut they drop the robot computer's orders, hold their place, and their brake coils switch off (`plant.cpp:16-18`). Nobody is shown sending that order. A real drive would follow old orders until told otherwise, and a coil fed from the same branch could stay on until its capacitors run down.
- **Only feet, hands and head can touch the floor** (`stepping/__init__.py:48-64`). Knees, shins and hips pass through it. Falls are still seen, by lean and height. Everything scored after a fall is doubtful. It may also be why some heads moved faster than the test's 6.6 m/s limit for a stiff robot.
- **Leaning is not scored.** With a hip-pitch joint stopped, the 24 standing robots ended the "safe" crouch leaning 0.16 to 0.20 rad (9 to 12 degrees). Over all four tasks the largest was 0.31 rad (18 degrees). They stood, but the page should say so.
- **Only the first joint's brake is checked for slip** (`plant.cpp:52`), and also after a fall. "The brakes hold the pose" was not scored for the other 23.
- **The step reverses in one 4 ms cycle** (`walk.hpp:114`). The planned speed changes sign at once. We estimate 0.12 m/s sideways, so the balance error jumps by 2 x 0.12 / 3.7 = 0.06 m. A gentler turn might save robots.
- **The balance program was tuned elsewhere:** 12:1 gears and empty hands, against 15:1 and 1 kg in each hand here. That may be part of why 1 in 16 fell with nothing stopped.
- **Sensor noise differs between rules after the stop.** Stopped joints draw no random numbers (`plant.cpp:44`), so the shared stream shifts. This is fair, but a difference of one or two robots between rules can be noise.
- **The bus never dips or spikes.** Opening a branch does not disturb the others.
- **Two feet sideways, 1,492 N·m/rad,** leaves out the gears (`hand.py:27`). The true figure is lower.

## What is right

| Checked by hand or by reading | Result |
|---|---|
| Brake torque, joint side to motor side (`plant.cpp:31`) | Right: 4 N·m x 15 / 15 on the shaft, 14 / 14 for arm joints |
| Brake timing: 90% torque at the drawn time, let go after 45 ms | Right. The slowest brake grips at 31.9 ms |
| Frozen: reset 3.5 ms, cut 13 ms. Limp: 12 and 21 ms | As documented |
| Arm weight torque, sign and lever (`plant.cpp:41`) | Right |
| What the program sees of a stopped joint | Fair: the board's own sensor, one cycle old, after the news delay |
| True lean, contact and fall data | Do not reach the balance program. The host's second phase checks "not fallen", which is harmless |
| Robot, joint, side and moment draws | Separate streams. Same robot and moment for every rule |
| Rows of the plan, load share and foot height columns | Right |
| Healthy lift, hand speed | About 1.1 m/s by hand, as the page says |
| Free fall before the brake, 4 mm and 10 mm | 4.0 and 9.5 mm |
| Weight-centre times 0.15, 0.34, 0.52 s | Right |
| Bump limits 10.6 and 14.7 N·s | Right |
| Two feet forward 588, soft floor 249, one foot 87 N·m/rad | Right |
| Exact 95% limits | The search is right |
| Runs that broke off without a fall | None in the saved columns. `tally` would list them as errors, but the page's "x of y" would hide them |

## A test for each bug

All light unless marked. Described only, not written.

1. **Still falling:** load every saved row. Fail if a "not fallen" run ends above 0.25 rad and faster than 0.3 m/s. Then watch those robots for 8 s (heavy, about ten runs). We expect all to fall. If more than two recover, our counts above are too harsh.
2. **Hold still:** one drawn robot, standing. Order "hold" with nothing stopped. Each leg joint should stay within 3 mrad. We expect a sag of torque / 1,614 plus half the play. Then score "hold still" again (heavy). A fall from 61 to under 40 of 76 would change the page.
3. **Scores:** one robot that falls. Energy must not grow after the fall is declared. Hand speed must be given up to first contact, under its own name.
4. **Impact:** a stiff pole tipping over from rest. The saved speed must match the head ball's speed from the energy sum within 5%.
5. **Page number:** the test that reads the page should also compare the capacitor time with `hand.branch`, with the power stated.
6. **Cut branch:** feed 3 J back into a six-drive branch. The voltage must not pass 42.4 V. Take 3 J out: the drives must see sqrt(2 x (5.14 - 3) / 7.2 mF) = 24 V.
7. **Stamp:** change one balance gain in memory or in a copied folder. The stamp must change.

**Do 1 and 3 first.** They need only the saved rows and small edits, and they touch numbers people will quote.

## What this review does not cover

- The floor, gear friction and drive law were read for units and order only, not checked against measurements.
- The balance program has its own review, [stepping](stepping.md).
- We did not check the brake times against the maker's sheet again.
