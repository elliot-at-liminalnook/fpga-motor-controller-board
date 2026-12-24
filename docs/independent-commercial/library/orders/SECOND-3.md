# Independent review 3 of "orders": what happens if we do it

Written 2026-12-23. Lens: consequence. I assumed each finding is true, then asked what the change fixes, what it breaks, and whether something cheaper does the same. Reading and hand sums only. Joint numbers are our simulation or estimates. I did not read the other two reviews. Code paths are under `independent/commercial/`.

## Result

**Build two things: a drive that ignores old orders, and a board that treats an order it cannot read as an alarm.** The drive rule as written in the report would lock out our own restarts and bring back a repaired fault, so it needs three additions. The range check becomes simpler than proposed. The new order format is not needed now.

| Finding | Change | Verdict | My evidence, short |
|---|---|---|---|
| 1, 2 | Drive: only a number 1 to N newer renews; the rest of an old message is dropped | **Uphold with correction** | Without a fresh start after a stop, a restarted computer or drive is locked out. During a retreat the stored number stands still, so valid orders fall out of the window |
| 3 | Board: compare inside 16 bits, count +2 / −1, stop at 4 | **Uphold with correction** | Same fresh start needed. One of our own test senders wraps at 16,384, not 65,536 |
| 4 | An order without an angle must not pass | **Uphold, by a cheaper route** | Our own robot library sends such orders on purpose, for torque and speed control |
| 5 | Drop both gain scales and the largest torque; fixed list of fields | **Not upheld** | Our library, bench kit and second drive use those fields. The space is only needed for additions that are not decided |
| 6 | Choose the reaction first, then a range limit with stopping room | **Uphold with correction** | Compare the *ordered* angle with a fixed range. Then healthy moves are never refused, and the room goes outside the range |
| 7 | Lateness: warn only | **Not upheld as a change** | There is nothing to build yet. The one-hour delay test already exists as test 1 in MEASURE.md |
| 8, 9 | None proposed | **Not upheld** | They support finding 6 and change nothing by themselves |
| 10 | A 500 Hz smoother in front of a walking program | **Not upheld now** | No such program is chosen. The smoother also hides a hung program |

## 1 and 2: the drive ignores old orders

**It fixes a real gap, and the project does not handle it elsewhere.** WATCHMORE's number rule lives in the board only, and is in no firmware yet. The drive rule still works if the board is dead or not fitted.

**What the report leaves out:**

1. **A fresh start.** The report says stop messages always pass. It does not say that the next order then sets the number anew (`ours.md` does).
   - Our stop board resets drives. After a reset the stored number is 0. If the computer is at 40,000, every order is refused, for ever.
   - The same happens when the computer restarts, and after every gap over 20 ms.
   - *Repair:* a stop order clears the stored number, and the next number is accepted whatever it is. Our watchdog patch already hooks the stop order (`joint/image/combined/joint.patch:65`). The bench kit already begins every part with stop orders (`studies/benchday/kit.py:47`).
   - *Price:* one old order left in a queue can then start the drive, for 20 ms at most.
2. **Two stored numbers instead of one.** During a contact retreat `Arm` does not update the stored number (`studies/patchreview/patches/0102-permission-latch.patch`).
   - By hand, with 2 ms orders and N = 10: the numbers leave the window after 20 ms, and the permission ends 20 ms later. A 50 ms retreat ends after about 40 ms. In the patch's own test, with 1 ms orders, after about 30 ms.
   - That is fault 11 of [PATCHREVIEW](../../topics/PATCHREVIEW.md) again.
   - *Repair:* one number for "last order accepted", another for "number at the trip".
3. **N needs no setting.** Use the permission time in ms, which stands in the same register. Orders at least 1 ms apart can never be refused wrongly. A too large N does no harm, because the permission has ended by then.

**A cost the report understates.** It says the board should act first. That is not enough.
- The board acts after two old orders, about 4 ms. The brake grips 24 to 32 ms later, so at 28 to 36 ms. The drive lets go at 20 ms. The arm is loose for 8 to 16 ms.
- From standstill: 56 × 0.016² / 2 = 0.007 rad, then 0.90² / 238 = 0.003 rad. Together about 4 mm at the hand.
- Lowering at 4.41 rad/s: 0.007 + (5.31² − 4.41²) / 238 = 0.044 rad, about 18 mm more than with a drive that holds.
- I still uphold it. A repeated order then ends like a silent computer, a case the design already accepts.

**The number must come from the planner.** If the sending loop counts by itself, neither rule sees a hung plan. WATCHMORE says so, the report's change list does not.

**Test first:** `studies/patchreview/headers.cc` already runs `Arm` on a computer. Add four cases: wrap, restart after a stop, retreat with a counting sender, one repeated order. Its present cases renew with the *same* number and will change their result. This is lighter than card 1 and should come before it.

## 3: the board's count

- The wrap is real: `studies/watchmore/rules.c:25-26` calls every smaller number old.
- The board's program does not read the permission register at all. `regs` in `studies/boardfirmware/fw/stopboard.c` keeps only registers below 48 and the step count. So this is new code, not a changed line.
- The board needs the same fresh start as the drive. It already clears a joint's memory on entering "ready".
- **A trap in our own tools:** `studies/image/image.rs:56` counts from 1 to 16,384 and starts again. (1 − 16,384) mod 65,536 = 49,153, which both new rules refuse. Correct that sender in the same change.

## 4: an order the board cannot judge

**The case is ordinary, not exotic.** `openstack/interface/drive.py`, `_encode`, sends "not a number" as the angle in torque mode and in speed mode. The board skips such orders and still counts the computer as alive (`stopboard.c`, `hear`).

**Cheaper change:** let an order that is neither a stop nor a readable angle and speed add +2 to the counter of finding 3. No list of fields, no new message.
- Reaction: brake while the drive holds. At the 1.5 rad/s that passes today: 1.5 × 0.0319 + 1.5² / 238 = 0.057 rad, 23 mm. With the drive off, downwards, it is 0.122 rad, 49 mm.
- **New limit it brings:** a joint watched by this board may then be driven by angle only. Torque mode needs its own rule first. Say so in BOARDFIRMWARE.md.

## 5: the order format

**The defect in the proposed list is real, but dropping the fields is the wrong repair.**
- `openstack/interface/bot.py` offers stiffness and damping for each order. `drive.py` sends a torque limit with every order. The bench kit's own stop uses gain 0, damping 1 and 1.5 N·m (`studies/benchday/player.py`).
- Dropping the largest torque removes a limit that the sender sets today.
- The 67 bytes contain echo, its question and a checksum. The report itself leaves lateness open. Without those three, today's 52 bytes fit.
- *Cheaper, if wanted later:* the board checks the values of the fields, for example both scales 1 on a joint driven by angle only.
- *One honest gain:* 40 bytes travel in a 48 byte frame, 52 in a 64 byte frame. That saves 16 × 8 / 5 Mbit/s = 26 µs an order. It is a bus question, not a safety one.

## 6: the range

**The finding rightly stops the predicted-distance check. A simpler check avoids the conflict.** Compare the ordered angle with a fixed range. A healthy plan never orders an angle outside it, so no healthy plan is refused, however fast.

The stopping room then lies outside the range, as free space before an obstacle:

| Wrong order leaves the range at | Drive follows until the grip | Drive off at once, downwards |
|---|---:|---:|
| 1 rad/s, the fastest drift we simulated | 0.036 rad, 14 mm | 0.093 rad, 37 mm |
| 6.25 rad/s, top healthy speed | 0.36 rad, 145 mm | not worked out |

- Same brake as the report: 54 N·m, 32 ms, friction left out.
- So the reaction is: brake while the drive holds.
- **Partly there already:** `openstack/interface/bot.py`, `command`, refuses targets outside the joint's limits and jumps above its speed limit. It runs on the same computer as the planner, so it does not replace the board.
- **A free second fence:** the maker's `servopos.position_min` and `position_max` hold the target at the limit and set its speed to zero (`vendor/moteus/fw/bldc_servo_position.h:800-852`). They are off in our joint. They count the drive's own turns, so leave at least one motor turn, 24° at the joint.
- It still does not find a drift inside the range.
- Card 3 of the report loses its priority: with this check its answer is zero by construction.

## 7: lateness

- "Warn only" is a decision not to build something. I agree with that decision.
- [MEASURE](../../MEASURE.md), test 1, already loads the computer for an hour and allows no pause over 20 ms. Add one line there: count orders later than 10 ms. Card 6 is then not a separate test.
- Leave the echo out until that count exists.

## 10: walking programs

- True for whoever copies such a program. It changes nothing in the first joint.
- If a smoother comes, it must stop raising the order number when the walking program gives nothing new. Else it creates the fault that WATCHMORE misses in 13 of 16 runs.

## Page corrections worth making

VIRTUALJOINT.md:22 ("after the last one *received*, however old") and WATCHMORE.md:29 and :125. The others are wording.

## What I did not check

- Nothing was run. The lock-out, the shortened retreat and the 16,384 trap are code reading and hand sums, confidence high for the logic.
- The outside sources of findings 7 to 10 were not opened again, because no verdict here depends on them.
