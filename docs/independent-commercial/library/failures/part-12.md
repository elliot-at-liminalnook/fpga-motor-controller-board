# Frame, load, end stops, cables and people: how they fail, and what our fault list misses

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Joint numbers are our simulation or estimates. This is not a safety assessment.*

## Verdict

**The 97 simulated faults break the electronics well and the world around the joint hardly at all.** No case changes the load, adds an end stop, holds a cable, pins a person or loosens the frame.

- **The worst gap is a screw or hub that lets go beyond the joint angle sensor.** Motor and sensor then agree while the arm falls. By hand, no rule we have would notice.
- **The second is contact.** Our stop closes the brake while the joint is still pressing. By hand about 130 to 170 N can stay on whatever is trapped.
- **Assembly mistakes can pass every check** when they are consistent: a joint built mirrored, a whole harness swapped, a load the computer was not told about.
- **No angle limit exists in the simulated joint.** The board's range rule is set to ±1,000,000,000 rad and the drive's own limits are switched off. Both functions already exist in the code. This is the cheapest repair on this page.
- **Published robots point the same way.** The first troubles named are loose screws, tangled cables and operator mistakes (S1 to S5).

## Words

- **End stop:** a solid block that the arm meets at the end of its range.
- **Snag:** a cable that catches on something and goes tight.
- **Feedforward:** torque the computer adds in advance because it knows the load.
- **Off its path:** the board's rule that joint and order may differ by at most 0.10 rad.
- **Too fast:** the board's rule that the joint may leave its order at no more than 1.5 rad/s.
- **Cross-check:** the board's rule that motor and joint angle may differ by at most 0.065 rad.

## What the model contains today

| Item | In the simulated joint | Where |
|---|---|---|
| Load | One stiff link, gravity 17.28 N·m, never changes during a run | `independent/commercial/joint/load.py` |
| End stop | None | `load.py`; VIRTUALJOINT.md, "What this does not show" |
| Range rule in the board | Exists, but `lo = -1e9`, `hi = 1e9` | `joint/outside/part.c:8` |
| Range limit in the drive | `servopos.position_min` and `position_max` set to `nan`, which means no limit | `joint/image/chip.py:58`; moteus `docs/reference/configuration.md` |
| People and contact | Healthy jobs only: a set push of 12 to 20 N·m. The obstacle never refuses to move | `joint/cases/work.py` |
| Frame, cables | None | - |
| Force sensor | Advises only. It compares itself with motor torque, not with the expected load | `joint/outside/boards.py`, `think()` |

## How it fails

"Noticed" means by today's design. Times are hand sums unless a source is named.

| # | Failure | How it starts | Who notices, how fast | What happens then | In the 97? |
|---|---|---|---|---|---|
| 1 | Hub or link screws let go **beyond** the joint sensor | Vibration, missing screw, no thread locker (S1 to S3, S6) | Nobody | Arm falls. Motor, brake and sensor stand still and look healthy | **No.** "Gear slips" and "coupling broken" sit before the sensor, so the watcher sees them |
| 2 | Person or object pinned | Someone reaches in; arm meets a table edge | Board, about 5 ms if fast; at 0.10 rad if slow | Brake closes on the squeeze and keeps it | **No.** "Lower onto a table" is a set push |
| 3 | Load heavier than the computer believes | New hand, new tool, wrong setting (S7) | Nobody below about 40 N·m extra | Hand sags a little. A stop takes over twice as far | **No** |
| 4 | Joint built mirrored, or a left part on the right (S8) | Repair, mirrored limbs | Nobody for certain | Arm moves the opposite way, smoothly | **No** |
| 5 | Joint sensor zero wrong after a repair, any angle | Magnet or sensor refitted | Cross-check, but about 3 in 10 random angles pass | Whole arm stands elsewhere | **Partly.** The two listed ranges are nearly all-pass or all-caught |
| 6 | Cable snags | Loose loop, no strain relief (S4, S5) | Nobody below 40 N·m; then off its path | Sag, then a torn cable. Several wires can go at once | **No.** Only single broken wires |
| 7 | Orders or harness of two joints swapped | Wrong ID, wrong plug | Two boards, about 70 ms, if only the orders are swapped. Nobody if the whole harness is | Wrong limb moves | **No** |
| 8 | Arm hits its end stop | Runaway, fall, wrong zero | Off its path, once the drive leans on it | Shock through gear and force flange. Stop may bend (S9) | **No** |
| 9 | Base or frame loose or cracked | Same as 1 | Nobody. The sensor measures against the loose frame | Hand is off; ringing; at worst the whole arm drops | **No** |
| 10 | Robot hung from a crane with balance on (S10) | Test habit | No joint rule: every joint follows its order | Violent motion of all joints | **No** |
| 11 | Motor taken off with the brake on it | Service | Nobody. No board can help | Arm falls on the person | Not a simulation case. [Accidents](../standards/accidents.md) F5 has a death |
| 12 | Transport pin left in | Service | Off its path after about 0.1 s in a 1 rad move. In small moves nobody | Drive pushes on the pin | **Nearly.** "Brake never opened" acts the same |
| 13 | Payload falls out of the hand | Grip lost (S7, unconfirmed) | Nobody | Arm jumps up about 16 mm for 4 kg | **No.** Low harm to the arm; the object still falls |
| 14 | Wrong person's settings loaded, wrong order typed | Time pressure (S5) | Depends on the mistake | Any of the above | **Partly:** "wrong orders", "orders drift away", "watcher limits far too large" |

**On a 24-joint robot** rows 4, 5 and 7 grow with the number of joints and with every repair. Row 1 grows with the number of screws. We found no rate for any of them.

## The gaps, ranked

Harm and likelihood are **our judgement**, 1 to 5. No published rate supports them.

| Rank | Gap | Harm | Likelihood | Product |
|---|---|---:|---:|---:|
| 1 | Fixing lets go beyond the joint sensor | 5 | 3 | 15 |
| 2 | Person or object pinned | 5 | 3 | 15 |
| 3 | Load heavier than believed | 3 | 4 | 12 |
| 4 | Mirrored joint | 4 | 3 | 12 |
| 5 | Wrong zero at any angle | 4 | 3 | 12 |
| 6 | Cable snag, then several wires torn | 3 | 4 | 12 |
| 7 | End stop: hit, or missing | 3 | 3 | 9 |
| 8 | Loose base | 3 | 3 | 9 |
| 9 | Two joints swapped | 4 | 2 | 8 |
| 10 | Hung robot with balance on | 4 | 2 | 8 |

## Proposed simulated faults, with results by hand

**Values used** (`joint/outside/data.py`): load 17.28 N·m; link 0.18 kg·m²; motor side 5.69e-4 × 15² = 0.128 kg·m²; together 0.308 kg·m². Control stiffness 400 N·m/rad. Control damping by its formula: 1.4 × √(1.778 × 0.308 ÷ 225) × 225 = 15.5 N·m·s/rad. Drive limit 60 A × 0.083 × 15 = 74.7 N·m. Gear 1,614 N·m/rad. Hand at 0.4 m. Gear friction 0.61 N·m + 11.9% of load.

### 1. `link_loose`: the link slips after the sensor
- **Plant:** the link gets its own angle. The joint sensor keeps reading the hub. Slip torque 0 to 14 N·m, or a limit that starts at 35 N·m and shrinks with each slip.
- **By hand, arm level, slip torque 0:** 17.28 ÷ 0.18 = 96 rad/s². After 50 ms: ½ × 96 × 0.05² = 0.12 rad = **48 mm**.
- **What the board sees:** the unloaded hub is lifted by the feedforward, at most 17.28 ÷ 400 = 0.043 rad. That is under 0.10 rad. Its speed is about 0.9 rad/s, under 1.5. Motor and sensor agree.
- **Expect: missed on 16 of 16.** The force flange drops from 17 N·m to 0, but motor torque drops too, so today's advice stays quiet.
- **Fix to try:** compare force with the expected load while holding.

### 2. `blocked`: the hand meets something that does not move
- **Plant:** a stiff spring at the hand, 10 to 100 N/mm, met at 0.5 to 4.7 rad/s, up and down.
- **By hand, 4.7 rad/s downward:** damping alone asks 15.5 × 4.7 = 73 N·m, so the drive is at its limit at once. Less 9.5 N·m of friction, plus gravity: 82 N·m ÷ 0.4 m = **about 210 N**. Impact is extra.
- **Slow contact:** the board acts at 0.10 rad × 400 = 40 N·m. With gravity, less about 5 N·m of friction: 52 ÷ 0.4 = **130 N**.
- **After the stop:** the order runs on about 0.11 rad while the computer slows it at 100 rad/s². That adds 44 N·m or more. With gravity, 130 to 170 N remain. The brake holds at least 60 N·m, so it does not let go.
- **Compare:** the public limit for a hand is 140 N and for a face 65 N ([numbers](../standards/numbers.md)).
- **Expect:** "stopped" on 16 of 16, with the squeeze still there. **Score the force left after one second,** not only the distance.

### 3. `load_added`: 1 to 8 kg more at the hand
- **Plant:** from the start. The computer keeps its old load.
- **By hand, 4 kg:** +15.7 N·m and +0.64 kg·m². Sag 15.7 ÷ 400 = 0.039 rad = **16 mm**, so nobody notices. The rule would need 40 N·m, or 10 kg.
- **Brake stop from 4.7 rad/s with the weakest cool brake, 60 N·m at the joint:**

| | Listed load | 4 kg more |
|---|---:|---:|
| Load less friction | 14.6 N·m | 28.5 N·m |
| Turning mass | 0.308 | 0.948 kg·m² |
| Angle in the 28 ms before grip | 0.150 rad | 0.143 rad |
| Speed at grip | 6.03 rad/s | 5.54 rad/s |
| Angle while braking | 0.123 rad | 0.462 rad |
| **Hand moves** | **109 mm** | **242 mm** |

- With a brake above 100 °C (42 N·m) the same sum gives 0.14 + 1.08 = 1.22 rad, or **490 mm**.
- **Expect: no alarm, and stops 2.2 times as long.**
- **Fix to try:** at every start, hold still and compare motor torque with the expected load.

### 4. `mirrored`: joint and both its sensors reversed
- **Plant:** reverse the sign of motor and joint sensor together against the load.
- **By hand, level, holding:** the feedforward now pushes the wrong way. The error is 2 × 17.28 ÷ 400 = 0.086 rad, less friction. The limit is 0.10. Peak speed is 0.086 × 36 rad/s × 0.46 = 1.4 rad/s. The limit is 1.5.
- **Expect: a coin toss.** The nominal machine passes both rules by a little; heavier machines trip. On a joint with little gravity load, nobody notices at all.
- **Easier variant, only the motor's sign wrong:** too fast trips when twice the plan's speed passes 1.5 rad/s, 45 ms into a 1 rad, 0.4 s move. The joint is then only 0.012 rad (5 mm) off its start.

### 5. `zero_wrong`: joint sensor off by any angle
- **Plant:** offset drawn evenly from 0 to 2π, before power-up.
- **By hand:** the computer rounds to whole motor turns of 0.419 rad. What is left over must pass 0.065 rad to be seen. So 2 × 0.065 ÷ 0.419 = **31% pass**.
- **Why today's cases hide this:** 0.1 to 0.3 rad always leaves more than 0.065, so it is always caught. One turn ± 0.05 always leaves less, so it always passes.
- **A 90° mistake** is 3.75 turns and leaves 0.105 rad. It is caught, but by luck of the gear ratio.
- **Fix to try:** touch an end stop slowly at low torque at the first start after any repair.

### 6. `snag`: a cable goes tight, then tears
- **Plant:** from a drawn angle on, a spring of 20 N/mm at 0.1 m radius (200 N·m/rad). It breaks at 100 to 1,000 N. At the break, joint sensor, brake coil and health wire open together.
- **By hand, breaking at 300 N:** 30 N·m, so the error is 30 ÷ 400 = 0.075 rad = 30 mm. **Nobody notices before the tear** in slow work. At 400 N the path rule acts.
- **After the tear:** the brake coil is open, so the brake grips in about 28 ms. The arm first springs back about 30 mm.
- **Expect:** a stop after every tear, because these wires fail towards "stop". **It would change our minds** if a tear could put 24 V onto a signal wire. Plant that as a second version.

### 7. `end_stop`: a block at each end of the range
- **Plant:** stiff block or 5 mm pad at 50 mm radius. Replay every fault that ended in a fall or a long runaway.
- **Gear shock, link stopped dead at 4.7 rad/s:** 4.7 × √(1,614 × 0.128) = 68 N·m. With the drive still pushing at its limit: 74.7 + √(74.7² + 68²) = **176 N·m**. The force flange ends at 150 N·m. The gear broke at 240.
- **A fall of 1 rad from level:** 17.28 × sin 1 = 14.5 J. The hand arrives at √(2 × 14.5 ÷ 0.18) = 12.7 rad/s, or 5.1 m/s. A pad giving 0.1 rad must supply about 160 N·m, or 3.2 kN at 50 mm.
- **A benefit:** "orders drift away" is missed today on 16 of 16. With a stop, an order running away at 0.5 rad/s passes 0.10 rad about 0.2 s after contact. **Expect it to be noticed.**
- **Room needed:** the soft limit must sit before the block by one stop. The locked prediction's 114 mm is 0.29 rad.

### 8. `base_loose`: the frame moves under the joint
- **Plant:** play of 0.01 to 0.05 rad and a spring of 300 to 3,000 N·m/rad between floor and motor housing.
- **By hand:** 0.05 rad is 20 mm at the hand, and no sensor sees it. In normal lowering gravity keeps the play closed: 36 rad/s² × 0.308 = 11 N·m is less than 17.28. A stop while lifting can open it.
- **At 300 N·m/rad** the frame rings at √(300 ÷ 0.18) = 41 rad/s, close to the joint's own 36 rad/s.
- **Expect:** ringing, no runaway, no alarm. A runaway would change our minds.

### 9. `orders_swapped`: two joints get each other's orders
- **Plant:** two joints, one moves 1 rad in 0.4 s, the other holds.
- **By hand:** the wrong joint passes 1.5 rad/s after 68 ms and 15 mm. The stop adds about 0.08 rad, so **about 47 mm in all**.
- **Expect:** stopped. Then swap orders, sensors and boards together: nobody notices.

### 10. `hung`: whole-robot case
- **Plant:** in the robot model, lift the feet 5 cm off the floor with the balance program running.
- **By hand:** no useful number. Without floor force the program's corrections change nothing, so its orders may grow until they reach the limits.
- **Expect:** joint boards stay quiet, because each joint follows its order. **Fix to try:** no balancing without floor force.

## Cheap repairs, before any of this is simulated

These are proposals. None is a purchase request.

1. **Set the angle limits that already exist,** in the drive and in the board. The drive then limits torque that pushes further out (code 103) and refuses to start outside the range (code 39).
2. **Add a "still and expected load" test at every start.** It addresses gaps 1, 3 and 4. It also needs the true load to be entered after each tool change.
3. **After any repair:** one joint at a time, low torque, arm supported, nobody within reach. Check sign, name and zero against a written list.
4. **Mark every screw in the load path with paint** and look at the marks before each session.
5. **Shape each plug or label it** so that a neighbour's plug does not fit.
6. **Plan how to free a trapped person** before the first powered test.

## Findings from outside

| | Claim and value | Source | Type and confidence | Affects |
|---|---|---|---|---|
| S1 | A small humanoid fell 38 times. Its only two hardware failures came from loose screws and glue | Berkeley Humanoid, §5.3, [arXiv 2407.21781](https://ar5iv.labs.arxiv.org/html/2407.21781) | User report. High for the event; one robot type | `faults.py` |
| S2 | About 14,000 robot hours: loose screws are the main occasional repair, blamed on vibration from impacts. 29 of 190 motors broke | ROBEL, §5.3 and Table 3, [arXiv 1909.11639](https://arxiv.org/pdf/1909.11639) | User report, approximate, development time included. Medium; small servo robots | `faults.py` |
| S3 | A leg broke in a learning run, and a screw was found missing | Open Ant, Fig. 6(g), [arXiv 2607.18488](https://arxiv.org/pdf/2607.18488) | User report. The authors say only that it could have mattered. Medium | `faults.py` |
| S4 | The same robot's cables tangled and a person had to pause it. A power plug also lost contact under vibration | Same paper, experiments and §10.2 | User report, plug fault seen on an oscilloscope. High | `faults.py` |
| S4b | Loops and slack can catch on fixtures or the robot itself | igus blog, 24 June 2026, [page](https://blog.igus.ca/?p=6000) | Vendor claim, no numbers. Medium | `faults.py` |
| S5 | In a 2015 robot contest the top six teams all had major operator errors. One team's robot ran hours or at most days between failures | Atkeson and others, §2.1, §2.2, [PDF](http://chenggang-liu.com/publications/jfr-what.pdf) | Team self-reports. High for the statement | FAULTTREE.md |
| S6 | Six screws in a surgical arm's mount may break over time. If all six break, the mount can separate | New Zealand regulator, [ref. 37552](https://www.medsafe.govt.nz/hot/Recalls/RecallDetail.asp?ID=37552) | Official recall. High | PARTS.md |
| S7 | A payload set about 1.2 lb (0.5 kg) too high made an arm rise by itself in hand-guiding mode | Robot maker's forum, 2017, [thread](https://forum.universal-robots.com/t/teach-mode-freedrive-malfunction-with-incorrect-payload/1234) | User report, cause confirmed by the user. Medium. A [2025 thread](https://forum.universal-robots.com/t/sudden-unwanted-movements-after-release-of-object/41085) on a dropped load is a guess | `host.py` |
| S8 | A replaced humanoid wrist read about 90° off. The owner suspected a right-hand part on the left | Reseller forum, 2025, [thread](https://forum.mybotshop.de/t/unitree-g1-new-wrist-for-left-joint-calibration-or-hardware-issue/1463) | User report, cause **not** confirmed. Low to medium | `faults.py` |
| S8b | Sideways drift of a new walking robot is "almost always a joint sign/offset error" | Quad-SDK [FAQ](https://robomechanics.github.io/quad-sdk/ros2/faq/) | Developers' experience, no count. Medium | COMMISSIONING.md |
| S9 | A stop pin deformed by a hard collision must be replaced. Hitting stops can shorten gearbox life | ABB manuals: IRB 1660 [p. 108](https://www.manualslib.com/manual/1598427/Abb-Irb-1660.html?page=108), IRB 760 [p. 120](https://www.manualslib.com/manual/1311005/Abb-Irb-760.html?page=120) | Maker's instruction. High | HOLDARM.md |
| S10 | A humanoid hung from a crane thrashed and damaged equipment. No injury | OECD incident record, July 2025, [record](https://oecd.ai/en/incidents/2025-07-21-b91f) | Press reports. High that it happened. The record gives **no** cause; "balance on while hung" is our guess | ROBOTSTOP.md |

## What we did not find

- **A rate** for loose screws, snags or mirrored joints in robots of this size.
- **A measured torque** from a snagged or stiff cable. Two searches gave patents and vendor pages only. The 20 N/mm and 100 to 1,000 N above are our choices.
- **A measured shock** at a robot's end stop. One search.
- **A standard human-error rate** for swapped plugs. The search named a handbook, but we did not open it, so we give no number.

## Evidence against our current advice

- **Better watching electronics does not help with gaps 1, 4 and 9.** Every sensor it reads agrees with the fault. A paint mark, a written check and an end stop do more.
- **"Close the brake" is the wrong last step for a pinned person.** It keeps the squeeze.
- **For the advice:** none of these failures favours a custom motor drive. They are the same with any drive.

## Experiment cards

| Question | Why | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Do faults 1 to 6 pass today's guards? | They decide whether the board needs a load check | Add them to `faults.py`, 16 fresh machines each | Missed: 1, 3 all; 4 about half; 5 about 31%; 6 until the tear | Fault 1 noticed on most machines | heavy | high |
| Do angle limits and end stops catch the missed order faults? | Cheapest repair | Set limits, add a block, replay the missed cases | "Orders drift away" from 16 missed to 0 | Healthy work stopped | heavy | high |
| How much force stays after a stop on a blocked hand? | Trapped person | Spring at the hand, score force after 1 s | 130 to 170 N | Under 65 N | heavy | high |
| What does our own cable bundle pull? | No source gives it | Unpowered: spring scale on a cable at 0.1 m radius, arm fixed | Unknown | Over 400 N without tearing | hardware | medium |
| Do marked screws move? | No rate exists | Inspect paint marks after each guarded session | None in the first hours | Any moved mark | hardware | high |

## Limits of this page

- The hand sums leave out gear play, sensor delay and most friction. Treat them as good to about 20%, and less for impacts.
- The mirrored-joint and loose-hub results sit close to limits or rest on one nominal machine. They need the simulation.
- Several web pages were read through an automatic page reader. The contest paper and the two robot papers S2 to S4 were searched as text, not read in full.
- Gaps 1 and 5 touch the gear and joint-sensor pages of this folder ([part 3](part-03.md), [part 5](part-05.md)).
