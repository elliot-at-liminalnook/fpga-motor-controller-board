# Desk review of the robotpack study code

**Verdict: the physics core reads correctly, and no headline is overturned. The scoring is weaker than the page suggests.** The row most at risk is "Leg bus lost in a fast crouch, 6 of 12 stayed up". Two of those six robots were leaning 33.3 and 29.1 degrees. The code calls it a fall only at 34.4.

Two other faults bias comparisons. The 12:1, 14:1 and 15:1 gears did not get the same damping. The "bad day" motor tells its drive exactly how weak it is.

One fault did no visible harm, but should be fixed first: a robot that falls in the first second is scored as "stayed up".

This is code reading and hand arithmetic. Nothing was run. All quoted results are the project's own simulation, from the stored files in `independent/commercial/studies/robotpack/results/`. Nothing was measured.

**Read completely:** `pack.cpp`, `pack.py`, `runs.py`, and the page [ROBOTPACK](../../topics/ROBOTPACK.md). **Read as needed:** `openstack/twin/joint.hpp`, `openstack/robot/body.cpp`, `studies/watcher/watcher.c`, `studies/package/spec.py`, `openstack/twin/__init__.py` (`_joint`), `tests/test_robotpack.py`. **Not reviewed:** the watcher's own limits study, and `studies/regen/bus.c`.

## Terms

- **Watcher:** the small separate computer that compares its own joint sensor with the drive's report.
- **Settling second:** the robot holds its first pose for 1 s before the plan starts. Plan time 0 is the end of that second.
- **Damping:** torque that opposes speed. Too little lets a joint swing.
- **Residual:** what is left of the difference between the two angle sensors after the gear's twist is subtracted.

## Suspected bugs

Paths are relative to `independent/commercial/`. They are ordered by effect on what is published.

### 1. A robot leaning 33 degrees counts as "stayed up"

- **Where:** `studies/robotpack/pack.cpp:86`, the `down` rule (`tilt() > .6 || b.o.z < .3`, or a link other than a foot touching). Used by `runs.py:44`.
- **What it does:** the trunk must pass 0.6 rad, which is 34.4 degrees, before a fall is recorded. The run then ends 1.5 s after the plan. A robot still leaning, or still going over, is "up".
- **What it should do:** also check the end of the run. The later study does: `studies/recover/runs.py:49` calls more than 10 degrees of final lean a fall.
- **Evidence, largest tilt of the six "survivors" of the lost leg bus** (`fresh-36` to `fresh-47`):

| Robot | 36 | 39 | 43 | 45 | 46 | 47 |
|---|---:|---:|---:|---:|---:|---:|
| Largest tilt, degrees | 33.3 | 9.1 | 12.2 | 9.9 | 9.8 | 29.1 |

- **By hand:** three of six never passed 10 degrees, so they pass the later rule for certain. The other three cannot be decided, because the files store the largest tilt and not the last one. Under the later rule the row is **between 3 and 6 of 12**, not 6.
- **Other rows:** the frozen knee sensor becomes 8 or 9 of 12 (robot 40 reached 22.2 degrees). The older lost-bus figure of 3 of 12 becomes 1 to 3 (10.2, 9.4 and 10.5 degrees).
- **Late falls:** robot 38 fell at 3.97 s in the deep crouch, and that run ends at 4.3 s. A slightly slower fall would have been missed.
- **Direction:** published survival is too high, or unchanged.
- **Confidence:** high for the rule and the tilts. Medium for the size of the change.

### 2. The gear comparison gives each ratio a different damping

- **Where:** `pack.py:79`, together with `at()` at `pack.py:73` and `leg()` in `runs.py`.
- **What it does:** `at()` scales the stiffness setting by (14/ratio)², which is right. Line 79 then scales the damping setting by the **square root** of that, 14/ratio.
- **What it should do:** both settings count in motor turns, so both need (14/ratio)² to stay the same at the joint. The square root is right only when the joint stiffness itself changes, as for the ankles at 600.
- **By hand:** the package's damping at a heavy joint is 1.4 × √(400 N·m/rad × 0.2845 kg·m²) = 14.9 N·m·s/rad.

| Ratio | Setting is multiplied by | Damping at the joint | Against 14:1 |
|---|---:|---:|---:|
| 12:1 | 1.167, should be 1.361 | 12.8 N·m·s/rad | 14% less |
| 14:1 | 1 | 14.9 | same |
| 15:1 | 0.933, should be 0.871 | 16.0 | 7% more |

- **What would move:** the table "12:1, 14:1 or 15:1". The error helps 15:1 and hurts 12:1, the same way as the published conclusion.
- **Why the conclusion probably stands:** current explains the 12:1 failure in the fast crouch. The plan asks 53.55 N·m. Two-stage friction adds 0.609 + 0.1189 × 53.55 = 6.97. That is 60.5 N·m / (12 × 0.083 N·m/A) = **60.8 A, past the 60 A limit**, before iron saturation. At 14:1 it is 52.1 A, at 15:1 48.6 A.
- **Also affected:** `studies/recover/robot.py:78` is a copy, and its joints use 15:1 through the same `at()`. They have 7% more damping than intended. The page's words "the same stiffness at the joint" are true, but say nothing of damping.
- **Confidence:** high for the scaling. Low that a published row changes.

### 3. On the "bad day" the drive knows its motor is weak

- **Where:** `pack.py:77` (`tired`) feeds `openstack/twin/__init__.py:92` and `:96`, where the drive's own torque constant is taken from the same weakened motor.
- **What it does:** the motor gets 10% less torque per ampere and 30% more resistance. The drive's settings get the same new values, so it asks for 11% more current and delivers the full torque.
- **What it should do:** keep the drive's settings at the healthy values. The interface has `kt_err` and `r_err` for this, and this study does not use them.
- **By hand, 14:1 deep crouch:** a drive that does not know delivers 0.9 × 38.9 = 35.0 N·m, 3.9 short. At 400 N·m/rad the knee sags 3.9 / 400 = 0.0097 rad more, 0.56 degrees. It also reports 11% too much torque. With doubled friction the motor gives about 49.4 N·m and reports 54.9, so the twist rule is wrong by 5.5 / 1,614 = 0.0034 rad.
- **What would move:** the "bad day" crouch row, towards worse. The holding currents barely move, because the load sets them.
- **What the page says:** it gives "up to 0.003 rad, by hand" for this effect. It does not say that its own bad-day runs left it out.
- **Confidence:** high for the code. Low that "finished" becomes "stopped".

### 4. A fall in the settling second is scored as "stayed up"

- **Where:** `pack.py:221` and `runs.py:44`.
- **What it does:** a fall time is moved to plan time by subtracting 1 s. A negative time then means "no fall".
- **By hand:** a robot falls 0.6 s after the start. The stored time becomes 0.6 − 1 = −0.4 s. `up = (−0.4 < 0)` is **true**, and `fell_s` is empty. The next `go(…, stop=True)` ends after one 50 µs step, because the C++ side does know about the fall. If no watcher stopped it, the robot even counts as "finished".
- **What it should do:** keep "never fell" as its own value, separate from the sign of the time.
- **Did it reach a published row?** Not through tilt. In the stored files that record tilt, no "up" run passes 33.5 degrees, and a tilt fall needs 34.4. The `twist` files do not store tilt, so they cannot be checked this way. Neither can a fall by touching the floor at a small tilt.
- **Direction if it happens:** survival too high. The wrong-gear runs are the most exposed: their watchers stop the robot about 0.85 s before the plan starts.
- **Confidence:** high that the bug exists. Medium-high that no table row is wrong because of it.

### 5. The "healthy robots" table contains robots that fell, and does not say so

- **Where:** `runs.py`, `twist()`, keeps four fields and drops `stops`. `watcher.c:52` records its largest readings only until its first stop.
- **What it does:** the sensor rule is switched off for these runs, but every other rule can still stop the robot. From then on the reading is frozen.
- **Evidence:** 9 of the 180 runs have `up: false`: development robot 4 in the fast crouch and robot 11 in both crouches, each three times.
- **What it should do:** store the stops, and give the largest reading over complete runs, with the number of cut-off runs beside it.
- **Direction:** the 0.013 rad for "this gear's own stiffness" is a lower bound. The largest value on robot 11 before its stop was 0.0117 rad.
- **Confidence:** high for the missing field. Low that the maximum changes much.

### 6. A straight collapse is not a fall

- **Where:** the same `down` rule as bug 1. The robot file gives contact balls only to the feet, hands and trunk top (`pack.py:40-56`).
- **By hand:** both knees sink to their end stops at 2.4 rad. The trunk origin is then at 0.06 + 0.70 × cos(1.2) + 0.05 = **0.364 m**, above the 0.30 m limit. The hands hang about 0.16 m above the floor. Nothing is recorded.
- **Did it reach a published row?** No sign of it in the five fault and crouch rows checked on the 12 fresh robots. The largest joint error of a robot scored "up" was 26.7 degrees, in one knee.
- **What it should do:** also fail a run when a knee ends more than, say, 10 degrees from its last command. That figure is our suggestion.
- **Confidence:** high for the geometry. High that the checked rows are clean.

### 7. "Six fresh robots" in the gear table are not fresh

- **Where:** `runs.py`, `gearfresh()`, uses confirmation robots 36 to 41. `fresh()` had already run those same six.
- **What it means:** the robots were not used to tune the ratio, so the comparison between ratios is still fair. But they are not new evidence. Robot 41 fails the shallow crouch in both studies: it is one failure seen twice.
- **What it should do:** use unused robot numbers, or say "the first six of the same twelve".
- **Confidence:** high. No number moves.

### 8. Smaller points

- **Foot sliding is computed and never reported.** `pack.cpp` tracks `slip`. `report()` leaves it out, so a robot whose feet slid still reads as "finished". Confidence high; effect unknown.
- **"As recommended" fault runs in the `units` files use the wide limit,** not the recommended one (`w2` in `units()`). The published cures table uses the `fresh` files, which are right.
- **One random stream serves message timing and sensor noise.** When a bus is lost, its messages stop drawing numbers, and the noise on every other joint changes. Two "paired" runs then differ in more than the fault. Near a threshold that can flip a robot. Confidence high for the mechanism, low for any effect.
- **Heavy shoulder parts add no weight.** Shoulder pitch motors are part of the fixed 12 kg trunk (`pack.py:41`). The heavy set is about 0.84 kg heavier per side, and the trunk stays at 12 kg. This hardly touches the shoulder current that row reports.

## Hidden assumptions

1. **The watcher's joint sensor is almost perfect.** It has 14 bits and 0.1 mrad of noise, with no offset and no error that repeats each turn. The twist rule leaves 0.013 rad of a 0.020 limit, so only **0.007 rad, 0.4 degrees**, is left for every real sensor error. This is the most important one to test.
2. **The twist rule trusts the drive it is checking.** The correction is the drive's reported torque times the gear's softness. A report wrong by 35 N·m moves the check by 35 / 1,614 = 0.022 rad, more than the whole limit. After a sensor slip the reported torque is wrong by nature.
3. **The watcher knows exactly when the drive took its reading.** `rep_age_s` is the true age. A real watcher sees only the reply. The assumed firmware delay varies from 179 to 432 µs. At 3.75 rad/s that is at most about 0.5 mrad either side of the middle, so it is small.
4. **The settings were tuned for a light joint.** Damping ratio 0.7 assumes 0.28 kg·m² at the joint. The page itself estimates 1.2 to 1.5 at the hip. There the ratio is 14.9 / (2 × √(400 × 1.5)) = **0.30**.
5. **The standing robot rocks with little damping.** Treated as one stiff body on two ankles: inertia about 43.5 kg × (0.735 m)² = 23.5 kg·m², gravity takes away 314 N·m/rad. At 400 per ankle the damping ratio is 29.9 / (2 × √(486 × 23.5)) = 0.14. At 600 it is 0.13. The ankle change stiffens the robot; it does not damp it. Gear twist and friction are left out of this sum.
6. **The plan ignores the rotor's inertia and gear friction.** At 14:1 the rotor counts as 5.43×10⁻⁴ × 196 = 0.106 kg·m² at the joint. In the fast crouch, at 23.1 rad/s², that is 2.5 N·m, or 0.006 rad of extra error. This makes the results slightly pessimistic.
7. **The host learns of a watcher's stop at once.** The stop order and the host's reaction happen in the same millisecond, over a wire that never fails.
8. **Brakes reach full torque in one step** after 20 ms, on all six joints of a limb together.
9. **The battery takes any returned current** at a fixed 37.8 V behind 30 mΩ, although it starts full.
10. **Every fault comes at one fixed moment** of each motion, mostly 0.5 s. "12 of 12" is over robots, not over moments.

## What is right and was checked

- **Supply power:** heat, switching loss and shaft power, positive when drawn. Dead-time volts are no longer charged. The sign into the bus is right.
- **Supply numbers:** the 13 values from `supply_of()` match the order of the `Bus` structure one by one.
- **Gear side:** position, speed and torque are converted with the ratio in the right direction, both to the drive and back. Brake torque is divided by the ratio, because the brake sits on the motor side.
- **Sign of the twist rule:** the motor leads the joint when it pushes, and the code subtracts torque × softness from the motor's angle. Correct.
- **Believed and real gear ratio** are kept apart, including where the counts are matched.
- **Planned torque:** the floor force is placed so that the moment about the trunk balances, and is subtracted at each joint of the leg. Signs are right for two flat feet.
- **Heat:** the sum over three windings and the factor 2/3 back to peak amperes agree. The end temperature formula solves T = air + R × P × (1 + 0.0039 (T − 25)) exactly. The unluckiest angle puts two thirds of the heat in one winding, which is right.
- **Clock:** drive period and simulation step are both 50 µs. Rounding can split a step in two, but still gives one control step each.
- **Coupling:** the gear torque uses the joint angle carried forward by half a step. With 1,614 N·m/rad and 50 µs this is far from unstable for these links.
- **Closing a brake on a still joint** adds a little energy from nothing, because the friction spring stiffens while wound. By hand: ½ × 2.7 N·m × 0.002 rad = 2.7 mJ. Negligible.
- **Robot differences and noise** come from separate generators. Mass changes are applied to a freshly read model, so they do not pile up.
- **Push sizes** in the page match the files: 6 N·s from front and back, 9 from the sides.

## Test proposals

Described only. Each should fail on today's code, except where noted.

| Bug | Test | Passes when |
|---|---|---|
| 1 | Score a stored end state with a final tilt of 33 degrees | It is a fall. Store last tilt next to largest tilt |
| 1 | Run each surviving lost-bus robot 5 s longer | The same robots are still up |
| 2 | Build a heavy joint at 12, 14 and 15 with `at(ratio, 400)` and compute damping × ratio² | All three agree within 0.1% |
| 3 | Build a `tired` joint and read the drive's torque constant | It is the healthy 0.083, while the motor has 0.0747 |
| 4 | Hold the first pose for 4 s instead of 1, and push the robot over early in that time | `up` is false and the fall time is negative, not empty |
| 5 | Plant a stop by another rule in a twist run | The stored row names the stop and is left out of the "healthy" maximum |
| 6 | Set the knee brakes and drives to zero torque in both legs, trunk guided straight down | It is a fall |
| 7 | Compare the robot numbers used by all `fresh`-type parts | No number appears twice without a label |
| 8 | Run the same robot with and without a lost arm bus | The leg sensors' noise is identical until the motions differ |

## Experiment cards

**Card A. Does the lost-bus row survive a stricter score?**
- *Why:* it is the page's weakest claim, and the most exposed to bug 1.
- *Method:* repeat only the 12 "all four, leg bus lost" runs, with final tilt stored and 5 s added.
- *Expected by hand:* 3 to 6 of 12.
- *Would change our minds:* all six end below 10 degrees.
- *Load:* light. *Priority:* high.

**Card B. How much joint sensor error can the twist rule stand?**
- *Why:* only 0.4 degrees is left, and no error was modelled.
- *Method:* add a once-per-turn error of 0.1, 0.2, 0.4 and 0.8 degrees to the watcher's sensor, with a random phase, on the 12 development robots.
- *Expected by hand:* no false stops at 0.2, some from about 0.4.
- *Would change our minds:* false stops at 0.2, or none at 0.8.
- *Load:* heavy. *Priority:* high.

**Card C. Is the fall after several lifts cured by stiffness or by damping?**
- *Why:* the rocking has a damping ratio of only about 0.14 by hand.
- *Method:* three lifts on 12 unused robots. Ankles at 400 with double damping, against 600 as now.
- *Expected by hand:* doubling gives about 0.28, so the rocking should die out between lifts.
- *Would change our minds:* the robots still fall as often as with 400 today.
- *Load:* heavy. *Priority:* medium.

**Card D. Repeat the gear table with equal damping and an unaware drive.**
- *Why:* bugs 2 and 3 both touch it.
- *Method:* correct both, then rerun `gear` and `gearfresh` on six unused robots.
- *Expected by hand:* 12:1 still fails the fast crouch, on current.
- *Would change our minds:* 12:1 finishes it.
- *Load:* heavy. *Priority:* medium.
