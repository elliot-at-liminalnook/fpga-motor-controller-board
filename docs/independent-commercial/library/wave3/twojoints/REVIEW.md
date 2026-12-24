# Review of the two-joint pages: sources hold, four of our own conclusions do not

> **Status: first review.** The [count of the second reviews](SECOND.md) holds where it differs. It dropped "orders gone" as its own state for now.

**Verdict.** The outside sources we opened say what the pages report, with small exceptions. The arithmetic we repeated is right too. The faults are in what the sums were applied to.

1. **armstop's headline distances cannot happen in an ordinary forward reach.** They turn the elbow 31° to 61° past straight. Our drawn elbow stops 3° past straight.
2. **armstop's "best cure", bending the elbow, is much weaker than stated** when a brake does the stopping. A bent arm stops harder, which cancels most of the gain.
3. **common and armstop contradict each other** on how fast a loaded arm can slow down: 100 rad/s² against 16 to 25.
4. **common proposes "hold", but in our own runs holding felled more robots than braking everything,** in every task that moved.
5. **selfhit's stopping room and squeeze force belong to the heavy virtual joint,** not to the arm it talks about. The room is about half of what the drawn arm needs. The squeeze at the elbow is about four times too high.

Written 2026-12-23. Reading and hand sums only. Nothing was run, built or measured. All figures for our robot are estimates or our simulation. "Upheld" means that we opened the source or repeated the sum.

## The five objections in detail

### 1. The elbow only bends one way (armstop, headline, sections 2 to 4, findings 1 to 3)

- **Source:** `independent/commercial/studies/robotpack/pack.py`, line that starts `d.joint(n('elbow')`. Limits −2.4 and +0.05 rad about the sideways axis. `openstack/robot/make.py`, function `arm`, has the same.
- **Direction, by hand.** The forearm hangs down at zero. A negative angle swings it forward and up. So on an arm that reaches forward, *further down* is the positive direction, and only 0.05 rad (3°) is left.
- **What follows.** The page lets a straight, level arm fall with the elbow also turning downwards by 0.54 to 1.07 rad. In a forward reach the end stop catches the forearm at once. The arm then acts as one body, and the page's own "rigid" value applies: **0.27 m, not 0.40 or 0.53 m**.
- **Turning the upper arm over does not rescue it in front.** That would need a half turn of `sh_yaw`. Its range is ±2 rad, the default in `make.py`.
- **Where the numbers can still apply:** an arm held out sideways and turned so that the elbow bends down, or an arm stretched backwards.
- **The danger does exist in the other direction.** Shoulder brake on while a straight, level arm moves *up*: slowing = (60.6 + 17.4) ÷ 0.989 = 79 rad/s². The elbow then needs 0.445 × 79 − 8.0 = **27 N·m** against bending. That is again more than its 17.
- **Effect on the design.** The elbow's end stop becomes a loaded part. By the page's own 27.5 N·m it takes that torque each time a lowered straight arm stops, and more with gear spring and play. The page asks only for "a padded end stop".
- armstop says itself that a straight arm is at the end of the range, and that a real elbow "could" hit the stop. It did not carry this into the headline or the table.

### 2. A bent arm brakes harder (armstop headline, section 1)

The table compares elbow angles at the *same* slowing. That is right for a planned stop. A brake gives a fixed torque, and a bent arm is easier to stop, so it slows faster. We repeated the sum with the elbow held, upper arm level, 60 N·m, the page's inertias and friction:

| Elbow | Shoulder slows at | Coupling torque on the elbow | The page's column (44 rad/s²) |
|---:|---:|---:|---:|
| 0° | 43.2 ÷ 0.989 = 44 rad/s² | 19 N·m | 19 |
| 60° | 46.7 ÷ 0.795 = 59 | 20 | 15 |
| 90° | 50.3 ÷ 0.599 = 84 | **19** | 10 |
| 120° | 53.8 ÷ 0.405 = 133 | **15** | 5 |

- Gravity at the elbow falls from 8.0 to 0 N·m at 90° if the forearm points straight up or down. So the total goes from 27 to 19 N·m. **It is still over the drive's 17.**
- The page itself uses 84 rad/s² for the bent shoulder alone in section 2. It did not use it in section 1.
- "At 90° halved, at 120° a quarter" is true for a planned stop only. The rule "bent by 120° or more: coupling is small" needs the same limit.

### 3. Two pages order different arm stops (common, change 3 and sum 3; armstop, section 6)

- common wants a "hard" path for a loaded arm and gives 100 rad/s², 128 mm.
- armstop finds that the elbow drive allows about 25 rad/s² with the shoulder alone, 16 with both, and about 0.7 m from top speed.
- The 128 mm is right for the virtual joint: 0.4 m and 0.308 kg·m². It should not be called the answer for "a loaded arm".
- **A second gap in common's 128 mm.** After a time-out moteus drops the extra torque that carries the load (`bldc_servo_control.h` 1595 to 1602, and RECOVER 236). The spring must take over: 17.28 ÷ 400 = 0.043 rad, or 17 mm at 0.4 m. So about 145 mm, close to today's worst 148. RECOVER's "one firmware line" cures it. common mentions that line in finding 4, but not in its list of changes or in card C2.

### 4. "Hold" has worse numbers than "brake everything" (common, main proposal)

[ROBOTSTOP](../../../topics/ROBOTSTOP.md), table "rules", robots fallen, one joint broken:

| | Slow crouch | Lifting | Stepping | Stepping, only the bad joint cut |
|---|---:|---:|---:|---:|
| Everything brakes at once | 3 of 80 | 2 of 80 | 45 of 76 | 45 of 76 |
| The other drives hold still | **8 of 80** | **11 of 80** | **56 of 76** | **61 of 76** |

- common quotes the stepping figures, but not the crouch and lifting ones. They are the very cases ("crouches or holds a load") for which it says its rule is enough.
- These runs stop at once and have one broken joint. They do not test common's "slow down on a path, then hold". So they do not refute the proposal. They do mean that card C1 must beat plain braking in **slow crouch and lifting**, not only in the fast crouch.
- **Finding 3 does not carry over to a dead computer.** Its 229 of 288 belongs to the rule "undo or finish the step", which a living robot computer carries out.
- **"Braking felled 8 of 8"** comes from a fast crouch with old settings and was not stored. common says so in finding 4, but uses it without that warning in contradiction 4. The newer slow crouch gives 3 of 80.

### 5. selfhit uses the heavy joint for the arm (sums 1 and 4, card S4)

- **Room to stop.** The 44 and 132 mm use a hand at 0.4 m and 0.308 kg·m². With armstop's arm (0.61 m, falling at 17 rad/s², braking at 43.7, 32 ms) one shoulder alone needs:
  - from 1.4 rad/s: (0.045 + 0.009 + 1.94² ÷ 87.4) × 0.61 = **59 mm**;
  - from 4.7 rad/s: (0.150 + 0.009 + 5.24² ÷ 87.4) × 0.61 = **0.29 m**, against 132 mm.
- With an 82.5 N·m shoulder brake the second value is about 0.2 m. The advice "margin must grow with speed" gets stronger. The number 130 mm must not be used for our arm.
- **Squeeze.** 400 N at 0.10 m uses 400 N·m/rad. The elbow is an "arm" joint with 100 N·m/rad (`studies/package/spec.py`, `KP`). With the same 0.10 rad rule: 10 N·m, or **100 N at 0.10 m and 200 N at 0.05 m**. At most its 17 N·m counts: 170 and 340 N.
- So card S4 "at the elbow" expects the wrong force. The 140 N limit is still passed close to the axis, so shape still matters. For knee and shoulder the 400 N stands.

## Claims checked

| File | No. | Claim | Verdict | Evidence |
|---|---|---|---|---|
| armstop | Table of inertias | 0.978, 0.445, 0.224 kg·m² | **Upheld** | 0.067 + 3.36 × 0.27² + 0.224 = 0.536; 0.27 × 0.820 = 0.221. Weights add to 2.016 kg·m, as in true-arm |
| armstop | Section 2 | 31 and 31; 106 and −100 rad/s² | **Upheld as arithmetic** | Solved again: 31.5 and 30.7; 106 and −100. Bent 90°: 64 and 62 |
| armstop | 1 | 27.5 N·m needed, 17 available | **Corrected** | Sum right. When lowering a forward arm the end stop carries it. When raising, 27 N·m by our sum |
| armstop | 2, 3 | 0.53 m; stronger shoulder brake buys nothing | **Corrected** | Only where the elbow can bend downwards. In a forward reach 82.5 N·m does help: 0.21 m against 0.27 |
| armstop | Headline | 90° halves the torque, 120° quarters it | **Refuted for brake stops** | Objection 2 |
| armstop | Section 4 | Trips after 14, 25 and 41 ms | **Upheld as arithmetic** | 6 turns/s × 2π ÷ 14 = 2.7 rad/s; 0.2 turns = 0.090 rad; `spec.py` `ERR`; vendor source lines after "fault_position_error". Direction as in objection 1. The page itself warns that gear spring blurs the short ones |
| armstop | 4 | KR16: axis 3 halts, breaks loose, ends up moved backwards | **Upheld** | Dietz and Verl, section IV, text on figure 4. 10 kg confirmed. Simulated, as the page says |
| armstop | 5 | Mostly under 0.9 m and 0.4 s, worst case hard to find | **Upheld** | Same paper, text on figure 5. End stops and self-collision ignored |
| armstop | 6 | KUKA and Doosan warn about several axes | **Upheld, and incomplete** | KUKA sheet V12, 4.10.1; Doosan page (page summary). ABB says the same, see below |
| armstop | 8 | Joint-by-joint planning after a transformation | **Upheld** | arXiv 2306.06525: simulation, seven joints, three moving. Read through a page summary |
| armstop | 9 | CAPSTONE's brakes "happened to match" | **Sum upheld, reason weak** | 32 and 12.6 N·m are right, because the fault runs carried no load (`tasks.py`, `faulted`). But the window 0.32 to 0.46 is for a straight arm. By hand the targets bend the elbow about 40° to 125°. With the 1 kg of the `carry` task the ratio is 8.7 ÷ 24.5 = 0.36 and the window 0.42 to 0.50, so the elbow brake would slip |
| armstop | 10 | KUKA patent has no coupling term and "would miss 10.5 J" | **Not proven** | 10.5 of about 26 J is right for our arm. But the patent writes speed as a quadratic form with a matrix, and takes largest inertias. The page summary does not say whether cross terms are zero. Do not state a shortfall |
| selfhit | 1 | 28 volumes, 302 pairs, 0.3 to 0.4 ms, T7400 | **Upheld** | Dietrich 2012, text after fig. 4 and footnote 4 |
| selfhit | 2 | Gaps 12, 41, 110 mm; braking 7, 25, 58 mm | **Upheld** | Täubig 2011, caption of fig. 8 |
| selfhit | 2 | 27 to 41 mm too much room, "measured on a real robot" | **Corrected** | Values right (Table I). But Table I comes from fig. 9, whose caption says "in simulation". Only fig. 8 is the real robot |
| selfhit | 5 | Franka node: 45 mm, only publishes | **Upheld, stronger** | Package page. We also opened the node's code: it sends no command to the robot |
| selfhit | 6 | Reachy 2 has no arm-against-arm or arm-against-trunk limit | **Upheld** | Maker's SDK page |
| selfhit | 7 | 1 self-hit in 20, unnoticed | **Upheld** | arXiv 2511.10448, section 3.4. One operator, one bolting task. 0.1 to 25 % is right |
| selfhit | 8 | Finger 25, hand 100 mm and so on | **Upheld** | ISO 13854:1996, clause 4.2, Table 1, p. 3, all eight rows |
| selfhit | 12 | Links do not touch each other in our simulation | **Upheld** | `openstack/robot/README.md` "Limits"; `body.cpp`, function `collide`: balls against floor and boxes only |
| selfhit | 13 | Mink defaults 50 mm, 5 mm, 85 % | **Upheld** | Constructor defaults in the file |
| selfhit | Sums 2, 3, 5, 6 | 102 mm; 7°; 117 mm; 143 N·m; 0.5 ms | **Upheld as arithmetic** | All repeated. Sum 6 scales a PC processor to a small controller, as the page admits. Do not plan on it |
| common | 1 | Agility changed its stop because of lost communication | **Upheld** | Article, read through a page summary |
| common | 2 | 12 of 12 stable, 0.5 to 1.3 s | **Upheld** | arXiv 2608.02809, section on S6: four methods, three trials each. The same passage calls freezing in single support generally infeasible |
| common | 4 | 9 of 12 against 12 of 12 | **Upheld, not significant** | One-sided chance: 220 ÷ 2,024 = 11 %. The page says it may be chance |
| common | 7 | 4.5 kW, 20 V sag, limits 4,640 to 7,356 W | **Upheld** | arXiv 2602.22118, page summary |
| common | 8, sum 1 | 3.8 kW and 2.7 kW | **Upheld as arithmetic** | 45 mΩ is an estimate |
| common | 9 | 20 V, 10 V, 8.0 to 8.8 V, 4 V | **Upheld** | `stopboard.c` 163; `hardware.md` 20; TI SLVSDY6A p. 15; `bldc_servo_control.h` 1790 |
| common | 11 | Drone battery setting | **Upheld** | AAIB 11/2019: 22.5 V shown as 100 %, warning 9 s before the end, 20 m, 10 % rule |
| common | 12 | 248 days, four units, 120 days | **Upheld** | FAA AD 2015-09-07, "Discussion" and the 120-day paragraph. 2³² µs = 71.6 min is right |
| common | 14 | "None of the seven … cuts its supply because orders stopped" | **Misleading** | True for the seven rows. Two walking robots left out of the list do cut, after a controlled stop, see below |
| common | Contradictions 1, 5 | 20, 30 and 50 ms exclude each other | **Upheld** | VIRTUALJOINT 22, RECOVER 238 to 242, PACKAGE; `joint.patch` near 1130 leaves the time-out state out of the healthy list |

## Contrary or missing evidence

- **Spot's rule for a missed check-in is public.** common says the maker does not tell. The interface file does: after `timeout` the robot tries to reach a safe state and then loses motor power. After `cut_power_timeout` power goes at once, whatever the robot is doing. [estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto). Type: maker's interface, read through a page converter. Confidence: high.
- **Agility's Category 1 stop also ends in a power cut.** So two makers of walking robots agree on *controlled stop first, then cut*. This supports common's order. It speaks against holding for long, and for a hard second time limit like Spot's.
- **A third maker warns about several axes.** ABB's CRB 1300 sheet: stops were measured with one axis moving, and can be longer when more than one moves. [Page 67](https://www.manualslib.com/manual/3374150/Abb-Crb-1300.html?page=67). It gives no size either.
- **We found no measured one-axis against two-axis comparison** in two more searches. armstop's finding 10 stands.
- **We found no rate or damage report for self-hits** in one more search. selfhit's gap stands.
- **A cheaper cure was not weighed.** armstop's 17 N·m comes from our own 20 A limit. For 27.5 N·m the same motor would need about 20 × 27.5 ÷ 17 = 32 A for less than 0.1 s. Whether the motor and drive allow that is unverified here.

## What to change before anyone builds on these pages

1. armstop: mark the headline "only where the elbow can bend downwards". Add a row "forward reach, lowering: end stop takes the load, 0.27 m" and a row "raising".
2. armstop: add the brake-stop column of objection 2, and drop "best cure".
3. common: replace "a loaded arm" by "the virtual joint" in sum 3. Point to armstop section 6 for the real arm. Add the load-torque line to the list of drive changes.
4. common: put slow crouch and lifting into card C1, with 3 of 80 and 2 of 80 as the marks to beat.
5. selfhit: give the margin for the 0.61 m arm, and split sum 4 into heavy joint and elbow.
6. **Keep:** close the elbow brake with the shoulder's and leave the elbow drive on. It helps when raising and in sideways poses, and we found no harm in it for arms.
7. **Keep:** one distance check in the robot computer, gap shapes first, and "orders gone" as its own state.

**Card R1, by hand first, then light, priority 1.** Run armstop's card 1 with the elbow's end stop at +0.05 rad, lowering and raising, elbow at 0, 60, 90 and 120°. Expected: lowering about 0.27 m with 60 N·m from 4.7 rad/s, elbow torque about 19 N·m at 90°. It would change our minds if the forward, lowering case still passes 0.4 m.

## What we did not check

- **armstop:** Arai and Tachi, Lindqvist, English and Maciejewski, Modern Robotics. The patent only through a page summary. The 0.027 kg·m² elbow rotor was checked only against brake-sizes' total.
- **selfhit:** Dietrich 2011, Khazoom, arXiv 2502.02858, 2411.07534 and 2610.31923, the toy table, YuMi, the skin patent, the Spot arm manual, Universal Robots, Unitree, NAO, Pink, ISO 13854:2017, and the 140 N limit at its source.
- **common:** both ODRI threads, the DARPA paper, the four patents, the Honda and UBTech rows, the 71-minute test, finding 10 beyond the fault number, and finding 16 beyond ROBOTPACK's text. The Lite3 page confirmed damping after lost commands; we did not confirm the 1 s. The AgiBot page confirmed that there is no time-out.
- **Our own runs** were read from pages and code, not repeated.
- **Our sums** ignore gear play, spring and the change of pose, like the pages they check.
