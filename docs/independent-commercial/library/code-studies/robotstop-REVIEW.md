# Second reading of the robot-stop desk review

## Verdict

**All seven reported bugs are really in the code. Two of their consequences were overstated.** The main advice stands: foot down, stop the plan, keep balancing, cut only the bad joint. Its best row (2 of 76 robots fell) does not change.

- **Refuted:** the estimate that a head could have hit the floor at 6.5 m/s. The saved row itself caps it at 5.65 m/s.
- **Too strong:** the version-stamp example. An existing test would probably catch it.
- **Stronger than reported:** "hold still" is an unfair trial. It felled 9 of 36 lifting robots whose legs were all healthy.
- **Missed:** the Lifting column mixes arm stops with leg stops. With a whole leg cut, lowering the hands felled 19 of 44 robots, not "19 of 80".
- **Missed:** the "fastest hands" column mostly shows how fast the hands already moved before the stop.

This checks [robotstop.md](robotstop.md). Read on 2026-12-23: `plant.cpp`, `study.py`, `__init__.py`, `hand.py`, the tests, `stepping/step.cpp`, `stepping/walk.hpp`, `openstack/twin/joint.hpp`, the contact part of `openstack/robot/body.cpp`, and the saved result rows. No simulation, test or script file was run. Rows were picked out and counted with text search. Every robot number is **our simulation** or a hand estimate, and nothing was measured.

File names without a folder are in `independent/commercial/studies/robotstop/`. "Page" means [ROBOTSTOP](../../topics/ROBOTSTOP.md).

## The seven reported bugs

| # | Claim | Code | Consequence |
|---|---|---|---|
| 1 | Robots still falling at 4 s count as standing | Upheld | Upheld, and slightly too few were listed |
| 2 | "Hold still" sends the joint's angle to the motor | Upheld | Upheld, with new evidence |
| 3 | Hand scores stop at the fall, energy does not | Upheld | Upheld |
| 4 | Impact speed taken at the wrong point | Upheld | 6.5 m/s refuted. At most 5.65 m/s |
| 5 | "About 0.2 s" for a cut leg is wrong | Upheld | Upheld |
| 6 | Wrong ceiling and no falling voltage on a cut branch | Upheld | Unclear, probably small |
| 7 | Version stamp misses files | Upheld | Partly covered by other checks |

### 1. Still falling at the end: upheld

- **Code:** `study.py:12` watches 4 s. `step.cpp:68` calls it a fall only above 0.6 rad of lean, or below 0.5 m trunk height.
- **Rows:** we searched every saved file and found all the rows behind the first reader's table. The counts are right: 22 becomes 23 of 76, and 94 becomes 96 of 173.
- **Better proof than the 0.25 rad limit:** in all of those rows the final lean equals the largest lean. They were still going over.
- **Our sum for repeat robot 1:** lean 0.414 rad, speed 0.54 / 0.71 = 0.76 rad/s, growth rate 2.8 per s. Solving 0.344 y + 0.070 / y = 0.6 gives y = 1.62, so 0.6 rad is ln(1.62) / 2.8 = **0.17 s** away. The first reader said 0.13 to 0.24 s.
- **Strongest case:** lifting, then lowering the hands, leg cut. Of 19 falls, 17 came between 3.0 and 4.0 s, and three more robots were on their way. The clock stopped in the middle of the cluster. The hands need 0.3 + 2 = 2.3 s to come down, so only 1.7 s was left to watch.
- **Missed by the first reader:** see new bug D.

### 2. "Hold still": upheld, and the effect looks real

- **Code:** `walk.hpp:112` keeps the measured angles. `walk.hpp:73` sends them without the twist that `walk.hpp:105` normally adds. The measured angle comes from after the gear (`step.cpp:48`, `after_gear=1`), and the drive compares with the motor angle (`step.cpp:47`).
- **Our sum:** 40 / 1,614 + 0.00576 / 2 = 0.0248 + 0.0029 = 27.7 mrad. Same as reported.
- **Arms too:** `plant.cpp:42` adds the arm's weight torque in a hold, but not the twist that `plant.cpp:41` adds normally.
- **New evidence that the order itself fells robots:**

| Lifting | Stopped joint in an arm | Stopped joint in a leg |
|---|---:|---:|
| Hold still, whole limb cut | **9 of 36** | 2 of 44 |
| Hold still, only the bad joint cut | **10 of 36** | 15 of 44 |
| Foot down, then stand, whole limb cut | 0 of 36 | 2 of 44 |
| Everything brakes, whole limb cut | 0 of 36 | 2 of 44 |

- In the first column both legs are healthy. The two leg falls that every row shows are robots that fall with nothing stopped.
- More healthy legs on "hold" means more falls. More legs on brakes means fewer.
- **Still unclear:** how much comes from the missing twist, and how much from the soft hold (400 N·m/rad). Reading cannot separate them.

### 3. Scores that stop at different times: upheld

- **Code:** `plant.cpp:49` adds energy all the time after the stop. `plant.cpp:51` scores hands and body only before the fall.
- **Rows:** stepping, our rule, whole limb cut. Standing runs pushed in 0.4 to 16.1 J. Fallen runs pushed in 50 to 208 J, except 7.6 J in one that fell 0.17 s before the end.
- **So "101 J, 95% of runs below" describes fallen robots.** 22 of 76 is 29%, so the 95% point must lie among them.
- **Add:** the "0 J" for "everything brakes" is true by construction. Those joints are skipped, although their drives still push for up to 45 ms.

### 4. Impact speed: upheld in code, 6.5 m/s refuted

- **Code:** `plant.cpp:53` takes the link origin's speed and leaves out the turning part. `body.cpp:60-64` confirms that this speed belongs to the origin.
- **Why 6.5 m/s is impossible:** on a stiff trunk, speed along a straight line never exceeds the larger of its two ends. The ends here are the origin and the top point at 0.6 m. The head ball sits between them at 0.5 m. In the row with 3.97 m/s, the top point never passed 5.65 m/s (`head` column). So the head ball cannot have hit faster than **5.65 m/s**.
- **If a hand hit first,** the error is only 0.12 m times the hand's turning speed.
- **Cannot be settled from the rows:** the part that touched is not saved.
- **Safety text:** unchanged. It already quotes 7.4 m/s for the head point.

### 5. "About 0.2 s": upheld

- **Our sum:** 6 x 0.5 x 1.2 mF x (37.8² - 8²) V² = 4.91 J. At 60 W that is 0.082 s.
- **On one foot (estimate):** motor current is torque / 15 / 0.083 N·m/A. For 40, 36 and 13 N·m that is 32, 29 and 10 A. With 0.024 ohm the copper heat is 37 + 30 + 4 = 71 W. Adding the drive's 0.0031 ohm makes it 80 W, before switching loss.
- **Result:** 4.91 / 80 = 0.061 s. That is 1.4 times the 45 ms hold, and 1.9 times the slowest brake grip (31.9 ms).
- **Missing check:** `one()` never saves how many branches ran empty, although `rs_state` reports it. So the saved rows cannot show that no leg ran dry.

### 6. Cut branch voltage: upheld in code, effect unclear

- **Code:** `plant.cpp:32` allows 24 x 1.2 mF x 900 V² = 25.9 J on any branch. On six drives that is sqrt(2 x 25.9 / 7.2 mF) = 85 V.
- **The drives never notice.** `cut` is not set anywhere in `step.cpp` or `plant.cpp`, so each drive keeps its own 37.8 V supply.
- **Who is touched:** only runs with a shared branch, for at most 45 ms. "A switch per joint" cannot be touched, because its only drive is already off when the cut comes.
- **Direction:** standing legs use energy, so sagging voltage matters more than the ceiling.

### 7. Version stamp: upheld, but the example is too strong

- **Code:** `__init__.py:154` leaves out `study.py` and `stepping/__init__.py`.
- **Partly covered:** `study.py:114` puts the rules, the parts and both watch times into the piece's file name. Changing those does start fresh runs.
- **The example (balance gain 1.36 to 1.0):** old pieces would come back. But `test_two_saved_robots_live` runs two saved robots again without the store and compares every number within about 2%. It would very probably fail.
- **Still open:** the draws and scores in `study.py`, and motor or package settings.

## New bugs

### A. The Lifting column mixes two different faults

- **Where:** `study.py:23` and the first table of the page.
- **What happens:** in lifting, the stopped joint is drawn from six leg and six arm joints. 36 of the 80 robots lost an arm joint, 44 a leg joint. The page shows one number.

| Lifting, whole limb cut | Page | Leg cut | Arm cut |
|---|---:|---:|---:|
| Carry on with the task | 30 of 80 | 30 of 44 | 0 of 36 |
| Foot down, then crouch | 44 of 80 | **44 of 44** | 0 of 36 |
| Foot down, then lower the hands | 19 of 80 | **19 of 44** (22 with bug 1) | 0 of 36 |
| The other drives hold still | 11 of 80 | 2 of 44 | 9 of 36 |

- **Why it matters:** rule 5 of the page says to lower the hands only if nothing but the bad joint lost its supply. The data say something sharper. With a **leg** cut, about half fall. With an **arm** cut, none of 36 did.
- **Also wrong:** the page says each robot got "one leg or arm joint". Arm joints were stopped only in lifting, never while standing, crouching or stepping.
- **Confidence: high.** Counted from the saved rows.

### B. "Fastest the hands go down" shows the speed before the stop

- **Where:** `plant.cpp:51` starts scoring at the first instant after the stop.
- **What happens:** a hand already moving at 1.07 m/s in the healthy task scores 1.07 m/s under every rule.
- **Evidence:** the two fastest standing runs read 1.067 and 1.054 m/s under four different rules, to the last digit.
- **What it should do:** also show the speed from 0.1 s on. The code already works that out (`late_hv`), but `one()` never saves it.
- **Would move:** the 1.1 m/s in five of six rows. The rules may then differ, or the column should go. The distance column is still useful.
- **Confidence: high.**

### C. A healthy drive that trips has no stop board

- **Where:** `plant.cpp:49` only counts the trip. `joint.hpp:84` lets the tripped drive go limp after a short while.
- **What should happen:** that joint's own stop board would close its brake.
- **Evidence:** trips are common in fallen runs, up to 13. Runs that crossed the line just before the end have none, so trips seem to follow the fall.
- **One counted standing run has a trip:** `news`, robot 18, 300 ms, only the bad joint cut. It stood.
- **Would move:** no published fall count that we can show. It makes post-fall energy and speeds less reliable.
- **Confidence:** high on the code, medium on the order of events.

### D. Slow falls are missed by both the page and the first reader

- **What happens:** a locked robot on one foot tips forward slowly. Gravity wins by 317 - 294 = 23 N·m/rad. With an inertia of 28.7 kg·m² the lean grows by a factor e in sqrt(28.7 / 23) = 1.1 s, not 0.36 s.
- **Evidence:** two "everything brakes" stepping robots end at their largest lean and still moving. Confirmation robot 30: 0.139 rad at 0.062 m/s, stopped with a foot in the air. Repeat robot 4: 0.142 rad at 0.116 m/s.
- **Would move:** "everything brakes", 45 of 76, to at most 47 of 76. That only strengthens the page's advice.
- **One more:** a side bump of 15 N·s on a braked robot (robot 16) ended at 0.58 rad and 0.97 m/s, not counted as a fall. The table does not change, because that robot already fell from another side.
- **Confidence: medium.** They may have come to rest.

### E. Brake slip is measured through the gear

- **Where:** `plant.cpp:52` compares the joint's angle, not the motor shaft's, with its angle just after the brake gripped.
- **By hand:** a torque that swings from +40 to -40 N·m moves the joint by 2 x 24.8 + 5.8 = 55 mrad with no slip at all.
- **Evidence:** the largest value in a standing run of the scored sets is 83 mrad. In that range slip and gear twist cannot be told apart.
- **What it should do:** compare the motor angle, for every braked joint, and only before a fall.
- **Would move:** no table. "The brakes hold the pose" has no clean number behind it.
- **Confidence: high.**

### F. Stepping back gets no foot correction

- **Where:** `walk.hpp:86` moves the landing point only while the plan runs forward (`rate > 0`).
- **What happens:** when the shortest way down is back, the foot lands where it was planned, whatever the balance error.
- **Would move:** the comparison between finishing and undoing a step. The page calls that comparison too close to call.
- **Confidence:** high on the code, low on the effect.

## Ranked list of bugs worth fixing

1. **Clock and "still moving" (1 and D).** Watch 8 s, or until the robot is still, and add a third outcome. This touches the headline table.
2. **Split lifting into arm and leg stops (A).** No new runs needed. It sharpens rule 5.
3. **One scoring window (3 and B).** Report energy up to the fall, and hand speed from 0.1 s on. Give standing and fallen runs apart.
4. **"Hold still" (2).** Add the twist, then try a stiffer hold. Until then the page should call that row "a soft hold with a known error".
5. **The "about 0.2 s" sentence (5).** Write "about 0.06 to 0.08 s on a loaded leg". Save the count of empty branches.
6. **Impact point (4).** Use the contact point's speed and save which part hit.
7. **Cut branch voltage (6).**
8. **Brake slip at the motor (E) and trips of healthy drives (C).**
9. **Version stamp (7).** Cheap, so do it with the next change.
10. **Foot correction when stepping back (F).** Only if the step rule is tuned again.

Items 2 and 5 need no new simulation. Item 3 needs new runs for the hand speeds, because the late speed was never saved.

## Experiment cards

**1. Do the cut-short robots fall?**
- Why: it decides the counts for bugs 1 and D.
- Method: run every "not fallen" row that ends at its largest lean, above 0.1 rad, for 8 s.
- Expected: all rows above 0.25 rad and 0.3 m/s fall within 0.5 s. The two slow ones fall within about 3 s.
- Would change our minds: more than two of the fast ones recover.
- Load: heavy, about 25 short runs. Priority: high.

**2. Is "hold still" bad, or only badly done?**
- Why: a hold is the simplest rule to build.
- Method: the 36 lifting robots with an arm stop. Three holds: as now, with the twist added, and with each drive holding its own motor angle.
- Expected: the falls drop from 9 towards 0 if the missing twist is the cause. If they stay near 9, softness is.
- Would change our minds: 0 falls with the twist. Then "hold still" needs a full new trial.
- Load: heavy. Priority: medium.

## What this review does not cover

- The balance program's tuning, the floor model and the maker's brake times.
- Whether the simulation matches a real robot.
- Rows were matched by text search, so a row with an unusual layout could have been missed.
