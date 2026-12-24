# Second reading of the robotpack desk review

**Verdict: the first reading holds. All seven numbered bugs and the four smaller points are real in the code. None is refuted.** Two need a correction: the size of number 2 and the direction of number 5. Two of its hand sums are also too kind: the damping of the standing robot, and the current margin of the 14:1 gear.

**It missed four things.** The most important is in the host's stop: when the plan is halted, the extra torque for the interrupted motion is never taken away. The next is in the twist table: two of its three heavy-joint figures come from a robot that fell.

This is code reading and hand arithmetic. Nothing was run. All results quoted are the project's own simulation, from the stored files. Nothing was measured.

First reading: [robotpack.md](robotpack.md). Page: [ROBOTPACK](../../topics/ROBOTPACK.md). Paths below are relative to `independent/commercial/`. `pack.cpp`, `pack.py` and `runs.py` are in `studies/robotpack/`.

## The reported bugs

| No. | Claim | Result |
|---|---|---|
| 1 | A robot leaning 33 degrees counts as "stayed up" | **Upheld** |
| 2 | Each gear ratio gets a different damping | **Upheld, size corrected** |
| 3 | On the bad day the drive knows its motor is weak | **Upheld** |
| 4 | A fall in the settling second is scored as "stayed up" | **Upheld, no published row shown wrong** |
| 5 | The "healthy robots" table contains robots that fell | **Upheld, but "lower bound" is not proven** |
| 6 | A straight collapse is not a fall | **Upheld** |
| 7 | The "fresh" gear robots were used before | **Upheld** |
| 8 | Four smaller points | **Upheld by reading.** Effects unknown |

### 1. Leaning robots: upheld

- The rule at `pack.cpp:86` needs 0.6 rad, 34.4 degrees. The six tilts in the first reading match the files.
- "Between 3 and 6 of 12" is the right statement from stored data.
- **The truth is probably nearer the low end.** A stiff body about 0.7 m tall topples with a growth rate near √(9.81 / 0.7) = 3.7 per second. Going from 10 to 34 degrees then takes about ln(3.4) / 3.7 = 0.33 s. If robots 36 (33.3 degrees) and 47 (29.1 degrees) were still going over, they had under 0.1 s left. This is an estimate: trunk lean is not the same as whole-body lean.
- **The same fault touches "finished", not only "stayed up".** In `gearfresh-38`, the 15:1 robot is stored as up, plan done and no stops in the 1 s deep crouch, with 18.8 degrees of tilt. The same robot fell at 3.70 s with 12:1 and 4.19 s with 14:1. The run ends at 4.3 s. That row is not on the page.
- Confidence: high for the rule, medium for the direction.

### 2. Damping: upheld, but the target is not exactly (14/ratio)²

- `pack.py:79` multiplies damping by √a, where a = (14/ratio)². Joint damping then grows with the ratio. The first reading is right on this.
- The package's own rule is a damping ratio of 0.7 on the total inertia (`studies/package/spec.py`, `motion`). That inertia includes the rotor, which changes with the ratio.

| Ratio | Inertia at the joint | Damping by the package's rule | Damping the code gives | Error |
|---|---:|---:|---:|---:|
| 12:1 | 0.18 + 5.33e-4 × 144 = 0.257 kg·m² | 14.2 N·m·s/rad | 12.8 | 10% low |
| 14:1 | 0.285 | 14.9 | 14.9 | none |
| 15:1 | 0.300 | 15.3 | 16.0 | 4% high |

- So the error is 10% and 4% against that rule, or 14% and 7% against equal damping. Either target can be defended. The page should name one.
- **The current margin is thinner than the first reading says.** It gives 52.1 A for 14:1. That leaves out the rotor's inertia and iron saturation. With both, by hand:

| Ratio | Gear torque + rotor | Current without saturation | With saturation | Stored peak, nominal robot |
|---|---:|---:|---:|---:|
| 12:1 | 60.5 + 1.8 N·m | 62.6 A | about 67 A | 64.9 A, stopped |
| 14:1 | 60.5 + 2.5 N·m | 54.2 A | about 57 A | 61.0 A, finished |
| 15:1 | 60.5 + 2.8 N·m | 50.9 A | about 53 A | 59.4 A, finished |

- 12:1 still fails on current: it stops at 0.945 s, just after the hardest moment of the rise. That conclusion stands.
- **But 14:1 also reached the 60 A limit.** "Finished" for 14:1 and 15:1 in the half-second crouch is a near miss, so damping could move the "2 of 6" cells.
- Confidence: high for the scaling, medium for the consequence.

### 3. The drive knows its motor is weak: upheld

- `_joint` in `openstack/twin/__init__.py` takes `kt_set_nm_a` and `r_set_ohm` from the same motor entry that `tired` changed. `kt_err` and `r_err` exist and are not used here.
- Small correction: the joint's stiffness is weakened too. The extra sag is 38.9 / 0.9 − 38.9 = 4.3 N·m, or 4.3 / 400 = 0.011 rad (0.62 degrees), not 0.56.
- **What it adds up to for the twist rule.** The reported torque also contains gear friction, which does not twist the gear. In the deep crouch while rising, bad day, two-stage gear:

| Part of the error | Catalogue gear, 1,614 N·m/rad | Soft gear, half of that |
|---|---:|---:|
| Friction, 10.5 N·m | 0.0065 rad | 0.0130 rad |
| Drive unaware of the weak motor, 5.5 N·m | 0.0034 | 0.0068 |
| Stiffness figure wrong by 10%, 54.9 N·m reported | 0.0034 | 0.0068 |
| Half the gear play, opposite sign | −0.0029 | −0.0029 |
| **Sum, limit 0.020** | **0.010** | **0.024** |

- So a soft gear on a bad day could bring the false stop back. The bad-day runs used only the nominal robot, so this case was never tried.
- Confidence: high for the code, medium for the sum.

### 4. Falls in the settling second: upheld

- `pack.py:221` subtracts the settling second, and `runs.py:44` calls any negative value "up". A fall at 0.6 s becomes −0.4 s and scores as up.
- No stored "up" row shows a tilt above 33.5 degrees, so no tilt fall slipped through in files that store tilt. The `twist` files do not store it.
- Confidence: high for the bug, medium-high that no table row is wrong.

### 5. The healthy table: upheld, direction unclear

- 9 of 180 runs have `up: false`, as reported. `twist()` drops the stops.
- **"Lower bound" is not proven.** `watcher.c:52` freezes the readings of the limb that stopped. The other limbs keep recording while the robot goes over. A stored maximum may therefore be too low or too high.
- For the same reason, "robot 11 before its stop" cannot be known from the file.
- See new bug B for what this does to the page.

### 6. Straight collapse: upheld

- By hand: 0.06 + 0.70 × cos(1.2) + 0.05 = 0.364 m, above the 0.30 m limit.
- **Kneeling is missed too.** Knees, shins and pelvis have no contact balls (`pack.py:40-56`), so a knee passes through the floor without being noticed.
- No stored row was found where this happened. Confidence: high for the geometry.

### 7 and 8

- `gearfresh()` uses robots 36 to 41, which `fresh()` had already used. Upheld.
- `slip` is computed in `pack.cpp:86` and left out of `report()`. Upheld.
- `units()` forces the wide limit on its three fault jobs, also under "as recommended". Upheld. New bug C shows it is wider than that.
- A lost bus skips one random draw per message, so later sensor noise differs. Upheld.
- Shoulder pitch mass never enters the robot file. Upheld.

## A correction to a hidden assumption

**The standing robot is much closer to tipping than the first reading says.** Its assumption 5 leaves out gear twist and the floor. The project's own test includes both (`tests/test_robotpack.py`, `test_ankle_stiffness`): 1,614 N·m/rad per gear and 1,296 for the floor under both feet.

| Ankle setting | Two ankles with gears | With the floor | Left after gravity's 314 | Rocking period |
|---|---:|---:|---:|---:|
| 400 N·m/rad | 641 | 429 | **115 N·m/rad** | about 2.8 s |
| 600 | 875 | 522 | 209 | about 2.1 s |
| 800 | 1,070 | 586 | 272 | about 1.8 s |

- The first reading had 486 left at 400, about four times too much.
- The period uses its inertia of 23.5 kg·m². Friction is left out.
- Its damping ratio of 0.14 falls to about 0.08, because the ankle takes only part of the movement.
- **The lifts are 3 s apart, close to the 2.8 s period.** That may be why repeated lifts fell at 400 and not at 600. It would make the "ankles 600" cure partly a matter of timing.
- The floor stiffness is a project estimate, and it matters here as much as the ankle setting.
- Confidence: high for the stiffness sum, medium-low for the timing explanation.

## New bugs

### A. A halted plan keeps pushing for a motion that has stopped

- **Where:** `pack.cpp:58`, `tick()`. The same line is in `studies/recover/plant.cpp:59`.
- **What it does:** when the host halts, `rate` falls to 0 in 0.1 s. The speed sent to the drive is multiplied by `rate`. The extra torque `o[2]` is not. It was planned for full speed and includes the torque that accelerates the body.
- **What it should do:** store the holding torque and the motion torque separately, and shrink the motion part as the plan slows.
- **By hand, leg bus lost at 0.25 s in the half-second crouch:** the host halts after about 16 ms, and the plan stops near 0.316 s. Planned knee acceleration there is about 14.8 rad/s², 64% of the 23.1 peak. The peak carries about 53.6 − 33 = 20 N·m of motion torque. With the shorter lever at that knee angle, about **11 N·m** stays on. That is 11 / 400 = 0.028 rad, 1.6 degrees of extra push in each leg that still listens.
- **In the 1 s crouch:** at most about 5.6 N·m, or 0.8 degrees.
- **What would move:** rows where the host halts in mid-motion, first the lost leg bus. The direction is unknown.
- **Evidence type:** code reading and estimate. Confidence: high for the code, low for the effect on any row.

### B. Two of the three heavy-joint twist figures come from a robot that fell

- **Where:** the twist table on the page, from `twist-5.json`, development robot 11.

| Row | Published | From | Largest among runs that stayed up |
|---|---:|---|---:|
| Nothing known | 0.051 rad | robot 11, fast crouch, fell | 0.045 (robot 10, fast crouch) |
| Catalogue stiffness | 0.021 | robot 11, fast crouch, fell | **0.0195** (robot 11, three lifts) |
| Own stiffness | 0.013 | robot 6, fast crouch, stayed up | 0.013 |

- **Why it matters:** the page says the catalogue figure is not good enough, because 0.021 passes the 0.020 limit. Among runs that stayed up, it stays just inside.
- The advice to measure each gear is still sensible: 0.0195 leaves almost nothing. The page should say "no margin", not "over the limit", or label the row.
- Confidence: high.

### C. Many "recommended" runs used the withdrawn wide limit

- **Where:** `go()` and `largest()` in `runs.py` default to `lim='wide'`, 0.08 rad.
- **What it touches:** every stored run in `frozen`, `hung`, `slip` and `link`, and all push runs. The page's "Single faults" and "Pushes" sections speak of the recommended settings and do not mention the wide limit.
- **Pushes:** the nominal figures probably stand. Their largest reading is 0.018 rad against 0.020. But in at least **7 of the 12** push runs on varied robots, at the size they survived, the reading passed 0.020 (0.021 to 0.029). The recommended watcher would probably have stopped those.
- **What it should do:** make the limit a required argument, and print it in the page's table.
- Confidence: high for the setting, medium for the effect.

### D. "0 of 12" for the hung knee is partly not a test of the hung knee

- **Where:** the cures table, row "As recommended", last column.
- The drive hangs at 0.5 s. In 4 of 12 runs (robots 40, 41, 42 and 44) the false stop came first, at 0.386 to 0.494 s.
- The cell is true as a count. As evidence about the fault it rests on 8 robots.
- The next row, "Twist rule only", also gives 0 of 12 without that false stop, so the conclusion stands.
- Confidence: high.

## Suspected and cleared

- **Board diodes:** `supply_of()` uses the x1 diode for n1 boards. Both entries in `studies/regen/bus.py:111` are the same part, so nothing is wrong.
- **Drive trip limits** are in motor turns and are not rescaled per ratio. The 0.5-turn limit is 0.26 rad at 12:1. The watcher's 0.10 rad acts first.
- **Masses piling up between runs:** `rb.open` reads the file each time. They do not.
- **Stop times:** `stops[0]` is the first limb, not the first stop. The quoted slip times concern the left knee, on limb 0, so they are right.

## Bugs worth fixing, ranked

1. **Fall scoring (1, 4 and 6).** Store final tilt, run longer, keep "never fell" separate from the time, and add a knee-error check. It is cheap, and every survival count depends on it.
2. **Torque left on after a halt (A).** It is a real host error, and a real robot program could copy it.
3. **Twist table (5 and B).** Store the stops, and separate complete runs from fallen ones.
4. **Hidden wide limit (C).** Label the affected sections now. Rerun pushes at 0.02 later.
5. **Bad day (3).** Use `kt_err` and `r_err`, and add soft gears.
6. **Damping per ratio (2).** Choose one rule and state it.
7. **Reused robots, the hung-knee cell, foot sliding and shared random numbers (7, D and 8).** Labels first, code later.

## Experiment cards

**Card E. Does the leftover torque decide the lost-bus row?**
- *Why:* bug A acts in exactly the runs the page calls unsolved.
- *Method:* split the planned torque into holding and motion parts. Shrink the motion part with the square of `rate`, plus the braking term of the stop itself. Repeat the 12 lost-bus runs with final tilt stored.
- *Expected by hand:* about 1.6 degrees less knee error in the listening leg.
- *Would change our minds:* the number of survivors moves by 3 or more.
- *Load:* light. *Priority:* high.

**Card F. Is the lift failure a matter of timing?**
- *Why:* the ankle cure may only avoid one rhythm.
- *Method:* five lifts at spacings of 2.4, 3, 4 and 6 s, with ankles at 400 and 600, on the nominal robot. Repeat with the floor half and twice as stiff.
- *Expected by hand:* 400 is worst near 2.8 s. 600 gets worse near 2.1 s, which is shorter than one 2.3 s lift.
- *Would change our minds:* 400 falls equally at every spacing.
- *Load:* heavy. *Priority:* medium.

**Card G. Does the twist rule survive a bad day with soft gears?**
- *Why:* the hand sum gives 0.024 rad against a limit of 0.020.
- *Method:* 1 s deep crouch, two-stage friction doubled, `kt_err` set so the drive believes the healthy value, knee gears at 0.5, 0.7 and 1.0 of catalogue.
- *Expected by hand:* false stop at 0.5, none at 1.0.
- *Would change our minds:* no false stop at 0.5.
- *Load:* light. *Priority:* high.

## What this review does not cover

- The tests were searched, not read in full. The body solver was read quickly, not derived again.
- The watcher's own limits study and `studies/regen/bus.c` were not reviewed.
- No effect of a bug on a result was confirmed by a run.
