# Attack on the order format: keep the number rule, do not build the rest as written

Attack on [order-format.md](order-format.md). 2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Joint numbers are our simulation or estimates. Code paths are under `independent/commercial/`.

## Verdict

- **The core holds.** Only a newer, complete order may renew the permission, and an old one is dropped whole.
- **As worded, a joint cannot start.** The rules describe one kind of frame, but the start needs four kinds.
- **A short hiccup of the planner stops the arm**, although the page says lateness never does.
- **After a stop, one old order can lock out all good ones.**
- We found no sequence that keeps pushing for ever while drive rule and board are both healthy.

## Faults that must be repaired first

### 1. The start is stuck: frames that are not orders count as bad orders

**What happens, step by step**

1. The board enters "ready" and clears its count.
2. R15 step 2 sends mode 0. That frame has no number and no angle.
3. R2 says that a frame without number, mode 10 and three finite values gets **no answer**. So the wait for "mode 0" never ends.
4. R11 lists "a missing number" and "a frame it cannot read to the end" as +2. Two such frames reach 4.
5. R15 step 3 reads the settings. That uses the maker's text channel, not registers. The board's reader refuses every such frame.
6. The count is cleared only on entering "ready", so the brake cannot open in this start.

- The state table and "mode 0 needs no number" say the opposite of R2 and R11. A programmer must guess.
- The same holds for a frame with questions only, and for the frame that sets the angle (0x130).
- Source: R2, R11 and R15; `openstack/path/conf.py`, `Text.say`; `studies/boardfirmware/fw/stopboard.c`, `regs`, which returns 0 for any other frame type.
- Type: code reading for the frames, page reading for the rules. Confidence: high for the contradiction, medium for the stuck start, because the new rules do not exist as code.
- **Repair:** define four kinds of frame first. Judge only frames that write mode 10.

| Kind | Number needed | Answered | Board counts it |
|---|---|---|---|
| Motion order (writes mode 10) | yes | if accepted | yes |
| Stop (mode 0, nothing else written) | no | always | no, clears the number |
| Question only | no | always | no |
| Settings and angle | no | always | only in "run": +2 |

Any other mode stays forbidden (R9).

### 2. A planner that is 4 ms late stops the arm

- R1 lets the sender repeat an order when the planner has nothing new. R10 counts each repeat as +2 and stops at 4.
- So two missed steps, **4 ms**, close the brake. Then a person must press start.
- If the sender stays silent instead, the same delay is harmless up to 20 ms.
- R13 says "lateness is a warning, never a stop". R1 and R10 together break that.
- It is not a rare case. An ordinary Linux program was up to 9.4 ms late at 250 Hz, under heavy load and without real-time priority. Source: [permission-time](../followup/permission-time.md), its finding 1. Whether our planner does this is not measured.
- By hand: 9.4 ms late covers four sending slots. Four repeats give 8, twice the limit.
- Confidence: high. It follows from the page's own numbers.
- **Repair:** when the planner has nothing new, **send nothing, or a question only**. Then a repeat really means a fault, and the 20 ms permission alone decides about lateness.

### 3. "Only if more than one in three is old" is wrong

- The sum 2p − (1 − p) > 0 gives the average trend. The count stops at the first *peak* of 4.
- Two old orders in a row are enough at any p. For small p that happens about p² times per order.

| Share of old orders | Mean time to a false stop, one joint, 500 orders a second |
|---:|---:|
| 1 in 100 | 1 / (0.0001 × 500) = 20 s |
| 1 in 1,000 | 1 / (0.000001 × 500) = 2,000 s, 33 min |
| 1 in 10,000 | 200,000 s, 56 h |

- With 24 joints, divide by 24: 1 in 1,000 means one stop about every 83 s.
- This assumes independent events. Bursts make it worse.
- **The bus alone hardly causes this.** [protocols](../orders/protocols.md), line 93, quotes a published estimate: at worst 2,840 repeats an hour at 1 Mbit/s, 90 % load and 110-bit frames. By hand that is 2,840 / 29.5 million, about 1 in 10,000.
- **A planner that repeats orders (fault 2) may be far worse.** We found no count of it.
- Type: estimate. Confidence: high for the sum.
- **Repair:** delete the sentence. State an allowed share instead, and count it in the bus test.

### 4. After a stop, one old order locks out the good ones

1. The computer sends mode 0. Drive and board clear the number.
2. An old order, number 1000, arrives from a second path or a serial repeat. R5 accepts it "whatever it is".
3. The drive moves towards the old angle.
4. The good orders begin at 1051. They are 51 ahead, so R3 refuses all of them.
5. The board stops at the second refused order. The drive lets go 20 ms after the old order.

- R15 empties one queue and says itself that this "proves nothing about a second path".
- Confidence: high for the logic, low for how often it happens. While the brake is closed, the damage is mainly a failed start.
- **Repair:** the first order after a stop must also lie near the *measured* angle. [start-sequence](start-sequence.md), item 16, already asks the computer for this. The drive or the board should check it.

### 5. R15 leaves out the extra start state, and that gives another reset

- The board notes the drive's turn count at its first answer in "ready". R15 sets the angle *after* that.
- If the setting shifts the drive by one motor turn, the board sees 2π / 15 = 0.42 rad of mismatch. Its limit is 0.065 rad.
- After its 150 ms warm-up the board resets the drive. The drive forgets the angle, and the start begins again.
- [patches/SECOND](../patches/SECOND.md) warns of this under "Two traps". R15 cites that section but explains only the first trap.
- [start-sequence](start-sequence.md) cures it with the new state PROVE, with the stop wire open. The order page lists the board's stages without PROVE.
- Source: `stopboard.c`, `turns` and `n_cross`; `decide.h`, `S_READY` with `K_NOW`. Type: code reading. Confidence: medium, not run.
- **Repair:** delete the steps in R15 and point to start-sequence. Two lists of one sequence will drift apart.

## Smaller holes

| # | Hole | Why it matters | Repair |
|---:|---|---|---|
| 6 | **R2 does not refuse extra fields.** An order with number, angle, speed and torque, plus stiffness scale 0 (0x023), passes drive and board | The arm loses its stiffness while everything looks healthy. Field 0x02a, a fixed voltage, passes too | Drive refuses any written field outside the list, for this joint |
| 7 | **R9 says "R2 enforces it". It does not.** The time limit 0x027 is not in R2's list, and "not a number" there means no limit | Harmless while the permission is switched on. If that setting is lost, nothing ends the order. A *missing* 0x027 is safe: the drive uses its own 0.1 s | Add 0x027, finite and above 0, to R2 |
| 8 | **R2 and R11 differ on extra torque.** The drive refuses one that is not finite, the board does not look | The board counts "good" until the pulses end. Unheld time is 24 to 32 ms, not 8 to 16 | One shared list of fields for both programs |
| 9 | **"Check at the end of the frame" is not enough.** `Arm` renews the permission while the frame is still being read | A cut frame would still renew it, against R2 | Store number and permission, use them in `CompleteFrame` |
| 10 | **R13 forgets clock drift.** Its source lets the smallest lag creep up by 200 ppm. The page dropped that | At the source's assumed 100 ppm, 10 ms is reached after 100 s. The warning then stays on for ever, if the drift has that sign | Copy the creep rule |
| 11 | **"Pause" does not say that orders must go on.** If the computer sends "stop" and falls silent, the drive lets go at 20 ms | The brake grips at 24 to 32 ms. That is 4 to 12 ms unheld, up to about 3 mm from rest | "Keep sending new orders for 45 ms" |
| 12 | **"Repeat until the stages say braked"** can miss its end. "Braked" lasts only 45 ms, then the stage is "limp" or "reset" | A slow program repeats for ever. Harmless, but stuck | End on braked, limp or reset |
| 13 | **R7 and the state table disagree.** R7 wants a stop *and* a new start. The table needs only mode 0 | With a dead board, stop plus one order gives torque again | Choose one. Our choice: the table, because a drive cannot see the start button |

Sources: 6, 7 and 9 `vendor/moteus/fw/moteus_controller.cc`, `Write`; `docs/protocol/registers.md`, 0x023 and 0x027; `bldc_servo_control.h:280`; `joint/image/combined/joint.patch:746`. 8 `stopboard.c`, `hear`. 10 [protocols](../orders/protocols.md), line 45. 11 and 12 `decide.h`, `T_HOLD`. 13 `0102-permission-latch.patch`. All are code or page reading, confidence high, except the results in 8 and 11, which are hand sums (medium).

**Sum for 11,** with the page's own values: fall 56.3 rad/s², braking 80.3 rad/s². After 12 ms: 0.0041 rad and 0.68 rad/s. Braking: 0.68² / 160.6 = 0.0029 rad. Together 0.0070 rad × 0.4 m = 2.8 mm.

## Requirements that nobody can check

- **R12, range.** The reaction is "open", so there is nothing to test. It is a question, not a requirement.
- **R1, "+1 for each 2 ms of plan".** Drive and board cannot tell whether planner or sender made the number. Only a test of the computer program can, as its check says. Move R1 into that program's own tests.
- **R14, "in every stage".** The hazard has low confidence in its own source, because a person at the button is needed too.

## Numbers checked

| Number | Result |
|---|---|
| Order, 15 bytes for angle, speed, torque | **Wrong: 14.** The maker's encoder packs up to three values behind one length byte: 1 + 1 + 12. The order is 45 bytes without padding, not 46. It still travels as 48, so nothing else changes |
| Answer, 45 bytes | Correct |
| 128, 160 and 192 µs | Correct against `studies/fleet/frames.py`, worst stuffing |
| 1,755 µs for four joints, 1,355 µs for three | Sum correct. The 155 and 80 µs have **no source on the page**. We found them in `library/blind/can-latency-COMPARE.md`, where the 80 µs is *fitted*, not measured. The board's own messages are left out |
| 60 h, 131 s, 56 mm, 20 mm, 5 mm | Correct from the stated inputs |
| 13 of 16 | Correct, WATCHMORE line 84. The same line says the arm ended up to 399 mm from where it should be. The page should say so |
| 98 mm in the audit | Correct. It starts from 4.41 rad/s. The 104 mm in orders/SECOND stays unexplained there |

## Needless cost

- **Start count (R14).** It changes three messages and both programs for a hazard of low confidence. A simpler rule: the board ignores "open" until it has answered a question *after* entering "ready". Its answer already proves which question it saw. This is a proposal, not checked in code.
- **Count of refused orders in the link state.** A refused order gets no answer, so the computer already sees the gap. Useful for a log, not needed for safety.
- **R4 without a card 3 result.** The page admits that dropping may move the arm further: about 60 mm against 5 mm. Those two are not alike, since one is at top speed and the other at random moments. Build R3 and R10 first, and R4 after card 3.

## What stands

R3, R6, R8, R16 and the wrap rule. So do "mode 0 is not a safe stop" and "no stop depends on the bus". We tried two senders in turn, the wrap, a dead board and nine lost orders. Each ends as the page says, by reading.

## Experiment cards

**A. Does every kind of frame get the right treatment?**
- Why: fault 1 stops every start.
- Method: list real frames from our own library: stop, question, settings text, angle setting, motion order. Feed them to both rule sets on a computer. Add stiffness 0, fixed voltage and a missing time limit.
- By hand, rules as written: count 4 after two stop frames. With the table above: count 0 through a whole start.
- Changes our mind: the start passes with the rules as written.
- Load: light. Priority: 1, before card 1 of the page.

**B. How often does our own planner miss two steps in a row?**
- Why: it decides fault 2, and gives p for fault 3.
- Method: bare computer, no drive. Log the time of each new plan step for an hour under normal load. Count gaps over 4 ms and over 18 ms.
- By hand: unknown. The only published figure we have is 9.4 ms worst.
- Changes our mind: no gap over 4 ms in an hour with real-time priority. Then R1 may stay.
- Load: light on the computer, but it needs a quiet hour. Priority: 1.

## How this was checked

- **Read:** the page; `stopboard.c`, `decide.h`, `stopboard.h`; the permission patch and parts of `joint.patch`; moteus and mjlib source; `conf.py`, `drive.py`, `frames.py`; the second reviews of orders and patches; start-sequence; protocols; parts of permission-time, the audit and WATCHMORE.
- **Not checked:** the mayr sheet, the 14 / 62 and 82 / 99 mm results, the 12.8 ms wake-up, and anything about legs.
- **Limit:** the new rules exist only as text. Each sequence above is our reading of that text joined to today's code.
