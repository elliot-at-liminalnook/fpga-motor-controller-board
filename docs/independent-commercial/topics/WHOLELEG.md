# If a knee drive fails, brake the knee first and cut the supply a second later. Even so, a leg that carries the whole robot often falls

We joined three complete virtual joints into one leg on one foot, and broke its parts on fresh simulated legs.

- **Cut later, not at once.** When a knee drive fails, today's boards cut the supply after 10 ms, and that locks all three joints. 2 of 12 legs then fell and 9 rocked. With the other two joints balancing for one second before the cut, none fell and 3 rocked. The weight stayed further from the edge of the foot on 12 of 12 legs.
- **This is a knee result.** With a failed hip or ankle drive the wait made no clear difference: 0 and 1 of 12 legs fell, either way.
- **The cut is still needed.** One known fault keeps a motor pushing against its own closed brake, with up to 33 A, until the branch opens.
- **Those numbers are for a leg that carries half the body.** With the whole body on it, 7 of 7 legs with a failed knee fell with today's cut and 3 of 7 with the later one. This leg and its balance program are not ready to stand on one foot with the full robot.
- **A false stop can throw a healthy leg over.** In two rounds the boards stopped 10 of 48 healthy legs. 5 of them were landing, and 4 of those fell, with nothing broken.
- **Waiting does not help when the holding part itself breaks.** A slipping knee gear, or a knee brake that does not grip, dropped 12 of 12 legs either way.

Everything here is **our simulation** around the maker's drive program, which really runs in each of the three joints (level 1, with our repairs). No leg was built or measured. Second round, 2026-12-23, with the finished joint and fresh simulated legs. The first round had serious mistakes; they are listed [below](#what-the-first-round-got-wrong).

## Words

- **Hip, knee, ankle:** here only the joints that swing the leg forwards and backwards.
- **Centre of mass:** the point where the weight of body and leg acts. While it is above the foot, the leg can stand. Past the heel or toe, it falls.
- **Branch:** the supply cable shared by the three drives. **Branch cut:** our stop board opens it. The healthy drives lose their supply too, so the board brakes all three joints.
- **Brake:** sits on the motor shaft, in front of the gear. It closes when its current stops.
- **Balance:** a small program in the robot computer. It reads the body's tilt and the three joint angles and leans the ankle and hip against a fall. A locked joint cannot do that.
- **False stop:** the board stops a leg although nothing is broken.

## The leg

| Part | Value | Where from |
|---|---|---|
| Joints | Hip, knee and ankle pitch | The three that carry weight when the leg folds. Hip roll, hip yaw and ankle roll turn sideways and do not shorten the leg, so they are locked |
| Above the hip | 14.8 kg | Half of what sits above the hips of the 43.5 kg [robot](ROBOTPACK.md). Heavier loads: [below](#a-leg-that-carries-the-whole-robot) |
| Thigh, shin, foot | 3.1, 2.6, 1.3 kg; 0.35 m each for thigh and shin | Same robot file |
| Foot | 60 mm behind the ankle, 120 mm in front | Same robot file |
| Each joint | The [virtual joint](VIRTUALJOINT.md): 15:1 gear, moteus drive, 4 N·m brake | Unchanged |
| Supply and stop boards | One branch, one board pair, 0.5 Ω clamp | [RECOMMENDATION](../RECOMMENDATION.md) |

**14.8 kg on one foot is an easy case.** On two feet the other leg helps to balance. On one foot this leg carries everything.

Holding the deepest crouch takes 32 N·m at the knee, 6 at the ankle and almost none at the hip. By hand: 14.8 kg × 9.81 × 0.212 m, plus the thigh.

**Two settings differ from the single joint.** The watcher's "faster than ordered" limit is 5 rad/s instead of 1.5, because a landing foot turns the joints that fast. And the leg has the balance program. Both were chosen on development legs.

## Which stop should a loaded leg use?

Every leg was hit at a random moment of its job, and every way of stopping started from exactly that moment. **A leg counts once,** by its worst result over three faults: program frozen, strong wrong voltage, and a weak wrong voltage that neither "off" nor reset can end. "At most" is the exact 95 % limit for the share that would fall.

- **Today:** brake the faulty joint, reset its drive, and 10 ms later cut the branch.
- **Cut after 1 s:** the same, but the other two joints keep balancing for a second first.

<!-- stops -->
| Failed joint | How it stops | Legs | Stood / rocked / fell | At most, % fall | Closest to the edge of the foot, mm |
| --- | --- | ---: | ---: | ---: | ---: |
| hip | Today: cut after 10 ms | 12 | 6 / 6 / 0 | 22 | 75 / 38 |
| hip | Cut after 1 s | 12 | 8 / 4 / 0 | 22 | 78 / 27 |
| hip | No brake, only switched off | 12 | 0 / 0 / 12 | 100 | - |
| knee | Today: cut after 10 ms | 12 | 1 / 9 / 2 | 44 | 45 / 13 |
| knee | Cut after 1 s | 12 | 9 / 3 / 0 | 22 | 75 / 44 |
| knee | No brake, only switched off | 12 | 0 / 0 / 12 | 100 | - |
| ankle | Today: cut after 10 ms | 12 | 3 / 8 / 1 | 34 | 71 / 39 |
| ankle | Cut after 1 s | 12 | 3 / 8 / 1 | 34 | 72 / 35 |
| ankle | No brake, only switched off | 12 | 0 / 0 / 12 | 100 | - |
<!-- end -->

Distances are middle / smallest, for legs that stayed up. "No brake" was tried with the frozen program only.

**The falls alone prove little.** 2 against 0 of 12 can be chance, and the limits, 44 % and 22 %, overlap. The distance to the edge is the stronger sign for the knee: larger with the wait on 12 of 12 legs. For the ankle it was larger on 8 of 12, for the hip on 5 of 12, so there we see no difference.

**Why the wait helps the knee, as we understand it.** The knee carries the most, so the leg sinks a little before its brake grips, and that starts it rocking. A leg that is locked at that moment cannot stop the rocking. After a second of balancing it has mostly come to rest, and then locking does little harm.

**Why one second?** On four development legs the knee still rocked in 3 of 8 runs after a wait of 0.3 s, and in 1 of 8 after 1 s or 2 s ([runs](../../../independent/commercial/studies/wholeleg/results/waits-development.json)).

## What the branch cut is for

One known fault needs it. The output stage puts out a weak wrong voltage, ignores "off", and its reset lead is broken. The motor then pushes against its own closed brake until the branch opens. The board cannot recognise this reliably: a drive in reset sends no report, and one current reading serves three drives. So the cut has to come after **every** reset, needed or not.

<!-- current -->
| Joint | Legs | Today: current at the end, A | Cut after 1 s: just before the cut, A | Same: at the end, A | Never cut: at the end, A | Never cut: legs over 40 A | Never cut: heat, W |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| hip | 12 | 0 / 0 | 2 / 10 | 0 / 0 | 3 / 10 | 0 | 0 / 4 |
| knee | 12 | 0 / 0 | 18 / 34 | 0 / 0 | 17 / 33 | 0 | 12 / 42 |
| ankle | 12 | 0 / 0 | 0 / 5 | 0 / 0 | 2 / 5 | 0 | 0 / 1 |
<!-- end -->

Middle / worst. The current is the torque-making part, rms over the last quarter second. The motor's maker allows 40 A in still air ([data](../../../independent/commercial/joint/outside/data.py)). Heat is worked out from the current, 1.5 × I² × 24 mΩ. No temperature was worked out.

- **With the cut, today's or the later one, the current ends.** Without it, it does not.
- **None of these 12 legs passed 40 A.** The reader who checked our first round saw 41.9 A on one of seven other legs. For one second either is short.
- **Our board can mistake this fault for a stuck clamp.** It sees extra branch current, brakes all three joints and cuts at once. That ended the wait early on 2 of 12 legs at the knee, 4 at the hip and 5 at the ankle. The one ankle leg that fell despite the wait was one of these. A current reading for each drive would tell the two apart.

## Every fault, one joint at a time

<!-- faults -->
| Fault | Joint | Legs | Today: stood / rocked / fell | Cut after 1 s: stood / rocked / fell | Hip below the plan, today, mm | Same, cut after 1 s, mm |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Planned stop, nothing broken | all | 12 | 9 / 3 / 0 | 9 / 3 / 0 | 0 / 0 | 0 / 0 |
| Drive program frozen | hip | 12 | 9 / 3 / 0 | 12 / 0 / 0 | 0 / 0 | 0 / 0 |
| Drive program frozen | knee | 12 | 2 / 8 / 2 | 10 / 2 / 0 | 4 / 13 | 4 / 12 |
| Drive program frozen | ankle | 12 | 7 / 5 / 0 | 9 / 3 / 0 | 0 / 1 | 0 / 1 |
| Strong wrong voltage | hip | 12 | 10 / 2 / 0 | 12 / 0 / 0 | 0 / 0 | 0 / 0 |
| Strong wrong voltage | knee | 12 | 2 / 8 / 2 | 10 / 2 / 0 | 4 / 14 | 4 / 12 |
| Strong wrong voltage | ankle | 12 | 6 / 6 / 0 | 5 / 7 / 0 | 0 / 1 | 0 / 1 |
| Weak wrong voltage that neither "off" nor reset ends | hip | 12 | 7 / 5 / 0 | 8 / 4 / 0 | 0 / 7 | 0 / 11 |
| Weak wrong voltage that neither "off" nor reset ends | knee | 12 | 6 / 6 / 0 | 11 / 1 / 0 | 0 / 2 | 0 / 2 |
| Weak wrong voltage that neither "off" nor reset ends | ankle | 12 | 4 / 7 / 1 | 6 / 5 / 1 | 0 / 8 | 0 / 13 |
| Motor angle sensor slipped | hip | 12 | 9 / 3 / 0 | 12 / 0 / 0 | 0 / 0 | 0 / 0 |
| Motor angle sensor slipped | knee | 12 | 2 / 6 / 4 | 9 / 3 / 0 | 0 / 26 | 2 / 24 |
| Motor angle sensor slipped | ankle | 12 | 10 / 1 / 1 | 9 / 2 / 1 | 0 / 2 | 0 / 2 |
| Gear slips | hip | 12 | 12 / 0 / 0 | 12 / 0 / 0 | 0 / 0 | 0 / 0 |
| Gear slips | knee | 12 | 0 / 0 / 12 | 0 / 0 / 12 | - | - |
| Gear slips | ankle | 12 | 10 / 0 / 2 | 10 / 0 / 2 | 0 / 0 | 0 / 0 |
| Brake does not grip, then a planned stop | hip | 12 | 2 / 0 / 10 | 2 / 0 / 10 | 0 / 0 | 0 / 0 |
| Brake does not grip, then a planned stop | knee | 12 | 0 / 0 / 12 | 0 / 0 / 12 | - | - |
| Brake does not grip, then a planned stop | ankle | 12 | 0 / 0 / 12 | 0 / 0 / 12 | - | - |
| Robot computer silent | all | 12 | 4 / 6 / 2 | 5 / 5 / 2 | 4 / 14 | 4 / 14 |
| Battery lost | all | 12 | 10 / 2 / 0 | 10 / 2 / 0 | 0 / 1 | 0 / 1 |
<!-- end -->

**Stood:** the mean lean changed by less than half a degree in the last half second. **Rocked:** by more, but nothing is past the edge of the foot. **Fell:** the hip dropped 200 mm, the body leaned 34°, or the weight was on its way past heel or toe. Runs last 3 s after the cut, less if the leg comes to rest. Sinking is middle / worst, for legs that stayed up.

- **A slipped motor angle sensor in the knee** gains most from the wait: 4 of 12 fell with today's cut, none with the later one.
- **A brake that does not grip is the worst single fault, in any joint.** The healthy drive was holding the leg, and our board told it to let go. The time of the cut does not matter there. Letting go slowly while watching the angle might help. Not tried.
- **A silent robot computer costs 2 of 12 legs.** The drives then let go by themselves, everything locks and nobody balances.
- **Even a planned stop leaves 3 of 12 legs rocking,** with nothing broken.

## Healthy work: a false stop can throw a leg over

24 fresh legs did all four jobs. *Stand* lasts 4 s, *crouch* lowers the body 100 mm in 0.8 s, *step down* drops it about 20 mm onto the foot, and *swing* moves the leg while the other leg carries the body. The floor was up to 5 mm higher or lower than the robot computer believed.

<!-- healthy -->
| Healthy job | Legs | Stopped for no reason | Then fell | First round, 24 other legs: stopped | Then fell | Hardest gear load, N·m | Highest current, A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stand | 24 | 0 | 0 | 0 | 0 | 28 / 33 | 22 / 27 |
| crouch | 24 | 0 | 0 | 0 | 0 | 36 / 40 | 27 / 33 |
| step down | 24 | 0 | 0 | 5 | 4 | 56 / 73 | 43 / 49 |
| swing | 24 | 2 | held | 3 | held | 57 / 61 | 51 / 56 |
<!-- end -->

Numbers are middle / worst, for legs that were not stopped.

**In the first round 4 of the 5 legs stopped while landing fell,** 1.5 to 2 s after the stop. We found that only when we watched them for longer. Over both rounds 10 of 48 legs were stopped (at most 33 % of all legs, exact 95 % limit) and 4 fell (at most 18 %).

**The second round had no false stop in a landing. We think that is luck, not a cure.** The limits are the same, and three landings came within 0.002 rad of the path limit. Two limits copied from the single joint are too tight for a leg:

- *Off its path*, 0.10 rad: the five landings of the first round reached 0.101 to 0.102.
- *Motor and joint angle disagree*, 0.065 rad: five swings passed it, because a hard-driven gear twists. [ROBOTPACK](ROBOTPACK.md) already has the cure: subtract the twist, which follows from the torque.

We have not changed them. New limits need development legs first and then fresh legs for scoring.

## A leg that carries the whole robot

Eight more fresh legs stood or crouched with more weight, and the knee drive froze.

<!-- load -->
| What the leg carries | Above the hip, kg | Legs | Stopped before the fault | Of those fell | Undisturbed: fell | Planned stop: stood / rocked / fell | Frozen knee, today | Frozen knee, cut after 1 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| half of the body | 14.8 | 8 | 0 | 0 | 0 of 8 | 7 / 1 / 0 | 1 / 7 / 0 | 7 / 1 / 0 |
| all of the body | 29.6 | 8 | 1 | 1 | 0 of 7 | 4 / 3 / 0 | 0 / 0 / 7 | 3 / 1 / 3 |
| body and the other leg | 36.7 | 8 | 2 | 2 | 1 of 6 | 3 / 1 / 2 | 0 / 0 / 6 | 1 / 1 / 4 |
<!-- end -->

The first row counts the standing and crouching legs of the main test. "Undisturbed" legs had nothing broken and were watched for 3 more seconds.

- **Waiting is still the better of two bad choices.** With all of the body on the leg, today's cut dropped all 7 legs and the later one 3. Seven legs are too few to be sure (exact p = 0.13).
- **With the other leg's 7 kg as well, most legs fall either way,** and even a planned stop with nothing broken dropped 2 of 6.
- **False stops get worse with weight.** 1 of 8 legs was stopped for no reason with the whole body on it, and 3 of 8 with the other leg as well. All of them fell.

The balance program and the limits were tuned for half the body. Better ones might do better.

## While the leg swings

The other leg holds the body, so nothing can fall except the foot itself. The boards stop as they do today.

<!-- swing -->
| Fault while the leg swings | Legs | Runs | Foot off the plan, mm | Foot past a planned stop, mm |
| --- | ---: | ---: | ---: | ---: |
| Drive program frozen | 4 | 12 | 19 / 33 | 15 / 28 |
| Strong wrong voltage | 4 | 12 | 19 / 33 | 15 / 28 |
| Weak wrong voltage that neither "off" nor reset ends | 4 | 12 | 15 / 33 | 13 / 22 |
| Motor angle sensor slipped | 4 | 12 | 19 / 40 | 37 / 405 |
| Gear slips | 4 | 12 | 33 / 207 | 362 / 697 |
| Brake does not grip, then a planned stop | 4 | 12 | 102 / 301 | 281 / 580 |
| Robot computer silent | 4 | 4 | 26 / 35 | 42 / 66 |
| Battery lost | 4 | 4 | 4 / 35 | 31 / 72 |
<!-- end -->

The foot stays within a few centimetres of its plan after a drive fault. A slipped angle sensor may go unnoticed, and the swing then simply goes on. A slipping gear or a brake that does not grip lets the foot travel up to 0.7 m too far. A swinging leg may be cut at once: nobody stands on it.

## How hard may it land?

<!-- drops -->
| Falls from, mm | Legs | Fell | Passed a watcher limit | A joint furthest from its plan, rad | Hardest gear load, N·m | Highest current, A | Floor pushes with, N |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 0 | 0 | 0.047 / 0.051 | 36 / 38 | 27 / 29 | 381 / 391 |
| 5 | 4 | 0 | 0 | 0.061 / 0.065 | 38 / 40 | 27 / 30 | 479 / 486 |
| 10 | 4 | 0 | 0 | 0.073 / 0.078 | 44 / 48 | 33 / 33 | 559 / 587 |
| 20 | 4 | 0 | 0 | 0.090 / 0.096 | 55 / 62 | 42 / 43 | 674 / 738 |
| 30 | 4 | 0 | 3 | 0.103 / 0.110 | 64 / 72 | 50 / 50 | 764 / 854 |
| 50 | 4 | 0 | 4 | 0.125 / 0.133 | 78 / 89 | 60 / 61 | 909 / 1037 |
<!-- end -->

Four development legs, watched for 3 s after the landing, with the watcher's motion limits switched off so that the landing itself could be seen. By hand, 20 mm ends at 0.63 m/s.

**A 20 mm drop is already at the edge of the watcher's path limit.** From 30 mm most legs pass it. The landing itself threw no leg over, even from 50 mm, but the drives are then at their 60 A limit.

## What the first round got wrong

A second reader found most of these. Each is now a test.

| Mistake | What it hid | Now |
|---|---|---|
| Healthy runs ended 0.15 s after the job | A stopped leg needs 1.5 to 2 s to topple. The page said "0 fell"; in fact 4 of the 5 legs stopped while landing did | Watched for 3 s after any stop |
| "Output stage ignores off" was planted with value 0, as in the joint's own fault list. The code reads 0 as "not broken" | That fault was never tested, and we wrote that no fault needs the cut | Planted with value 1. The joint's list still needs the same repair |
| "Never cut" also held the main contactor closed and logged a stuck switch | It took away a second safety layer | A real setting: how long to wait |
| Two rules for "stood" | Legs that had just leaned 0.7° passed | One rule |
| The robot computer knew the floor to the millimetre | Made landings too easy | Up to 5 mm off |
| Only half the body on the leg | The good result | A table with the full weight |

Two older ones: the first balance program slowly rocked even a healthy leg off its foot, and a slowly toppling leg was once counted as standing.

**One result of the first round still stands.** With a knee drive frozen at *full* voltage, its watchdog dead and its reset lead broken, the current trips the branch switch by itself (160 A in our model) in under 1 ms. The cut then changes nothing, and 4 of 12 legs fell. A fuse or trip for each drive might protect the other two. We have not tried it. ([runs](../../../independent/commercial/studies/wholeleg/results/left_on.json))

## What we suggest

Shown only for one leg with half the body, and not yet built into the boards:

1. Brake the faulty joint and reset its drive. Leave the branch on.
2. Tell the robot computer, which keeps balancing with the other two joints.
3. **Cut the branch one second after any reset,** whether or not the fault seems to be over.
4. Cut at once if the clamp is on without cause. It would burn about 3 kW.
5. Use the second to bring the other foot down or lower the body. **We did not simulate this step,** and at full weight it is the one that matters.

**This disagrees with an earlier study.** In [ROBOTPACK](ROBOTPACK.md), with two feet on the ground and a simpler drive model, one shared wire that closes all brakes kept 12 of 12 robots up, and braking one joint kept none. There, nothing kept balancing after a stop. Here, in the first round, 3 of 10 legs with a failed knee fell with that wire. Only a whole robot with complete joints can settle it.

## How the mechanics were checked

| Check | Agreement asked for |
|---|---|
| Thigh as a pendulum from 90°, exact period by hand | 0.001 % |
| Energy and momentum in free flight | 1 part in a million |
| Energy and floor push in a landing | 0.001 % and 0.2 % |
| 200 random poses against `openstack/robot`, a separate 3D method | 1 part in 100 million |
| A landing stepped by both | 0.02 mm |
| Knee torque by hand | 1 part in a billion; 3 % on the soft floor |
| Speed at which a locked leg tips over its heel, by hand | between 0.85 and 1.15 times |
| First 18 ms of a frozen knee, by hand | 35 %, because the hand sum leaves out the gear's give |
| Same leg with steps of 100 and 50 µs | 0.3 mm |

The two models share the floor formula, so their agreement says nothing about the floor.

## From one leg to a whole robot

The leg already runs on `openstack/robot`, which takes any robot file: pass `body=RobotLeg` (tested, same result within 0.02 mm). It cannot hold the body and then let go, so it plays only the jobs that stand. A whole robot still needs:

1. **More than one supply branch and board pair.** `rig.Rig` has one of each.
2. **A balance program for two feet, in 3D.** Ours keeps one foot under one body, in one plane.
3. **Speed.** Three drives take about 6 s of processor time for each simulated second, and two thirds of that is the drives' own code. 24 joints would take roughly a minute (estimate). Only the drives need to move to C++ threads, because they share nothing within a step.
4. **A rule for who may stop whom.** Today one board decides for its three joints only.

## Run it

    LEG_BITS=mine QTHREADS=1 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.wholeleg.study parts fault confirmation 100 16
    LEG_BITS=mine python3 -B -m independent.commercial.studies.wholeleg.study gather fault confirmation faults
    python3 -B -m independent.commercial.studies.wholeleg.page                     # writes the tables above
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_wholeleg

The other parts are `well`, `again`, `load`, `drop` and `waits`; `study.py` lists them. Results: [faults](../../../independent/commercial/studies/wholeleg/results/faults.json), [healthy work](../../../independent/commercial/studies/wholeleg/results/healthy.json), [first round's stopped legs, watched longer](../../../independent/commercial/studies/wholeleg/results/again.json), [heavier loads](../../../independent/commercial/studies/wholeleg/results/load.json), [landings](../../../independent/commercial/studies/wholeleg/results/drops.json).

Every result holds the checksums of its files. One of our own files got a small repair after most runs: a leg that was down before the fault came had ended the run in an error. A test replays a stored run and gets the same digits.

## What this does not show

- **Real hardware.** Gear friction, play, stiffness and brake grip are estimates, as in the single joint.
- **How a real locked leg calms down.** Our gears have little damping. The second reader raised it 13 times on four legs with a frozen knee and the order of the two stops stayed the same. We have not repeated that.
- **A robot on two feet, or sideways falls.** Hip roll, hip yaw and ankle roll are locked, and the body is one stiff piece.
- **A good balance program.** Ours is the simplest that stands, tuned for half the body. A better one might save the heavy leg.
- **All 97 faults of the joint.** We ran 8 kinds, mostly one at a time, one moment per leg. Weak brakes, wrong current readings and pushes are missing.
- **How warm the motor gets.**
