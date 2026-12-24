# How a wrong order gets through our own design, and the fewest checks that close the gaps

**Answer.** Our boards ask "does the joint do as ordered?" They hardly ever ask "is this a sensible order?" So an order passes if it is on time and smooth, whatever angle it asks for. Reading the code gave thirteen ways through. Five small checks close or bound most of them. **None of the five finds a smooth, steady drift.** They only limit where it can go.

1. **The permission proves that something is sending, not that somebody is planning.** The drive renews it for any number, also an old one. A repeated order keeps the drive on for ever.
2. **An order counter does not help against drift.** VIRTUALJOINT suggests it for that. A drifting plan counts perfectly.
3. **The paper stop board's program has no angle range rule and no order counter.** The virtual joint has the range rule, but its range is set to a thousand million radians.
4. **An order whose angle is "not a number" blinds the board, while the drive accepts it.** It then follows the speed in the order. Only our rule for speeds over 1.5 rad/s is left.
5. **Our checks demand a smooth planner.** A published walking program steps its targets 50 times a second and always sends speed zero. Our jump rule would probably stop it.

Everything about our joint is code reading, our simulation or a hand sum. Nothing was built, run or measured for this page. Written 2026-12-23.

## Words

- **Order:** one message to a drive: mode, angle, speed, extra torque, permission. 500 a second in our model.
- **Stale:** right once, but too old now. **Drifting:** each order is close to the last, yet the whole plan runs away.
- **Permission:** a time limit in the order. The drive lets go when it ends, 20 ms in our settings.
- **Order number:** a counter written by the planner, one step for every 2 ms of plan.
- **Echo:** the order repeats a clock reading that the drive sent in its last answer.
- **Extra torque:** the torque the order adds to what the drive's angle loop makes, mostly to carry the load.

## The way of an order

| Step | What is checked there today | What is not |
|---|---|---|
| Planner works out angle, speed, extra torque | nothing | everything |
| Sending loop puts it on the bus | nothing | whether the plan is new |
| Bus | the frame's own checksum | a wrong value put in before the checksum |
| Drive | permission time over zero | order number, age, range (switched off in the joint), speed |
| Stop board, simulated | joint against order; with WATCHMORE's rules also number and jump | age, range, extra torque, all other fields |
| Stop board, written firmware | joint against order | the same, **and number and jump** |

## Every way through that we found

"Hand" is at 0.4 m. Hand sums are under the table. "New check" uses the letters of the next section.

| # | Wrong order | Why it passes today | What it can do | New check |
|---:|---|---|---|---|
| 1 | Same order repeated for ever | The drive renews permission for any number. Today's board noticed 3 of 16 runs. WATCHMORE's number rule, not in any firmware yet, noticed 16 of 16 | Arm stops following: up to 182 mm (our simulation) | B |
| 2 | Plan hangs, sending loop counts on | Number, time and jump all look good | Up to 399 mm behind (our simulation) | D if it hung in motion. Else nobody |
| 3 | Every order late by the same time, under about 18 ms | No gap, no old number. Nobody knows how old an order is | 45 mm behind at top speed | C |
| 4 | Delay that grows slowly | The same | The same, up to the queue's length | C |
| 5 | Old and new orders in turn (two senders) | The rule wants two old ones in a row. The drive obeys both | Arm hangs between two plans, up to about 40 mm from each | B |
| 6 | Smooth drift, angle and speed agree | Nothing to compare with | No end inside the simulated time | E only bounds it |
| 7 | Angle runs away while the speed field says zero | The jump rule allows 0.02 rad per order: 10 rad/s | As 6 | D |
| 8 | Angle right, speed field wrong | The board looks at speed only if the joint moves further away | About 39 mm at 2.5 rad/s wrong | D |
| 9 | Extra torque wrong | "Motor torque against plan" compares with the **order's own** torque | 1 mm for each N·m, up to about 36 mm | E |
| 10 | Angle is "not a number", or only a speed is sent | Firmware ignores the frame. Simulated rules compare with it, and every such comparison is "no alarm" | Moves up to 1.5 rad/s, 0.6 m/s at the hand, with no end | A |
| 11 | Order holds other fields: weaker gains, less torque, "ignore range", fixed voltage | The board does not read them | Weak or open-loop motor. Not worked out | A |
| 12 | Order sent without a number | Both number rules then switch off by themselves | They protect nothing, and nobody is told | A |
| 13 | Permission time itself wrong | The drive takes whatever stands in the order, up to 65.5 s | Only if the maker's 50 ms limit is wrong too: drive holds or runs on for a minute after the computer dies (corrected after REVIEW.md). The board still acts after 100 ms | A, B |

**A fourteenth is known already:** a joint sensor that slipped while off fools computer and board alike. No check on orders can see it.

### The hand sums

- **#3, how much delay passes.** Permission lasts 20 ms and orders come every 2 ms. When a delay D begins there is one gap of 2 ms + D. It passes if D < 18 ms. Hand: 6.25 rad/s × 0.018 s × 0.4 m = 45 mm.
  - *Check against our simulation:* delays were drawn from 5 to 50 ms. (50 − 18) / 45 = 71 % should stop, or 11.4 of 16. The table says 11 of 16, all by permission.
- **Top speed of healthy work:** the plan moves 1 rad in 0.3 s. Its peak is 1.875 × 1 / 0.3 = 6.25 rad/s.
- **#5:** with orders D apart and the arm in the middle, each error is D / 2. The rule needs 0.10 rad, so D up to 0.20 rad passes: 0.10 rad × 0.4 m = 40 mm.
- **#7:** 0.02 rad / 0.002 s = 10 rad/s.
- **#8:** the joint's stiffness is 400 N·m/rad. Turning mass is 0.18 + 5.69e-4 × 15² = 0.308 kg·m². Damping is 1.4 × √(400 × 0.308) = 15.5 N·m·s/rad. A speed wrong by 2.5 rad/s pushes with 39 N·m and moves the joint 39 / 400 = 0.097 rad, or 39 mm. This leaves out the drive's own path smoothing, so it is rough.
- **#9:** error X settles at X / 400 rad, so X × 0.4 / 400 = 1 mm for each N·m. A sudden X also gives a speed peak of about 0.041 × X rad/s (same stiffness and damping, damping ratio 0.7). The 1.5 rad/s rule then acts at about 36 N·m. A slow rise would pass up to 40 N·m, the 0.10 rad rule.

## The smallest set of checks

In order of value. All limits are **our estimates by hand** for this one joint.

| Check | Where | Limit | Finds | Cost | False-stop risk |
|---|---|---|---|---|---|
| **A. Only known fields.** A frame to a running drive must hold exactly: mode 10, angle, speed, extra torque, permission, number, echo. All finite. Permission exactly 20 ms | Board. Same test in the sending library | none to tune | #10, 11, 12, 13 | program only | Near zero in work. **Certain** if somebody opens a set-up tool on a live robot, and that is right |
| **B. The number must move on.** The drive throws away an order whose number is not 1 to 10 ahead, and does not renew permission. The board counts +2 for an old one, −1 for a good one, and stops at 4 | Drive and board | see left | #1, 5 | No new bytes: the permission register already carries a 16-bit number. One firmware change | Two old in a row stop, as in WATCHMORE. One late order in 100 never reaches 4. **See the wrap trap below** |
| **C. Echo.** The planner copies the drive's latest step count from its last answer. Board: count now − count in the order | Board | 14 ms, two in a row | #3, 4, also 1 | about 7 bytes in each order, estimate | Normal age 2 to 3 ms. An order 8 ms late: about 10 ms. That plus one lost answer: 12 ms |
| **D. Speed and angle must agree over time.** Add up (angle step − mean speed × 2 ms), forget with 0.1 s | Board | 0.02 rad in the sum. Keep 0.02 rad for one step | #2 in motion, 7, 8 | program only | Healthy smooth plan: under 0.0001 rad, so 0.5 % of the limit. **Very high for planners that step** |
| **E. A box.** Range, order speed, extra torque | Board, from its own stored limits | Range with room to stop. 7.5 rad/s. 45 N·m | bounds #6 and 9 | program, and one table a joint | Range: nearest healthy approach about 60 % by hand. Speed: 83 %. Torque: 82 % |

**Three rules for B.** A "stop" order is always obeyed, whatever its number. After a stop, the first accepted order sets the counter anew, so old messages must be flushed before a restart. And the number must be read before the rest of the frame is used.

**D replaces the jump rule** of WATCHMORE. B replaces its number rule.

**Reaction.** A, D and E: drive off and brake, because the drive would chase the wrong order. WATCHMORE's simulation found that for jumps (13 against 26 mm in the middle). B and C: brake while the drive holds.

### Why these limits

- **D, how fast.** A plan frozen at speed v grows the sum as v × 0.1 s × (1 − e^(−t / 0.1 s)). At 1 rad/s it passes 0.02 after 22 ms, with the hand 9 mm behind. At 6.25 rad/s it takes two orders. Below 0.2 rad/s it never gets there.
- **D, healthy error.** The mean-speed rule is wrong by jerk × step³ / 12. The jerk of the fastest plan is 60 / 0.3³ = 2,222 rad/s³. That gives 1.5e-6 rad an order, and under 1e-4 rad for the 50 orders before the sum forgets.
- **E, range with room to stop.** Stop when angle + speed² / (2 × 100 rad/s²) leaves the range. At 6.25 rad/s that is 0.2 rad ahead. A 0.3 s move that ends exactly on the limit uses at most about 60 % of what is left. By hand at four points: 52, 60, 57 % at 0.6, 0.7 and 0.8 of the time, and 39 % at half time.
- **E, extra torque.** Healthy: 17.3 for the load + 64 rad/s² × 0.308 = 19.7 for speeding up, so 37 N·m. 45 leaves room for no more than 8 N·m of payload, about 2 kg in the hand. **It is a weak check.** #9 up to 28 N·m stays hidden at a level arm.

### The wrap trap: today's number rule would stop a healthy robot

`rules.c` calls an order old when its number is not **greater** than the last one. A counter must wrap at some point.

| Number stored as | Goes wrong after, at 500 a second |
|---|---|
| 16 bits, as in the permission register | 65,536 / 500 = **131 s** |
| Float | 16,777,216 / 500 = 33,554 s = **9.3 hours**. Above that, neighbouring numbers round to the same value, and soon three in a row are equal |
| 32-bit whole number | 2,147,483,648 / 500 s = 50 days |

The study used a 64-bit float in the simulator, so it could not see this. **Compare the difference inside 16 bits instead:** (new − old) mod 65,536 must be 1 to 10.

### What the five still miss

- **Smooth drift inside the range.** The range of the healthy jobs is about 2 rad, or 0.8 m at the hand. So the box protects the machine, not a person beside it.
- **A plan that hangs while the arm is meant to stand still.** The orders are the same as in a healthy hold.
- **A wrong goal,** planned well.

**One idea for drift, not in the minimum:** the planner announces the goal and end time of each move in a separate message. The board keeps every order between start and goal, and within 0.02 rad when holding. A drift of 0.2 to 1 rad/s would show after 100 to 20 ms. It finds errors made *after* the goal was chosen, such as a bad sum in the path program. It does not suit a robot that balances, because there the goal changes all the time.

## What it would change in our design

1. **Put the number into the permission register now.** The field exists. Change the drive's rule from "any number renews" to "only a newer number renews". It needs the same review as the other patches.
2. **Add A, the wrap-safe B, D and E to the stop board's program.** They need no part and no wire. The number and jump rules are not in that program at all today.
3. **Ask the drive for its step count in every answer, and echo it.** The board's program already reads that register (0x1e0).
4. **State a rule for planners:** one new angle, speed, number and echo for every bus cycle, all from the same calculation.
5. **For a learned walking program,** put a path smoother between it and the bus. Then number the *walking program's* steps too, or a hang hides behind the smoother.
6. **Say in RECOMMENDATION that limits bound drift but do not find it.**

## Findings

**1. Old numbers renew the permission.**
Value: with no trip pending, `Arm()` accepts any number and sets the time again. "Fresh" matters only after a trip.
Source: `studies/patchreview/patches/0102-permission-latch.patch`, function `Arm`; the original is in `firmware/patches/ext_reflex.patch`.
Type: code reading. Confidence: high, the function is ten lines. Affects: topics/WATCHMORE.md, topics/PATCHREVIEW.md, FIRMWARE.md.

**2. The simulator hides this gap from any future test.**
Value: the level-1 door raises the permission number itself for every order (`++joint.number`), also for a repeated old one.
Source: `joint/image/build.py`, line 65.
Type: code reading. Confidence: high. Affects: any test of check B in the drive. The number must come from the order first.

**3. The permission time has no upper limit in the drive.**
Value: lower 16 bits in ms, so up to 65,535 ms.
Source: as finding 1. Type: code reading. Confidence: high. Affects: topics/PATCHREVIEW.md.

**4. The range rule is off in the joint and missing in the firmware.**
Value: range −1e9 to +1e9 rad in the joint. The reason `W_LIMIT` is in the firmware's list, but `stopboard.c` never uses it.
Source: `joint/outside/part.c`, line 8; `studies/boardfirmware/fw/stopboard.h`, line 27.
The maker's own range is off too: `adapters/moteus/adapter.cc`, line 164, and `joint/image/chip.py`, line 58.
Type: code reading. Confidence: high. Affects: topics/STOPBOARD.md, topics/BOARDFIRMWARE.md.

**5. The drive has a range limit, but it has holes for our use.**
Value: `servopos.position_min` and `position_max` hold the target inside a range. An order can switch them off with register 0x02d. They count in the drive's own turns, and it can wake up one motor turn off (24° at the joint).
Source: moteus `docs/protocol/registers.md`, 0x02d; `docs/reference/configuration.md`; `fw/bldc_servo_position.h`, lines 800–820.
Type: maker's documentation and code. Confidence: high. Affects: check E belongs in the board, with the drive's limit as a second fence.

**6. An order without an angle blinds the board.**
Value: moteus reads "not a number" as "stay where the target is", then moves on at the ordered speed. Our firmware wants a finite angle **and** speed as floats, else it skips the order. After 20 ms the "off its path" rule sleeps. The host still counts as alive. Speeds up to 1.5 rad/s then pass.
Source: moteus `docs/guides/control-modes.md` (velocity mode) and `fw/bldc_servo_position.h`, lines 676–700; our `stopboard.c`, functions `hear` and `watch`.
In the simulated rules, `rules.c` line 31 compares "not a number > 1", which is false.
If the speed is "not a number" too, the drive takes it as zero and the arm only stops following.
The order must also carry permission, so this is a fault of our own sender. A maker's tool sends none, and its motion ends within 20 ms.
Type: code reading. Confidence: high for the logic, medium for the size of the motion. Affects: topics/BOARDFIRMWARE.md, topics/WATCHMORE.md.

**7. The jump rule trusts the speed field and forgets at once.**
Value: up to 0.02 rad an order, without end: 10 rad/s.
Source: `studies/watchmore/rules.c`, lines 28–33. Type: code reading and hand sum. Confidence: high. Affects: topics/WATCHMORE.md.

**8. "Motor torque against plan" cannot see a wrong plan torque.**
Value: the comparison is ratio × the order's extra torque, limit 60 N·m.
Source: `rules.c`, lines 38–42. Type: code reading. Confidence: high. The 36 mm is a hand estimate, medium. No fault in the joint's list plants this. Affects: topics/WATCHMORE.md, `joint/cases/faults.py`.

**9. A maker of robot arms does check orders on arrival, and it false-stops on lost messages.**
Value: Franka stops a motion when commanded values jump too far between cycles. Its guide names two causes: a real jump, or lost network packets. After a loss the robot assumes constant acceleration.
Source: [Franka troubleshooting](https://frankarobotics.github.io/docs/troubleshooting.html); [`rate_limiting.h`](https://raw.githubusercontent.com/frankarobotics/libfranka/main/include/franka/rate_limiting.h), comment at `kTolNumberPacketsLost`.
Type: maker's documentation and code. Confidence: medium, read through a page summariser. Affects: supports checks D and E, and WATCHMORE's choice of the number as the clock.

**10. That maker's limits are far tighter in acceleration than ours can be.**
Value: Franka FR3: 2.62 to 5.26 rad/s, 10 rad/s², 5,000 rad/s³. Our fastest plan needs 6.25 rad/s, 64 rad/s² and 2,222 rad/s³.
Source: [robot specifications](https://frankarobotics.github.io/docs/robot_specifications.html), joint limits.
Type: maker's specification against a hand sum. Confidence: medium. Affects: check E. Copying an arm's limits would stop our healthy work.

**11. A published walking program breaks our order rules.**
Value: new target every 0.02 s; target = default angle + 0.25 × network output; speed field always 0.
Source: Unitree [`deploy_real.py`](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/deploy_real.py) and [`g1.yaml`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/configs/g1.yaml).
By hand: a change of 0.08 in the network's output moves the target 0.02 rad, our limit. Its 20 ms step also equals our whole permission.
Type: code reading, through a page summariser. Confidence: medium. How large its steps really are is unknown. Affects: topics/WATCHMORE.md, and every page that plans walking.

**12. How often robots get wrong orders is unknown.**
One web search for field reports of replayed or invalid commands gave no counted rate. That is a thin search, so it shows little. Type: search result. Confidence: low.

## Contradictions with our pages

| Page, line | It says | The source says |
|---|---|---|
| topics/VIRTUALJOINT.md, 117 | A counter in every order, and limits for angle and speed, could help against drifting orders | A counter does not see drift. Limits only bound it: a 0.2 to 1 rad/s drift is slower than healthy work |
| topics/WATCHMORE.md, 29 | "Today there is none" (a running number) | The permission register already carries a 16-bit number. Nobody checks that it moves on |
| topics/WATCHMORE.md, 125 | Two old numbers in a row are an alarm | True. But with a 16-bit number the written comparison stops a healthy arm after 131 s |
| topics/WATCHMORE.md, 217 | Longer gaps end the permission | True for gaps. A steady delay up to about 18 ms makes one short gap and then none |
| topics/VIRTUALJOINT.md, 22 | The drive lets go 20 ms after the last order | After the last order *of any age*. An endlessly repeated one keeps it on |
| `joint/outside/boards.py`, list `WHY` | Lists "joint outside its range" as a reason to stop | It can never happen with the range that is set |
| RECOMMENDATION.md, 115 | The arm needs limits on what the computer may order | Right, but it reads as if limits would find drift |

## What remains unknown

- Whether a robot computer ever sends such orders, and how often.
- How late real orders are. "One in a hundred, 2 to 8 ms" is our assumption, and checks B and C lean on it.
- How the drive's own path smoothing treats two streams in turn (#5) or a wrong speed (#8).
- What the fixed-voltage and fixed-current fields do on this joint (#11). We read only the maker's short description.
- Limits for a joint in a leg, where the load depends on the other joints.
- Whether a moteus answer has room for the step count at every bus rate we want.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**1. Do the five checks stay quiet?**
Why: false stops decide whether they get built. Method: add A to E to `rules.c`, play the stored healthy recordings, then 28 fresh machines with late orders.
By hand: D under 1 % of its limit, speed 83 %, torque 82 %, echo age up to 12 of 14 ms.
Changes our minds: any healthy machine stopped, or anything over 90 %. Load: light for recordings, heavy for fresh machines. Priority: high.

**2. Plant the missing wrong orders.**
Why: ways 4, 5, 7, 8, 9, 10 and 12 are in no fault list. Method: seven new kinds on the joint's bus, 16 machines, today's board against the new checks.
By hand: today nearly all pass; hand up to 36 to 40 mm for 5, 8 and 9. New: noticed within 2 to 25 ms, except a small extra torque.
Changes our minds: today's board already stops most of them. Load: heavy. Priority: high.

**3. Does the counter survive its wrap?**
Why: a stop after 131 s is a bad first day. Method: a small test that feeds numbers 65,530 to 5 to today's rule and to the 16-bit difference.
By hand: today's rule alarms on the second order after the wrap. The new one stays quiet. Changes our minds: nothing likely. Load: light. Priority: high, and it belongs in the tests.

**4. Drive throws away old orders.**
Why: it is the only check that still works when the board is dead. Method: patch `Arm`, take the number from the order in the level-1 door, then repeat one order.
By hand: drive off 20 ms after the last new number. Changes our minds: healthy late orders lose permission. Load: light to build and play one case. Priority: medium.

**5. How late are real orders?**
Why: it sets checks B and C. Method: a computer and a bare drive on a bench supply, no motor. Log echo age for an hour with the computer busy.
By hand: 2 to 3 ms, rare peaks. Changes our minds: more than 1 in 10,000 orders over 10 ms. Load: hardware. Priority: high once a drive is here.

**6. Announce the goal.**
Why: the only idea here that finds smooth drift. Method: add start, goal and end time to the job, keep orders between them, play "orders drift away".
By hand: noticed after 20 to 100 ms, hand about 8 mm off plus the stop. Changes our minds: healthy jobs need a new announcement so often that it is only a second order. Load: heavy. Priority: medium.

## Sources

**Opened, in our repository** (paths under `independent/commercial/` unless they begin with topics):

- topics/WATCHMORE.md and topics/VIRTUALJOINT.md: read whole. RECOMMENDATION, PATCHREVIEW and BOARDFIRMWARE: single lines.
- `joint/host.py`, `core.py`, `drives.py`, `outside/boards.py`, `outside/data.py`, `outside/part.c`: order path, limits, joint values.
- `joint/cases/faults.py`, `play.py`, `work.py`, `results/level1-confirmation.md`: which wrong orders were planted, healthy moves, results.
- `joint/image/level1.py`, `settings.py`, `build.py`: how permission is given in the simulation.
- `studies/watchmore/rules.c`, `rules.py`, `fit.py`, `results/chosen.json`; `studies/watcher/watcher.c`: the rules.
- `studies/boardfirmware/fw/stopboard.c`: bus reading and motion watcher.
- `firmware/patches/ext_reflex.patch`, `0001-hooks.patch`; `studies/patchreview/patches/0102-permission-latch.patch`: the permission.

**Opened, maker's source in our copy (moteus `dfd74db`):** `docs/protocol/registers.md`, `docs/guides/control-modes.md`, `docs/reference/configuration.md`, `fw/bldc_servo_position.h`, `fw/bldc_servo_control.h`, `fw/moteus_controller.cc`: order fields, "not a number", range limits. Parts only.

**Opened on the web, through a page summariser:** Franka troubleshooting, Franka robot specifications, `rate_limiting.h`, Unitree `deploy_real.py` and `g1.yaml`. Also the abstract page of [arXiv 2608.19740](https://arxiv.org/abs/2608.19740) on protective stops of a Franka arm: it blames timing jitter of the outside control loop, without numbers there.

**Could not be opened:** Franka's libfranka guide and its network requirements page (not found); a libfranka page on docs.ros.org (refused). Search results say the arm stops after 20 lost packets in a row. **Unverified,** so it is not used above.
