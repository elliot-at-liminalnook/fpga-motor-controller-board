# Wrong orders: make the drive refuse old ones, and bound the wrong ones you cannot detect

2026-12-23, corrected. Reading and hand sums only; joint numbers are our simulation or estimates. Code is under `independent/commercial/`. See [protocols](protocols.md), [outside evidence](plausible.md), [our gaps](ours.md), [review](REVIEW.md), [second look](SECOND.md), [sources](SOURCES.md).

## The answer

- **An old order, repeated for ever, keeps our drive running.** Any number, old or new, renews its permission, the time limit in each order.
- **The repair is small, but needs a restart rule.** Only a newer number renews. Else a stopped joint stays locked out.
- **A smooth wrong plan stays undetected.** Limits on range and speed only cap the damage.
- **The brake is slower than the permission.** After the repair, a repeated order leaves the arm loose for about 16 ms at most.

## What it changes in our design

Votes: [second look](SECOND.md), of three.

| Change | Votes | Findings |
|---|---:|---|
| **1. Drive:** renew only if `(new − last) mod 65536` is 1 to 10 (20 ms permission / 2 ms orders). Drop an old message whole. A stop order clears the stored number and the next order sets it. The sender empties its queue first. Store "last accepted" separately from the number at a trip | 3 | 1, 2 |
| **2. Board:** same comparison and restart rule. Count +2 for an old order, −1 for a good one, stop at 4. Build it together with 1. New code: the board never reads the number today | 3 | 3 |
| **3. Board:** an order without a readable angle must not count as healthy. Open: a fixed field list, or +2 on the same count | 3 | 4 |
| **4. Range limit:** choose the reaction first, then the distance. Put the stopping room outside the working range | 3 | 6 |
| **5. This joint only, no general ban:** leave both gain scales and the largest torque out of the order | 2 | 5 |
| **6. Lateness:** warn only | 2 | 7 |
| **7. Slow walking programs:** something must send at 500 Hz, and stop raising the number when the program gives nothing new | 2 | 10 |

**Fallen**
- The bare "1 to N" rule: locks out restarts.
- "The board should act first": the brake is too slow.
- A required *smoother*: only a sending rate is shown.
- Findings 8 and 9: nothing to build.

## Findings

**1. A repeated number renews the permission.**
- Value: any number, up to 65,535 ms.
- Source: `studies/patchreview/patches/0102-permission-latch.patch`, `Arm`.
- Type: code reading. Confidence: high. The number is compared first, but that only decides whether a trip ends. The time is set in every case.
- Affects: topics/PATCHREVIEW.md, topics/WATCHMORE.md.

**2. The maker's code can already drop a whole message.**
- Value: with `discard_all_` set, no order is used and no answer is sent. The written board program would brake after about five missing answers, 10 ms.
- Cost: the drive lets go at 20 ms, the brake grips at 28 to 36 ms. About 4 mm from rest, more in motion.
- Source: `vendor/moteus/fw/moteus_controller.cc:617-635`; `vendor/mjlib/mjlib/multiplex/micro_server.cc:241-247`; `studies/boardfirmware/fw/stopboard.c:117-129`.
- Type: code reading, hand sum. Confidence: medium, not run.
- Affects: topics/BOARDFIRMWARE.md, FIRMWARE.md.

**3. The written number rule would stop a healthy arm when the counter wraps.**
- Value: 65,536 / 500 orders a second = 131 s with 16 bits.
- Two senders in turn pass "two old in a row". The +2/−1 count catches the third old order.
- Our test sender `studies/image/image.rs:56` wraps at 16,384, which both new rules refuse. Correct it.
- Source: `studies/watchmore/rules.c:25-26`.
- Type: code reading, hand sum. Confidence: high.
- Affects: topics/WATCHMORE.md.

**4. An order without an angle blinds the board, and the drive obeys it.**
- Value: the drive follows the speed field. The board skips the order but counts the computer as alive. Up to 1.5 rad/s, 0.6 m/s at the hand, passes. Our library sends such orders.
- Source: `stopboard.c`, `hear` and `watch`; moteus `docs/guides/control-modes.md`; `openstack/interface/drive.py`, `_encode`.
- Type: code reading. Confidence: high for the logic, medium for the motion.
- Affects: topics/BOARDFIRMWARE.md.

**5. Today's order is nearly full.**
- Value: 52 of 64 bytes. Echo 7, question 3 and checksum 5 make 67. Without three fields: 40 + 15 = 55.
- Missing gain scales become 1.0, the value we send. A missing largest torque becomes 100 N·m in the code (`bldc_servo_structs.h:363`), although `registers.md` says "not a number".
- Our motor gives about 60 A × 0.083 N·m/A = 5 N·m, so 100 N·m limits nothing. That the current limit then holds was not traced.
- Source: `joint/image/chip.py:23-27`; `moteus_controller.cc:645`; moteus `docs/protocol/registers.md`, 0x023 to 0x025.
- Type: code reading, maker's specification. Confidence: high.
- Affects: the fields check (A) in ours.md.

**6. A range limit with honest stopping room stops healthy fast moves.**
- For 1 rad downwards in 0.3 s ending on the limit. Weakest hot brake 42 N·m at the joint, 32 ms, friction left out. Our model has no brake below 54 N·m.

| Reaction | Room needed at 4.41 rad/s | Room left | Short by |
|---|---:|---:|---:|
| Drive off, brake | 0.41 rad | 0.16 rad | 0.25 rad, 98 mm |
| Drive follows a steady order until the grip | 0.26 rad | 0.16 rad | 0.10 rad, 40 mm |

- Brake: the maker takes off 30 % above 100 °C, so 4 × 0.7 × 15 = 42 N·m. It does not guarantee the 4 N·m.
- Slowing (42 − 17.28) / 0.308 kg·m² = 80.3 rad/s². Drive off: 0.169 + 6.20² / 160.5 = 0.408 rad. Drive on: 0.141 + 4.41² / 160.5 = 0.262 rad.
- Worst point, at 5.18 rad/s: drive-off is short by 0.26 rad, 104 mm.
- Both are pessimistic: at 4.7 rad/s and 54 N·m drive-off gives 142 mm, our locked prediction 81 to 114 mm.
- Source: mayr B.8981.EN, page 15, notes 2 and 3; `joint/outside/data.py:20-40`; VIRTUALJOINT, prediction table.
- Type: maker's specification, estimate. Confidence: medium. The brake's real temperature is unknown.
- Affects: the box check (E) in ours.md, topics/STOPBOARD.md.

**7. A number does not reveal delay.**
- Value: a sudden steady delay under 20 − 2 = 18 ms passes, 45 mm at 6.25 rad/s. A longer one ends the permission. A slowly growing one can pass 18 ms unseen.
- Source: [OPC 10000-15, table 2](https://reference.opcfoundation.org/specs/OPC-10000-15/5): only the time limit covers delay. AUTOSAR lists the counter too (table 6.4), but its receiver must run on its own clock (6.3.5).
- Type: specification, hand sum. Confidence: high for the principle.
- Affects: topics/WATCHMORE.md. Open for legs.

**8. Orders alone show steps, hardly drift.**
- Value: without a limit on false alarms, the smallest step found in the orders is 0.29 mm at the tip, and no ramp at any size tried. In the *reported position* a ramp is found from 1.30 mm.
- With such a limit, nothing in the reported position was found reliably. Neither size is a usable alarm threshold.
- Limit: the orders came from a human hand, not a planner.
- Source: [arXiv 2609.33951](https://arxiv.org/pdf/2609.33951), tables II and III.
- Type: recordings with errors added by computer. Confidence: medium, one preprint.
- Affects: topics/VIRTUALJOINT.md.

**9. Industry limits orders and checks that a stop is still possible.**
- Value: Universal Robots lists stopping time and distance as safety functions. Franka's FR3 allows 10 rad/s²; our fastest move needs 64.
- Source: [UR table](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-usr-man/complianceG5/safetyFunctionsAndinterfaces/safety_functions_table1.htm); [Franka limits](https://frankarobotics.github.io/docs/robot_specifications.html).
- Type: maker's specification. Confidence: high that the limits exist.
- Affects: RECOMMENDATION.md.

**10. A published walking program breaks our order rules.**
- Value: it steps its targets, sends speed zero, and sleeps 20 ms *after* its calculation. Our permission ends in between.
- Source: [`deploy_real.py`](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/deploy_real.py), `run`.
- Type: code reading through a page converter. Confidence: medium.
- Affects: slow walking plans.

## Contradictions with our pages

| File, line | Says | Correction |
|---|---|---|
| topics/WATCHMORE.md:29 | No running number today | Our patched order has one, unchecked |
| topics/WATCHMORE.md:125 | Two old numbers in a row are an alarm | Add the wrap and restart rules |
| topics/WATCHMORE.md:217 | Longer gaps end the permission | True for gaps, silent on steady delay |
| topics/VIRTUALJOINT.md:22 | Drive lets go 20 ms after the last order | After the last one *received*, of any age |
| topics/VIRTUALJOINT.md:117 | Counter and limits could help | Counter: repeats only. Limits cap a drift, never find it |
| topics/PACKAGE.md:140 | 20 ms stopped healthy arms; maker's limit 50 ms | The permission is still 20 ms. At 50 ms, N is 25 and the hidden delay 48 ms |

## What remains unknown

- How often real computers send wrong orders. Our searches were thin.
- Whether 20 ms is right ([guesses](../guesses/REPORT.md), 8).

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question and why | Method | By hand | Changes our minds | Load, priority |
|---|---|---|---|---|
| **1. Do both rules survive wrap, restart, long stop and retreat?** | Four cases in `studies/patchreview/headers.cc`; feed 65,530 to 5 to the board rule | Bare rule locks out, `rules.c` alarms at the wrap, corrected rules pass | Any lock-out | light, 1 |
| **2. Does it work in the whole joint, and is dropping worse than obeying?** | Repeat one whole message, board rule and drive rule each on or off. **First stop both simulator doors counting by themselves** (`chip.py`, `command`; `build.py:65`) | Today: runs for ever. New: drive off at 20 ms | Drive stops today, or one repeat stops it | heavy, 1 |
| **3. How close to the limit may a healthy move end?** | Replay stored orders, limit 0 to 0.3 rad beyond the end, both reactions, 54 and 42 N·m | Quiet from 0.17 and 0.06 rad (54), 0.26 and 0.10 (42) | Quiet at 0 | light, 1 |
| **4. How late are real orders?** | MEASURE.md, test 1: also count orders over 10 ms late | 2 to 3 ms | Over 1 in 10,000 above 10 ms | hardware, 1 |

## Corrected after the citation audit

[Audit](../audit/orders.md): all eight replacement wordings were checked at the source and accepted. None was rejected.

- **1:** what `Arm` compares, and when it sets the time.
- **5:** a missing largest torque is 100 N·m in the code.
- **6:** hot brake 54 → 42 N·m; shortfalls 67 → 98 mm and 24 → 40 mm; cross-check 144 → 142 mm. The audit's open 6 mm gap is explained: 98 mm is at 4.41 rad/s, 104 mm at the worst point.
- **7:** AUTOSAR's apparent contradiction explained (from the audit and protocols.md, not reopened).
- **8:** both sizes hold only without a limit on false alarms.
- **SOURCES:** `registers.md` row, and two evidence labels.
- **Second look:** restart rule, separate stored number, brake gap and fallen changes added. Cards 1 and 2 are re-cut into one light and one heavy card. Two cards were dropped here because they stand in ours.md (card 1, quiet checks) and plausible.md (card B, drift that fades in).
- **Other pages here:** the same order-of-steps and label errors corrected in protocols.md, REVIEW.md, SECOND-1.md and SECOND-2.md.
- **From the first review, now also in the pages:** jerk limit in plausible.md; rows 1 and 13 in ours.md.
- **Confidential sources:** none found in this folder, so nothing was deleted. No home paths, private names, e-mails, signed links or long quotes found.

Withdrawn earlier, after the first review: "after a stall the drive obeys 0.1 s old orders"; "a wrong permission lets the drive run on for a minute"; "RECOMMENDATION 115 is a contradiction"; "a drift leaves 0.002 rad in the jump rule".
