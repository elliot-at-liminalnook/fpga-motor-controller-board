# Attack on the whole-robot stop logic: its sign-of-life rule can lock the robot after a single joint stop

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Robot numbers are our simulation. Reviewed page: [robot-stop-logic](robot-stop-logic.md), version of 17:30. "R14" means its requirement 14.*

## The answer

**The main idea stands: foot down, stand, keep balancing. The rules around it contradict each other, and three contradictions end in the fall the page wants to avoid.**

Repair these before anybody builds from the page:

1. **One stopped joint can lock the whole robot.** Its report may take 100 ms (R2). The silence rule locks after 40 to 60 ms (R14, R15).
2. **The planned late supply cut (R5) does the same,** about a second later. It also removes the safe crouch and most of the resistance to bumps.
3. **In stage 1, one short circuit on the shared lock wire can disable the red button.** The timers that would help exist only in stage 2.
4. **The state table gets stuck.** OFF cannot pass its own brake test. SETTLE has no way out if the foot never lands, and lists no lock.
5. **Three different rules say when the overhead support may go.** None of them covers a dead program or a dead battery.

Most copied numbers are right. The exceptions are in "Numbers".

**Words.** *Pulse* or *sign of life*: the signal the balance program sends after each healthy cycle. *Lock*: all brakes, then reset of all drives, then supply cut. *Branch*: one supply cable feeding several drives.

## Sequences that end unsafe

### 1. A single joint stop locks the robot

| Time | Event | Rule |
|---:|---|---|
| 0 | A leg drive freezes | – |
| about 4 ms | Its stop board resets it. It no longer answers | STOPBOARD, "How a stop runs" |
| next cycle | The program sees a silent leg drive that nobody has reported. It sends no pulse | R14 excuses only a joint "already reported" |
| 40 to 60 ms after the last pulse | All brakes close | R15 |
| up to 100 ms | The report arrives, on time | R2 |

- **Result:** "everything brakes", which felled 45 of 76 stepping robots. The intended path felled 2 of 76.
- **Why the simulation did not show it:** it has no sign-of-life rule. In `studies/robotstop/plant.cpp` (`tick2`) the program simply works on without fresh data until the news arrives. So "100 ms is as good as 2 ms" was found without R14.
- **The same mistake sits under "Left out on purpose":** "a fast fault wire: up to 100 ms made no difference". With R14 it does.
- **Repair, either one:**
  - The report arrives within 20 ms. By hand: 40 ms shortest window − 4 ms cycle − 4 ms for the next pulse = 32 ms, less a margin.
  - Or one silent leg joint is excused at once, reported or not. The program then treats it as stopped.
- *Evidence:* code reading and comparison of rules. *Confidence:* high for the contradiction. The fall share is borrowed from another run.

### 2. The late cut turns one stopped joint into a locked robot

R5 cuts the neighbours' supply after "about 1 s of balancing".

- **The neighbours go silent** when their capacitors are empty. The code review puts that at 0.06 to 0.08 s. R14 excuses one joint, not three or six. So the pulse ends and the robot locks, with nobody holding it. That breaks R4 and R7.
- **The neighbours drop first.** With a supply cut a healthy drive holds only 0.5 ms after its brake order, then falls until the brake grips ([BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md)). On a carrying leg that is about 32 ms with no torque.
- **One second is too early.** The page's own sum has the weight centred by 1.7 s and settled by 2.8 s. R5 does not say when its second starts. A foot still in the air then locks there: 94 of 173 fell.
- **It removes the crouch.** The "yes" rows were run with only the bad joint cut. With the whole leg cut every row was 24 of 24 falls. Nobody has run half a leg cut. So after R5 only an arm joint still allows a crouch.
- **It weakens R7's reason.** "2 of 24 balancing robots fell at 10 N·s" holds with only the bad joint cut. With the limb cut it was 10 of 24. The page leaves that number out.
- **The cited verdict does not ask for it.** It says "Build no switch" and "keep the neighbours powered". The late cut is its answer to "*if* a cut is designed".
- **Repair:** no routine cut. Cut at once on a short circuit. Cut late only if the reset did not work, meaning the drive still pushes.
- *Confidence:* high for the contradictions. The outcome of a late cut has not been simulated.

### 3. A short on the lock wire disables the red button in stage 1

- The lock wire is high in normal running. If it touches 24 V it stays high.
- The red button's latch, its second contact, the silence rule and the direct lock all act through this one wire.
- [stop-button](../followup/stop-button.md) lists this break. Its answer is a backstop timer on each board. The page moves those timers to stage 2.
- The page's failure table has the wire *broken* and *pulled low by mistake*, but not stuck high.
- **So stage 1 fails the page's own test 1** ("no single break removes every way to lock"). R22 covers only an open wire.
- **Repair:** the second button contact needs its own path that does not use the lock wire. It could open the contactor and the 24 V brake feed. Losing that feed closes the brakes without any logic. The price: no 45 ms of holding first.
- *Confidence:* high for the missing row, medium for the repair.

### 4. Two joints, or a cut leg: two pages in one

| Case | One place says | Another place says |
|---|---|---|
| Two stopped joints | Crouch table and R10: do not crouch, stand | Failure table: lock |
| Whole leg without supply | Crouch table, R12, failure row 3: stand, keep the hands still, 94 of 173 | R14: six silent joints, so lock |
| Lock wire broken to one leg | "See the third row", so it stands | R14: lock |

- **The 94 of 173 does not apply to the design as written.** That run kept balancing. This design locks after about 50 ms.
- **Repair:** decide it once. Suggestion until a run exists: known silent joints do not end the pulse. The pulse then means "the program is healthy", not "the legs are healthy".
- *Confidence:* high.

### 5. The low battery has no ending in stage 1

- R25 asks for "stand". In stage 1 that has no timer, so the robot balances until the pack switches off. Then all brakes close with nobody holding it.
- By hand at the page's average (118 W motors + 161 W brakes = 279 W): each watt-hour left lasts 3,600 / 279 = **13 s**. That is the walking average. Standing may need less.
- The source page let the same request start the lock timer. The stage split lost that.
- **Repair:** add an end. For example an alarm with a stated remaining time, then a lock once the robot stands still. A lock from standing felled few: 5 of 240 robots that were not stepping.
- *Confidence:* high for the gap.

### 6. A sagging brake supply has no lower limit

- R26 warns under 21.6 V and does not lock. "Brake supply gone" is a lock cause, but no voltage is given.
- In between, each brake may let go at its own voltage. The robot could then lose joints one at a time.
- **Repair:** a second threshold that locks. Its value is **unverified**: it needs the brake's drop-out voltage.

## Where the state table gets stuck

| State | Problem | Repair |
|---|---|---|
| OFF | Supply off, drives in reset. It ends when the start test has passed. R31's brake test needs a drive that pushes, so it cannot run here | Add a TEST state with supply on |
| READY | Lasts 10 s. If the brake tests go here, 24 of them leave 0.4 s each | Same |
| READY to RUN | RUN "may step" at once. Brakes open one at a time: 24 × 0.14 s = 3.4 s, plus 0.6 s to settle. A lock meanwhile finds a brake that needs up to 64 ms, but reset comes at 34 to 56 ms | Add OPENING. Robot supported, no steps, later reset |
| SETTLE | Only exit: "both feet still". No lock cause, no time limit. A cut leg in the air never lands | Add the lock exit, and an alarm after 3 s |
| CROUCH | No rule for a request or a second stopped joint | Say "stay and balance" or "lock" |
| RELEASE | "Hand off: brake closes", next state missing | Back to LOCKED |

*Sources:* the page's table; STOPBOARD, "Power-up", "Brake drive". *Confidence:* high.

## Requirements that contradict each other

- **R7 against R15, R20 and all of stage 2.** R7 says all brakes close *only* when somebody holds the robot. Silence, the red button, the timer and a missing confirmation all lock an unheld robot. R7 should bind the *program* only: "the program never orders a lock on its own".
- **R7 against R27.** Someone must hold the robot before the lock, but nobody may come near until it is supported. Only a hoist worked from outside solves this. Delete "a person" from R7 and LOCKED.
- **R13 against R15.** Pulses are "accepted 2 to 20 ms" apart, but silence counts from 40 ms. What does a 25 ms gap do? The source page says too slow is a fault. Then the real limit is 20 ms.
- **R16 is not met today.** The page says so openly. But test 4 hides it: no drives are connected, so the 20 ms permission clock is absent. The bench can pass while the robot brakes at 20 ms.
- **When may the support go?**
  - The bold line near the top: when card A has run. Card A is a simulation.
  - The stage table: after test 10.
  - R28: never, "every stepping test".
  - Test 10 checks only the button. A dead program, a lost leg supply and an empty battery still fell the robot. **Keep R28 and delete the other two.**

## Requirements nobody can check

| Item | Why not | Better |
|---|---|---|
| Test 4: "Lock within 60 ms" | The page defines lock as brakes, reset *and* cut. That takes 60 + 73 = 133 ms | "Brakes ordered within 60 ms, power gone within 133 ms" |
| Test 10: "no fall" under a nearly tight support | The support hides the fall | Log the rope force. Fail above a set limit |
| Test 10 against card A | Card A accepts up to 10% falls. At 3% (middle of the page's guess) 59 clean presses have a chance of 0.97^59 = 17%. Even at 1% it is 55% | One target for both. Few hardware presses to check the model, not to prove a rate |
| R14: "fresh", "on time" | No number | For example: answer no older than two cycles |
| R7, R8 "checked by card E" | Card E tests bumps. It checks neither rule | Test 3 |
| R21, checked by test 1 on paper | A contact block that falls off is a mechanical fault | Take the block off on the bench |
| Test 8 | 300 quiet hours *hanging* say little about stepping, where load and messages differ. No allowed rate is stated | State the rate first. Log hours under the support as well |
| R9: "a person asks for the crouch" | No button, wire or screen for it in the parts list | Name it, or drop the crouch |

## Numbers

| On the page | Source says | Verdict |
|---|---|---|
| "In mid step about 59%" fall when brakes close (R15, failure table) | 45 of 76 is the average over the whole walk. With a foot in the air it is 34 of 39 = **87%**; both feet down 11 of 37 = 30% | **Wrong label.** It fits card A, whose presses are random. All with one frozen joint |
| R7: "2 of 24 balancing" | Also 10 of 24 with the limb cut | Half the result |
| R25: "sags to 23.3 V" | At 26.1 V resting and 451 W drawn | Right, conditions missing |
| Card B2: "250 worse (2.0 times)" | e^(0.25/0.36) = 2.0 leaves out the brake's 32 ms. With it: 2.2 | The silence section counts the grip, the card does not |
| R27: "less than 1 s", cited to two pages | ROBOTSTOP still says 1.1 s. Only the test review says under 1 s | Right number, one source disagrees |
| R1, R4, R12, R20, the crouch table, 43 N, 73 ms, 52 and 92 ms, 5 mm, 59 presses, 93 h (51 to 202) | Recomputed or found in the source | Hold |

## Needless cost

- **The crouch, for now.** It ends nothing: after it the robot still balances and waits (R11). By hand it takes 45.5 × 9.81 × 0.12 = 54 J out of a possible fall, about 17% of the height. It brings R8 to R12, a name comparison and cards C and E. *Suggestion:* leave it out of stage 1.
- **The stand key in stage 1.** Red already locks at once everywhere. The key then changes only the "stand" button.
- **A separate battery watcher in stage 1.** It asks the same program for "stand". The drives already report supply voltage (moteus `docs/protocol/registers.md`, 0x00d). A separate chip pays only when it can lock without the program.
- **A new latch board, perhaps.** Each planned stop board already has a run latch and a stop-button loop (STOPBOARD, "The two boards"). A window timer that opens this loop might do stage 1. That needs a drawing and the four-way wire check before anybody relies on it.
- **The 93 hours are too low for a board of its own.** They leave out its power rails. The same list gives 18 + 8 + 8 = 34 h for those (18 to 76). That makes about **127 h** (69 to 278). The [hours list](../../../../independent/commercial/studies/stopspec/hours.csv) was made for another board, so confidence stays low.

## What survived the attack

- Do not brake everything in mid step.
- No crouch with a stopped knee or ankle pitch.
- The pulse must come from the balance cycle itself.
- Only a person's new start ends a stop.
- Two stages, with the direct red button first.
- The page names its own largest hole, the three clocks.

## Experiment cards

| Card | Question and why | Method | By hand | Changes our minds | Load, priority |
|---|---|---|---|---|---|
| **R-A** | Does R14 lock the robot after one joint stop? Decides the report time | Add the sign-of-life rule to the ROBOTSTOP simulation. Report after 2, 20, 50 and 100 ms | 2 and 20 ms: near 2 of 76. 50 is borderline. 100 ms: near 45 of 76 | 100 ms does as well as 2 ms | Heavy, 1 |
| **R-B** | Does the state table have dead ends? | Write the states and exits as a table. Walk every state against every lock cause, a second joint and a cut leg, on paper | At least the six gaps above | No gap | Light, 1 |
| **R-C** | Two silent leg joints: lock, or go on standing? | Two joints of one leg stopped, once standing, once stepping. Lock against stand | Standing: alike. Stepping: standing better | Lock fells no more | Heavy, 2 |

The page's card D should also count the lock that follows the cut.

## What this review does not cover

- No outside source was reopened. Datasheet values were checked only against our own pages.
- STEPPING and most of RECOVER were not read again.
- Two sources behind R29 and R31 were followed only to the standards count, not to the original documents.
- Every fall share comes from one simulated robot type on one flat floor.
