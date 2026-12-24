# Prior art 1: how long is a healthy stop?

**Answer: mostly known. Leaving out the slowing torque is a textbook omission, and measurements on a geared industrial robot agree. Fixing it should shorten our simulated stop from 62.9 mm to about 48 mm. Nobody else can publish that exact number, because it depends on our brake and gear. Shrink the job to a short check of the repair. Do not run it as research.**

*2026-12-23, challenged the same day. Nothing here was run or built. All project numbers are simulation or hand estimates.*

## The question

Copied from [the queue](../QUEUE.md), light list, rank 1:

> **How long is a healthy stop?** Decides whether any published stop distance may be quoted. Method: planned stop while lowering, with and without the slowing torque in the order. Middle machine, then machines 11 and 14. By hand: 40 to 55 mm instead of 62.9 mm, at 34 to 39 A. Changes our mind: less than 3 mm shorter.

**Words.** *Feedforward:* torque sent because the plan needs it, before any error appears. *Planned stop:* the robot computer slows the arm while the brake closes. *Slowing torque:* inertia times the planned deceleration. *Twist:* how far the gear winds up under load, like a stiff spring.

## What is known, and what is not

| Part of the question | Status | Why |
|---|---|---|
| Should the order carry the slowing torque? | **Known: yes** | Textbook control, two drive makers' firmware, measurements on real arms |
| Does leaving it out lengthen our stop? | **Known: yes** | Follows from the control law |
| By how much, for our joint? | **Estimated:** about 16 mm, likely 11 to 19, accept 8 to 23 | Hand sum below; gear twist is the main doubt |
| Is 40 to 60 mm normal for a robot arm? | **Partly known** | Real arms publish longer stops, under different conditions |

## Findings

**1. A controller without the right torque needs an error to make it.**
- **Value:** steady error = missing torque / position stiffness. The course gives it for gravity: m g r cos θ / Kp. The same division holds for any steady missing torque.
- **Source:** [Modern Robotics, 11.4 part 2](https://modernrobotics.northwestern.edu/nu-gm-book-resource/11-4-motion-control-with-torque-or-force-inputs-part-2-of-3/). [Part 3](https://modernrobotics.northwestern.edu/nu-gm-book-resource/11-4-motion-control-with-torque-or-force-inputs-part-3-of-3/) adds the planned acceleration, and warns that a poor model can do worse than plain feedback.
- **Type, confidence:** textbook; high. **Affects:** `independent/commercial/joint/host.py`, line 40.

**2. A geared robot has been measured with and without it.**
- **Value:** a KUKA KR300 with 150 kg at the tool. The same feedback controller ran without and with torque from a rigid model:

| Mean angle error, degrees | Joint 1 | Joint 2 | Joint 3 |
|---|---:|---:|---:|
| Feedback only | 0.087 | 0.020 | 0.106 |
| With rigid-model torque | 0.052 (-40%) | 0.018 (-10%) | 0.034 (-68%) |
| With gear twist in the model too | 0.044 | 0.023 | 0.024 |

- **Source:** [Weigand and others, arXiv 2101.04992](https://arxiv.org/pdf/2101.04992), Table 1 and text, pp. 8-9. The last row also uses a changed feedback controller.
- **What differs for us:** that model carries gravity, friction and inertia together. The paper does not separate inertia. It tests a smooth path, not a stop.
- **What it teaches:** the simple rigid model gives most of the gain. One joint hardly gained, so the size does not transfer.
- **Type, confidence:** measured, ten repeats; high for the direction, low for our size.
- **Older support:** on a direct-drive arm (no gear), errors also fell as more dynamics were added. [IEEE Transactions on Robotics and Automation, 1989, abstract](https://research.ibm.com/publications/experimental-evaluation-of-feedforward-and-computed-torque-control). Full paper not read.

**3. moteus already has this function, switched off. It also has a trap.**
- **Value:** `servo.inertia_feedforward` is 0 by default. Torque = 2π x planned acceleration in turns/s² x this value. The maker describes it for short moves, where the normal control cannot track well. Our stop is such a move.
- **For us:** 0.308 kg m² / 15² = 1.37e-3 kg m² at the motor. At 1,500 rad/s² that gives 2.05 N m, the same as the repair.
- **It can work with our moving target.** Our stored firmware accepts an acceleration in each order (register 0x02e). With no limits set, that value goes straight to this function. So there are two clean ways: send the torque, or send the acceleration and set the inertia. **Never both,** or the torque counts twice.
- **The trap:** the stock acceleration limit is 50 turns/s², and it applies when an order gives none. At 15:1 that is only 50 x 2π / 15 = **21 rad/s² at the joint**. Our stop plan needs 100, and the normal move peaks at 36. A stop held to 21 rad/s² would take 4.69² / (2 x 21) = 0.52 rad, about **210 mm** without the brake. Our model raises the limit to 100 rad/s² in `data.py`. A real board needs the same setting, or a negative limit in the order, which switches it off.
- **Source:** vendored moteus at `dfd74db`: `docs/reference/configuration.md:64-109`, `docs/protocol/registers.md:436-487`, `fw/bldc_servo_control.h:288` and `:1348`, `fw/bldc_servo_position.h:671-674`, `fw/bldc_servo_structs.h:624`.
- **Type, confidence:** code reading; high. We did not check which released firmware first has register 0x02e.

**4. ODrive has a similar setting, also zero by default.**
- **Value:** `controller.config.inertia`. Its manual says it must change with the load. In the code we read, it acts on the drive's own trapezoid path.
- **Source:** vendored ODrive, `docs/control-modes.rst:90`; `Firmware/MotorControl/controller.cpp:265`.
- **Type, confidence:** code reading; high.

**5. Published stops of real arms are longer than ours.**

| Arm | Stop | Shoulder result | Source |
|---|---|---|---|
| Rainbow, 7 models | Category 1 (slowed under power) | averages 140 to 359 mm, 0.28 to 0.35 s | [maker's table](https://rainbowrobotics.github.io/rb_cobot_docs/manual/appendix/stopping_time_distance) |
| Doosan A0509 | Category 0 (power removed at once) | 0.545 rad, 309 ms | [maker's table](https://manual.doosanrobotics.com/en/user-manual/3.5.0/2-a-series/a0509-s-stop-category) |
| Elite EC66 | Category 0 | 0.60 rad, 500 ms | [manual, p. 63](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=63) |

- **Conditions:** full speed and reach, with load; downwards for all three shoulders. Rainbow and Doosan give no speed in rad/s. Elite prints 180 with the unit damaged, most likely degrees per second.
- **Compare as an average slowing, v² / 2θ:** ours is 4.69² / (2 x 0.157) = 70 rad/s². Elite is 3.14² / (2 x 0.60) = 8 rad/s². Doosan, from 2θ / t², is about 11 rad/s².
- **What it shows:** our stop is six to nine times harder than those two. At the hand, the plan alone is 100 x 0.4 = 40 m/s², about 4 g. Our short distance comes from choosing a hard stop, not from a better design.
- **Type, confidence:** Rainbow is measured by the maker, three tries per joint. The other two pages describe maker's tests. High for the tables, low as a check on us. The averages are our estimates.

**6. The usual way to report a stop is settled.**
- **Value:** distance runs from the stop signal to complete rest. Doosan tests category 1 at 33, 66 and 100% of speed, and says the results reflect the worst case.
- **Source:** [Doosan, measurement methods](https://manual.doosanrobotics.com/en/user-manual/3.5.0/2-a-series/measurement-methods-and-conditions), which cites ISO 10218-1:2011. We did not read the standard.
- **For us:** always quote speed, load, reach, and "from the stop signal".
- **Our stored case is a lucky moment.** The stop at 0.75 s is heard exactly on an order tick. At a random moment the order waits up to 2 ms more. That adds up to about 3 mm (0.2 rad/s more speed at the brake).
- **Type, confidence:** maker's method, high; the 3 mm is an estimate, medium.

**7. Our brake's own manual says it is not for routine stops.**
- **Value:** the mayr 8981 is for holding, with a limited number of emergency stops. The manual calls it "Not suitable for cyclic STOP braking actions".
- **Energy is not the problem.** Size 80 may take 200 J in one stop. Its wear table gives 1,000 stops at that work, up to 2,500 rpm. Our stop puts about 2 J into it, from about 480 rpm.
- **Source:** mayr B.8981.EN, 23-11-2023, sections 5.2.3 (p. 16) and 6.1 (p. 19), read from our stored copy, `docs/datasheets/library/mayr-b.8981.en_23-11-2023.pdf`. The maker's [product page](https://www.mayr.com/en/products/safety-brakes/roba-servostop) was not opened.
- **Another maker agrees:** Beckhoff calls its motor's holding brake unsuitable for service braking, with at most 2,000 emergency stops. [AM8000 manual, PDF p. 22](https://download.beckhoff.com/download/document/motion/am8000_am8500_ba_en.pdf), read from our stored copy. That is a different brake type.
- **For us:** a *planned* stop that closes the brake on a moving shaft every time is outside the intended use. The energy margin suggests wear will be small, but only mayr can say how many 2 J stops are allowed.
- **Type, confidence:** maker's specification; high.

## The hand sum for our joint

Job "lower" at 0.75 s, middle machine. Inputs are from `joint/outside/data.py`, `host.py` and `cases/work.py`.

**Part one: rigid gear**

1. **Speed:** 1.875 x 1 rad / 0.4 s = 4.69 rad/s, or 1.88 m/s at the hand.
2. **Inertia at the joint:** 0.18 (arm) + 5.69e-4 x 15² = 0.128 (motor side) = 0.308 kg m².
3. **Missing torque:** 0.308 x 100 rad/s² = 30.8 N m.
4. **Current with the repair:** (17.3 + 30.8) / 15 = 3.2 N m at the motor. At 0.082 N m/A that is 39 A before friction helps. The drive's limit is 60 A.
5. **Error it would settle to:** 30.8 / 400 = 0.077 rad.
6. **Response:** √(400 / 0.308) = 36 rad/s, damping 0.7. Slowing starts about 2.3 ms after the stop. The brake grips at 28 ms, so the controller has 25.7 ms. By then it has built 27% of that error: 0.021 rad, and 1.25 rad/s of extra speed.
7. **Brake:** 4 N m x 15 = 60 N m. With the motor's help, both cases slow at about 290 rad/s².

| | With slowing torque | As coded |
|---|---:|---:|
| Before slowing starts, 2.3 ms | 4.3 mm | 4.3 mm |
| Until the brake grips | 35.0 mm | 43.4 mm |
| Speed at that moment | 2.12 rad/s | 3.37 rad/s |
| Under the brake | 3 mm | 8 mm |
| **Total at the hand, rigid** | **42 mm** | **56 mm** |

**Part two: let the gear twist**

The brake holds the motor side only. The arm then swings on against the gear, at √(1614 / 0.18) = 95 rad/s. Twist below is counted from the steady twist under the load.

| | With slowing torque | As coded |
|---|---:|---:|
| Motor side when the brake grips | 92 mrad | 113 mrad |
| Its way to rest, 4 or 6 ms | 4 mrad | 11 mrad |
| Twist and arm speed then | 15 mrad, 1.7 rad/s | 19 mrad, 2.6 rad/s |
| Largest twist, √(twist² + (speed / 95)²) | 23 mrad | 34 mrad |
| **Furthest point of the hand** | **119 mrad = 48 mm** | **158 mrad = 63 mm** |

- **Check:** the coded case gives 63 mm, and the simulation gave 62.9 mm. So twist explains the 7 mm that the rigid sum misses. The close match is partly luck: friction, ringing and a slipping brake are left out.
- **Difference: about 16 mm.** The rigid sum gives 13 mm. Twist adds to the gain, because a faster arm swings further.
- **Gear play should not matter here.** While lowering, the load and the slowing push the same tooth face. Play is crossed only on the swing back, after the furthest point.
- **A sudden torque step can ring.** The slowing torque adds 0.18 x 100 / 1614 = 11 mrad of twist, and a step can briefly double it. That is why we allow 45 to 52 mm.
- **Gear load falls too.** Peak gear torque = 17.3 + 1614 x largest twist: about 71 N m as coded, 54 N m repaired.
- **An outer limit:** if the motor only carried the load, the rigid sum gives 52.5 + 22.5 = 75 mm. Today's result is below that, as it should be.

**Range to accept: 8 to 23 mm shorter,** as [the repair list](../code-joint/FIXLIST.md) already says. That list expects 8 to 15 mm. We expect 11 to 19 mm, because the list treats twist as reducing the gain. Only the run can settle it.

## A cheaper lesson: let the motor finish the stop

- With the right torque, the motor alone stops the arm in 4.69 / 100 = 47 ms.
- **Distance:** 4.3 + 4.69² / (2 x 100) x 400 = 48 mm rigid, about **53 mm** with twist. The early brake saves only about 5 mm.
- **Gain:** the brake closes at rest, as its manual intends. Gear torque falls to about 17.3 + 18 = 35 N m, before ringing.
- **Limit:** this works only while the drive is healthy. For a drive fault the brake must still close at once. A stop board cannot always tell the two apart, so this is a question, not advice.

## What an experiment would still add

- **It proves the repair does what we think.** That is a code check, not new knowledge.
- **It tests the twist sum,** where two of our own pages disagree.
- **It gives machines 11 and 14,** where current, brake and stiffness differ.
- **It does not show the real distance.** The gear stiffness of 1,614 N m/rad is an estimate. Only a bench test can settle that.

## Recommendation: shrink

**Experiment card**
- **Question:** does the repaired order shorten the planned stop by the expected amount?
- **Why it matters:** the healthy stop is the yardstick for almost every "beyond a healthy stop" distance.
- **Method:** repair F3 first. Then six runs: middle machine, 11 and 14, each with and without the slowing torque. Record motor side, hand and gear torque separately. Add three runs with the brake ordered only when the shaft is at rest, and one repaired run with the stop 0.1 ms after an order tick.
- **Expected by hand:** middle machine 45 to 52 mm, centre 48; peak 34 to 39 A; gear torque about 54 N m. Brake at rest: about 5 mm longer. Off the tick: up to 3 mm longer.
- **Would change our minds:** less than 3 mm shorter, more than 23 mm shorter, or over 45 A. Each points to a mistake in the model or in this sum.
- **Load:** light, ten short runs. **Priority:** first, because later jobs use the yardstick.
- **Leave out:** a scan of gains or decelerations. The formulas above already give the trend.

## The decision it can change

- **Now, without a run:** do not quote 62.9 mm as our healthy stop. Do not quote any "beyond a healthy stop" figure without a warning. For a drive that lets go, those figures are too small by about the same 8 to 23 mm.
- **After the run:** which distances return to [VIRTUALJOINT.md](../../topics/VIRTUALJOINT.md), and how many runs still count as within 25 mm.
- **It cannot change** whether to send the slowing torque. That is settled.

## Rule for the guide

- **Rule:** send inertia x deceleration with every stop order; otherwise expect a lag of up to that torque / Kp.
- **Companion check:** make sure the drive's own acceleration limit is above the stop you plan. Stock moteus allows 50 turns/s² at the motor.
- **Why it works:** the controller no longer has to wait for an error.
- **When it fails:** wrong inertia (a load picked up), a current limit, or a soft gear that rings on a sudden step.
- **Strength:** strong for the direction, medium for the size on a geared joint.
- **Source:** findings 1 to 4.
- **Check in under an hour:** read the order log during a stop. The torque must step by J x a when the slowing starts and return when it ends.

## What was not found

- **A measured with/without test of inertia torque alone, or of a stop, on one geared joint.** Three web searches gave finding 2 as the closest.
- **A second geared test.** A Toshiba paper (IFAC 2020) appears to cover arm-tip vibration from rigid-model feedforward. Its server did not answer, so nothing here rests on it.
- **Stop tables in numbers for more arms.** Doosan prints its category 1 results as graphs. A Universal Robots page did not load.
- **The standards themselves.** ISO 10218-1 and IEC 60204-1 were not read. Category names here follow the makers' manuals.
- **How many light stops the mayr brake allows.** The manual gives a count only at the highest friction work.

## Changed after challenge

- **Upheld:** the missing torque, the direction, the rigid sum (42 against 56 mm) and the advice to shrink. We found no evidence for the opposite.
- **Best estimate moved** from about 13 to about 16 mm shorter, and from 49 to 48 mm. The old page added a fixed 7 mm to both cases. A sum with gear twist replaces that.
- **Gear play removed as a cause.** The load keeps the teeth on one side during this stop.
- **New measured evidence on a geared robot** (finding 2). The old page said none was found.
- **moteus corrected.** The old page doubted that its inertia function suits a moving target. An acceleration can be sent with each order, so it can.
- **New trap:** the stock moteus acceleration limit equals only 21 rad/s² at our joint.
- **Brake corrected.** The old page left our brake open. Its manual rules out routine stops, while its energy limit is about 100 times our stop.
- **New:** comparison by average slowing, gear torque, and up to 3 mm for a stop between two orders.
- **Not independent:** the sums use the same model inputs as the simulation. They check its logic, not reality.
