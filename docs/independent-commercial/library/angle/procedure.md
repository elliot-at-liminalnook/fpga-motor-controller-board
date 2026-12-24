# A start check for a joint sensor that slipped while the power was off

**Compare before you move. With the brake still closed, make two comparisons for each joint and store one number. That finds a slip of one motor turn without opening the brake, so the load cannot drop.**

Everything here is a hand sum on our example joint. Nothing was built, run or measured. Written 2026-12-23.

> **Read with the [report](REPORT.md), which counts where the two differ.** Corrected there: the zero is set midway; motor angle, counter and "clean" mark are saved with the joint angle; the stop touch is only a fallback and not ready to program; after a failed touch the arm may *not* be down. The sensor sum below uses the typical error after calibration, 0.06°. With the maximum, 0.1° (MA600 Rev. 1.0, p. 7), it is 6.4 mrad and the sum is 43.

## The answer

The joint sensor has two jobs at start. It must say which motor turn the drive woke up in, and it must agree with the motor sensor inside that turn. A slip fools us only when it is close to a whole number of motor turns. So the start check has one small question to answer: **is the turn right?** Any witness that is good to well under half a turn (12° at the joint) can answer it.

| Step | Brake | What is compared | Pass | If not |
|---|---|---|---|---|
| **1. Fit** | closed, drive limp | Joint sensor against motor sensor, using the offset stored at set-up | within 65 mrad (3.7°) | A slip that is no whole turn. Stay braked, call a person |
| **2. Memory** | closed, drive limp | Joint sensor now against its value saved after the brake last gripped | within 100 mrad (5.7°) | Sensor or gear slipped, or the arm really moved. See below |
| **3. Stop touch**, only if step 2 cannot pass | open, drive holding | Joint sensor when the arm rests on its lower end stop, against the stored stop angle | within 100 mrad | Sensor slipped, or something else stopped the arm. It may not be down. Close the brake, support the arm, call a person |

- **Steps 1 and 2 are the smallest check.** They need no new part, no motion and no open brake.
- **Step 2 alone is not proof when it has no good record.** After a power cut in motion the saved number is missing or old. Then step 3 decides.
- **If step 2 fails but the motor sensor shows the same angle as before, do not go on to step 3.** The brake held the motor, so either the sensor or the gear slipped. A slipping gear may drop the arm. Support the arm first and let a person look.
- **An arm that always parks on its lower stop gets step 3 for nothing.** Reading the sensor there is the whole test. It needs no memory. This is the best choice wherever the robot can park.
- **Gravity is a second opinion, not the proof.** It is blind near level, fooled by an unknown load in the hand, and useless on an upright axis.
- **Moving a little and watching both sensors ("two poses" without torque) proves nothing about the offset.** A slipped sensor still moves by the right amount.

Nobody may be under or within reach of the arm in any step. None of this is a certified safety function.

## What it would change in our design

1. **Move the comparison in front of the brake.** Today the board starts judging about 20 ms after the brake opens. The same sum can run while the brake is closed.
2. **Save one number for each joint:** its angle after the brake has gripped and the arm is still. Add a counter and a mark that says "clean". Clear the mark before the brake opens.
3. **The saved number may only refuse. It must never set the turn.** A robot maker's stored turn count was itself wrong after a power cut, in one user's report (finding 7).
4. **Keep the set-up offset fixed.** If step 1 compared with yesterday instead, many small slips could add up unseen.
5. **Give every loaded joint a firm lower stop** at a known angle that it can reach without hitting anything else.
6. **Correct a wrong turn only with the drive limp and the brake closed.** Doing it while the drive follows position orders can swing the arm by 24°, 168 mm at the hand.
7. **No new motor controller is needed.** This is a few lines in the robot computer and the stop board.

## The joint used in the sums

All values are from the model inputs ([data.py](../../../../independent/commercial/joint/outside/data.py), [PARTS](../../../../independent/commercial/joint/outside/PARTS.md)). Friction, play and stiffness are estimates there.

| Quantity | Value |
|---|---|
| Gear | 15:1. One motor turn = 360/15 = 24° = 419 mrad at the joint |
| Load torque G | 17.28 N·m × cos q. q is the angle from level, hand at 0.4 m |
| Friction, slow | 0.609 N·m + 0.119 × load. At level: 0.609 + 2.05 = **2.66 N·m**. Machines vary from half to 1.5 times that |
| Stiffness | 1,614 N·m/rad, half to 1.5 times that |
| Play | 10 mrad, 2 to 30 |
| Inertia at the joint | 0.18 + 225 × 0.000569 = 0.308 kg·m² |
| Position stiffness of the drive | 400 N·m/rad |

A slip of one turn puts the hand 2 × 0.4 m × sin 12° = **166 mm** from where everybody thinks it is.

## The sums, and where each check fails

### 1. Fit: is the slip a whole turn or not?

What a healthy joint can show with the brake closed, all worst cases added:

| Cause | mrad |
|---|---:|
| Gear twist: 17.28 / (0.5 × 1,614) | 21 |
| Half of the largest play | 15 |
| Joint sensor: calibration error 0.06°, step 1.5 mrad | 2.5 |
| Joint sensor: 40 °C of warming × 0.0045°/°C | 3 |
| **Sum** | **42** |

Our present limit of 65 mrad has room for that. The largest healthy reading in our simulation was 42 mrad too.

**It fails near whole turns.** The blind windows are 2 × 65 = 130 mrad wide and repeat every 419 mrad. If a loose magnet can stop at any angle, 130 / 419 = **31% of slips land in a window**. About 2% are the harmless small ones, so about 29% are wrong by one turn or more. That is not a rare coincidence. (Equal chance for every angle is our assumption.)

**It also hides small slips.** A healthy offset the other way can hide a slip of up to about 65 + 42 = 107 mrad, 43 mm at the hand. Subtracting the expected twist and measuring the play would shrink that.

### 2. Memory: did the joint move while it was off?

The brake sits on the motor shaft. While it grips, the arm can only move through play and twist. Healthy change: 30 (all the play) + 3 + 2.5 = about 36 mrad.

A slip that passed step 1 is either below 107 mrad or at least 419 − 107 = 312 mrad. Take off 36 for healthy change: the sensor reading must have jumped by at least 276 mrad.

**So any limit between 36 and 276 mrad separates the two. We take 100.** That is 2.8 times the healthy change and 2.8 times less than the smallest jump. The record may be sloppy, and that makes the check cheap.

**Where it fails:**

| Case | Result |
|---|---|
| Power cut in motion. A frozen drive at top speed lets the hand run 98 mm, or 98 / 400 = 245 mrad, before the arm is still | A record made before the fall is refused. False alarm, then step 3. Safe |
| Old record: arm moved and was saved wrongly, or an old file was restored | May pass wrongly. The counter and the "clean" mark are there for this |
| Arm really moved one turn one way **and** the sensor slipped one turn the other way | **Passes silently.** Needs two events that cancel within 100 mrad |
| Sensor changed or refitted on purpose | Refused. Needs step 3 and a new set-up |
| Slip happened before the very first record | **Not seen.** The first record must come from step 3 |
| Gear or coupling slipped by a turn | Refused, but it looks like a sensor slip. A person must look |

### 3. Stop touch: can the drive hold the load without knowing the angle?

**Yes.** The drive steers the motor by the motor sensor, which still works. A position order of "not a number" makes moteus start from where it is (finding 4). The joint angle is only needed to guess the load in advance.

- **Opening the brake without a load guess:** the arm sinks 17.28 / 400 = 43 mrad, 17 mm at the hand.
- **With a load guess from the wrong angle:** the worst error is 2 × 17.28 × sin 12° = 7.19 N·m. The arm moves 7.19 / 400 = 18 mrad, 7 mm. It does not drop.
- **Current to hold it:** 17.28 / (15 × 0.083) = 13.9 A. With all friction against us 19.94 / 1.245 = 16.0 A.

**The move.** Go down at 0.2 rad/s, which is 80 mm/s at the hand. The reading may be wrong by a turn, so go slowly all the way, not only near the stop.

- **Energy at the stop:** 0.5 × 0.308 × 0.2² = 6 mJ.
- **If the drive dies on the way:** the arm speeds up at 17.28 / 0.308 = 56 rad/s². In 32 ms, before the brake grips, it moves 0.2 × 0.032 + 0.5 × 56 × 0.032² = 0.035 rad, 14 mm.
- **Longest search:** the distance by the reading, plus one turn, plus 0.1 rad. No contact by then means "refuse".
- **Time:** 1.5 rad plus one turn takes 1.92 / 0.2 = 10 s. 24 joints one after another take about 4 minutes, but only joints without a good record need it.

**Noticing the stop.** Say the stop is 60° below level, where the load is 8.64 N·m. Going down, friction carries 0.609 + 0.119 × 8.64 = 1.64 N·m, so the motor holds 7.0 N·m. That can be wrong by half the friction (0.8), motor heat (5.5%, 0.5) and load spread (3%, 0.3): 1.6 N·m in all. Call it contact when the joint stands still **and** the motor torque is 5 N·m below the expected value. The order is then 5 / 400 = 12.5 mrad ahead, which takes 63 ms.

**Margin:** a slipped sensor reads at least 312 mrad wrong at the stop. The limit is 100.

**Where it fails:**

| Case | Result |
|---|---|
| Something in the way that is not the stop | Reads wrong, so it is refused. It passes only if the object stands exactly where the wrong reading expects the stop |
| Sticky gear | Can look like contact. The reading is then wrong and it is refused |
| Bent or loose stop | A small shift passes, a large one is refused. Nobody checks the stop itself |
| Leg that carries the robot, or an arm whose way down is blocked by its own body | **Cannot be done.** Hang or support the robot first |
| Brake that does not hold | The arm falls when the drive lets go after the test. Do it on the stop, where there is nothing left to fall |

### 4. Gravity: does the load fit the angle?

If the joint is one turn off, the load differs from the expected one by 7.19 N·m × |sin(q ± 12°)|. We must tell the two apart, so the error must stay below **half** of that.

| q from level | Smaller of the two differences | Half of it | Torque sensor, brake closed: error 1.2 | Motor current, standing still | Motor current, slowly up and down |
|---:|---:|---:|---|---|---|
| 0° | 1.49 | 0.75 | fails | 4.9, fails | 1.1, fails |
| 12° | **0** | 0 | fails | fails | fails |
| 30° | 2.22 | 1.11 | fails, just | 4.4, fails | 0.9, passes, just |
| 45° | 3.91 | 1.96 | passes | 3.8, fails | 0.8, passes |
| 60° | 5.34 | 2.67 | passes | 2.9, fails | 0.5, passes |
| 75° | 6.40 | 3.20 | passes | 2.0, passes | 0.3, passes |

- **Torque sensor with the brake closed** is the interesting one. The assumed flange sits after the gear, so gear friction does not matter and nothing has to move. Error: zero drift 0.7, bend 0.3, hysteresis 0.1, scale 0.1, together 1.2 N·m after a careful zero at set-up. It works from about **31° away from level**: sin(31.3° − 12°) = 0.33 = 2 × 1.19 / 7.19. Between −90° and +90° it is blind for 63 of 180 degrees, about a third.
- **Motor current at a standstill** is nearly useless. Friction can carry part of the load either way. At 45° the error is 1.5 × (0.609 + 0.119 × 12.2) = 3.1 for friction plus 0.055 × 12.2 = 0.7 for a hot motor, together 3.8 N·m, against 1.96 allowed. It works only beyond about 63° from level.
- **Slowly up, then down, and the average** cancels friction that is equal both ways. What is left is mainly motor heat, 5.5% of the load, and about 0.8% for the gear's uneven loss: (1/0.88 + 0.88) / 2 = 1.008. It works from about 28°. It needs the brake open. Cogging is left out, so the real figure is worse.
- **1 kg in the hand that nobody knows of** adds 9.81 × 0.4 = 3.92 N·m × cos q. At 45° that is 2.8 N·m, more than the 1.96 allowed. **The check then picks the wrong turn.**
- **An upright axis** (waist, some shoulder and hip joints) has no gravity torque. The check does nothing there.
- **A tilted robot** shifts the angle one for one. The tilt sensor and every joint before this one must be right first.

### 5. Two poses with torque: finding the angle without knowing the load

Measure the load at one pose, move by D, and measure again. The two values give both the size of the load and its angle, so an unknown weight no longer matters. A wrong motor constant also cancels, because it changes both alike.

At level, the worst place, torque errors of ±e that go opposite ways give an angle error of e / (A × tan(D/2)). A is the load at level. (From tan(angle) = (cos D − T2/T1) / sin D.)

With e = 0.5 N·m (our allowance) and A = 17.28 N·m, the error must stay below half a turn, 0.209 rad:

- tan(D/2) = 0.5 / (17.28 × 0.209) = 0.138, so D = 15.7° with **no** margin.
- With twice the margin D = 31°, which moves the hand by 0.4 × 0.54 = **216 mm**.

**It fails** with a light load: at half of A, 31° has no margin left. It fails if the elbow is wrong too. If the forearm makes 30% of the load, an elbow that is one turn off shifts the load's direction by atan(0.3 × sin 24° / (0.7 + 0.3 × cos 24°)) = 7.1°, over half of the 12° we have. Check the outer joints first.

**A 216 mm move with an unproven angle is worse than a slow move down to a stop.** We would not use this at start. It suits a set-up day.

## Which one catches what

| | One turn off | Between turns | Small, under 65 mrad | Needs memory | Opens the brake | Upright axis |
|---|---|---|---|---|---|---|
| Fit | no | **yes** | no | set-up offset only | no | yes |
| Memory | **yes** | yes | no | **yes** | no | yes |
| Parked on the stop | **yes** | yes | no | stop angle only | no | yes |
| Stop touch | **yes** | yes | no | stop angle only | yes | yes |
| Torque sensor, one pose | beyond 31° from level, load known | partly | no | load model | no | **no** |
| Current, up and down | beyond 28°, load known | partly | no | load model | yes | **no** |
| Two poses with torque | with a 31° move | partly | no | no | yes | **no** |
| Two poses without torque | **no** | no | no | no | yes | no |

## Findings

**1. The boards trust a slip near a whole turn, and the sums say this is common.**
- Value: 31% of evenly spread slips fit within ±65 mrad of a whole turn, about 29% of them harmful.
- Source: [boards.py](../../../../independent/commercial/joint/outside/boards.py), line 112 (turn is rounded to the nearest) and line 26 (limit 0.065 rad). Outcome on 16 of 16 machines: [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), line 101.
- Type: code reading and estimate. Confidence: high for the rounding, low for the 29% (slip angles are assumed even).
- Affects: topics/VIRTUALJOINT.md.

**2. moteus has the same blind spot in its own two-sensor mode.** It picks the nearer of two turns and sets its state to "homed". The code shows no limit on how badly the two sensors may disagree.
- Value: up to half a motor turn, 12° at our joint, is accepted without a message.
- Source: `independent/commercial/vendor/moteus/fw/motor_position.h`, `ISR_SetOutputPositionNearestHelper`, lines 1501–1583 (vendored copy). The option is documented in [encoders.md](https://github.com/mjbots/moteus/blob/main/docs/reference/encoders.md), `motor_position.output.reference_source`.
- Type: code reading. Confidence: high for this function. We did not search the whole firmware for a separate check.
- Affects: topics/STOPBOARD.md, FIRMWARE.md.

**3. The step 1 comparison can be made from outside.** moteus reports each configured sensor's own filtered position (registers 0x050, 0x052, 0x054) and which ones are valid (0x058). The host can set the nearest turn (0x130).
- Source: [registers.md](https://github.com/mjbots/moteus/blob/main/docs/protocol/registers.md), those entries.
- Type: maker's specification. Confidence: medium. We did not check that all of them update while the drive is stopped.
- Affects: topics/STOPBOARD.md.

**4. The drive can take over the load without a true joint angle.** Position "not a number" means "use the current position". **Trap:** if the position is left out altogether, moteus uses 0.0 and swings there, as fast as its limits allow.
- Source: [registers.md](https://github.com/mjbots/moteus/blob/main/docs/protocol/registers.md), register 0x020, and `independent/commercial/vendor/moteus/fw/bldc_servo_control.h`, lines 336–344.
- Type: maker's specification and code reading. Confidence: high for the order, medium for the result. The sag of 17 mm and 7 mm are hand sums, not runs.
- Affects: topics/STOPBOARD.md, power-up steps 4 and 5.

**5. A large machine-control maker uses the memory check.** Siemens saves the stop position, compares it with the position at power-up, and accepts it only inside a tolerance window. If it does not fit, an authorised person must confirm the real position, for example at a visible mark.
- Value: the tolerance is a machine setting, delivered as 0.01, in mm or degrees ([09/2011 edition, p. 8-391](https://cache.industry.siemens.com/dl/files/559/57024559/att_103854/v1/FBSIsl_0911_en.pdf)). The manual says to count play, twist, temperature and coarse resolution, the same list as ours. The pages do not say who sets it.
- Source: SINUMERIK 840D sl Safety Integrated manual, 12/2017, pages [91](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=91), [92](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=92) and [366](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=366), `$MA_SAFE_REFP_POS_TOL`.
- Type: maker's specification. Confidence: high that the method exists. It says nothing about our numbers.
- Affects: the new start check.

**6. A robot-arm maker reports movement while off as a fault.** Universal Robots code C161 is "Large movement of the robot detected while it was powered off". The page names two causes: the joints were moved, or the encoders do not work.
- Value: no size is given for "large".
- Source: [C161](https://www.universal-robots.com/manuals/EN/HTML/SW10_8/Content/prod-err-codes/topics/CODE_161.html).
- Type: maker's specification. Confidence: high for the code, none for the threshold.
- Affects: the new start check.

**7. Against us: a stored turn count can be the thing that is wrong.** A user reports that after a power cut one axis came back 360° off. The controller kept the turn count in a file of last seen positions. Deleting the file did not help. Moving the joint by hand did.
- Source: [forum thread 18694](https://forum.universal-robots.com/t/axis-3-absolute-position-offset-by-360deg-after-power-loss/18694).
- Type: user report. No maker's answer in the thread. Confidence: low, one case.
- Consequence: use memory only to refuse, and have a check that needs no memory.
- Affects: the new start check.

**8. Gravity can find joint offsets, but the published way is a calibration.** Ma, Hollerbach and Xu turned joints over their full range, pushed the others against their mechanical stops, and bolted on a known load in two positions by hand. They used joint torque sensors, not motor current. They fixed the first joint's zero at a mechanical stop.
- Value: 134.2° found for joint 2, 135.0° nominal. The authors do not call that the error. They expect less accuracy than from the usual methods.
- Source: [ICRA 1994, pages 2763–2767](https://users.cs.utah.edu/~jmh/Papers/Ma_ICRA94.pdf), sections 1 to 3, Tables 1 and 4.
- Type: measured, one hydraulic arm. Confidence: high for the method, low for carrying the accuracy over to us.
- Affects: COMMISSIONING.md.

**9. Friction at a standstill really does hide the load.** In bench logs of three small servos the joint sat 67–79% of the way to one edge of its friction band after lifting and 67–93% of the way to the other after lowering.
- Source: [LEGRATIO](../../topics/LEGRATIO.md#which-friction-reading-is-right), our analysis of Zenodo 25367741. We read our page, not the logs again.
- Type: measured, our analysis. Confidence: medium. Hobby servos, another gear type.
- Consequence: one motor current at rest is not a load reading.
- Affects: topics/WATCHMORE.md.

**10. Up and down cancels friction only if it is equal both ways.** US patent 11,161,242 B2 uses this average and says it does not work when friction differs by direction, as with hypoid gears.
- Value: no accuracy and no speed are given.
- Source: [US11161242B2](https://patents.google.com/patent/US11161242B2/en), background and formulas 7 to 13.
- Type: maker's claim in a patent. Confidence: medium. Nobody has measured our gear both ways.
- Affects: COMMISSIONING.md, power-up stroke.

**11. An end-stop search is ordinary practice, with a warning that fits us.** The Open Dynamic Robot Initiative moves each joint with a small torque until something stops it. It demands that no other obstacle can be hit first, and says the home position varies a little because the system is soft. No size is given.
- Source: [robot_fingers, Homing](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/homing.html).
- Type: maker's documentation. Confidence: high for the method. We found no published repeatability for a geared, gravity-loaded joint (two general searches, 2026-12-23).
- Affects: topics/BENCHDAY.md, step 3 above.

## Contradictions with our pages

| Page and line | It says | What we find |
|---|---|---|
| [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), 118 | A slip that is no whole turn was caught, "only once the brake was already open" | True of the model, but not necessary. In boards.py line 116 the judgement waits for "armed", 20 ms after the brake opens. The sum itself needs no open brake |
| VIRTUALJOINT, 11 and 118 | The danger is a slip of "about one motor turn" | Too narrow. **Any** whole number of turns passes |
| [STOPBOARD](../../topics/STOPBOARD.md), 241 | After reset the turn is set from the output angle | This is the step that swallows the slip. Nothing in the start list checks that angle first |
| STOPBOARD, 255 | A small motion is seen by both sensors | Good for a dead sensor. It cannot see an offset |
| [COMMISSIONING](../../COMMISSIONING.md), 106 | The power-up stroke noticed a wrong turn 11 of 12 times | Do not carry this to the heavy joint. Those joints were 8:1 to 10:1 and their turn is 36–45°. At 24° the gravity signal is sin 12° / sin 20° = 0.6 of the signal at 40° |
| [WATCHMORE](../../topics/WATCHMORE.md), 161 | Check the force sensor's zero at every start at a known angle | Fine as a **check**. If somebody uses it to **set** the zero, a slipped angle is hidden: at 45° up to 6.0 N·m would become "zero error". Prove the angle first |
| [ROBOTPACK](../../topics/ROBOTPACK.md), 210 | The sensor after the gear must set the turn before the motors are enabled | Right, but it needs a second witness |

## What remains unknown

- **How often a magnet slips, and by how much.** Everything about "29%" hangs on this. A magnet holder that can only fit one way would remove most of the problem. See the neighbouring page on sensors.
- **Whether the brake really holds the motor still for days.** The mayr manual B.8981.EN (saved text) gives no creep and no figure for play between rotor and hub.
- **Real friction, play and stiffness.** All three are estimates.
- **Whether the last angle can still be saved when the battery is pulled.** The board lives behind the fuse and before the branch switch, so it survives a branch cut, not a lost battery.
- **How often step 2 refuses a healthy joint.**
- **How exactly a soft or padded stop repeats.** HOLDARM asks for padded stops. Padding of a few millimetres is fine at 100 mrad = 40 mm at the hand, if the stop acts that far out.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Two comparisons with the brake closed**
- Question: do steps 1 and 2 catch every harmful slip, with no false refusal?
- Why: this fault passed on 16 of 16 machines.
- Method: add both sums before the brake opens in the virtual joint. Play slips evenly over ±180°, plus healthy starts, starts after a fall, and an old record.
- Expected by hand: about 69% caught by step 1 and the rest over 276 mrad by step 2. No healthy refusal except after a fall. Slips under 107 mrad may pass.
- Would change our minds: one harmful slip passes with a clean record, or a healthy joint changes by more than 100 mrad.
- Load: light. Priority: **1**.

**B. Take over the load with a wrong angle, then touch the stop**
- Question: does the arm stay up when the load guess is one turn wrong?
- Why: step 3 rests on it.
- Method: virtual joint with an end stop added. Slip ±1 turn, poses from −60° to +60°, friction 0.5 to 1.5 times, one obstacle on the way.
- Expected: hand moves 7 mm at brake opening, 17 mm without a guess. Contact seen within about 0.1 s.
- Would change our minds: more than 25 mm, or a false contact on a healthy machine.
- Load: heavy (the model has no end stop yet). Priority: 2.

**C. Torque sensor with the brake closed**
- Question: is the real error below 1.2 N·m after days and warm-up?
- Why: it would add a witness that needs neither memory nor motion.
- Method: first joint, arm on a support that catches it, known weight, five angles, repeated over a week.
- Expected: the right turn beyond 31° from level, wrong or unsure inside.
- Would change our minds: more than 2 N·m error at 45°.
- Load: hardware. Priority: 3.

**D. Does the parked joint stay where it was?**
- Question: how far do both sensors change overnight with the load on the brake?
- Why: it sets the limit of step 2.
- Method: load on, support just below the arm, power off, read both sensors before and after. Ten nights, one with a temperature change.
- Expected: under 36 mrad at the joint.
- Would change our minds: over 70 mrad, or motor movement that grows every night.
- Load: hardware. Priority: 2.

**E. Repeat the stop touch**
- Question: how well does the stop angle repeat, cold and warm, soft and hard?
- Method: 50 slow touches at 0.2 rad/s with a guard around the arm and nobody in reach.
- Expected: spread of a few mrad on a hard stop.
- Would change our minds: over 50 mrad.
- Load: hardware. Priority: 3.

**F. Turn the magnet on purpose**
- Question: does the whole check refuse a real slip?
- Method: power off, arm on its lower stop. Turn the magnet holder by 24°, by 12°, and by 3°. Start.
- Expected: 24° refused by step 2, 12° by step 1. 3° (52 mrad) may pass, depending on play and twist.
- Would change our minds: 24° passes.
- Load: hardware. Priority: 1 on the first bench day with a joint sensor.

## Sources

| Opened | What we read |
|---|---|
| VIRTUALJOINT, COMMISSIONING, PARTS | All |
| PACKAGE | Lines 1–150 |
| STOPBOARD, HOLDARM, WATCHMORE, LEGRATIO, RECOMMENDATION, ROBOTPACK, CLAIMS | Start list, handover, force zero, friction band, and lines found by search |
| data.py, sensors.py, boards.py, faults.py | Inputs, sensor error, turn rounding, limits, slip cases |
| moteus: motor_position.h, bldc_servo_control.h, registers.md, encoders.md, dual-encoders.md | The functions and entries named above |
| ODrive endstops.rst | First part only: homing uses a switch on an input pin. Not used in the sums |
| MPS MA600 data sheet, saved text | Accuracy and drift table |
| ATO torque flange page, saved text | Zero, bend, hysteresis, creep, drift, yearly stability |
| mayr B.8981.EN, saved text | Torque table and notes on page 15, brake test on page 25, search for play and hand release |
| Ma, Hollerbach, Xu, ICRA 1994 | Pages 2763–2767, scanned text |
| Siemens 840D sl manual | Pages 91, 92 and 366, through a page reader |
| Universal Robots C161, joint zeroing page, forum thread 18694 | Whole pages, through a page reader |
| Open Dynamic Robot Initiative, Homing | Whole page, through a page reader |
| US 11,161,242 B2 | Google Patents text, through a page reader |

**Could not open:** the thread at dof.robotiq.com/discussion/448 on the small start-up move of Universal Robots arms (timed out). A search excerpt mentions it, so it is not used as evidence. The patent office's scan of US 11,161,242 has no readable text.
