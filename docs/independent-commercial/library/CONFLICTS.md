# Contradictions between the library and the main pages

**Buy no brake, output shaft or pack, draw no board and release no board program until the first ten rows below are settled.** The listed arm brakes are too weak for a straight arm. The advised shaft steel can bend. The stop board as programmed can stop healthy joints, and its reset does not lock a drive that comes back.

*2026-12-23, third edition: conflicts 1, 12 and 30 follow newer reviews. A last check added a clash to conflict 2, corrected card 10 and closed the list of drafts. Reading, text search and hand sums only. Nothing was run, built or measured. Every distance and count is our simulation or an estimate unless a line says otherwise. No main page was edited. No hardware step is approved.*

**How to read this.**

- **Numbers are labels, not ranks.** Other pages cite conflicts 1 to 28 and cards 1 to 6, so those keep their numbers. New ones start at 29 and card 7. The table below gives the rank.
- "Opened" means that a source line was read for this page. Everything else rests on the review named.
- Main pages are relative to `docs/independent-commercial/`. Library files are relative to `library/`. Code is relative to `independent/commercial/`. `fw/` is `studies/boardfirmware/fw/`.
- Drafted replacements exist in [pages/](pages/). Where one is right, this page only points to it. Six drafts once needed a correction; [they have it now](#drafts-to-correct-first).

**Words.** *Health wire*: a wire on which the drive's program keeps flipping a signal while it is well. *Small guard*: a stop board with timers but no processor. *Reset lead*: a wire that holds the drive's processor in reset, which switches its transistors off. *Stop wire*: the drive lets go when this wire opens. *Branch*: a group of drives behind one supply switch. *Clamp*: a transistor and resistor that burn braking energy. *Bad day*: weak motor, hot winding, double gear friction. *Yield*: the stress at which steel stays bent. *Cold* and *hot* brake torque: up to 60 °C, and at 100 to 120 °C, where the maker takes off 30%.

## Rank: what changes the build most

| Rank | Conflict | What it changes |
|---:|---|---|
| 1 | [1](#1-what-comes-first-a-relay-a-small-guard-or-the-watching-board) | Which stop part comes first |
| 2 | [30](#30-the-listed-brakes-are-too-weak) | Every shoulder, elbow, knee and hip roll brake |
| 3 | [31](#31-the-output-shaft-three-torques-three-steels) | The output shaft, its screws and the first test speed |
| 4 | [32](#32-our-own-reset-does-not-lock-the-drive) | Drive firmware and start order |
| 5 | [2](#2-the-health-timer-is-too-short-for-a-healthy-drive) | A timer that can stop a healthy drive |
| 6 | [3](#3-when-the-supply-is-cut-after-a-reset) | When a branch loses its supply |
| 7 | [4](#4-the-stuck-clamp-check-switches-off-a-clamp-that-works) | A check that cuts healthy joints in a hard stop |
| 8 | [33](#33-the-boards-speed-and-path-limits-forbid-our-own-moves) | Two board limits that stop a walk or a fast leg |
| 9 | [29](#29-the-simulated-arm-is-too-light-to-be-real) | Every stopping distance on the main pages |
| 10 | [5](#5-eight-cells-or-nine) | The pack, and all settings tied to its voltage |
| 11 | [6](#6-reset-at-once-or-wait-for-the-brake), [8](#8-one-stopped-joint-may-lock-the-whole-robot), [34](#34-a-ground-shift-can-stop-a-healthy-joint) | Order and timing of a stop |
| 12 | [7](#7-a-switch-for-every-joint-or-two-branches-for-each-leg), [10](#10-whether-to-subtract-gear-twist-from-the-angle-check), [9](#9-how-hard-to-push-in-the-brake-test) | Number of switches, angle rule, brake test |
| 13 | 11 to 28 and 35 to 43 | See the tables |

## The biggest conflicts, by label

### 1. What comes first: a relay, a small guard, or the watching board

| Says | Where |
|---|---|
| "Start with the one that watches"; a plain relay "did nearly as well" | RECOMMENDATION.md:44 |
| "Draw the logic board first" | topics/STOPBOARD.md:393 |
| With the relay, 1 of 154 runs was bad | topics/VIRTUALJOINT.md:12, 194, 200 |
| Draw nothing. The small guard is the first candidate, if a repaired comparison agrees | debates/relay-or-boards-FINAL.md:13, 41–44 (3 votes) |
| Draw nothing. First candidate: **one combined board**, the watching board with the guard's reset paths and latch in plain hardware. About 7 in 10 sure | specs/small-stop-board-FINAL.md, "Recommendation" (newest, one author) |

**Right: draw nothing. The combined board is the first candidate for now.** The judges voted for the guard before its parts were counted. With its holes closed the guard needs 29 parts against 22 for the watching board, and it misses a drive that pushes wrongly while its pulses look healthy (specs/small-stop-board.md, first table). A comparison can still bring the guard back: at most 10 bad of 44 runs with lying pulses ([queue](QUEUE.md), job 3).

**The plain relay is out in every version.** Its score hides runs in which the motor stayed on.

- Opened: `joint/cases/scoring.py:35` accepts "transistors off **or** brake closed". So a motor pushing against a closed brake counts as stopped.
- There are 28 such runs. [Repair 3](repairs/03-planted-and-still-on.md) recounted them in the stored rows. So the relay turned 1 + 28 = 29 runs bad, and 14 + 28 = 42 of 154 were bad in all, against 13 with both boards.
- Opened: `joint/cases/faults.py:46` plants "output stage ignores off" with no value, so 0. `joint/cases/more.cpp:13` reads 0 as "not broken". That fault never happened.
- The relay row also got help from the removed board in 21 runs. Without that help and with the fault really planted, 15 to 26 runs turn bad, by hand ([repair 4](repairs/04-relay-help.md)).
- The older one-page circuit is dropped (followup/smallest-stop-COUNT.md, 3 votes). The specification replaces it. A stuck latch no longer disables its stop button: version 5 resets the drive by two paths that do not pass the latch (R7). The stop is then not remembered. One reviewer walked version 4 and found the two paths sound; nobody has reviewed version 5's repairs.

**Change.** RECOMMENDATION 44, from "Start with the one that watches" to the end of the relay sentence: "**Draw neither board yet.** The first candidate for a loaded bench joint is one board that watches the joint and holds its reset paths and stop memory in plain hardware. In our first comparison a plain relay left the motor switched on in 28 of 154 runs." STOPBOARD 393: "**Draw nothing yet.** The logic board comes before a joint works unwatched, once its false stops are repaired."

**Settles it:** [queue](QUEUE.md) jobs 2 and 3, which replace card 1. Two decision lines are still in use: 10 bad of 44 there, and "14 or more runs better than the relay" in repair 4. Choose one before the run.

### 2. The health timer is too short for a healthy drive

| Says | Where |
|---|---|
| 0.23 ms (0.17 to 0.29), and the timer "restarts on every edge" | topics/STOPBOARD.md:280, 312 |
| The timer restarts on one direction only. Healthy flips are up to 0.103 ms apart, so 0.206 ms between usable edges. Use about 0.5 ms | stopboards/SECOND.md:15; specs/small-stop-board.md, R1 |
| Study 24 kΩ with 10 nF: 0.235 ms, shortest 0.176 ms | wave3/emissions/SECOND.md, finding 4 (3 votes, value 2) |

**Right: the library.** Opened: TI SCES586E, table 7-1. Input A triggers on a falling edge, input B on a rising edge. 2 × 0.103 = 0.206 ms, which is above the timer's 0.17 ms low end. A board built as drawn could close the brake on a healthy drive.

Opened: `fw/stopboard.c:17` holds a second limit, `lapse_us = 230`. **Changing only the chip's resistor and capacitor would leave the program at 0.23 ms.** Both must move together.

**Do not use the newer 24 kΩ vote.** It protects the old 0.17 ms floor, and one of its reviewers compared that floor with a gap of 0.103 ms (wave3/emissions/SECOND-3.md:37). The usable gap is 0.206 ms, so a shortest pulse of 0.176 ms can still stop a healthy drive. The larger capacitor is the good part of that vote, and 47 kΩ with 10 nF keeps it. It also stays under the 50 kΩ that one reviewer there sets as the most a damp board should have.

**Change.** STOPBOARD 312: "restarts on one edge direction per input: falling on A, rising on B". STOPBOARD 280: "0.5 (0.44 to 0.55) ms, 47 kΩ and 10 nF; the same limit in the program. Not simulated yet".

**Side effect.** VIRTUALJOINT 271 is a locked prediction of 0.15 to 0.25 ms for the brake after a freeze. Keep it, and write a second prediction beside it.

### 3. When the supply is cut after a reset

Four rules exist:

| Rule | Where |
|---|---|
| Cut if the joint still moves 9 ms after the reset | topics/STOPBOARD.md:177, 110, 365; topics/VIRTUALJOINT.md:230 |
| Cut after **every** reset, once the robot is steady | switch/SECOND.md:12 |
| Cut later than 9 ms, wait "not set". One second does not stand | debates/switch-per-FINAL.md:35, 42 |
| No routine cut. At once on a short. Late only if the reset did not work | specs/robot-stop-logic-REVIEW.md:51 |

**Wrong for certain: the 9 ms rule.** Opened: `fw/decide.h:131` cuts when `turning` is set after 9 ms. `turning` means more than 0.15 rad/s. One step of the 12-bit angle over 5 ms already reads 6.283 ÷ 4,096 ÷ 0.005 = 0.31 rad/s. So a joint at rest can trip it.

**Best supported now: the last rule.** The late cut empties the healthy neighbours' capacitors, so they go silent, and the robot's own silence rule then locks everything. It has two weak points. A sensor cannot always tell that a reset failed, and one planted triple fault pushed on unrecognised until the cut (switch/SECOND.md:12).

**Change.** STOPBOARD 177, first sentence: "**After a reset:** cut the branch at once on a short, or if the reset lead did not go low. Motion after 9 ms is no reason to cut. Whether a late cut follows every reset is **not decided**." Same change at 110, 365 and VIRTUALJOINT 230.

**Settles it:** card 2.

### 4. The stuck-clamp check switches off a clamp that works

| Says | Where |
|---|---|
| A stuck clamp shows as 20 A for 20 ms that no drive reports | topics/STOPBOARD.md:108, 288, 289 |
| The same check is the clamp's protection | specs/leg-power.md:80 (P19) |
| Healthy hard braking gives 41 A of such current, five times longer than the limit | specs/leg-power-REVIEW.md:17–30 |

**Right: the review.** Opened: `fw/stopboard.c:160–164`. The program takes the branch current and subtracts what the drives report. Drives that brake report negative power, so the difference grows.

By hand: drives return 1,437 W at 41 V, so they report −35 A. The clamp draws 41 A and the branch sensor reads +6 A. The excess is 6 − (−35) = 41 A, twice the limit. The program then resets the joints and cuts the branch in the middle of a hard stop.

**Change.** STOPBOARD 108, add: "**Not usable yet.** A clamp doing its job looks the same. Count the excess only while the branch is below 39 V, where the clamp must be off." The 39 V repair comes from the review (line 37) and is untested. It fits between a full nine-cell pack at 37.8 V and the lowest clamp switch-off at 39.4 V.

**Settles it:** card 3.

### 5. Eight cells or nine

| Says | Where |
|---|---|
| Nine cells, 37.8 V, "the only count that passes the bad day" | topics/PACKAGE.md:3, 21, 75; RECOMMENDATION.md:74; topics/STOPBOARD.md:269 |
| Plan on eight at 15:1, held to 10 rad/s. Buy no pack | debates/battery-FINAL.md:3 (2 votes to 1, about 60% sure) |

**Better supported: eight, provisionally.** Nine was chosen for 12 rad/s, a speed we invented. At 10 rad/s eight cells have 11.20 V per phase against 10.78 V needed: 0.42 ÷ 10.78 = 4% room. That is thin. With the leg loads from real walking, the knee has −3 to +13% on a bad day (legloads/SECOND.md:15, 3 votes). That replaces "at least 53%" in debates/battery-FINAL.md:22.

**Hidden cost.** The voltage sets the clamp, the drive's voltage limits, the start test and the locked prediction. Do not change one page alone.

**Change.** PACKAGE 21: "Plan on 8 lithium cells (33.6 V full) at 15:1, held to 10 rad/s, and buy no pack yet. Nine only if a real move passes 10 rad/s near peak torque. The tables below still use 9 cells and 12 rad/s."

"Held to 10 rad/s" is a planning limit. It is not a drive setting, see conflict 33.

**Settles it:** card 4.

### 6. Reset at once, or wait for the brake

| Says | Where |
|---|---|
| A drive that went silent: reset "only after the brake grips" | topics/PACKAGE.md:29; PROTECTION.md:76 |
| A silent drive is reset after about 4 ms. "Not reconciled" | topics/STOPBOARD.md:167, 174, 182 |
| Brake and reset together, no wait | specs/small-stop-board.md:112 (R13) |
| A gentle stop after 20 ms without orders cannot finish, because the board resets first | followup/permission-time-REVIEW.md:8 |

**Neither rule is right for every fault.** A frozen drive still holds some load, so waiting helps. A drive that pushes wildly gets worse with every millisecond. By hand, from rest (specs/small-stop-board.md:140–148): for a frozen drive, resetting at once costs 16 mm of drop. For a deaf, pushing drive, waiting costs 290 mm against 20 mm. So waiting risks far more than it saves. The exception is a stop with a healthy drive on a moving joint: resetting at once gives 59 mm, letting the drive brake gives 4 mm (specs/small-stop-board-REVIEW.md:97–98).

Opened: `fw/decide.h:71` resets after 3 ms unless the drive has said that it is running or stopped. Its comment at line 12 calls this "ask the drive". Opened: `fw/board_g474.c:117` sends only one kind of message, to the robot computer. **The board never asks the drive.** It only listens.

**Change.** STOPBOARD 174: "The board listens for 3 ms for the drive's answer to the robot computer." Keep line 182 and add: "Waiting is right for a frozen drive and wrong for a wild one. Until both are simulated, the small guard resets at once."

**The permission time stays at 20 ms** (followup/permission-time-COUNT.md:11, 3 votes). Do not split it into 60 and 20 ms with this board: it resets the drive about 23.5 ms after the last order.

**Settles it:** card 1, with waits of 0, 3 and 45 ms.

### 7. A switch for every joint, or two branches for each leg

| Says | Where |
|---|---|
| 2 of 76 robots fell "when only the bad joint lost its supply" | RECOMMENDATION.md:72; topics/ROBOTSTOP.md:3, 5, 128 |
| 0.5 Ω **or** two branches for a whole leg | RECOMMENDATION.md:73; topics/PACKAGE.md:46 |
| Brake and reset stopped the joint before its cut. No joint switch. Two branches per leg | switch/SECOND.md:11; debates/switch-per-FINAL.md:22, 41 |

**Right: the verdict.** Opened: `studies/robotstop/plant.cpp:21–22`. A frozen joint lets go at 3.5 ms and is cut at 13 ms. A limp one lets go at 12 ms and is cut at 21 ms. The credit belongs to brake and reset.

One branch does not fit a leg either: 4 heavy joints × 41 A = 164 A, and the paper switch may trip from 140 A.

**Change.** RECOMMENDATION 72: "2 of 76 robots then fell when only the bad joint was stopped, by its brake and reset." RECOMMENDATION 73 and PACKAGE 46: "Give a whole leg two branches, each with its own fuse, diodes and clamp: the three hip joints on one, knee and ankle on the other."

**Not shown:** 9 falls of 39 with two branches against 5 of 39 with joint switches may be chance.

### 8. One stopped joint may lock the whole robot

| Says | Where |
|---|---|
| A stop report after 100 ms is as good as after 2 ms. A fast path is "not worth paying for" | topics/ROBOTSTOP.md:158 |
| Silence of any drive locks the robot after 40 to 60 ms | specs/robot-stop-logic.md, R14 and R15 |
| Together they lock a robot that should keep balancing | specs/robot-stop-logic-REVIEW.md:11, 29–34 |

**Both cannot be built.** A reset drive goes silent. The robot locks by 60 ms, before a 100 ms report arrives. Closing every brake while stepping felled 45 of 76 robots; stopping one joint felled 2.

The review says that the simulation behind line 158 contains no silence rule. The part of `plant.cpp` that I opened shows none.

**Change.** ROBOTSTOP 158, last sentences: "This holds only without a rule that locks the robot when a drive goes silent. With such a rule the report must arrive sooner, 20 ms at most in the present proposal, or one silent joint must be excused."

**Settles it:** card 5.

### 9. How hard to push in the brake test

| Says | Where |
|---|---|
| 17.3 N·m at the joint | topics/STOPBOARD.md:255 |
| 1.3 times the load: 22.5 N·m at the joint, 1.5 N·m at the brake | brakes/SECOND.md:11; stopboards/SECOND.md |
| Also about 2.8 N·m at the brake, for stopping | guesses/SECOND.md:18 |
| Up to about 4 N·m, pass from 3.6 | topics/BENCHDAY.md:35, 89 |
| At most 3.2 N·m delivered as the routine test, 2.9 when warm. 4.0 only as a rare acceptance test | bench/SECOND.md:13 (3 votes; 4.0 allowed by 2) |

**They are different tests, and the pages do not say so.** The first two agree on one point: 1.3 × 17.3 ÷ 15 = 1.5 N·m.

- Opened: mayr B.8981.EN p. 25 allows a slow push up to the lower torque limit. P. 15 gives only a plus tolerance, so that limit is 4 N·m when cool.
- Opened: mayr's static brake test leaflet p. 1 asks for a lowest brake torque of at least 1.25 times the test torque. 4 ÷ 1.25 = 3.2 N·m, or 2.9 N·m above 60 °C.
- A 3.2 N·m push cannot prove a 3.6 N·m pass mark.
- `benchday/steps.py` orders 4.3 N·m, says pages/BENCHDAY.md. That can pass the maker's 4 N·m.

**Change.** Three named tests, all at the brake:

| Test | Push | How often |
|---|---:|---|
| Holding | 1.5 N·m, arm hanging | about every 8 hours of use or each shift |
| Stopping | about 2.8 N·m | proposed, interval open |
| Acceptance | 4.0 N·m at most | once per brake, cool |

The two panels voted differently on the 3.2 N·m limit: none for it in the brake area (brakes/SECOND.md:31), three in the bench area (bench/SECOND.md:13). The split above fits both: 4.0 rarely, never more than 3.2 as routine. BENCHDAY 89 must change its 3.6 pass mark with it.

**Two more repairs in the same place.** "Nothing may move" is wrong: the leaflet allows twist, play and 5° of rotor movement. And the start rule that the arm must hang within 5° leaves a joint that stopped with its arm raised unable to start again (specs/start-sequence-REVIEW.md:27–31).

### 10. Whether to subtract gear twist from the angle check

| Says | Where |
|---|---|
| Keep 65 mrad and subtract nothing. Set zero midway: 42 mrad | angle/SECOND.md:15 |
| Subtract the expected twist | gears/SECOND.md:16 |
| Subtract only up to 35 N·m, and good brake stops above about 82 N·m still trip | specs/joint-mechanics-REVIEW.md:64 |

**Both votes are right, about different checks.** The first is the check at start, with the brake closed and the joint still. The second is the check in motion.

Opened: `studies/watcher/watcher.c:47` and `fw/stopboard.c:120` compare the two angles and subtract nothing. Hard work reaches 67 to 71 mrad by hand, and the limit is 65. **So the present rule can stop a healthy joint, and the drive is reset at once.**

Two later counts support subtraction in motion. With the real arm of conflict 29 even the improved rule reads 67 to 79 mrad in some healthy planned stops (specs/virtual-joint-two-REVIEW.md:32–35). So subtraction alone may not be enough.

**Change.** Write two rules. Start: 65 mrad, no subtraction. In motion: subtract the expected twist, and do not judge while a brake is closing.

**Settles it:** card 6.

### 29. The simulated arm is too light to be real

| Says | Where |
|---|---|
| 17.3 N·m level load, hand 0.4 m from the joint. A frozen program moves the hand 98 mm in the middle case | topics/VIRTUALJOINT.md:34, 273 |
| "71 to 106 mm" past the path | RECOMMENDATION.md:113; topics/PACKAGE.md:35 |
| Build a real bench arm of 0.70 kg·m², and lock a second prediction | followup/true-arm-COUNT.md:11 (3 votes) |
| "71 to 106 mm" is due for a rerun | followup/true-arm-COUNT.md:16 |

**Right: the count.** Opened: `joint/outside/data.py:21` sets a load of 17.28 N·m with an inertia (resistance to a change of speed) of 0.18 kg·m².

- By hand, a small weight that gives both numbers sits at 0.18 ÷ (17.28 ÷ 9.81) = 0.10 m and weighs 17.2 kg. That is not a hand at 0.4 m.
- A real weight at 0.4 m is 17.28 ÷ (9.81 × 0.4) = 4.4 kg, and 4.4 × 0.4² = 0.70 kg·m². That is four times as much.
- A frozen drive at 4.7 rad/s then lets the hand move about 121 mm, against 95 by the same hand method. Carried over to the simulation, that is about 125 against 98.

**Change.** RECOMMENDATION 113 and PACKAGE 35, add: "This arm was lighter than a real one. By hand, a real arm goes about a quarter further. Due for a rerun." Leave the locked prediction at VIRTUALJOINT 273 alone and add under its table: "Made with 0.18 kg·m². Do not use it as clear space around the bench."

**Settles it:** card 7.

### 30. The listed brakes are too weak

| Says | Where |
|---|---|
| Arm 7.0 N·m, shoulder about 14, heavy joints 37.8 | topics/PACKAGE.md:28; topics/ROBOTPACK.md:43, 139 |
| Shoulder: at least 28 N·m | followup/true-arm-COUNT.md:13 |
| Shoulder: at least 37 N·m cold | guide/EASY-WINS.md:66 |
| Shoulder: mayr size 80. Elbow: size 60 | cost/SECOND.md:11 (3 votes) |
| Elbow: size 60 of the stronger series 8982, because a braking shoulder loads the elbow | wave3/twojoints/SECOND.md, 1a (3 votes) |
| Knee: 5.5 N·m at the motor, 82 at the joint | followup/holding-stop-COUNT.md:11 (3 votes) |
| Knee 40 to 43 N·m, hip roll 38 to 46 | followup/brake-sizes.md:9, 32 |

**The package is wrong at the shoulder, on every count.** A straight, level arm with 1 kg needs 19.8 N·m. The 14 N·m brake holds about 16.6 with the help of friction. The 14 was tested in an easier pose with a load of 12.5 N·m.

**Of the three shoulder figures, use 37 N·m cold.** The 28 only breaks even when hot: 19.8 ÷ 0.7. With 1.3 times the load it is 19.8 × 1.3 ÷ 0.7 = 37.

Opened: mayr B.8981.EN p. 15 gives size 80 a nominal 4 N·m, and note 2 takes off 30% at 100 to 120 °C. So at 15:1, before friction:

| Brake at the motor | Cold | Hot | Enough for |
|---|---:|---:|---|
| 8981 size 80, 4 N·m | 60 | 42 | Shoulder with 1 kg: yes. Knee in a deep crouch: only while cool |
| 8982 size 80, 5.5 N·m (B.8982.EN p. 15) | 82 | 58 | Knee and hip roll, held still |

**Legs are not decided.** The votes agree on 5.5 N·m at the knee. They split on the hip roll (cost/SECOND.md:34). The maker calls its nominal torque very likely, not guaranteed.

**Change.** PACKAGE 28: "Brake: shoulder at least 37 N·m cold at the joint (candidate: mayr 8981 size 80 at 15:1). Elbow: mayr 8982 size 60. Knee: plan room for 5.5 N·m at the motor. Hip roll: open. Buy none before the masses are fixed." ROBOTPACK 139, replace "Choose about 14 N·m" with: "14 N·m was enough in this pose only. A straight arm needs more."

**Settles it:** card 8.

### 31. The output shaft: three torques, three steels

| Peak at the shaft, N·m | Steel | Where |
|---|---|---|
| 84 | none named | topics/BENCHDAY.md:274 |
| 120 | at least 650 MPa yield, as short as possible | gears/SECOND.md:13 |
| 128, or 148 after a driving fault | 1144, 690 MPa yield, at most 40 mm free | followup/steel-shaft-or-other-gear-COUNT.md, changes 1 and 2 |
| up to 165 | about 920 to 1,010 MPa. Do not order yet | guide/EASY-WINS.md:83–85; guide/FIELD-GUIDE.md:110 |

**They answer different questions.** 120 is where the strongest brake begins to slip. 128 and 148 use the light arm of conflict 29. 165 uses the real arm, the strongest brake the maker allows, and 4.7 rad/s.

**Right for now: order no shaft. Choose the test speed first, then the torque, then the steel.**

- With the real arm at 165 N·m the stress is 517 × 165 ÷ 120 = 711 MPa. That is above both advised steels.
- The 100 N·m force flange has the same problem. By hand it is safe up to about 2 rad/s, or to 2.5 to 3 if 120 is allowed (followup/true-arm.md:261).
- Opened: BENCHDAY 39 closes the brake at **3 rad/s**, twice. By hand that is about 138 N·m (specs/joint-mechanics-REVIEW.md, finding 2).
- The speed proposals differ: 2.0 rad/s in the mechanics review, 2.5 in the arm count. **Take 2.0.** The 2.5 was chosen for hand travel, not for the shaft.

**The screws disagree too.** followup/creeping-clamp.md:7 gives seven M6 screws 279 N·m. guide/mechanics.md:27 gives 138 at a friction of 0.10. Only the second is below 165. Friction in the joint is not known, so add a pin sized for the full load.

**Free length:** 40 mm fell in the gear count (0 of 3) and stood in the steel count (3 of 3). The first rejected a reason taken from legs. The second judged this bar. Use "as short as the frame allows, at most 40 mm".

**Change.** BENCHDAY 39: "Brake closed while turning: start at 1.0 rad/s, at most 2.0 until measured peaks allow more." BENCHDAY 274, replace 84 with: "about 100 N·m at 2 rad/s and up to 165 at 4.7, by hand with the real arm".

**Settles it:** card 7, then a measured stop at low speed.

### 32. Our own reset does not lock the drive

| Says | Where |
|---|---|
| After a watchdog reset the drive stays off until the computer sends "stop" | topics/WATCHDOG.md:145 |
| Close the lock after **every** start, never by reset flags | followup/lock-after-reset-COUNT.md:13 (3 votes); patches/SECOND.md, change 1 |

**Both are true, and the gap is ours.** Opened: `joint/image/combined/joint.patch:879` locks only if one of two watchdog flags is set. The stop board resets the drive through its reset lead. The chip marks that with a different flag. So after our own stop the drive accepts motion orders again as soon as it has started.

The present test cannot see this. The review found that the emulator sets a watchdog flag after a pin reset too.

A second gap sits beside it. Opened: `fw/stopboard.c:145` closes the stop wire in the same step in which it lets go of the reset lead. The drive has not yet been told its position (patches/SECOND.md, change 2, 2 votes to 1).

**Change.** `joint.patch:879`: lock at every start. WATCHDOG 145, add: "This covers the watchdog only. After a reset through the lead the lock stays open today." STOPBOARD, start sequence: "Order: stop, settings, position, close the stop wire, and only then motion."

**Settles it:** card 9.

### 33. The board's speed and path limits forbid our own moves

Opened: `joint/outside/boards.py:26` and `fw/stopboard.c:15` hold one set of limits for every joint. Speed: 10 rad/s, with an immediate reset after two readings. Distance from the planned path: 0.10 rad.

| Limit | Clashes with | Right |
|---|---|---|
| 10 rad/s | PACKAGE 21 and 137 size the pack and the drive for 12 rad/s, and allow 1.5 times that. Recorded stair climbing reached 11.2 and 13.3 rad/s (legloads/SECOND.md:17) | **Neither number.** Each leg joint needs its own limit, from logged motion. 3 votes |
| 0.10 rad | PACKAGE 171: with a 0.22 rad limit in the drive only 5 of 12 robots finished the walk. With 0.6 rad, 12 of 12 | **The walk.** 0.10 rad is for arms and for standing. Walking needs a second rule (fullsim/SECOND.md:11, 3 votes). Do not just widen it |

**The odd result:** nine cells were chosen for a speed at which our own board resets the drive.

**One trap.** Opened: `studies/watcher/watcher.c:34` and `fw/stopboard.c:109` use the same 10 rad/s to throw out impossible angle readings. Raise the limit for a leg, and a bad angle sensor is noticed later. Split it into two constants first.

**Another trap.** Do not lower `servo.max_velocity` to 10 rad/s to match. The maker's settings page says that the drive limits power above that speed.

**Change.** STOPBOARD, limits table, add: "Track 0.10 rad and overspeed 10 rad/s are for arms and standing. They probably stop a walking leg. Leg limits: open."

**Settles it:** card 10 for the path, card 4 for the speed.

### 34. A ground shift can stop a healthy joint

| Says | Where |
|---|---|
| The health wire fails first, at 0.98 V between the two grounds | topics/STOPBOARD.md:205 |
| Under load the reset-lead check trips at 0.09 to 0.23 V, and the 3.3 V check at 0.30 V | wiring/SECOND.md:34 |

**Right: the wiring review.** Opened: `fw/stopboard.c:205` compares the reset lead with a fixed 3.3 V. It does not use the drive's own 3.3 V, which the same line measures. Current in the thick minus wire lifts the drive's ground. By hand that is up to about 0.5 V at 77 A over 1 m (wiring/grounds.md:44). So hard work can look like a broken lead.

**Change.** STOPBOARD 205: "Health needs about 0.5 V of shift to fail. The reset-lead check trips earlier, at 0.09 to 0.23 V, so hard work may stop a healthy joint. Compare the lead with the drive's own 3.3 V. Not simulated."

**Settles it:** card 11.

## Next: changes parts, settings or advice

| # | Conflict | Right, and why | Change, or what settles it |
|---:|---|---|---|
| 11 | WHERE-CUSTOM 16 and RECOMMENDATION 89: a firmware rule "cannot see" a bad current sensor. debates/drive-bought-or-reve-FINAL.md: moteus reads three currents and a sum check exists | **The verdict.** Opened: `vendor/moteus/fw/bldc_servo.cc:1019–1021` reads all three. The check was left out of the virtual joint. It misses three sensors that all read low together | Use the drafts in pages/RECOMMENDATION.md for both lines. This is the main argument for custom electronics, so run the comparison again with the check in |
| 12 | BENCHDAY 274: a brake stop puts 84 N·m on the coupling. Later pages: 116 to 165 at 4.7 rad/s with a real arm | **The higher figures**, by hand | Now conflict 31 |
| 13 | PACKAGE 26 and STOPBOARD 289: rate the clamp for 50 to 72 J. battery/SECOND.md:16 and blind/clamp-energy-COMPARE.md:5: 165 to 170 J | **The library.** One clamp may take a whole stop alone. Two routes agree | PACKAGE 26: "1.8 kW and about 170 J in one stop". The TE HSC100 is a candidate only |
| 14 | PACKAGE 23, 136: an n1 holds 13.8 A. heat/SECOND.md:15: 9.6 A | **9.6 A, by hand.** Opened: `studies/package/heat.py:18` uses the maker's 100 A limit, not our 20 A setting | Run the heat tables again with 60, 20 and 5 A. See also conflict 35 |
| 15 | PACKAGE 24: n1 firmware "1.1 or newer". field and open SECOND: 1.2.1 or newer | **1.2.1** for a drive as sold. Our patched drives stay on the pinned version | PACKAGE 24: "1.2.1 or newer; never below 1.1.2" |
| 16 | PACKAGE 139: a regeneration limit "takes braking torque away". MEASURE 69: set it near 0 on a bench supply. followup/regen-limit-COUNT.md (3 votes): it leaves braking alone and adds winding heat | **The count.** It does not replace the diode and the clamp | PACKAGE 139: "As delivered. A limit leaves the braking order alone and adds winding heat. In a hard stop it saves little or nothing." MEASURE 69, add: "It does not protect a hard stop." |
| 17 | STOPBOARD 34, 234: logic feed after contactor and fuse. stopboards/SECOND.md:19: logic and contactor coil ahead of the contactor. `supervisor_bom.csv` has a third version | **The library.** As drawn, the logic that must close the contactor has no supply | Battery, main fuse, contactor, branch fuses. Logic and coil through their own fuse ahead of the contactor. Brakes behind it |
| 18 | STOPBOARD 240, 302: precharge 110 ms. switch/SECOND.md:13: six drives reach only 64% | **The library.** Opened: `fw/stopboard.c:217` also leaves precharge on while running | End on measured voltage with a time limit, then switch the path off. The gap is still open: 2 V in one specification, 5 V in the other |
| 19 | STOPBOARD 300: brake opening push 140 ms. Small guard: 190 ms. followup/brake-low-supply-COUNT.md:14: 200 ms (3 votes) | **200 ms.** Opened: mayr p. 18 allows 2 to 3 times t2; with t2 = 70 ms that is 140 to 210 ms | 200 ms on all pages. Judge the coil only after the push has ended |
| 20 | VIRTUALJOINT 22: 20 ms. PACKAGE 140: 50 ms. STOPBOARD 285: 100 ms. RECOVER 238: 30 ms | **Four clocks, not one.** Permission, the maker's time-out, the board's pause and the leg plan. Opened: `fw/stopboard.c:133` is the 100 ms | One table with all four and which acts first. Keep the 20 ms permission |
| 21 | RECOMMENDATION 113, 116 and VIRTUALJOINT 41–92 quote distances beyond a healthy stop. code-joint/FIXLIST.md:3 says that yardstick is too long | **FIXLIST.** 8 to 15 mm too long, up to 23 mm | Quote no "beyond" or "within 25 mm" figure until rerun. VIRTUALJOINT 92 must go: the hand moved 413 mm in the worst run |
| 22 | LANDCATCH 5, 8: an elastic block catches up to 1.8 m/s. blind/leg-landing-COMPARE.md: the model had 8 kg on the leg | **The comparison.** Not shown for a 43.5 kg robot | LANDCATCH 8, add: "with 8 kg on the leg". Remove the onsemi transistor at 255 and 273 (landing/SECOND.md:15) |
| 23 | ROBOTSTOP 32, the leg-power lock and the stop button give three rules for closing all brakes | **debates/stop-near-people-FINAL.md:** keep balancing until somebody supports the robot. followup/stop-button-COUNT.md:13 (3 votes) adds: on a stepping robot the button asks for "foot down, stand", then locks, and no program can delay that lock | One rule in ROBOTSTOP; the others link to it. Simulate it before wiring the button |
| 24 | HOLDARM 20: keep the old brake handover on a two-brake arm. tests/holdarm-REVIEW.md: one healthy stop of 20 was reset and cut | **The review.** The cause is the rule in conflict 3 | Repair that rule first. The arm stayed held |
| 25 | STOPBOARD 71, 328: the angle chip gives 1 kHz pulses. stopboards/SECOND.md:20: no pulse pin is set as delivered | **The library**, from the released MA600 sheet. The MA600A is unverified here | Write the setting, read it back, measure the rate at start |
| 26 | VIRTUALJOINT 209, 214: without the supply cut the drive "never" lets go | **Wrong.** Opened: `joint/outside/boards.py:143` disables the main contactor too. By hand the contactor ends it after about 43 ms | Use the draft in pages/VIRTUALJOINT.md |
| 27 | MEASURE 75: "small sealed battery". battery/SECOND.md:17: "sealed lead-acid, not lithium" | **The library** | Change MEASURE 75, 127 and the programs that print it |
| 28 | WHERE-CUSTOM 15: 86 mm further on moteus. Stored runs: 102 mm | **Both, for different gears.** 102 mm is stored, at 8:1. The 86 mm is a reviewer's run at 15:1 with no stored row (tests/PLAN-REVIEW.md, row 10) | Give both with their gear ratio. Two tests need the old words; change them with the page |
| 35 | PACKAGE 23 and RECOMMENDATION 69: heavy parts at "the shoulder", or "the two joints that lift the arm". ROBOTPACK 181: "shoulder pitch". cost/SECOND.md:12: pitch **and** roll, four joints | **The count**, 3 votes. An empty arm held sideways needs 18 A, and an n1 holds 8 to 9.6 A | PACKAGE 23: "Shoulder pitch and roll, four joints in all". Check fuse and clamp again |
| 36 | followup/contactor-choice.md:11: the JJN-200 main fuse has to break the short. battery/SECOND.md:33: JJN-200 fell, 0 of 3 | **The vote.** The fuse may not melt behind a small pack. The place stands, ahead of the contactor; the size does not | STOPBOARD 34: "main fuse, size open, DC rating above the full pack voltage" |
| 37 | RESETSTOP 166: off within 100 µs, 100 times in a row. MEASURE 114: within 1 ms | **ownboards/SECOND.md:19.** Over 100 µs: find out why. Current at 1 ms, or one miss: fail. One reviewer wants 0.3 ms | The same sentence on both pages |
| 38 | STOPBOARD 149: 24 V rail "low: kept, at once" | **Not shown.** Low was only tried at 0 V. followup/brake-low-supply-COUNT.md:16–17: below 21.6 V open no brake, below 14 V close this board's brakes | Use that text. Delay still open |
| 39 | STOPBOARD 238–241 and 255: the brake push runs before the drives leave reset | **Impossible as ordered.** The push needs a live drive | Order: rails, wires, precharge, drives, then the push |
| 40 | STOPBOARD 285: robot computer silent for 100 ms. followup/stop-button-COUNT.md:17: 50 ms (2 votes, 1 unsure). RECOVER: 30 ms | **Open.** Part of conflict 20 | Keep 100 ms in the program until card 5 has run with 50 ms |
| 41 | PACKAGE: damping settings made for 0.18 kg·m². The real arm has 0.70 | **Needs retuning** (true-arm count, change 1). Do not raise the damping gain on the aluminium shaft: current noise rises with it | Run with card 7 |
| 42 | PACKAGE 3, 22: 15:1 has about 1% left on a bad day. pages/PACKAGE.md, cause A: 0 to −7% with the motor's own drag | **The draft**, by hand. "No margin to rely on" is safe; the size is not known | Use the draft |
| 43 | RECOMMENDATION 13: the stop "needs a drive with a proper stop input". ownboards: try the small wire fix first, then another drive | **The library**, 2 votes. The fix itself is untested on hardware | Add: "Try the reset wire first" |

## Drafts to correct first

**All six are gone.** The drafts in [pages/](pages/) were reviewed and rewritten after this list was made. A text search of the new versions shows:

1. **Cut "about one second later":** dropped from pages/STOPBOARD.md and pages/PACKAGE.md. The wait is open, as conflict 3 says.
2. **8 or 9 cells:** pages/RECOMMENDATION.md and pages/PACKAGE.md both plan on 8.
3. **Clamp check:** pages/STOPBOARD.md calls it "not usable yet" and counts only below 39 V.
4. **Brake push at start:** left to [edit card 2](guide/apply/win-02.md).
5. **The 4.3 N·m push:** pages/BENCHDAY.md now orders 4.0 at most. `benchday/steps.py` still orders 4.3.
6. **Shoulder brake:** left to [edit card 3](guide/apply/win-03.md).

For edits that clash with each other, use the words in the [index of page edits](pages/README.md), section 3.

## Experiment cards

None of these was run. "By hand" is what we expect.

| Card | Question | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| 1 | Does the small guard earn its place, and should it wait before the reset? **Replaced by [queue](QUEUE.md) jobs 2 and 3** | Repair the scoring. Plant "ignores off" with value 1. Compare relay, small guard, watching board and both. Reset after 0, 3 and 45 ms. Count "motor off" separately | The small guard ends most of the 28. No wait wins for wild drives, waiting wins for frozen ones | It ends fewer than 3 more runs than the relay, or stops healthy work | heavy, 1 |
| 2 | When should a branch be cut after a reset? | Whole robot, half a leg per branch. Cut never, after 9 ms, 1 s, 3 s and only on a failed reset. Store the whole motor current | Late or no cut fells fewer robots than 9 ms | A drive whose reset failed harms its motor or moves the arm before a late cut | heavy, 1 |
| 3 | Can the clamp check tell a stuck clamp from a working one? | Board program with recorded hard braking and a battery that refuses charge. Then a clamp stuck on. Compare the old rule with "only below 39 V" | Old rule trips at 41 A in 20 ms on healthy braking. New rule stays quiet | The new rule misses a stuck clamp, or trips on switch-off delay | light, 1 |
| 4 | Do our moves need more than 10 rad/s? | Log joint torque and speed together in every simulated move, then on hardware | Crouches near 4 rad/s. In walking the knee has −3 to +13% to spare on a bad day | A needed move passes 10 rad/s near 35 N·m: choose nine | light, 1 |
| 5 | Does a silent stopped joint lock the robot? | Add the silence rule to the robot model. Report after 2, 20, 50 and 100 ms, with and without excusing one joint | Locks at 50 and 100 ms, not at 20 ms or with the excuse | No lock at 100 ms | heavy, 2 |
| 6 | Does the angle check in motion stop healthy joints? | Healthy hard work and brake stops, soft and stiff gears, with and without twist subtraction | 67 to 71 mrad without it, against a limit of 65 | Healthy work stays under 60 mrad on every machine | light, 2 |
| 7 | How far does the hand go, and what does the shaft carry, with a real arm? | Repair the scoring first. Then the virtual joint with 0.70 kg·m², brakes of 60, 78 and 105 N·m, at 2, 3 and 4.7 rad/s. Log the gear torque. Lock it as a new prediction | 121 mm and 116 to 165 N·m at 4.7 rad/s. About 100 N·m or less at 2 | Under 100 N·m with the 78 N·m brake at 4.7 rad/s | light, 1 |
| 8 | Which brakes hold a straight arm and a deep crouch, hot? | Level arm with 1 kg, drive frozen at rest and at 2 rad/s, brakes of 14, 20, 25 and 60 N·m. Then knee and hip roll with real part masses at 42, 58 and 82 | 14 slips, 20 just holds at rest. Hip roll needs 38 to 46 | 14 holds the straight arm | light, 1 |
| 9 | Does a drive stay off after a reset through the lead? | Repair the emulator so that a pin reset sets only its own flag. Send motion orders all the time, reset, and watch the gates. Old and new patch | Old patch: motion within about 60 ms. New patch: none until "stop" | The old patch stays off | light, 1 |
| 10 | Which path rule lets a robot walk and still catches a runaway? | Run 12 healthy walks again with a trace, because none is stored ([repair 14](repairs/14-own-walk.md)). Count passes of 0.10, 0.22 and 0.6 rad at each joint. Then plant freezes and slips with a second rule for walking | 0.10 trips in at least 7 of 12, probably nearly all | No healthy walk passes 0.10 rad | light, 1 |
| 11 | At what ground shift does a healthy joint stop? | Board program with a shift from −1 to +1.5 V. Compare "divide by 3.3" with "divide by the drive's own 3.3 V" | First trip at 0.09 to 0.23 V, on the reset lead | No trip below 0.5 V | light, 1 |

## What this page does not cover

- **No conflict was settled by a run.** The new timer value in conflict 2 and the brake sizes in conflict 30 are not simulated either.
- **Opened for conflicts 1 to 10 and 29 to 34:** the code lines and maker pages marked "Opened". Conflicts 7 to 9 and 31 rest partly on hand sums of the reviews named, which were not all redone.
- **Votes are advice.** Three reviewers agreeing on a hand sum is still a hand sum.
- **Not read in full:** the area reports, the audits, the blind comparisons, the procedures, and most of the failure and test reviews.
- **Revision E's own electronics** have conflicts too, in the two electronics areas. They change no purchase today, so they are left out.
