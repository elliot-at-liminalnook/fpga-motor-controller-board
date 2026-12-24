# Order and reply format on CAN FD

**Proposal, not an owner decision.** 2026-12-23, corrected after [review](order-format-REVIEW.md). Reading and hand sums only. Nothing here was run, built or measured. Joint numbers are our simulation or estimates.

## Purpose

This page fixes what the robot computer, the drive and the stop board say to each other on the bus, and what each does with an old, repeated, missing or partial order. An order may move the joint only if it is new, complete and still permitted. A bus message may ask for a stop, but no stop may depend on the bus.

**It does not catch a smooth, wrong plan.** Such a plan has perfect numbers. Only a range limit would bound it, and that limit is still an open question.

**Four things to do first**

1. Sort frames into four kinds before judging any of them. Without this no joint can start.
2. Put the number rule in the drive **and** the board, with the restart rule (R3 to R7, R10).
3. Make the drive refuse an incomplete order (R2). Today one that lost its angle means "go to 0".
4. Test the rules on a computer with cards 1 and 4, before any emulator run.

## Words

- **Order:** a frame from the computer that may move one drive, normally every 2 ms.
- **Number:** a 16-bit counter in the order. The planner raises it by one for each 2 ms step of its plan.
- **Permission:** the time in the order after which the drive lets go by itself.
- **Old:** not newer than the last accepted order. A repeat is old too.
- **Lock:** our rule that a restarted drive refuses motion until it gets a stop.
- **Let go:** no motor torque. A loaded arm falls until the brake grips.
- **Health wire:** pulses from a healthy drive. When they end, the board closes the brake.
- **Register:** a numbered value in the drive that a frame can write or read.

Code paths are under `independent/commercial/`. "orders 1" means change 1 in [orders/SECOND](../orders/SECOND.md). "patches 1" means change 1 in [patches/SECOND](../patches/SECOND.md).

**Status marks:** **[kept]** survived the three-vote review. **[follow-up]** comes from a reviewed follow-up page. **[new]** is a choice or code reading made here. The review of this page has read these once; nobody has voted on them.

## Four kinds of frame [new]

**Drive and board sort each frame by what it writes. Only a motion order is judged.**

| Kind | What it writes | Number needed | Answered | Board's count |
|---|---|---|---|---|
| **Stop** | Mode 0, nothing else | no | always | not counted; clears the stored number |
| **Question** | nothing | no | always | not counted |
| **Setting** | The text channel, or only the angle setting 0x130 | no | always | not counted while the brake is closed; +2 while it is opening or open |
| **Motion order** | anything else, and any frame that cannot be read to its end | yes | only if accepted | judged by R10 and R11 |

- "Anything else" is on purpose. A frame that holds a number but lost its mode is then a broken order, not a question.
- The text channel is the maker's way to send typed commands inside CAN frames. Our program uses it to compare settings (`openstack/path/conf.py`, `Text.say`).
- The board's reader refuses every text frame today (`studies/boardfirmware/fw/stopboard.c`, `regs`). It must learn to recognize their first byte, 0x40 or 0x42 (`vendor/mjlib/mjlib/multiplex/format.h`).
- **Hole:** the text channel can also order motion (`vendor/moteus/fw/board_debug.cc:695`). Such a command does not pass R2. It still needs a live permission. In "run" nobody may use this channel.

## The frames

### Motion order, computer to drive

| Bytes | Content | Register | Value |
|---:|---|---|---|
| 7 | Number (upper 16 bits), permission in ms (lower 16) | 0x180 | next number, 20 |
| 3 | Mode | 0x000 | 10, "position" |
| 14 | Angle, speed, extra torque | 0x020 to 0x022 | finite floats, motor side |
| 6 | Maker's time limit | 0x027 | 0.05 s |
| 9 | Questions as today | 0x001 to 0x004, 0x00d, 0x000, 0x00f | – |
| 3 | Question: control step count | 0x1e0 | – |
| 3 | Question: link state **[new]** | 0x183, does not exist yet | – |
| 3 | Padding | – | 0x50 |
| **48** | | | |

- By hand: 1 + 1 + 12 = 14 bytes for the three floats. 7 + 3 + 14 + 6 + 9 = 39. With two questions of 3 bytes: 45. CAN FD has no 45-byte frame, so it travels as 48.
- The permission stands first, so an old number is known before anything else is read.
- Questions stand last. After a refused question the maker's library skips the rest of the frame (`vendor/mjlib/mjlib/multiplex/micro_server.cc:351-356`).
- 0x180 must be sent as a 32-bit whole number. As a float it can change its value ([drive-firmware-changes](drive-firmware-changes.md), R6).
- Left out for this joint: both gain scales and the largest torque **[kept, orders 5]**.

### Answer, drive to computer. The board listens

| Bytes | Content | Who needs it |
|---:|---|---|
| 19 | Angle, speed, torque, q current | both |
| 6 | Supply voltage | computer, voltage rule |
| 3 + 3 | Mode, fault | both |
| 7 | Control step count, 32 bits | both: the same count twice means a stuck control loop |
| 7 | Link state **[new]** | computer |
| **45, sent as 48** | | |

**Link state, proposed:** bits 31 to 16 the last accepted number; bits 15 to 0 a count of refused orders. The count is for the log only: a refused order also shows as a missing answer.

The lock and the reset causes are **not** in it. They have their own register, 0x1e1, in [drive-firmware-changes](drive-firmware-changes.md), R3. The computer reads that once in each start.

### Bus time, by hand

Formula from `studies/fleet/frames.py`, most stuffing (extra bits that CAN inserts), 1 and 5 Mbit/s:

| Frame | Time |
|---|---:|
| 32 bytes | 56 + 360 / 5 = 128 µs |
| 48 bytes | 56 + 520 / 5 = 160 µs |
| 64 bytes | 56 + 680 / 5 = 192 µs |

- Today: 64 + 32 bytes = 320 µs for each joint and cycle. Proposed: 48 + 48 = 320 µs. **No change.**
- Four joints: 1,280 of 2,000 µs, or 64 %, before adapter and drive delays.
- USB adapter, four joints: 155 + 4 × 240 + 4 × 160 = 1,755 µs, or 88 %. That breaks our "keep 20 % free" rule. Three joints need 1,355 µs, 68 %.
- The 155 µs (computer and adapter) and the 80 µs of rest after each order come from [can-latency-COMPARE](../blind/can-latency-COMPARE.md). The 80 µs is **fitted** to a published benchmark, not measured.
- The sum assumes that nothing overlaps, which is pessimistic. It leaves out the board's own messages, which is optimistic.

### Computer and board

These stay 8 bytes: a word and its inverse (`stopboard.c`, `hear`).

| Message | Word today | Change |
|---|---|---|
| Start | 0x5354a11f | none. It works only after a person has pressed the button |
| Open brake, plus one bit a joint | 0x4f50e200 | start count in bits 15 to 8 **[new, optional]** |
| Stop | 0x504c3300 | none. It carries no count and is always obeyed |
| Question | 0x51 and a changing 24-bit number | none |
| Answer | proof of that number, then stages | start count in the free bits 31 to 24 **[new, optional]** |

**Start count:** the board adds one each time it lets the drives wake. See R14.

## Requirements

### Making an order

**R1. The planner writes the number, together with the angle. If it has nothing new, no motion order is sent.** [corrected]
- Value: +1 for each 2 ms of plan. In an empty slot the computer sends nothing, or a question only. It never repeats an order.
- Reason 1: a number made by the sending loop hides a hung planner. That stayed unnoticed in 13 of 16 simulated runs, and the arm ended up to 399 mm from where it should be.
- Reason 2: a repeat counts as a fault (R10). Repeating through a short planner delay would close the brake after 4 ms.
- Such delays are normal. A published test of ordinary Linux programs found up to 9.4 ms at 250 Hz, under heavy load without real-time priority ([permission-time](../followup/permission-time.md), finding 1).
- With silence instead, up to 18 ms of delay is harmless, and the 20 ms permission alone decides.
- Source: [WATCHMORE](../../topics/WATCHMORE.md), last row of its score table; orders 7 **[kept]**. The "send nothing" part is **[new]**.
- Check: **a test of the computer program.** Drive and board cannot see who made a number. Stop the planner, keep the sender alive: no motion order may leave, and the drive lets go 20 ms after the last one.

### What the drive does

**R2. Only a complete motion order counts, and only at its end. [new]**
- Needed: 0x180; 0x000 = 10; 0x020, 0x021 and 0x022 finite; 0x027 finite, above 0 and at most 0.1 s. The maker's own default is 0.1 s.
- Any other written field refuses the order, for this joint. Examples: 0x023 = 0 takes away the stiffness, 0x02a sets a fixed voltage. Today both would pass drive and board unseen.
- Refused means: no motion, no new permission, no answer. This holds for motion orders only. Stops, questions and settings are always answered.
- Reason, from the code: after a damaged part the maker's program stops reading, but still uses what it has read. A missing angle then means 0.0, not "stay here".
- **Where to build it:** our `Arm` renews the permission while the frame is still being read. So number and permission must be stored first and used only in `CompleteFrame`.
- **Not everything can wait for the end.** The angle settings 0x130 to 0x133 act as soon as they are read. The drive must refuse them on the spot while it is following orders.
- The bus has its own checksum, so a cut order needs a fault in *our sender*, not on the wire.
- Source: `micro_server.cc`, `ProcessSubframes`; `vendor/moteus/fw/moteus_controller.cc:617-635`, `:818-835`; `vendor/moteus/docs/protocol/registers.md`, 0x020, 0x023, 0x027, 0x02a; `vendor/moteus/fw/bldc_servo_control.h`, `PrepareCommand`; `joint/image/combined/joint.patch:746`, `:1250`.
- Check: cut one good order after every byte. No cut before the end of the time limit may move the drive or renew the permission. Then add one forbidden field at a time.

**R3. Only a newer number renews the permission.**
- Value: `(new − last) mod 65536` is 1 to 10. Tolerance: none. Ten steps of 2 ms are the whole permission.
- Reason: today any number renews it, so one old order repeated keeps the drive on for ever.
- Source: orders 1 **[kept, 3 of 3]**.
- Check: card 1.

**R4. An old order is dropped whole.**
- Value: nothing in it is used, and no answer is sent.
- Reason: refusing only the permission would still obey the old angle.
- Source: `moteus_controller.cc:617-635`, the maker's `discard_all_`; orders 1 **[kept]**.
- **Order of work:** build R3 and R10 first. Make R4 switchable, and let card 3 decide it before any loaded joint. The three-vote review kept the rule but left open whether it helps when the board is healthy.
- Check: card 1, one repeat. The order in force stays, and one answer is missing.

**R5. Restart rule, with a check of the first angle.** [corrected]
- Value: a stop, or any drive start, clears the stored number. The next complete order sets it, whatever the number is.
- **That first order must also lie near the measured angle:** at most 50 mrad at the joint, 0.12 motor turn, 20 mm at the hand **[new, our choice]**. A first order farther away is refused and sets nothing.
- Drive and board must both check this, against the angle that the drive reports. If only one did, their stored numbers would differ.
- Reason: without the restart rule a restarted joint can stay locked out. Without the angle check, one old order could move the drive to an old place.
- **What stays open:** after a pause the arm still stands near the old orders. An old order can then pass the check and set an old number. The good orders look too far ahead and are refused. The result is a failed start with the brake still closed, and the next stop clears it.
- The check does not find a drive whose own angle is wrong. That is the job of [start-sequence](start-sequence.md), 8 and 9.
- Keep "last accepted" apart from "number at the contact trip". Otherwise good orders look old during a contact retreat.
- Source: orders 1 **[kept, corrected]**; start-sequence, 16, asks the same of the computer.
- Check: card 1, restart and retreat, with one old order placed after the stop.

**R6. The permission is 20 ms.**
- Value: 20 ms. The drive ends it within one control step, 0.05 ms at 20 kHz.
- The drive limits any larger value to 20 ms **[new]**. Today 65,535 ms is accepted.
- Reason: 50 ms adds 30 ms of blind motion, or 56 mm at the hand at 4.69 rad/s.
- Change it only on the evidence listed in [permission-time](../followup/permission-time.md) **[follow-up]**.
- Check: silence the computer. Current ends 20 ms after the last new order.

**R7. After the permission ends, the drive needs a stop before it moves again.** [corrected]
- Value: fault 67, health wire silent, no motion until mode 0. After mode 0 the restart rule R5 applies.
- **The start button belongs to the board, not to the drive.** A drive cannot see it. A healthy board has closed the brake and holds the drive in reset until a person presses start.
- With a dead board, a stop and one order give torque again. The brake must then be held closed by the health wire's own path.
- Source: `studies/patchreview/patches/0102-permission-latch.patch`, whose text says "off until the host sends a stop".
- Check: end the permission, then send good orders. No current. Then a stop and a good order: current.

**R8. The drive is locked after every start, whatever the cause.**
- Reason: a plain reset by the stop board leaves today's lock open.
- Source: patches 1 **[kept, 3–0]**.
- Check: patches 5 first, because the emulator does not copy the reset causes correctly. Then reset and stream orders. No gate may switch.

**R9. Never use an order that ignores silence.**
- Value: no current, zero-velocity, PWM or voltage mode, and no position order without a time limit.
- Source: patches 6 **[kept]**. R2 enforces it in the drive, now that the time limit is on its list **[new]**.
- A *missing* time limit is harmless by itself, because the drive then uses its own 0.1 s. "Not a number" means no limit at all.
- Check: send each mode with a good number, then a time limit of "not a number". No motion.

### What the board does

**R10. The board makes the same comparison and counts.**
- Value: old +2, good −1, never below 0, stop at 4. Reaction: close the brake while the drive holds.
- The number is cleared by a stop frame and on entering "ready". The count is cleared only on entering "ready" **[new]**.
- Reason: one repeat is normal on CAN and must not stop a robot. Two in a row must. Two senders in turn are caught at the third old order.
- **Two old orders in a row stop the joint, however rare old orders are.** At 500 orders a second and a random share p, that takes about 1 / (p² × 500) seconds:

| Share of old orders | One joint | 24 joints |
|---:|---:|---:|
| 1 in 1,000 | 2,000 s, 33 min | 83 s |
| 1 in 10,000 | 200,000 s, 56 h | 2.3 h |
| 1 in 1,000,000 | far over a year | 23,000 h |

- **Allowed share [new]:** for one false stop in 100 h on 24 joints, p may be at most 1 / √(500 × 24 × 360,000) = 1.5 in 100,000. The 100 h is our choice. Count p in the bus test.
- A published estimate for older CAN gives 1 in 1,000,000 on a good cable and 1 in 10,000 on a very bad one ([protocols](../orders/protocols.md), F6: 28.7 and 2,840 repeats in about 29.5 million frames an hour). Repeats that come in bursts are worse than this sum.
- Source: orders 2 **[kept, corrected]**. The board does not read 0x180 today, so this is new code.
- Check: card 1, same cases.

**R11. A motion order the board cannot accept adds +2 to the same count.** [corrected]
- **The test is the list in R2, the same list for both programs.** In addition the permission must be 20 ms.
- Stops, questions and settings are not motion orders. See the table of kinds.
- Reason 1: today such an order counts as "computer alive", and up to 1.5 rad/s passes, 0.6 m/s at the hand.
- Reason 2: today the board does not look at the extra torque. With two lists, the board would call an order good that the drive refuses. Then nobody would hold the arm for 24 to 32 ms instead of 8 to 16 ms.
- Source: orders 3 **[kept]**; `stopboard.c`, `hear`. The review left the means open: a field list (2 votes) or +2 (1 vote). Using the list as the test and +2 as the reaction joins them **[new]**.
- Price: this joint can then be driven by angle only. Our library's torque and speed control would stop it.
- Check: card 4, then replay healthy recordings (count stays 0), then one order of each bad kind.

**R12. Moved to "Open questions".** The range limit has no agreed reaction, so nobody could test it. The number stays free.

**R13. Lateness is a warning, never a stop.**
- Value: lag = board time − number × 2 ms, compared with the smallest lag seen. Warn above 10 ms, two in a row.
- **Let the smallest lag rise by 0.2 ms a second (200 ppm).** The two clocks drift. At an assumed 100 ppm the drift alone reaches 10 ms after 100 s, and the warning would then stay on.
- Limit: a delay that grows more slowly than that stays hidden.
- R1 makes this rule true. A planner that is late sends nothing, so lateness no longer looks like a repeat.
- Source: orders 6 **[kept]**; method and drift from [protocols](../orders/protocols.md).
- Check: count orders over 10 ms late in [MEASURE](../../MEASURE.md), test 1. Replay 10 minutes of healthy orders with 100 ppm of drift in each direction: no warning.

**R14. "Open brake" carries the current start count. [new, optional]**
- Value: equal to the board's count. Otherwise ignore the message and count it.
- Reason: an old "open" that arrives in "ready", once the watcher is warm, could open a brake before the computer has finished its checks.
- Confidence that this can really happen: low. A person must have pressed start as well. So it is not in the first build.
- "Start" needs no count, for the same reason.
- The review proposed a simpler rule: ignore "open" until the board has answered a question in "ready". It does not close this hole. The computer asks questions early in "ready", and an old "open" can arrive after that.
- Source: `stopboard.c`, `hear`; `studies/boardfirmware/fw/decide.h`, `S_READY`; protocols, F10.
- Check: repeat an old "open" in "ready", the only stage where the program looks at it. No brake may open.

### What the computer does

**R15. The start order stands in [start-sequence](start-sequence.md), and only there.** [corrected]
- That page adds a stage, PROVE, in which the stop wire stays open while settings and angle are checked. An earlier version of this page left PROVE out.
- Without PROVE the start can loop. The board notes the drive's turn count at its first answer in "ready". If the angle is set after that and shifts by one motor turn, the board sees 2π / 15 = 0.42 rad of mismatch and resets the drive.
- **What this page adds for the frames:**
  - Empty the send queue before the stop. The drive's answer "mode 0" with a moving step count shows that older frames *in the same queue* are gone. It proves nothing about a second path.
  - Every test order in the start needs a number and finite values, like any motion order. "Hold where you are" must be sent as the measured angle, not as "not a number".
  - Never use a serial link that repeats frames. The maker's library does so after 0.2 s, up to 3 times.
- Source: patches 1 and "two traps" **[kept]**; `stopboard.c`, `turns` and `n_cross`; protocols, F14.
- Check: restart 100 times with frames left in the queue. No motion before the start sequence allows it.

**R16. The computer reads every answer and never restarts by itself.**
- Stop the limb if: mode is not 10, a fault shows, the step count stands still or falls, or the last accepted number is more than 10 behind.
- The step count goes round after 2³² / 20,000 = 214,748 s, or 60 h. That is not a restart.
- Source: [IMAGE](../../topics/IMAGE.md), step count; limits **[new]**.
- Check: one test for each cause.

## Three different "stops"

| Name | Message | What happens | When allowed |
|---|---|---|---|
| **Pause** | "Stop" to the board, **while new orders go on** | Brake closes, drive holds. After 45 ms the stop wire opens | Always |
| **Let go** | Mode 0 to the drive | Torque ends at once. A loaded arm falls until the brake grips | At start, or once the brake is shown to carry the load |
| **Hard stop** | None. Wires only | See [robot-stop-logic](robot-stop-logic.md) | Always |

- **During a pause, keep sending new motion orders for at least 45 ms.** If the computer falls silent with its "stop", the drive lets go at 20 ms and the brake grips at 24 to 32 ms. By hand, 12 ms from rest: 0.0041 + 0.68² / (2 × 80.3) = 0.0070 rad, about **3 mm**. In motion it is more.
- **Repeat "stop" until the stages say "braked", "limp" or "reset".** "Braked" lasts only 45 ms, so a slow program can miss it.
- **Mode 0 on a moving robot is not a safe stop.** By hand, from rest: 32.1 ms of fall gives 0.029 rad, and braking at 42 N·m gives 0.020 rad. Together about **20 mm** at the hand, more in motion.
- **Mode 0 needs no number.** A stop must never be refused.
- The pause must become the careful handover: lower the torque slowly and watch the angle. It is not built. Source: stopboards 2 in [SECOND](../stopboards/SECOND.md).
- The board's "stop" acts on all its joints, up to four.

## States

| Drive state | Motion order accepted? | Leaves when |
|---|---|---|
| **Locked**, after any start | No. It gives fault 63 | Mode 0: Cleared |
| **Cleared**, no number stored | First complete order near the measured angle, any number | That order: Following |
| **Following** | Complete, 1 to 10 ahead | Mode 0: Cleared. 20 ms without a new order: Ended |
| **Ended**, fault 67 | No | Mode 0: Cleared |

Stops, questions and settings are answered in every state. In "following" the drive refuses angle settings.

The board keeps its own stages (`stopboard.h`): off, ready, opening, run, braked, limp, reset. [start-sequence](start-sequence.md) adds PROVE before "ready". This page adds only the count, the stored number and, if wanted, the start count. Leaving "braked", "limp" or "reset" for work needs a person at the start button.

## Timing

Time 0 is the last good order. The brake grips 24 to 32 ms after its order (our simulation).

| Event | One order repeated for ever | Computer or planner silent |
|---|---:|---:|
| Board count reaches 2 | 2 ms | – |
| Board count reaches 4, brake ordered | 4 ms | – |
| Drive lets go | 20 ms | 20 ms |
| Health wire counts as silent, brake ordered | – | 20.2 ms |
| Board resets the drive | about 23 to 24 ms | about 23 to 24 ms |
| Brake grips | **28 to 36 ms** | **44 to 52 ms** |
| Nobody holds the arm for | 8 to 16 ms | 24 to 32 ms |

- **The price of R1:** a hung planner now follows the right column, not the left one. In exchange, a short delay no longer stops the arm.
- Repeated order, from rest, 16 ms: 0.0072 + 0.90² / (2 × 80.3) = 0.012 rad, about **5 mm**. In motion it is more.
- Silent computer, our simulation: 14 / 62 mm (middle / worst) beyond a healthy stop at random moments, 82 / 99 mm at top speed.
- The health limit used here is 0.23 ms. [stopboards](../stopboards/SECOND.md) wants about 0.5 ms, which adds 0.3 ms.

## What goes wrong, who notices, what happens

| What fails | Drive | Board | Result |
|---|---|---|---|
| One order repeated once | Drops it | Count 2, then back to 0 | Nothing. One answer missing |
| Same order for ever | Lets go at 20 ms | Brake at 4 ms | Joint stopped, person needed |
| Planner late by up to 18 ms | Goes on at the last speed | Warning above 10 ms, if two in a row | Goes on |
| Up to 9 orders lost in a row | Goes on at the last speed | Nothing | Goes on. The 10th order arrives at 20 ms, on the edge |
| Computer or planner silent | Lets go at 20 ms | Brake at 20.2 ms | As in the timing table |
| Planner hangs, sender counts on | Nothing | Nothing unless the joint leaves its order | **Not caught.** R1 must prevent it |
| Every order late by a steady 17 ms | Nothing | Nothing if it was so from the start, else a warning | Arm late on its path, up to 45 mm |
| Order cut short, a field missing or a forbidden field | Drops it | +2 | Two in a row stop the joint |
| One old order just after a stop, far from the measured angle | Refuses it | Refuses it, +2 | Start goes on |
| The same, near the measured angle | Takes its number | The same | **Good orders refused. Start fails, brake closed** |
| Two senders, second one without a stop | Drops one of them | Stops at the third old order | Joint stopped |
| Two senders, second one starts with mode 0 | **Obeys the stop, then may take the second sender's number** | Pulses end: brake, then reset | By reading, the joint stops. Not run, see card 2 |
| Number goes round after 131 s | Accepts | Accepts | Nothing |
| Computer restarts with another number | Refuses until a stop | Counts, brakes | New start by a person |
| Drive restarts by itself | Locked | Pulses end: brake | Joint stopped |
| Board dead | R3 to R7 still act | – | The health wire's own path must close the brake |
| Permission rule not switched on | Runs without it. If the sender falls silent, the maker's 0.05 s limit still ends the order | Still counts | Settings compared at start, fault reported (patches 3 and 7) |
| Smooth wrong plan | Nothing | Nothing until the range limit is decided | **Not found** |

## What it costs

- **Parts:** none.
- **Bus:** none for each joint, by the sum above.
- **Code:** drive: R2 to R7 and one register. Board: the four kinds, R10, R11, R13. Computer: R1, R15, R16. Our test sender `studies/image/image.rs:56` goes round at 16,384, which both rules refuse, so it must change too.
- **Hours:** not estimated. We have no record of past work to base a figure on.
- **Failure modes added:**
  - A fault in the number rule can stop a healthy arm. This is the main risk.
  - The drive now lets go where it used to hold an old angle. With a healthy board this may be *worse* for a plain repeat. Card 3 decides.
  - One wrong sender stops every joint it feeds.
  - The maker's own tools cannot move a drive that has these rules on.
  - Two programs must hold the same field list. If they drift apart, the brake comes later.

## Deliberately left out

- **An echo of the drive's clock in the order.** It would measure delay. First count how late real orders are.
- **Our own checksum.** The bus has one. Ours would only catch damage inside the computer or adapter.
- **A certified safety protocol.** The ideas are free, the certificate is not. This page claims no safety level.
- **A longer or split permission.** With today's board the reset comes about 3 ms into the gentle stop.
- **A general ban on gain scales.** Soft joints and legs may need them. R2 forbids them for this joint only.
- **Limits on ordered speed and extra torque.** [ours.md](../orders/ours.md) suggests 7.5 rad/s and 45 N·m. They were not voted on.
- **A "stop all drives" broadcast.** It would drop every loaded joint at once.

## Open questions

| Question | Cheapest test |
|---|---|
| Does every kind of frame get the right treatment through a whole start? | Card 4 |
| Do the drive rules survive wrap, restart, long stop, retreat and a cut frame? | Card 1 |
| Can a second program take over a running drive with a stop? | Card 2 |
| Is dropping an old order better than obeying it, when the board is healthy? | Card 3 |
| How often does our own planner miss its slot? | Card 5 |
| **Range limit (was R12):** what happens at the edge? Brake while the drive holds, or let the drive brake by itself? | Replay stored orders with both, at 42 N·m |
| Should a stop also name the next number, to close the gap left in R5? | Add the case to card 1. Not studied |
| How late are real orders? | MEASURE, test 1, plus a count over 10 ms |
| Must this board ever allow torque control? | A decision, not a test |
| Do four joints fit on one USB adapter at 500 Hz with 48-byte frames? | Bare drives, no motors: count late answers |
| Is all this right for legs? | Not studied. A leg that lets go is a fall |

**What is known about the range limit.** The need for it was kept (orders 4). The working range of each joint is stored, and the stopping room lies *outside* it. For a move of 1 rad in 0.3 s and a hot brake at the maker's 42 N·m, that room is about 0.26 rad (104 mm) with the drive off. It is 0.10 rad (40 mm) if the drive follows until the grip. These are hand sums, friction left out. The [audit](../audit/orders.md) gets 98 mm for the first, starting from 4.41 rad/s.

## Experiment cards

**1. Do the number and field rules do what this page says?**
- Why: every later test rests on them.
- Method: add cases to `studies/patchreview/headers.cc`: wrap (65,530 to 5), restart at any number, a long stop, a retreat with a counting sender, one repeat, endless repeats, one old order after a stop (near and far). For R2, cut a good order after each byte and add each forbidden field; this also needs the maker's frame reader. Feed the same list to the board's count.
- By hand: only complete orders 1 to 10 ahead are accepted. The board counts 2, 1, 0 after one repeat, and 2, 4 for two.
- Changes our mind: a healthy sequence is refused, or a cut frame moves the drive.
- Load: light. Priority: 1.

**2. Does a second program that begins with a stop get the joint?**
- Why: R5 lets any stop clear the number. Our own library starts with a stop.
- Method: joint in run. A second sender sends mode 0, then orders from number 1.
- By hand: pulses end, because "stopped" and "starting up" send none (`joint/image/combined/joint.patch:1124-1132`). The brake is ordered after 0.23 ms. The motor needs over 12.8 ms to wake, so the board resets it first, after about 3 ms.
- Changes our mind: the brake opens again, or current flows after the stop.
- Load: heavy. Priority: 1.

**3. Does the drive rule move the arm further than today's drive?**
- Why: it decides R4, and shows the price of R3, when the board is healthy.
- Method: one order repeated, 16 machines, each at random moments **and** at top speed downwards. Board rule on or off. Drive: today's, R3 alone, R3 with R4. First stop both simulator doors counting by themselves.
- By hand: R3 ends the torque at 20 ms with or without R4. R4 decides whether the drive goes on at its last speed until then, or is pulled back to the old angle.
- What we have so far: about 60 mm beyond a planned stop for both rules at top speed (hand sum), and about 5 mm for the board rule alone at random moments (simulation). **These two are not comparable**, because the speeds differ.
- Changes our mind: less than 10 mm difference at the same speed. Then R4 costs nothing.
- Load: heavy. Priority: 1.

**4. Does every kind of frame get the right treatment?**
- Why: if stops and settings count as bad orders, no joint can start.
- Method: take real frames from our own library: stop, question, settings text, angle setting, motion order. Feed a whole start to both rule sets on a computer. Add stiffness 0, a fixed voltage and a time limit of "not a number".
- By hand: count 0 through the whole start. Without the four kinds, the count is 4 after two stop frames.
- Changes our mind: any frame of a healthy start that is counted or left without an answer.
- Load: light. Priority: 1, first.

**5. How often does our planner miss two slots in a row?**
- Why: it shows how much the "send nothing" part of R1 is worth, and whether 20 ms is enough.
- Method: bare computer, no drive. Log the time of each new plan step for an hour under normal load. Count gaps over 4 ms and over 18 ms.
- By hand: unknown. The published worst case above is 9.4 ms.
- Changes our mind: any gap over 18 ms. Then the planner or its priority must change before a loaded joint.
- Load: light on the computer, but it needs a quiet hour. Priority: 1.

## Confidence

- **High:** the old-order hole, the wrap, the lock-out without a restart rule, the need for four kinds of frame. The code was read more than once.
- **Medium:** the timing table. It adds up rules that were never run together.
- **Low:** everything marked **[new]**. The 50 mrad, the 100 h and the 0.1 s are our choices.

## Changed after review

The [review](order-format-REVIEW.md) was checked against the code. Most of it was right.

| Review point | What changed |
|---|---|
| 1. Start stuck | Four kinds of frame added; R2 and R11 now judge motion orders only; card 4 added |
| 2. Late planner stops the arm | R1: send nothing instead of a repeat; card 5 added |
| 3. "One in three" wrong | Sentence deleted; table of false stops and an allowed share in R10 |
| 4. Old order after a stop | R5: first order must be near the measured angle, in drive and board |
| 5. Start list without PROVE | Steps deleted; R15 points to start-sequence |
| 6, 7, 8. Field list | One list for both programs, with 0x027; other fields refused |
| 9. Permission renewed too early | R2: used only in `CompleteFrame` |
| 10. Clock drift | R13: 0.2 ms a second added |
| 11, 12. Pause | Orders go on for 45 ms; the wait ends on three stages |
| 13. R7 against the state table | The table wins: the drive needs a stop, the button is the board's |
| Bytes | Floats take 14, not 15. The order is 45 bytes, still sent as 48 |
| R12, range | Moved to open questions |
| Sources | 155 and 80 µs, and the 399 mm, now named |

**Where this page does not follow the review**

- **R5:** the angle check does not fully cure the lock-out. After a pause an old order can lie near the arm. The page now says so.
- **R14:** the simpler rule does not close the hole, so the start count stays, but as an option.
- **R4:** built after R3 and R10, as asked. But letting go at 20 ms comes from R3, not from R4, so card 3 now tests them apart.

**Found while correcting**

- Angle settings act before the end of a frame, so R2 needs a refusal on the spot.
- The text channel can order motion without passing R2, and by default without a time limit (`board_debug.cc:712-714`).
- The lock and the reset causes had two proposed registers on two pages. This page now uses 0x1e1 from drive-firmware-changes.
