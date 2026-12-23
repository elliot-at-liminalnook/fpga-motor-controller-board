# A standing leg survives a failed knee drive if its other joints keep balancing. Locking the whole leg makes it rock, and sometimes fall

We joined three complete virtual joints into one leg that carries 14.8 kg and stands on one foot, and broke its parts on fresh simulated legs.

- **Brake only the faulty joint and let the others balance.** With a failed knee drive, 10 of 10 legs stayed up that way. When our boards also cut the supply branch, which locks all three joints, 2 of 10 fell and 7 more rocked. A locked leg cannot shift its weight, so it rolls over its heel.
- **The branch cut did not help a standing leg in any fault we tried, and it hurt with a failed knee.** The weight then came nearer to the edge of the foot on all 10 legs. Do not remove the cut: delay it until the weight is off the leg.
- **The body sinks little.** 7 to 8 mm in the middle and 22 mm at worst after a failed knee drive, as long as something can hold the knee.
- **With today's boards the leg always falls when the knee's gear slips or its brake does not grip.** 10 of 10 legs in both cases. Switching the drives off without brakes also drops every leg, in about 0.3 s.
- **Our boards still stop healthy legs too often.** 8 of 24 were stopped for no reason, in 199 simulated seconds. All were landing or swinging.

Everything here is **our simulation** around the maker's drive program, which really runs in each of the three joints (level 1, with our repairs). No leg was built or measured. Written 2026-12-23.

## Words

- **Hip, knee, ankle:** here only the joints that swing the leg forwards and backwards.
- **Centre of mass:** the point where the weight of body and leg acts. While it is above the foot, the leg can stand. Past the heel or toe, it falls.
- **Branch:** the supply cable shared by the three drives. **Branch cut:** our stop board opens it.
- **Brake:** sits on the motor shaft, in front of the gear. It closes when its current stops.
- **Balance:** a small program in the robot computer. It reads the body's tilt and the three joint angles and leans the ankle and hip against a fall. A locked joint cannot do that.

## The leg

| Part | Value | Where from |
|---|---|---|
| Joints | Hip, knee and ankle pitch | The three that carry weight when the leg folds. Hip roll, hip yaw and ankle roll turn sideways and do not shorten the leg, so they are locked |
| Above the hip | 14.8 kg | Half of what sits above the hips of the 43.5 kg [robot](ROBOTPACK.md). The other half is the other leg's |
| Thigh, shin, foot | 3.1, 2.6, 1.3 kg; 0.35 m each for thigh and shin | Same robot file |
| Foot | 60 mm behind the ankle, 120 mm in front | Same robot file |
| Each joint | The [virtual joint](VIRTUALJOINT.md): 15:1 gear, moteus drive, 4 N·m brake | Unchanged |
| Supply and stop boards | One branch, one board pair, 0.5 Ω clamp | [RECOMMENDATION](../RECOMMENDATION.md) |

Holding the deepest crouch takes 32 N·m at the knee, 6 at the ankle and almost none at the hip. By hand: 14.8 kg × 9.81 × 0.212 m, plus the thigh.

**Two settings differ from the single joint.** The watcher's "faster than ordered" limit is 5 rad/s instead of 1.5, because a landing foot turns the joints that fast. And the leg has the balance program. Both were chosen on development legs.

## Healthy work

24 fresh legs did all four jobs. *Stand* lasts 4 s, *crouch* lowers the body 100 mm in 0.8 s, *step down* drops it 20 mm onto the foot, and *swing* moves the leg while the other leg carries the body.

<!-- healthy -->
| Healthy job | Legs | Stopped for no reason | Fell | Hardest gear load, N·m | Highest current, A | Largest lean, degrees |
|---|---:|---:|---:|---:|---:|---:|
| stand | 24 | 0 | 0 | 30 / 35 | 22 / 28 | 0.9 / 2.6 |
| crouch | 24 | 0 | 0 | 37 / 44 | 29 / 37 | 1.0 / 2.6 |
| step down | 24 | 5 | 0 | 59 / 67 | 43 / 51 | 2.1 / 8.0 |
| swing | 24 | 3 | 0 | 55 / 88 | 49 / 54 | held |
<!-- end -->

Numbers are middle / worst.

**One leg in three was stopped without a fault.** The true share could be up to 52 % (exact limit, 95 %). Two limits copied from the single joint are too tight for a leg:

- *Off its path*, 0.10 rad: five landings reached 0.101 to 0.102.
- *Motor and joint angle disagree*, 0.065 rad: three swings reached 0.066 to 0.068, because a hard-driven gear twists. [ROBOTPACK](ROBOTPACK.md) already has the cure: subtract the twist, which follows from the torque.

None of the four development legs showed this. We did not change the limits afterwards, because these legs had then been used for scoring.

## One fault, one joint at a time

Each leg was hit once per fault, at a random moment of its job. 12 legs stand; two of those were stopped by the false alarm above before the fault came, so 10 count. Here the boards do what they do today: brake the faulty joint, and 10 ms later cut the branch, which brakes all three.

<!-- faults -->
| Fault | Joint | Legs | Stood | Rocked | Fell | Below the plan, mm | Below a planned stop, mm |
|---|---|---:|---:|---:|---:|---:|---:|
| Planned stop, nothing broken | all | 10 | 10 | 0 | 0 | 0 / 2 | - |
| Drive program frozen | hip | 10 | 10 | 0 | 0 | 0 / 2 | 0 / 1 |
| Drive program frozen | knee | 10 | 2 | 6 | 2 | 7 / 10 | 8 / 10 |
| Drive program frozen | ankle | 10 | 9 | 1 | 0 | 0 / 0 | 0 / 1 |
| Strong wrong voltage | hip | 10 | 10 | 0 | 0 | 0 / 2 | 0 / 1 |
| Strong wrong voltage | knee | 10 | 2 | 6 | 2 | 7 / 10 | 7 / 10 |
| Strong wrong voltage | ankle | 10 | 9 | 1 | 0 | 0 / 0 | 0 / 1 |
| Motor angle sensor slipped | hip | 10 | 10 | 0 | 0 | 0 / 2 | 0 / 33 |
| Motor angle sensor slipped | knee | 10 | 6 | 3 | 1 | 10 / 17 | 10 / 117 |
| Motor angle sensor slipped | ankle | 10 | 9 | 1 | 0 | 0 / 1 | 0 / 99 |
| Gear slips | hip | 10 | 10 | 0 | 0 | 0 / 0 | 0 / 102 |
| Gear slips | knee | 10 | 0 | 0 | 10 | - | - |
| Gear slips | ankle | 10 | 6 | 0 | 4 | 0 / 0 | 0 / 99 |
| Brake does not grip, then a planned stop | hip | 10 | 2 | 0 | 8 | 0 / 0 | 1 / 2 |
| Brake does not grip, then a planned stop | knee | 10 | 0 | 0 | 10 | - | - |
| Brake does not grip, then a planned stop | ankle | 10 | 1 | 0 | 9 | 0 / 0 | 0 / 0 |
| Strong wrong voltage, stage ignores off | hip | 10 | 10 | 0 | 0 | 0 / 2 | 0 / 1 |
| Strong wrong voltage, stage ignores off | knee | 10 | 1 | 7 | 2 | 7 / 10 | 7 / 10 |
| Strong wrong voltage, stage ignores off | ankle | 10 | 10 | 0 | 0 | 0 / 0 | 0 / 1 |
| Robot computer silent | all | 10 | 3 | 4 | 3 | 5 / 10 | 8 / 10 |
| Battery lost | all | 10 | 10 | 0 | 0 | 0 / 4 | 1 / 90 |
<!-- end -->

**Stood:** at rest, or leaning less than half a degree more in half a second. **Rocked:** still swinging to and fro after 3 s. **Fell:** the hip dropped 200 mm, the body leaned 34°, or the weight was past the edge of the foot.

Distances are how far the hip sank, middle / worst, for legs that stayed up. *Below the plan* means lower than the job would ever have gone. *Below a planned stop* also counts distance along the path. The 90 to 117 mm there are crouches that simply went on, because nobody noticed the fault or it did no harm.

- **The knee decides.** It carries 32 N·m in the deepest crouch, the ankle 6 and the hip almost nothing. So a failed hip or ankle drive hardly matters while its brake grips.
- **A brake that does not grip is the worst single fault, in any joint.** The healthy drive was holding the leg, and our board told it to let go. Even the hip fails that way, because the body tips forward or back over it.
- **A silent robot computer costs 3 of 10 legs.** The drives then let go by themselves, everything locks and nobody balances.

## Which stop should a loaded leg use?

The same legs and moments, four ways of stopping. **A leg counts once,** by its worst result over the three faults. "At most" is the exact 95 % limit for the share that would fall.

<!-- stops -->
| How it stops | Failed joint | Legs | Stood | Rocked | Fell | At most, % fall | Hip below the plan, mm | Closest to the edge of the foot, mm |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Faulty joint brakes, 10 ms later the branch is cut and all brake | hip | 10 | 10 | 0 | 0 | 26 | 0 / 2 | 77 / 41 |
| Faulty joint brakes, 10 ms later the branch is cut and all brake | knee | 10 | 1 | 7 | 2 | 51 | 7 / 10 | 36 / 1 |
| Faulty joint brakes, 10 ms later the branch is cut and all brake | ankle | 10 | 9 | 1 | 0 | 26 | 0 / 0 | 75 / 59 |
| Only the faulty joint brakes, the others keep balance | hip | 10 | 9 | 0 | 1 | 39 | 0 / 0 | 79 / 64 |
| Only the faulty joint brakes, the others keep balance | knee | 10 | 10 | 0 | 0 | 26 | 8 / 22 | 71 / 50 |
| Only the faulty joint brakes, the others keep balance | ankle | 10 | 10 | 0 | 0 | 26 | 0 / 2 | 76 / 49 |
| One wire closes all three brakes | hip | 10 | 10 | 0 | 0 | 26 | 0 / 2 | 77 / 42 |
| One wire closes all three brakes | knee | 10 | 0 | 7 | 3 | 61 | 5 / 10 | 38 / 5 |
| One wire closes all three brakes | ankle | 10 | 9 | 1 | 0 | 26 | 0 / 0 | 75 / 59 |
| No brake, only switched off | hip | 10 | 0 | 0 | 10 | 100 | - | - |
| No brake, only switched off | knee | 10 | 0 | 0 | 10 | 100 | - | - |
| No brake, only switched off | ankle | 10 | 0 | 0 | 10 | 100 | - | - |
<!-- end -->

The three faults: program frozen, strong wrong voltage, and the same with an output stage that ignores "off". "No brake" was tried with the frozen program only.

**Ten legs cannot separate these numbers of falls.** Over all three joints, 2 legs fell at least once with the cut, 1 without it and 3 with the shared wire. The distance to the edge says more: with a failed knee it was larger without the cut on 10 of 10 legs.

**Does one joint's stop hurt the others?** The branch cut does: it takes two healthy joints that were keeping the leg up. The one fall without the cut has a similar cause. The hip failed during a landing, the ankle worked harder to balance, and the watcher locked it for being "off its path". So the first cure is a wider path limit while balancing.

**Is there a fault that needs the cut?** We looked for one and did not find it. The output stage that ignores "off" is already ended by the drive's reset. The harder case is a knee drive frozen at full voltage with its own watchdog dead and its reset lead broken. It draws so much current that the branch switch's own overcurrent trip (160 A in our model) opens in under 1 ms, before the board could cut. On 12 more fresh legs the result was the same with and without the cut, and 4 fell. So one bad drive can take its two healthy neighbours down with it. **A fuse or trip for each drive, not only for the branch, might prevent that. We have not tried it.** ([runs](../../../independent/commercial/studies/wholeleg/results/left_on.json))

**What we suggest for a leg that carries weight, not yet built into the boards:**

1. Brake the faulty joint and reset its drive. Leave the branch on.
2. Tell the robot computer, which keeps balancing with the other two joints.
3. Bring the other foot down or lower the body, then brake everything and cut the branch.
4. Cut at once only if current still flows into the faulty drive after its reset, or if the body is already falling.

**This disagrees with an earlier study.** In [ROBOTPACK](ROBOTPACK.md), with two feet on the ground and a simpler drive model, one shared wire that closes all brakes kept 12 of 12 robots up and braking one joint kept none. There, nothing kept balancing after a stop. Two feet may also hold a locked robot better than one. Until a whole robot has run with complete joints, treat our rule as shown for one leg on one foot only.

## While the leg swings

The other leg holds the body, so nothing can fall except the foot itself. Four legs, three joints each.

<!-- swing -->
| Fault while the leg swings | Legs | Runs | Foot off the plan, mm | Foot past a planned stop, mm |
|---|---:|---:|---:|---:|
| Drive program frozen | 4 | 12 | 26 / 41 | 11 / 32 |
| Strong wrong voltage | 4 | 12 | 26 / 41 | 11 / 32 |
| Motor angle sensor slipped | 4 | 12 | 17 / 49 | 21 / 342 |
| Gear slips | 4 | 12 | 30 / 214 | 328 / 677 |
| Brake does not grip, then a planned stop | 4 | 12 | 104 / 328 | 372 / 683 |
| Strong wrong voltage, stage ignores off | 4 | 12 | 27 / 41 | 11 / 33 |
| Robot computer silent | 4 | 4 | 35 / 42 | 35 / 57 |
| Battery lost | 4 | 4 | 9 / 43 | 4 / 49 |
<!-- end -->

Drive faults end within a few centimetres. A slipping gear or a brake that does not grip lets the leg drop by up to 0.7 m of foot travel. A swinging leg may be cut: nobody stands on it. One of the four legs was also falsely stopped 0.22 s after the chosen moment, which blurs its numbers.

## How hard may it land?

**A 20 mm drop is already at the edge of the watcher's path limit.** These four legs just passed, but 5 of the 24 fresh legs above did not. From 30 mm most are stopped. No leg fell, even from 50 mm, but the drives are then at their 60 A limit. By hand, 20 mm ends at 0.63 m/s.

<!-- drops -->
| Falls from, mm | Legs | Fell | Passed a watcher limit | A joint furthest from its plan, rad | Hardest gear load, N·m | Highest current, A | Floor pushes with, N |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4 | 0 | 0 | 0.047 / 0.051 | 36 / 38 | 27 / 29 | 381 / 391 |
| 5 | 4 | 0 | 0 | 0.061 / 0.065 | 38 / 40 | 27 / 30 | 479 / 486 |
| 10 | 4 | 0 | 0 | 0.073 / 0.078 | 44 / 48 | 33 / 33 | 559 / 587 |
| 20 | 4 | 0 | 0 | 0.090 / 0.096 | 55 / 62 | 42 / 43 | 674 / 738 |
| 30 | 4 | 0 | 3 | 0.103 / 0.110 | 64 / 72 | 50 / 50 | 764 / 854 |
| 50 | 4 | 0 | 4 | 0.125 / 0.133 | 78 / 89 | 60 / 61 | 909 / 1037 |
<!-- end -->

Development legs, with the watcher's motion limits switched off so that the landing itself could be seen.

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

**Two mistakes of ours, found and kept as tests.** The first balance program slowly rocked even a healthy leg off its foot. All jobs were shorter than that and passed. It would have made every "keep balancing" stop look bad. And a locked leg that was slowly tipping over was first counted as standing, because the run ended too early.

## From one leg to a whole robot

The leg already runs on `openstack/robot`, which takes any robot file: pass `body=RobotLeg` (tested, same result within 0.02 mm). A whole robot still needs:

1. **More than one supply branch and board pair.** `rig.Rig` has one of each.
2. **A balance program for two feet, in 3D.** Ours keeps one foot under one body, in one plane.
3. **Speed.** Three drives take about 6 s of processor time for each simulated second, and two thirds of that is the drives' own code. 24 joints would take roughly a minute (estimate). Only the drives need to move to C++ threads, because they share nothing within a step.
4. **A rule for who may stop whom.** Today one board decides for its three joints only.

## Run it

    LEG_BITS=mine independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.wholeleg.study parts fault confirmation 0 16
    LEG_BITS=mine python3 -B -m independent.commercial.studies.wholeleg.study gather fault confirmation
    python3 -B -m independent.commercial.studies.wholeleg.page                     # writes the tables above
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_wholeleg

Same for `well` and `drop`; `left_on UNIT STOP` for the fault that needs the cut. Results: [faults](../../../independent/commercial/studies/wholeleg/results/fault-confirmation.json), [healthy work](../../../independent/commercial/studies/wholeleg/results/well-confirmation.json), [landings](../../../independent/commercial/studies/wholeleg/results/drop-development.json).

## What this does not show

- **Real hardware.** Gear friction, play, stiffness and brake grip are estimates, as in the single joint.
- **How a real locked leg calms down.** Our gears have little damping. More damping would mean less rocking and perhaps fewer falls. This is the number that could most change the result.
- **A robot on two feet, or sideways falls.** Hip roll, hip yaw and ankle roll are locked, and the body is one stiff piece.
- **A good balance program.** Ours is the simplest that stands. It reads a tilt sensor with an estimated error of up to 5 mrad.
- **All 88 faults.** We ran 9 kinds, mostly one at a time, one moment per leg. Weak brakes, wrong current readings and pushes are missing.
- **Heat.** We did not work out how warm a motor gets when the branch stays on.
- **Final numbers of the joint.** The single joint was still under review when this ran. Every result holds the checksums of its files, so the runs can be repeated.
