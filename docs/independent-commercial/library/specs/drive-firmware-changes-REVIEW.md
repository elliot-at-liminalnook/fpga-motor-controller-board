# Attack on the drive firmware changes specification

**Verdict: R1, R2, R3 and R6 stand. R5 and R7 need repairs before anyone writes them. Add one rule: the drive itself refuses motion until its position has been set.** Reviewed 2026-12-23 by reading code and by hand sums. Nothing was run, built or measured.

Target: [drive-firmware-changes](drive-firmware-changes.md), "the page" below. `J:n` is a line of `independent/commercial/joint/image/combined/joint.patch`. `fw/` is moteus `dfd74db`. Other code paths are under `independent/commercial/`.

## The three worst

1. **A restarted drive can still move with a wrong angle.** Any stop opens the lock, and our own start program sends one.
2. **"Guard present" does not mean "guard works".** A stop wire shorted to ground passes R5.
3. **The new faults may not switch the motor off at once.** That depends on a setting that the page does not require.

## Sequences that end unsafe or stuck

### 1. Lock opened, position never set (unsafe, high)

- **Sequence:** the drive restarts. The host reacts with a stop, which opens the lock. Then it orders motion. The drive obeys in a frame that is wrong by whole motor turns, 24° each at the joint.
- **Why it is likely:** `_start` in `openstack/interface/drive.py:64-65` is a stop. `start` in `openstack/interface/bot.py:65-67` corrects the angle only while `_homed` is false.
- **The page knows this,** but leaves the cure to H4, H7 and open question 3. Neither H4 nor H7 exists in code. Steps 1 to 3 still reach a motor.
- **H7 cannot do all that the failure table says.** `stopboard.c` works out the turn count *from the drive's own report* (`w->turns = nearest(...)`). A position that was set wrong by whole turns is therefore accepted. H7 catches a forgotten position, not a wrong one.
- **Repair:** make open question 3 a requirement in step 1. Any motion order while home state is not 2 gives a fault, unless the bench pass is on. The value exists already (`fw/motor_position.h:418-422`, `:1582`). It falls back to 0 when the motor position settings change (`:534-537`).
- **Still open after the repair:** a wrong whole turn. Only the memory check in [start-sequence](start-sequence.md), requirement 9, looks for that.
- Evidence: code reading. Confidence: high.

### 2. The H7 signal never comes with today's host (stuck, high)

- **H4 says `bot.py` "sets" the position. It does not.** It changes a zero offset inside the host (`d.spec.zero += ...`). A search of `openstack/` and `joint/` for the drive's set-position registers, 0x130 and 0x131, found no use.
- **Result:** home state would not become 2 through our host. A stop board that waits for it never closes the stop wire. READY then ends after 10 s (`decide.h`, `T_READY`) with a reset.
- **Repair:** state that the host must write 0x130 or 0x131. Say which, because 0x130 is ignored when the drive has no absolute angle source (`motor_position.h`, `ISR_SetOutputPositionNearest`).
- **Correction to "it needs no new message":** the drive's reply holds home state only if the host asked for it. Our host asks in two of its four request forms (`drive.py`, `k & 2`).
- Evidence: code reading. Confidence: high for the code, medium for the search, which used names and numbers only.

### 3. Fault 69 wipes its own evidence (stuck, medium)

- **Sequence:** one guard is missing. The host sends a motion order in READY. The drive reports fault 69. Once its watcher is warm (150 ms), the stop board treats a reported fault as a reason to reset (`stopboard.c`, `rep_fault`; `decide.h`, `K_GRIP` in `S_READY`). It then holds the drive in reset until a person starts again.
- **Result:** the fault number and register 0x1e1 are gone. The next start does the same. The person sees "drive fault" each time, not "health wire missing".
- **Repair:** make it a numbered host duty: read 0x1e1 before the first motion order, log it, and send no motion while bits 12 to 15 are set. Today this is only a "should" under R3.
- Evidence: code reading. Confidence: medium, the pair was never run together.

### 4. A trip that keeps switching for 9.6 ms (unsafe, high)

- **Claim attacked:** "Off in the same step for our rules, with `servo.cooldown_cycles` 64".
- The delivered value is 256 (`fw/bldc_servo_structs.h:694-695`). The maker's code then runs the current loop for 256 − 64 = 192 more steps. That is 192 / 20,000 = **9.6 ms** (`fw/bldc_servo_control.h:1565-1572`).
- Faults 66, 68, 74, 75 and the gate guard set the counter to 0 themselves. **Faults 64 and 67 do not** (J:142-154, J:276-281). Fault 63 does not either, but the counter is 0 after a restart. The page does not say what 69 does.
- The setting is missing from R5's start values, from the guard table and from H2's text. It lives in `joint/outside/data.py:34` and `studies/package/spec.py:45`.
- **Repair:** 69 sets the counter to 0. Name `servo.cooldown_cycles` 64 in H2. Decide on purpose what 64 and 67 should do.
- **Test to add:** remove a guard while the motor turns, with the setting at 256. Expect no switching after that step.
- Evidence: code reading. Confidence: high.

### 5. A dead stop wire counts as present (unsafe, high)

- R5 says "present" means that the pin was taken over. A stop wire shorted to ground, or strapped low for a bench test, is taken over and reads "run" for ever. [FAULTWIRE](../../topics/FAULTWIRE.md), line 151, lists that short and answers it with the power-up test.
- **That test is not among duties H1 to H7.** It stands only in [start-sequence](start-sequence.md), requirement 10. The first unloaded motor may run without a stop board, so nobody would do it there.
- **Repair, nearly free:** the drive remembers whether it has read the stop wire open since this start. Until then the stop wire counts as missing. Show it as one more bit in 0x1e1. H7 already holds the wire open during the start, so a healthy joint passes by itself.
- **What this does not prove:** that the health wire reaches the stop board.
- Evidence: J:1112-1118 (`ISR_MustStop`) and page reading. Confidence: high. The repair is our proposal, not reviewed.

## Contradictions

| # | The page says | Clashes with | Settle it by |
|---:|---|---|---|
| 6 | H1 and H3: the host makes settings at each start | [start-sequence](start-sequence.md) 7: compare, **do not write**; writing hides a damaged save | One rule. Prefer compare. Then H3's reason, "loses unsaved settings", goes away |
| 7 | H7: the wire opens and closes inside today's states | start-sequence 5: a new state, PROVE, before READY. `stopboard.c` has no such state | Name PROVE in H7 |
| 8 | Order of work has five steps, all in the drive | R2 at a joint needs H1, H4 and H7 | Add a step "stop board and host changes" before any joint |
| 9 | R5 guards "are fixed in each image" | `Find()` refuses a pin whose own mode is not "nc", or while RS422 is on (J:1153-1156). Our model also sets `aux1.uart.mode`, `aux1.pins.3.mode` and `aux1.pins.4.mode` to 0 first (`joint/image/chip.py`, `WIRES`). The page names none of them | List them as start values |

## R7: too early, and three traps

- **10. The move is not needed for anything now allowed.** Rules 74 and 75 stay off in the first motor tests. With both off, `ISR_ExtAsked()` returns on its first line (J:175). The write then comes at about 3,686 − 139 = 3,547 cycles, before 4,250. Split R7: do the "not a number" repair and the extra mode now, and the move only when the rules go on.
- **11. The logging test can cancel the move.** The page says so, yet still places R7 in the order of work. Make the log a gate.
- **12. After the move a trip can hide the true cause.** `ISR_ExtAsked()` writes mode and fault without looking (J:184-185). Behind `ISR_DoControl()` it can overwrite fault 67, a driver chip fault, or a stop that the host has just ordered. The page forbids this for 69 but not here. Repair: always switch off, but write the fault only if none is shown and the mode is not "stopped".
- **13. "Turn both comparisons round" must keep the on/off test.** A limit of 0 means "off". If the whole expression is turned round, a rule that is off trips at once. Add a test with each limit at 0.
- **14. The table of hand sums mixes three kinds of number.** 4,566 is a median. 4,703 and 5,120 are maxima from a bench that ran *without* the permission demand (`joint/image/results/timing.json`, label). 868 comes from runs with a planted fault ([patches/SECOND-1](../patches/SECOND-1.md), row 4).
  - The longest step in the stored healthy run is 4,760 (`levels.json`, job `short`, no fault). By the same method: 4,760 − 868 − 139 = 3,753, so the room is 4,250 − 3,753 = **497 cycles**, not 691.
  - That still passes the page's own aim of 300. The conclusion stands; the table should show the worst case.

## Requirements that cannot be checked as written

- **15. "80 of 80" is really four tests of 20.** The page allows about 4% (3 / 80). The reset pin is the case that fails today, and it gets 20 tries: 3 / 20 = **15%**. Do 80 pin resets and fewer of the others.
- **16. R2 asks for 7 of 7 reset flags.** The test plants five causes. Low-power and option-byte resets are not among them. Either set those flags by hand in the emulator, or claim five.
- **17. R4 can be checked in the emulator only,** because we are told never to buy an n1 r1.2.
- **18. R3 leaves bits 12 to 15 undefined** for guards that an image does not have. Say "0 when not required", or the host cannot compare images.

## Needless cost

- **19. The bench pass may not be needed.** Calibrate with the maker's own program, then load ours. The maker's tool restores the old settings after loading a program (`moteus_tool.py:1388-1391`). That removes register 0x1e2, its test and one way to fail. The price is a reload for each new calibration. [SECOND-3](../patches/SECOND-3.md) warned that an override can be left on. Check first that calibration values survive the change of program.
- **20. R4 can be one line in H2.** An n1 reports its revision to the host ([field/SECOND](../field/SECOND.md)). The firmware check guards against a board we will not buy.
- **21. Five combined images are five sets of tests.** Say which one the first joint uses, and pause the others.

## What held up

| Checked | Result |
|---|---|
| Lock tests 2 of 7 flags, J:879; unlock comes before the swap, J:65 | Correct |
| Emulator gives every unknown cause bit 30, the window watchdog | Correct, `studies/watchdog/prepare.py` |
| R6: 1 + 1 + 2 + 64 = 68 bytes, and 15 written where 6 were checked; overrun from 50 to 58 | Correct |
| R6 table covers every readable register in `motor.patch` | Correct |
| A refused read drops the rest of the frame | Correct, `micro_server.cc:351-356` |
| n1 revision 0 is r1.2 and 1 is r1.3 | Correct, `fw/moteus_hw.cc:243-253` |
| Release to first switching, 31.7 to 54.8 ms; 22 µs; 43 A; 0.46 V | Sums correct |
| Fast memory left 1,872, 1,472 and 32 bytes | Match the stored builds |
| Numbers 69, 0x1e1 and 0x1e2 are free | Correct for our patches |

One gap in R6: the "whole number only" rule covers writes to 0x180. Register 0x1d0 takes a host time through the same conversion (`motor.patch:1680`). Give it the same rule.

## Experiment card: does a forgotten position move the motor?

- **Question:** after R2, does the sequence "reset, stop, motion order" still drive to a wrong angle?
- **Why it matters:** it decides whether finding 1 must be in step 1.
- **Method:** emulator with R1 and R2. Turn three motor turns, reset by pin, send a stop, then order the old position. Repeat with the home state rule added.
- **Expected by hand:** without the rule the motor turns 3 turns, or 3 × 24° = 72° at the joint. With it: a fault and no gate switching.
- **Would change our minds:** no motion in the first run.
- **Load:** light. **Priority:** 1.

## Not checked

RM0440 itself, the finished program files, the maker's current main branch, and delivered pin settings on an x1.
