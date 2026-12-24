# Review of the three wrong-order pages

Written 2026-12-23 by a reviewer who did not write [protocols.md](protocols.md), [plausible.md](plausible.md) or [ours.md](ours.md). Reading and hand sums only. Nothing was run or measured. All joint numbers are our simulation or estimates. Code paths are under `independent/commercial/`.

## Verdict

**The central finding holds: a repeated old order renews the drive's permission for ever, and no listed check finds a smooth drift. But the proposed checks are not ready to build. Four points must be repaired first.**

1. **Check A in ours.md would reject our own healthy orders.** Its list of allowed fields leaves out five that our order carries today, and one of those is "not a number" on purpose (R1).
2. **The corrected fence would stop healthy fast moves.** plausible.md rightly says the fence in ours.md is too short downwards. Neither page checked the longer fence against healthy work. By hand it needs up to 168 % of the room that is left (R2).
3. **The "three oldest orders after a stall" danger (protocols.md F7) does not happen in our joint.** The permission and the maker's own time limit both run out during the stall. After that the drive ignores position orders until it gets a stop (R3).
4. **The pages give different rules for the same number and the same lateness.** One rule must be chosen (R4, R5). All the proposed additions together also do not fit in the 64 byte frame (R6).

Most quoted figures that I could open are right. The arithmetic is nearly all right.

## Objections that change what is built

### R1. Check A refuses a healthy order

- ours.md allows exactly: mode, angle, speed, extra torque, permission, number, echo. "All finite."
- Our order also carries **kp scale, kd scale, largest torque, the maker's time limit (0x27) and questions** (`joint/image/chip.py:23-27`).
- Largest torque is sent as "not a number" when no limit is given, and `joint/host.py:42` gives none.
- So "false-stop risk near zero" is wrong as written. With today's sender it is certain.
- **Repair:** list every field of the real order. Fix the allowed value of each, for example both scales exactly 1. Allow "not a number" only for largest torque, or stop sending that field. Say what a frame with only questions may do.

### R2. The longer fence collides with healthy work

ours.md: room = speed² / 200. plausible.md: 28 ms of free fall, then braking at 139 rad/s². Both sums are right for their assumptions. I put the second into the healthy test of ours.md: 1 rad downwards in 0.3 s, ending exactly on the limit.

| Share of the time | Speed, rad/s | Room left, rad | Needed, ours.md | Needed, plausible.md |
|---:|---:|---:|---:|---:|
| 0.5 | 6.25 | 0.500 | 0.195 (39 %) | 0.42 (84 %) |
| 0.6 | 5.76 | 0.317 | 0.166 (52 %) | 0.38 (119 %) |
| 0.7 | 4.41 | 0.163 | 0.097 (60 %) | 0.27 (168 %) |
| 0.8 | 2.56 | 0.058 | 0.033 (57 %) | 0.155 (268 %) |

- Example at 0.7: 4.41 × 0.028 + 56 × 0.028² / 2 = 0.145 rad. Speed is then 5.98 rad/s. 5.98² / (2 × 139) = 0.129 rad. Together 0.274 rad.
- The largest shortfall is about 0.11 rad, 44 mm at the hand. A downward plan must end at least that far inside the fence, or slow down earlier.
- **The room is still not the worst case.** plausible.md uses a cold brake of 4 N·m and 28 ms. Our model also draws 3.6 N·m when hot and up to 31.9 ms (`joint/outside/data.py:40`). With 3.6 × 15 = 54 N·m braking is (54 − 17.3) / 0.308 = 119 rad/s².
  - From 4.7 rad/s: 0.150 + 0.029 + 6.49² / 238 = **0.36 rad**.
  - From 6.25 rad/s: 0.200 + 0.029 + 8.04² / 238 = **0.50 rad**.
- A planned stop needs less: 58 to 71 mm from 4.7 rad/s, or 0.15 to 0.18 rad. But the drive would still be following the wrong order. **The reaction must be chosen before the limit.**

### R3. The stale-order danger after a stall is stopped already

- protocols.md F7: a settings save stops the main loop for 98 to 128 ms, and then the drive obeys the three oldest orders.
- The page it cites says the opposite about the danger: a 20 ms permission runs out in that time and the load falls (`topics/PATCHREVIEW.md:42`).
- The permission is counted down in the control interrupt, which still runs. It ends in fault 67 (`0102-permission-latch.patch`, `ISR_Update`).
- The maker's own limit is 50 ms in our joint (`data.py:33`). It leads to the time-out state.
- In both states a new position order changes nothing: `ISR_MaybeChangeMode` returns at once for `kFault` and `kPositionTimeout` (`vendor/moteus/fw/bldc_servo_control.h`, from line 1666).
- **What is left:** a stall shorter than 20 ms can still leave three slightly old orders. That is a small effect. Step 2 ("keep the newest") and card C4 lose their priority. The chip's default itself is right: ST's slides name blocking as the default.

### R4. Two rules for one number

| | protocols.md | ours.md |
|---|---|---|
| Newer means | 1 to 50 ahead | 1 to 10 ahead |
| Alarm | two old in a row, or a leap over 50 | +2 for old, −1 for good, stop at 4 |

- **For the drive take 10.** Ten orders are 20 ms, the whole permission. After a longer gap it has let go anyway.
- **For the board the leaky count is better.** With two senders in turn, old orders never come twice in a row. The count goes 2, 1, 3, 2, 4 and stops at the third old one.
- **Support that all three pages missed:** the car-steering guard cited in plausible.md uses the same idea. It adds one for a wrong counter, takes one off for a right one and rejects at 5 ([`safety.h`](https://raw.githubusercontent.com/commaai/opendbc/master/opendbc/safety/safety.h), `update_counter`; read through a page converter).

### R5. Two answers to a late order

- protocols.md: warn over 10 ms, do not stop. ours.md: brake at 14 ms, two in a row.
- Neither has a measured delay to stand on. **Warn first** is the safer choice until the hardware card on real delays is done.
- **Check C does not close way 3, "late by under about 18 ms".** Normal age is 2 to 3 ms and the limit is 14 ms, so a steady delay up to about 11 ms passes. Hand: 6.25 × 0.011 × 0.4 = 27 mm.
- protocols.md opens with "every order comes 30 ms late" as something nothing notices. If the delay starts suddenly, the gap is 32 ms and the permission ends. In [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) line 84, 11 of 16 late cases stopped, all by permission. The claim is true only for a delay that grows slowly or stays under 18 ms.

### R6. The additions do not all fit

- Today's order: 7 + 3 + 27 + 6 + 9 = 52 bytes. I checked this against `chip.py`.
- Echo: 7 bytes. Question for the step count: 3 bytes (code 1, register number 2). Checksum: 2 bytes, plus at least 1 byte of code in front.
- 52 + 7 + 3 + 3 = **65 bytes. The limit is 64.** As a proper register write the checksum takes 5 bytes, 67 in all.
- "2 extra bytes" in protocols.md leaves out the code byte.
- **Repair:** drop both scales and largest torque, which saves 12 bytes. That also makes check A simpler.

## An answer to an open question

protocols.md does not know whether dropping a whole old frame has side effects. **It has one, and it is mostly useful.**

- The maker's code can already drop the rest of a frame (`kDiscardRemaining`). The permission stands first in our frame, so the order after it would not be used.
- The drive then sends either no answer or an empty one. The written board program counts both as silence (`studies/boardfirmware/fw/stopboard.c:83-92, 117, 124, 129`).
- After about five such orders, 10 ms, the board closes the brake. So an endless repeat would be caught by today's board program, with "silent" as the logged reason.
- A single repeat costs one missed answer and no stop.
- Changing only `Arm()` is not enough, because the rest of the frame would still be obeyed. "One rule in the drive" is a little more work than it sounds.

Type: code reading. Confidence: medium, not run.

## Claim by claim

| File, number | Claim | Verdict | Evidence |
|---|---|---|---|
| protocols F1, ours 1 | A repeated number renews the permission | **Upheld** | `0102-permission-latch.patch`, `Arm`: the time is set whether or not the number is new |
| protocols F2 | moteus, ODrive, VESC time limits accept any order | **Upheld** for our copies | `bldc_servo.cc:896-899`; `can_simple.cpp`, `do_command`; `comm_can.c`. The ODrive copy is its open firmware. I did not check what today's ODrive products run |
| protocols F3 | A number does not find delay | **Upheld** | [OPC 10000-15, table 2](https://reference.opcfoundation.org/specs/OPC-10000-15/5): only the time limit is ticked. AUTOSAR table 6.4 does say "Counter", as the page admits |
| protocols F4 | PROFIsafe restarts its timer only for a new next number | **Upheld** | System Description 2016, section 4, read in the PDF text |
| protocols F5 | Free 7 bit source, echoed | **Upheld** | `can.md:27-29`; filter mask in `moteus.cc`; `micro_server.cc`, `WriteResponse` |
| protocols F6 | 28.7 and 2,840 repeats an hour | **Figures upheld, use corrected** | Rufino, table 2. "Two in a row" multiplies two chances as if independent. Interference comes in bursts, so 0.0000018 an hour is a best case |
| protocols F7 | Old orders obeyed after a stall | **Refuted for our joint** | R3 |
| protocols F8 | AUTOSAR means 16 bits for us, not 8 | **Corrected: a suggestion** | Table 9.1 agrees. Requirement PRS_E2E_UC_00466 lets the length be extended on CAN FD if an analysis justifies it |
| protocols F10, F13 | Board commands have no number; an unknown code is a bad frame | **Upheld** | `stopboard.c:55, 71-76`. Worse than stated: such an order still counts as "computer alive" (line 83) |
| protocols F11 | Old answers ignored; one bad checksum in 6, 60 or 600 minutes | **Upheld** | OPC 10000-15 full text, through a page converter |
| protocols F12 | Forgotten second program sent zeros 10 times a second | **Upheld** as one user report | The project's appendix, defect 2A |
| protocols F14 | Serial link repeats a frame after 0.2 s, up to 3 times | **Upheld** | `fdcanusb_device.py:31, 172, 460-500` |
| plausible 1 | Orders alone show a step of 0.29 mm, no ramp | **Upheld, reach corrected** | [Paper](https://arxiv.org/pdf/2609.33951), table II. The orders came from a human hand, and the authors blame that: slow drift looks like normal posture change. A robot with a known plan is a different case. The same paper does find a ramp from 1.30 mm in the reported position |
| plausible 2 | 7, 4, 6 and 3 false takeovers of 30; 160, 140, 70 and 10 m | **Upheld** | PID-Piper, table II and section VI-E. The page rightly rejects the paper's "0 %" |
| plausible 3 | Franka: 10 rad/s², 5,000 rad/s³, 1,000 N·m/s | **Upheld** | `rate_limiting.h` |
| plausible 4 | Steering guard limits; two copies, mismatch only recorded | **Upheld, one correction** | `toyota.h`, `safety.h`. The jerk limit is **not** an ISO figure: the code says it is lower than ISO's 5.0 m/s³ |
| plausible 5 | UR tolerances 5°, 1.15°/s, 50 mm/s, 50 ms, 40 mm | **Upheld** | UR table, software 10.15 |
| plausible 7 | 429 joint failures against 115; 387 to 131 | **Upheld** for the 2026 paper | Its abstract and results. The 1986 figures: could not check, only the summary page opened |
| plausible 8 | 737 repair: 5.5°, off for the flight, once per event | **Upheld** | Federal Register 2020-25844. A330: not checked |
| plausible 9 | 98.5 % protected, over 30 % of flights disturbed | **Upheld** from the summary | Report summary page |
| plausible 10 | 9 caught, 6 harmful, 3 no effect, 4 hung, of 23 | **Upheld**, also the missing one | Section 4.2 |
| plausible 11 | 500 ms and under 100 ms | **Upheld** as a vendor claim | Patent description |
| plausible sum 1 | 0.30 rad down from 4.7 rad/s | **Upheld, not the worst case** | R2: 0.36 rad with a hot, slow brake |
| plausible sum 2 | Our drift fault starts with a speed step | **Upheld** | `joint/cases/play.py:100`. The whole drift speed is there from the first order |
| ours, wrap trap | Today's comparison stops a healthy arm after 131 s with 16 bits | **Upheld** | `rules.c:25-26`: after the wrap every number is "old", and two in a row are an alarm. The float case is also right |
| ours 2 | The simulator hides the gap | **Upheld** | `joint/image/build.py:65`; the same in `chip.py`, `command` |
| ours 4 | Range rule off, and missing in the firmware | **Upheld** | `part.c`: ±1e9; `W_LIMIT` appears only in `stopboard.h` |
| ours 6 | An order without an angle blinds the board | **Upheld** | `stopboard.c:85, 116, 127`. The most useful new finding of the three pages |
| ours way 1 | "5 of 16", then "16 of 16" | **Corrected** | Two different sets of machines. The matched pair in [WATCHMORE](../../topics/WATCHMORE.md) line 73 is **3 → 16** |
| ours way 13 | A wrong permission lets the drive "run on for a minute" | **Refuted for our order** | The order also carries the maker's 50 ms limit. After it the drive slows down and holds, and the health wire goes silent (`0002-health-wire.patch`). That closes the brake after about 50 ms. It holds for a minute only if both times are wrong |
| ours, ways 8 and 9 | 39 mm for a wrong speed, 36 mm for wrong torque | **Arithmetic upheld** | Recomputed: damping ratio 0.70, peak speed 0.041 rad/s per N·m |
| ours, check D | Healthy error under 0.0001 rad; frozen plan seen after 22 ms at 1 rad/s | **Arithmetic upheld** | 2,222 × 0.002³ / 12 = 1.5e-6 rad an order |
| ours 10 | Franka speeds 2.62 to 5.26 rad/s | **Could not check** | The page did not answer. Acceleration and jerk agree with the header file |
| ours 11 | Walking program: 0.02 s, scale 0.25, speed 0 | **Upheld, and worse** | `deploy_real.py` sleeps 20 ms *after* its calculation. So orders come more than 20 ms apart, and our permission would end at almost every step |

## Are the claimed contradictions with our pages real?

| Page, line | Verdict |
|---|---|
| WATCHMORE 29, "today there is none" | **Real.** The permission carries a 16 bit number |
| WATCHMORE 125, wrap | **Real,** but a gap in the note, not a wrong result of the study |
| WATCHMORE 217, longer gaps end the permission | **Partly.** The sentence is true for gaps. It is silent on steady delay |
| VIRTUALJOINT 22, "20 ms after the last one" | **Real.** It should say "after the last one received, however old" |
| VIRTUALJOINT 117, a counter could help | **Partly.** That point names repeated orders and drift together. The counter fits the first. The text should be split, it is not false |
| RECOMMENDATION 115, limits | **Not a contradiction.** The page asks for limits and does not say that they find drift. Adding that sentence is still wise |
| WATCHMORE 30, jump rule and drift (plausible.md) | **Right result, wrong reason.** The rule compares with where the last order was heading. Our drift changes angle and speed together, so the leftover is about zero, not 0.002 rad |

## What to do, in order

1. Drive: only a number 1 to 10 ahead renews the permission, and the rest of an old frame is dropped. Fix both simulator doors first, or the test will show nothing.
2. Board: wrap-safe leaky count, and a repaired check A with a full list of fields. Both are cheap and need no tuning.
3. Board: check D. Replay healthy recordings before trusting it.
4. Fence: choose the reaction, then the room, then test it on healthy downward moves that end near the limit.
5. Lateness: warning only, until real delays are measured.

**Experiment card. Does the longer fence stop healthy work?**
- **Question:** how close may a healthy downward move end to the fence?
- **Why:** R2 says that the safe fence and the fast job do not fit together.
- **Method:** replay stored healthy orders against both formulas, with the fence 0, 0.05, 0.11 and 0.2 rad beyond the end of the move.
- **By hand:** ours.md's formula never fires. The longer one fires at 0 and 0.05 rad and is just quiet at about 0.11 rad.
- **Changes our minds:** the longer one stays quiet at 0.
- **Load:** light. **Priority:** high.

## Contrary evidence that was missing

- **The steering guard's leaky counter** (R4). It was in a file that plausible.md had already opened.
- **The maker's own 50 ms limit in our order.** ours.md leaves it out of way 13, and protocols.md leaves it out of F7.
- **Nothing found on drift detectors for planned robot moves.** My one search was refused because the shared search allowance was used up. So this says nothing about whether such work exists.

## What I did not check

- FSoE, Cyphal, DroneCAN and CANopen rows in protocols.md, and the CAN FD checksum paper (F9).
- The 1986 programs report beyond its summary page, the A330 article, the SAVIOR paper and the DVCon paper.
- The rest of the ACSAC 2019 paper in plausible.md finding 2. Its thresholds (45 to 82°) and distances (8 to 11 m, 30 m, over 100 m) are in table 2 and the text, as stated.
- The proof in the Black-Box Simplex paper. I saw only that the definitions and theorems are there.
- Any statement by running it. R1, R3 and the dropped-frame answer are code reading.
- Web pages in raw code or HTML were read through a page converter. The PDFs named as "read" were read as text.
