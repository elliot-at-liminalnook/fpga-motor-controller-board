# Whole-robot stop logic: specification

**Proposal, not an owner decision.** *2026-12-23, corrected after [review](robot-stop-logic-REVIEW.md) the same day. Reading and hand sums only. Robot numbers are our simulation or estimates; nothing was built or measured. This is not a safety assessment.*

## Purpose

This page says what the whole robot does when one joint stops, when somebody presses a button, and when its own balance program dies. It protects the machine from falling where it can. It does not make the robot safe to stand near: only distance or an overhead support does that.

## The logic in six lines

1. **One joint stops:** foot down the shortest way, stand, keep balancing. Wait until a hoist holds the robot.
2. **A silent joint is a stopped joint, not a dead program.** It never locks the robot by itself.
3. **"Stand" button:** the same foot down and stand, asked for by a person.
4. **Red button:** closes all brakes at once. It may fell a stepping robot. It has a second path that does not use the shared lock wire.
5. **Balance program silent:** hardware closes the brakes after one agreed time. Today three clocks disagree about that time (see "The silence conflict").
6. **No crouch and no routine supply cut** in the first version.

**The robot steps only under a nearly tight overhead support, in both stages.** No simulation and no test on this page lifts that rule.

## Words

- **Balance program:** the part of the robot computer that keeps the robot upright.
- **Sign of life, or pulse:** a signal the balance program sends after each complete, healthy cycle.
- **Lock:** all brakes close, then all drives are reset, then the supply is cut.
- **Reset:** a wire holds the drive's processor off, so its motor cannot push.
- **Latch:** a small memory circuit. Once set, only a person's new start clears it.
- **Lock wire:** one shared wire, high while running. Low means "lock" on every board.
- **Stop board:** our planned board that closes one joint's brake and resets its drive.
- **Branch:** one supply cable feeding several drives.
- **Contactor:** the main switch between battery and robot.
- **Settled:** both feet down, weight between them, body still. **Limp:** no torque.
- **N·s:** size of a push, force times time.

## Two stages

| | Stage 1, now | Stage 2, only if card A passes |
|---|---|---|
| "Stand" button | Request only, no timer | Merged into the red button |
| Red button | Locks at once | Request at once, lock after 3.2 s |
| Covered button "only when held" | Not needed, red does it | Locks at once |
| Stand key | Not needed, red locks everywhere | Needed, see requirement 24 |
| Crouch | Left out | Only after card E |
| Robot may step | Under the support | Under the support |

*Why two stages:* the [second fall review](../fall/SECOND.md) (change 1) keeps the red button direct and the timer on paper. The [button page](../followup/stop-button.md) supplies the timer's design. Stage 2 wins if at most 10% of healthy stepping robots fall with the timer **and** more than 10% fall with the direct lock. That 10% only chooses between two buttons. It is not an accepted fall rate.

## Requirements

"Checked by" names a test at the end of this page or a card. *Sim* means our simulation.

### One joint stops

| # | Requirement | Value and tolerance | Reason | Source | Checked by |
|---|---|---|---|---|---|
| 1 | The joint's own stop board acts first, without the robot computer | Brake grips within 44 ms of the fault (sim) | Nobody holds the joint before that | [STOPBOARD](../../topics/STOPBOARD.md), "How a stop runs" | Test 6 |
| 2 | The program treats a joint as stopped when its board says so **or** when its drive misses 4 answers in a row, whichever comes first | 4 cycles = 16 ms; the report within 100 ms | 3 of 35 fell with news after 2, 20 or 100 ms; 4 of 35 at 300 ms | [ROBOTSTOP](../../topics/ROBOTSTOP.md), "How soon"; the 4 cycles are in our walking program, `stepping/walk.hpp` line 72 | Test 3, card G |
| 3 | A lifted foot goes down the shortest way, ahead or back | Normal pace, not faster | 1.5 to 2 times faster did not help and moved the hands faster | ROBOTSTOP, rule 2 and below | Test 3 |
| 4 | Then the plan stops, the arms stop, and the healthy joints keep balancing | No time limit | 2 of 76 fell. When everything braked, 45 of 76 | ROBOTSTOP, rule table | Sim done; card F |
| 5 | **Neighbour joints keep their supply. No routine cut** | Cut only (a) on a short, at once, or (b) if the reset failed: see below | An early whole-leg cut felled 22 of 76. The good result came from brake and reset, not from the cut | [Switch verdict](../debates/switch-per-VERDICT.md), "What the project should do now", 1 | Test 6, card D |
| 6 | No further step, no walking away | Until a new start | Never tried with a stopped joint in our runs | ROBOTSTOP, rule 4 | Test 3 |
| 7 | **The balance program never orders a lock.** After a joint stop a person presses the red button, and only once a hoist carries the robot | Hoist worked from outside the reach of requirement 27 | 10 N·s felled 24 of 24 braked robots. Balancing: 2 of 24, or 10 of 24 with a whole limb cut | ROBOTSTOP, "Harder bumps" | Test 3 |

- **Requirement 7 binds the program only.** Silence, the red button and a lost brake supply still lock a robot that nobody holds. That is their purpose, and it is why the support stays.
- **When has a reset failed?** The drive still pulses or its reset lead is still high 4 ms after the reset ([BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md)), or the joint still turns 45 ms after the brake order. "Still turning after 9 ms" is no longer a reason: a loaded joint nearly always does. The 45 ms is a design decision. It also cuts the branch when a brake does not grip, which helps nobody; the board cannot tell the two apart.
- **A failed reset must not wait for the robot to settle.** By hand, a drive pushing at 60 A gives 60 × 0.083 × 15 = 75 N·m. With 17.3 N·m of load that is 92 N·m, against 4 × 15 = 60 N·m of brake. So the joint runs through its closed brake. The neighbours then drop onto their brakes, which is the smaller harm. Not simulated on the whole robot.
- **The counts may be slightly low.** A code review found runs that ended while the robot was still tipping: 22 of 76 is at least 23, 94 of 173 at least 96. The 2 of 76 does not change ([review](../code-studies/robotstop-REVIEW.md)).
- **The gap in requirement 7 depends on a guessed floor.** On a rigid floor a braked robot takes 10.0 N·s by hand, not 8.1 ([verdict](../debates/stop-near-people-VERDICT.md), point 3).

### Several silent joints: one rule

**Known silent joints never end the sign of life.** The pulse means "the program is healthy", not "the legs are healthy".

| Case | What the robot does | Evidence (sim) |
|---|---|---|
| One joint | Foot down, stand | 2 of 76 fell |
| Two joints | The same | None. Never simulated (card H) |
| A whole leg without supply or without its bus | The same, hands kept still | 22 of 76 fell, against 45 of 76 when everything braked. With a foot in the air 94 of 173 |
| Lock wire broken to one leg | The same as a leg without supply | Same runs |
| No leg drive answers at all | The pulse ends: lock | Both legs cut: 32 of 39 fell. Balancing no longer helps |

*Confidence:* medium for one leg, low for two joints. The "22 against 45" comes from one frozen joint plus the cut of its limb.

### Balance program and its silence

| # | Requirement | Value and tolerance | Reason | Source | Checked by |
|---|---|---|---|---|---|
| 13 | The sign of life comes from the balance cycle itself, never from a timer or a second task | One pulse each 4 ms cycle. Faster than 2 ms counts as a fault. Gaps of 20 to 40 ms are logged and do not lock | A helper task lives on after the program has died | Fall review 2; button page | Test 4 |
| 14 | The pulse is sent only if the cycle ended before the next one was due, the body sensor's reading is at most 8 ms old, every number is finite and inside its limit, the board's last question was answered, and at least one leg drive answers | 8 ms = two cycles, *design decision* | Our simulated program once sent "not a number" to every drive | ROBOTSTOP, last section; button page | Test 4, card G |
| 15 | Silence closes all brakes, in hardware | 50 ms (40 to 60), **provisional** | Lean grows 1.15 times in 50 ms, by hand. A false alarm fells about 59% averaged over a walk: 87% with a foot in the air, 30% with both down | Button page, sum 3; ROBOTSTOP, "At the moment of the stop" | Card B |
| 16 | Only one clock decides about silence. The others end later | **Not met today**, see "The silence conflict" | Today they contradict each other | Fall review 2 | Card B |

*The fall shares in requirement 15 are borrowed from runs in which one joint was also frozen.*

### Buttons, stand and supplies

| # | Requirement | Value and tolerance | Reason | Source | Checked by |
|---|---|---|---|---|---|
| 17 | The program confirms every request. If not: stage 1 sounds an alarm and the person uses the red button; stage 2 locks in hardware | Confirm within 100 ms; act at 125 ms (100 to 150) | A program that ignores a person has failed | Button page | Test 2 |
| 18 | *Stage 2:* the lock timer starts from the latch. No program can stop or lengthen it | 3.2 s (2.9 to 3.5) | The longest way to "settled" is 2.79 s by hand. Two of its four terms are guesses | Button page, sum 1; [its review](../followup/stop-button-REVIEW.md) | Test 2, card A |
| 19 | *Stage 2:* a backstop on every stop board. The first to end pulls the shared lock wire for all | 4.2 s (3.8 to 4.6) | Separate timers lock the legs up to 0.8 s apart | Button page | Test 2 |
| 20 | Lock order | Brakes, reset after 45 ms (34 to 56), cut 4 ms later (3.2 to 5.3), contactor 12 ms | The slowest brake grips after 32 ms (sim) | STOPBOARD, limits | Test 6 |
| 21 | The red button stays in, its contacts are forced open, and a contact block that falls off reads as "pressed" | Two contacts, either one is enough | A loose block otherwise hides the button | Button page, findings 6 and 13 | Test 2: take the block off |
| 22 | A broken wire means "stop" or "do not start" | Every wire of this logic | A stop must survive a failure | Button page, "Wires" | Test 1 |
| 23 | Only a person ends a stop | Start button held 100 ms and let go, **and** the computer asks | A loose contact once undid a stop on paper | BOARDFIRMWARE | Test 2 |
| 24 | *Stage 2:* on the stand every press locks at once | A key in the stand's plug, read only in OFF | A hanging robot has no foot to put down. A slack safety line is not a stand | Button page | Test 7 |
| 25 | Low battery, first level: asks for "stand" and sounds an alarm | Under 27.0 V for 0.5 s under load, **provisional** | One battery string at 26.1 V resting sags to 23.3 V by hand at 451 W. No pack is chosen | Button page, sum 6 | Test 5 |
| 26 | Sagging 24 V brake supply, first level: warns and asks for "stand" | Under 21.6 V | Borrowed from the maker's ±10%, an assumption | [Standards review](../standards/SECOND.md), 3 | Test 5 |
| 32 | **The red button has a second path without the lock wire.** Its second contact also drops the contactor through its own slow relay | 150 ms (100 to 200), *design decision*: later than a normal lock of 73 ms | If the lock wire touches 24 V it stays high, and every other stop acts through it | Review, 3; hand sum below | Tests 1 and 2 |
| 33 | Low battery, second level: lock, but only from STAND | Under 24.8 V for 0.5 s, **provisional** | The joints need 24.8 V. An ordered lock holds the joints until the brakes grip; a battery that switches off does not | Button page, sum 6; *level is our choice* | Test 5 |
| 34 | Brake supply, second level: lock all brakes together | Under 14 V, and only with coil pulses that follow the rail | Otherwise brakes drop out one by one | [Low brake supply](../followup/brake-low-supply.md), "What to change" | Test 5 |

- **Requirement 32, by hand.** The contactor sits ahead of the boards and the 24 V converter (STOPBOARD, "The two boards"). After it opens, the drives' capacitors still feed them: 24 × ½ × 1.2 mF × (37.8² − 8²) = 19.7 J, about 70 ms at 279 W. Longest: 200 + 12 + 70 + 32 = **0.31 s** to grip. At lower power the capacitors last longer. The joints are then limp until the brake grips, because reset comes at the same moment. *Confidence: medium, no drawing exists.*
- **What it does not cover:** silence with the lock wire stuck high. That takes two faults. The start test must see the lock wire go low at every board.
- **Requirement 33, how long is left?** 118 W for motors and at most 161 W for brakes make 279 W. Each watt-hour then lasts 3,600 / 279 = 13 s. That is the walking average, and standing may need less.
- **Requirement 34 needs the pulse correction first.** With today's fixed pulses a cold brake may let go at 17.5 V and a hot one near 23.6 V, by hand. The maker does not publish the brake's drop-out current. A brake maker's own controller switches off at 21 V ([its review](../followup/brake-low-supply-REVIEW.md)).

### People

| # | Requirement | Value and tolerance | Reason | Source | Checked by |
|---|---|---|---|---|---|
| 27 | Nobody within reach while it steps, or after a stop until the hoist carries it | A body height plus an arm's length | The first simulated robot fell 0.75 s after the stop | ROBOTSTOP; [test review](../tests/robotstop-REVIEW.md) | Rule on paper |
| 28 | An overhead support for every stepping robot, with a way to take up its slack from outside | Rated for 1.8 to 2.7 kN (50 or 100 mm slack), nearly tight | 45 of 76 fell when everything braked. A dead program, a leg without supply and an empty battery still fell it | Standards review, 1 | Weight test of the support |
| 29 | The plan to free a trapped person exists, and is practised without power, before the first joint with a brake gets power | Order: drive off, support the limb, then free | A closed brake needs about 150 to 306 N at the hand to move | Standards review, 5 | Test 9 |
| 30 | No motion order may free a person | – | The program may be what failed | Button page | Rule on paper |
| 31 | Each brake is tested at every start and after 8 hours or a shift | 1.3 times its own load: 1.5 N·m at the heavy joint's brake, arm hanging, travel limited | A brake that does not grip stays hidden until then | Standards review, 2 | State TEST below |

**How a person is freed is undecided:** a hand box that opens one brake, or a bar and a removable coupling. With the brake open the limb still presses with 17.3 N·m / 0.4 m = 43 N.

### Crouch: left out of stage 1

**A crouch ends nothing.** Afterwards the robot still balances and waits. It takes 45.5 kg × 9.81 × 0.12 m = 54 J out of a possible fall, about 17% of the standing height. For that it needs a sure joint name, a way for a person to ask, and two heavy simulations. Requirements 8 to 12 are kept for later.

| Stopped joint | Crouch? | Fell in the crouch (sim, only that joint cut) |
|---|---|---:|
| Knee | **No** | 45 of 54, and 24 of 24 when standing |
| Ankle pitch | **No** | 37 of 42, and 24 of 24 when standing |
| Any leg joint with the whole leg cut | **No** | 24 of 24 for each |
| Hip pitch | Yes | 0 of 54 |
| Hip roll | Yes | 1 of 43 (that robot also falls with nothing stopped) |
| Hip yaw | Yes | 0 of 41 |
| Ankle roll | Yes | 0 of 46 |
| Arm joint | Yes | 0 of 36 |
| Name in doubt, two joints, or half a leg cut | **No** | Never tried |

Source: ROBOTSTOP, "When a crouch is safe". A stopped knee or ankle pitch keeps that leg long, so the other leg folds and tips the robot.

| # | Requirement, if a crouch is ever built | Source | Checked by |
|---|---|---|---|
| 8 | Only from two still feet, straight down, flat floor, 0.12 m in 2 s | The only crouch we tried (ROBOTSTOP) | Test 3 |
| 9 | A person asks for it. The program never starts it alone. The button for this is not designed | *No reference, design decision* | Test 3 |
| 10 | The stop board's name for the joint and the program's own finding must agree. Else: stand | Verdict on people, "What to do now" 1 | Card C |
| 11 | After the crouch the robot keeps balancing. It does not brake by itself | Verdict on people | Card E |
| 12 | Hands go down only if no leg lost its supply, slowly, after settling. With a leg cut 19 of 44 lifting robots fell; with an arm cut 0 of 36 | [Code review](../code-studies/robotstop-REVIEW.md), A | Test 3 |

*Standing needs no joint name.* In the simulation "foot down, then stand" never uses which joint stopped (`robotstop/plant.cpp` line 37, code reading).

## States and timing

| State | What the robot does | Enters when | Leaves when | Time |
|---|---|---|---|---|
| OFF | Brakes closed, drives in reset, supply off | Power-up, or a person clears LOCKED | Person presses start: TEST | – |
| TEST | Checks without supply first, then supply on. One drive at a time pushes against its own closed brake | From OFF. Limbs hanging or supported | All passed: READY. Any failure: OFF | Not worked out |
| READY | Brakes closed, drives awake | From TEST | Start button and computer agree: OPENING. No order: OFF | 10 s |
| OPENING | Brakes open one by one. **Robot on its support. No steps** | From READY | 0.6 s after the last brake: RUN. Lock cause: LOCKING | See below |
| RUN | Works, may step under the support | From OPENING | One joint stopped, or any request: SETTLE. Lock cause: LOCKING | – |
| SETTLE | Arms stop. Foot down, weight between the feet | From RUN | Both feet still: STAND. Lock cause: LOCKING. **Not settled after 3 s: alarm, keep balancing** | Weight centred by 1.7 s, settled by 2.8 s, by hand |
| STAND | Balances on two feet. No steps | From SETTLE | Lock cause: LOCKING | No limit. *Stage 2, after a request:* until 3.2 s from the press |
| CROUCH *(later)* | Sinks 0.12 m, then balances there | From STAND, one named harmless joint | A request or a second stopped joint: stop sinking, balance there. Lock cause: LOCKING | 2 s |
| LOCKING | Brakes, reset, cut, contactor | Any lock cause | LOCKED | At most 56 + 5.3 + 12 = 73 ms |
| LOCKED | Stiff, no motor power, alarm on | From LOCKING | Hoist carries the robot, then a person clears it: OFF. Person trapped: RELEASE | – |
| RELEASE | One brake open, drives dead | From LOCKED only, limb supported | Hand off: brake closes, back to **LOCKED** | – |

- **OPENING, by hand.** The push for one brake lasts 200 ms (the maker allows 140 to 210). One stop board opens its four brakes in 0.8 s. If all 24 open one after another it is 4.8 s. Then 0.6 s for the coils to settle.
- **A lock during OPENING leaves joints limp for a moment.** A brake that is still opening needs up to 64 ms, but reset comes after 34 ms at the earliest: 30 ms, or 4 mm of free fall. On the support that is acceptable. So the reset timer stays as it is.
- **A leg locked in the air never settles.** The robot then stays in SETTLE with the alarm on, until the hoist takes it.

**Lock causes:** red button (stage 1), silence, brake supply under 14 V, battery under 24.8 V in STAND, battery switched off. *Stage 2 also:* direct lock button, stand key set together with a press, missing confirmation, main timer, backstop.

**Priority:** lock beats request, request beats every motion order. A stopped joint and a request together: same path, and the request's rules win.

**After the press, by hand**

| Case | Brakes ordered | Motor power gone |
|---|---:|---:|
| Red button, stage 1, or stage 2 on the stand | at once | 73 ms |
| Red button with the lock wire stuck high | about 0.28 s | about 0.28 s |
| Stage 2, program ignores the request | 150 ms at most | 150 + 73 = 223 ms |
| Stage 2, normal | 3.5 s at most | 3.6 s |
| Stage 2, main timer dead | 4.6 s at most | 4.7 s |

## The silence conflict

**Today the shortest clock wins, and it is not the one in requirement 15.** This comes from reading rules side by side. Nobody has run the whole chain.

| Clock | Value | What it does | Source |
|---|---:|---|---|
| Permission in each order | 20 ms | The drive lets go, its health pulses stop, its board closes the brake and resets it | [Permission time](../followup/permission-time.md) |
| Crouch path | 30 ms | Go on, slow down, brakes after 0.25 s | [RECOVER](../../topics/RECOVER.md), "Lost leg bus" |
| Sign of life | 50 ms | All brakes close | Button page |
| Drive's own time-out | 50 ms | Meant to hold. But the health pulses stop in that mode too | Button page; `joint.patch` line 1131 |
| Stop board, computer quiet | 100 ms | Pause | STOPBOARD, `host_quiet` |

- **If the program dies and its orders stop with it:** let go at 20 ms, brake grip by 20 + 0.3 + 31.9 = 52 ms.
- **In between the leg is limp** for up to 32 ms. Free fall in that time: ½ × 9.81 × 0.032² = 5 mm, before the brake starts to slow it.
- **Lean by hand:** e^(0.052 / 0.36) = 1.16 times. With requirement 15 the grip comes by 60 + 32 = 92 ms, 1.29 times. So the early clock is not worse for balance. It is worse for false alarms: nobody has shown 20 ms to be quiet for 500 hours.
- **A drive that should carry the leg until its brake grips must outlast 92 ms,** and its board must not reset it for silence alone. Today both fail.
- **The evidence points two ways.** Going on for 30 ms and braking at 0.25 s kept 12 of 12 up, against 9 of 12, but only while crouching on both feet. In mid step nobody has tried it.

**Until card B decides:** keep 20 ms.

## Failure table

| What fails | Who notices | What happens |
|---|---|---|
| One drive freezes, pushes wrongly or lets go | Its stop board, within about 12 ms; a joint that only falls may take longer | Brake and reset. SETTLE, STAND. 2 of 76 fell (sim) |
| Reset does not work | Same board | Its branch is cut at once. Neighbours drop onto their brakes |
| One drive shorts the supply | Fuse or branch switch | Its branch dies at once. A lifted leg may lock in the air |
| Whole leg loses supply or bus, foot in the air | Stop boards, program | SETTLE cannot lower that leg. 94 of 173 fell (sim, supply cut) |
| Second joint stops | Program | SETTLE, STAND. Never simulated |
| Wrong joint named | – | No effect in stage 1: standing needs no name |
| Balance program dead | Sign of life or permission | Brakes close. Nearest simulation: 87% fell with a foot in the air, 30% with both down |
| Program alive but balances badly | **Nobody** in stage 1, except a person with the red button | Stage 2: the timer ends it after a press |
| Program ignores a request | Confirmation timer | Stage 1: alarm, a person must press red. Stage 2: lock after 150 ms at most |
| False loss of life | Nobody at once; the log | A needless lock. In mid step probably a fall |
| **Lock wire stuck high** | Start test only | Red button works through the contactor, about 0.31 s to grip. **Silence and low supply do not lock** |
| Lock wire broken to one board | That board | One branch locks alone. For a leg: as "whole leg loses supply" |
| Request wire broken to one board (stage 2) | The board's report on the bus | Computer stops the whole robot before that backstop ends |
| The shared lock wire is pulled low by mistake | At once | Whole robot locks. The price of the shared wire |
| Lock latch stuck at "run" | Start test, daily press | The second contact drops the contactor |
| Slow relay of the second path stuck closed | Daily press, timed with the lock wire held high | The first path still locks |
| Brake does not grip | Only the test in TEST | The joint goes limp at reset. Knee or hip roll: expect a fall |
| Brake supply sags | 24 V watcher | Under 21.6 V: warning, SETTLE, STAND. Under 14 V: lock |
| Battery runs down | Battery watcher | Under 27.0 V: alarm, SETTLE, STAND. Under 24.8 V in STAND: lock |
| Battery switches off in mid step | – | All brakes close, joints limp until they grip. Probably a fall. No answer except the support |
| Stand key says "stand" on the floor (stage 2) | Person at the start | A press locks in mid step |
| Stand key says "floor" on the stand (stage 2) | Person at the start | Legs may move up to 3.5 s in the air |
| Bump of 10 N·s after the lock | – | The braked robot tips |

## What it costs

| Item | Stage 1 | Stage 2 adds |
|---|---|---|
| Parts | "Stand" button, red button with two monitored contacts, latch, slow relay to the contactor, sign-of-life window timer, 24 V and battery watchers with two levels each, shared lock wire | Main timer with a 1% capacitor, a backstop and one lock output on each stop board, covered button, stand key |
| Price | **Not priced.** No list exists | Not priced |
| Hours | About 127 (69 to 278) for a board of its own | Partly included; changes to the stop boards are not |
| New ways to fall | False loss of life; lock wire broken to one leg; stuck shared wire | Backstop on one board; timer too short |

- **Hours are an analogy, low confidence.** Our stop board list (`independent/commercial/studies/stopspec/hours.csv`) gives 32 h for timers, latch and button loop, 41 for layout and order, 20 for cables, 34 for power rails: 127. Low 17 + 24 + 10 + 18 = 69, high 68 + 92 + 42 + 76 = 278.
- **Not in the 127 h:** the balance program's own part, the stop boards themselves, and the tests on a robot.
- **A cheaper way may exist.** Each planned stop board already has a run latch and a stop-button loop (STOPBOARD, "The two boards"). A window timer that opens this loop might do stage 1 without a new board. It needs a drawing and test 1 before anybody relies on it.
- **The battery watcher earns its place only through requirement 33.** For a mere request, the voltage that the drives report would do (moteus `registers.md`, 0x00d).
- **A bought relay could replace the stage 2 main timer for a first build.** Pilz PNOZ s5: 3 s step, 2.95 to 3.05 s when healthy, 235 g. With a fault it ends by 3.47 s, but it may end early without a stated limit. It has no input for a sign of life (button page, finding 7).

## Left out on purpose

- **Stepping on, or walking to a stand, with a stopped joint.** Not in our runs.
- **Crouching, and braking after a crouch with nobody holding.** Not before card E.
- **A routine supply cut, and a supply switch for each joint.** See requirement 5.
- **moteus "hold" as a stop.** With "hold", 3 of 24 stood on a carrying hip roll (fall review 5).
- **A promise about pushes.** No limit is claimed.
- **A different ending for a robot that is already falling.** Undecided.
- **A fast fault wire to the computer.** News after 100 ms did as well as after 2 ms. This holds only because a silent joint no longer ends the sign of life.

## Tests of the logic

Tests 1 to 5 need no motor. Nobody is in reach in tests 6 to 8 and 10. The owner reviews every hardware test first.

| # | Test | Pass |
|---|---|---|
| 1 | Paper: break every wire four ways (open, ground, supply, neighbour). Also walk every state against every lock cause, a second stopped joint and a cut leg | No single break disables the red button. Every state has a next state |
| 2 | Bench, lamps for brakes: 100 presses, with bounce and double presses, while the program tries to delay. Repeat with the lock wire tied high, and with the contact block taken off | Every lock inside its range, counted from the first press. Contactor drops at 100 to 200 ms, plus 12. No restart without a person |
| 3 | Program in simulation: all 24 joint names, one wrong name, two names, a silent leg | No new step, no lock ordered by the program, pulse goes on |
| 4 | Stop, freeze and loop the balance program; let it send "not a number". **Then repeat with one drive connected, motor unloaded** | Brakes ordered within 60 ms, power gone within 60 + 73 = 133 ms. With the drive: record which clock acts first. Today we expect 20 ms, so requirement 16 fails |
| 5 | Lower the battery and the 24 V supply, slowly and suddenly | "Stand" at 27.0 V and 21.6 V. Lock at 24.8 V in STAND and at 14 V. No restart when they return |
| 6 | One guarded joint with a weight. Also with the reset lead unplugged | Order and times of requirement 20. No cut after a good reset |
| 7 | Robot on its stand, red button. Stage 2: key plugged in | Lock at once, no leg motion |
| 8 | Quiet running: 300 h on the stand, then hours under the support counted separately | Target: under one false loss of life in 100 h. No false alarm in 300 h shows that with 95% confidence, for a hanging robot only |
| 9 | Freeing drill with a dummy limb, no power | Freed without a restart. The limb never drops |
| 10 | Stage 2, under the support: 20 presses at random moments. **Log the force in the rope, because the support hides a fall.** A press counts as a catch above 45 N (a tenth of the weight, *design decision*) | At most 4 catches. This checks the simulation. It proves no fall rate and does not remove the support |

*Test 10 by hand:* if 5% of presses need the rope, 5 or more catches in 20 have a chance of about 0.3%. So 5 catches mean the simulation is wrong.

## Open questions and the cheapest test for each

| Card | Question and why | Method | Expected by hand | Changes our minds | Load, priority |
|---|---|---|---|---|---|
| **A** | Which button fells fewer healthy stepping robots? Decides stage 2 | ROBOTSTOP simulation, 80 healthy robots, a third of the presses in the first and last step. Lock at once against timers of 1.5, 2, 2.5, 3.2 and 4 s. Watch 8 s after the lock | At once about 59%; 3.2 s: 1 to 5% | Over 10% at 3.2 s, or under 10% at once | Heavy, 1 |
| **B1** | Which clock acts first when the computer dies? | One virtual joint, today's settings: print let-go, brake order, reset, grip | 20, 20.2, 23.2 and up to 52 ms | Any other order | Light, 1 |
| **B2** | What silence time should close the brakes? | Card A's robots with a dead program: 20, 50, 100 and 250 ms, legs limp or carried until the grip. Once stepping, once crouching | Stepping: 20 and 50 alike, 250 worse (lean e^(0.282 / 0.36) = 2.2 times at the grip). Crouching: 250 better | One time wins in both | Heavy, 1 |
| **C** | What does a wrong joint name cost? Only for a crouch | Rows of the crouch table with a knee reported as a hip | About as bad as the knee row, 24 of 24 | Few falls: then requirement 10 can go | Heavy, 3 |
| **D** | Does a cut for a failed reset or a short fell the robot? Decides the wiring | Foot in the air, half a leg cut at once. Count any lock that follows | Near 9 of 39, against 5 of 39 for one joint | 6 more falls in 39 than with a joint cut | Heavy, 2 |
| **E** | Is "crouch, then brake" as hard to tip as balancing? | 24 robots, bumps of 8, 10 and 12 N·s from four sides, our floor and one four times stiffer | The crouch tips near 9.6 N·s on our floor | It falls no more often at 10 N·s | Heavy, 2 |
| **F** | How long can it stand and wait? Requirement 4 sets no limit | Motor heat of the standing pose with one locked joint, from stored torques | No basis for a number | Under 10 minutes: then the hoist must come sooner | Light if stored, 2 |
| **G** | Does the sign of life survive one joint stop? | Add requirements 2 and 14 to the ROBOTSTOP simulation. Compare with the old rule, which ended the pulse at an unreported silent joint. Reports after 2, 20, 50 and 100 ms | New rule: near 2 of 76 at every time. Old rule at 100 ms: near 45 of 76 | The new rule also locks | Heavy, 1 |
| **H** | Two silent leg joints: stand or lock? | Two joints of one leg stopped, standing and stepping | Standing: alike. Stepping: standing on is better | Lock fells no more | Heavy, 2 |

**Also open, with no cheap test:** the real floor (walking already fails at 14 kN/m under each sole corner, 16 of 24 finished), the drop-out voltage of the real brake, and what a real robot does in all of this.

## Pages this would change

| Page | Now | Change |
|---|---|---|
| `topics/STOPBOARD.md`, rule 4 | Cuts the branch 9 ms after a reset if the joint still moves | Cut only on a short or a failed reset |
| `topics/STOPBOARD.md`, stop button | Both contacts in one loop | Second contact also drops the contactor, slowly |
| `topics/STOPBOARD.md`, `host_quiet` | 100 ms, pause | One silence rule, after card B |
| `topics/ROBOTSTOP.md`, rule 5 | "Nothing but the bad joint lost its supply" | "No leg lost its supply" (0 of 36 fell with an arm cut) |
| `topics/RECOVER.md`, "Lost leg bus" | Its own path | Same silence rule |
| `topics/BOARDFIRMWARE.md` | The question goes to the robot computer | The balance cycle answers it |
| `followup/stop-button.md`, sign-of-life rule 2 | A silent joint ends the pulse unless already reported | Silent joints do not end it |

## Confidence

- **High in our model, medium for a real robot:** do not brake in mid step.
- **High:** the old sign-of-life rule contradicted the 100 ms report time (rules and code read side by side).
- **Medium:** foot down and stand, the crouch table (one crouch, flat floor), the request logic, the second path of the red button.
- **Low:** every time marked provisional, two stopped joints, the 3.2 s timer, the hours.

## Sources read

[Fall](../fall/SECOND.md) and [its review](../fall/REVIEW.md), [standards](../standards/SECOND.md), [verdict on people](../debates/stop-near-people-VERDICT.md), [verdict on switches](../debates/switch-per-VERDICT.md), [button](../followup/stop-button.md) and [review](../followup/stop-button-REVIEW.md), [permission time](../followup/permission-time.md) and [review](../followup/permission-time-REVIEW.md), [low brake supply](../followup/brake-low-supply.md) and [review](../followup/brake-low-supply-REVIEW.md), [robot-stop code review](../code-studies/robotstop-REVIEW.md), [test review](../tests/robotstop-REVIEW.md), [brakes](../brakes/SECOND.md), ROBOTSTOP, STOPBOARD, parts of RECOVER, STEPPING and BOARDFIRMWARE. Code: `robotstop/plant.cpp` and `stepping/walk.hpp`. Outside sources were not reopened for this page; the pages above cite them.

## Changed after review

| Point | Before | Now | Settled by |
|---|---|---|---|
| Silent joint and sign of life (14) | An unreported silent leg joint ended the pulse, so one stop could lock the robot | Silent joints never end it. The program counts 4 missed answers itself | `plant.cpp`: the simulated program works on until the news comes. `walk.hpp` line 72 |
| Two joints, a cut leg | "Stand" in one table, "lock" in another | Stand, in one table | 22 against 45 of 76 |
| Supply cut (5) | Late cut after about 1 s | No routine cut | Switch verdict, points 1 and 4 |
| Lock wire stuck high (32) | Not listed; disabled the red button | Second contact drops the contactor | STOPBOARD diagram; hand sum |
| "Only when somebody holds it" (7) | Contradicted silence, buttons and distance | Binds the program only; hoist worked from outside | – |
| Support | Three rules for when it may go | It stays | Standards review 1; verdict on people |
| Pulse window (13, 15) | 2 to 20 ms, but lock at 40 to 60 | One limit: 50 ms. Late pulses are logged | – |
| Low battery, low brake supply (33, 34) | No ending | Second levels at 24.8 V and 14 V | Button page, sum 6; low brake supply page |
| States | No TEST, no OPENING, SETTLE without a lock exit, RELEASE without a next state | Added | STOPBOARD, "Power-up" |
| Fall share when brakes close | "In mid step 59%" | 87% foot in the air, 30% both down, 59% on average | ROBOTSTOP, "At the moment of the stop" |
| Bumps (7) | 2 of 24 | Also 10 of 24 with a limb cut | ROBOTSTOP, "Harder bumps" |
| Crouch, stand key | Stage 1 | Later | Review; 54 J by hand |
| Tests 1 to 8 and 10 | Lock "within 60 ms"; 59 presses without a fall | 60 and 133 ms; rope force, 20 presses; more cases | Hand sums |
| Hours | 93 (51 to 202) | 127 (69 to 278), power rails added | `hours.csv` |

**Where we differ from the review**

- **A failed reset is cut at once, not late.** A drive at full push beats the closed brake, 92 against 60 N·m by hand.
- **The switch verdict does mention a late cut** (its points on STOPBOARD rule 4 and on wiring). But its first instruction is to build no switch and keep the neighbours powered, so the review's reading wins.
- **No later reset in OPENING.** The gap is 30 ms, and the robot hangs on its support.
- **Opening all brakes takes 0.8 to 4.8 s, not 3.4 s.** "One at a time" comes from one board's 24 V supply, and the push should last 200 ms, not 140.
- **The lower limit of the brake supply is not without a source.** Our own page gives 14 V as a choice. Only the brake's real drop-out is unknown.
- **The battery watcher stays,** because it can now lock without the program.
- **Not settled:** whether the stop boards' existing loop can replace the new board.
