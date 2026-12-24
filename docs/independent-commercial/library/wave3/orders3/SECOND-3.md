# Who may move the robot: second look 3 of 3, consequences

*2026-12-23. I assumed each finding of the [report](REPORT.md) is true and asked: does the change cure it, what does it break, do we have it already, is there a cheaper way? Reading and hand sums only. Nothing was built, run or measured. Not a safety assessment. Code paths start at `independent/commercial/`.*

## The answer

**Four changes should alter what a builder does, but none as worded.** Three would bring a new fault of their own: the restart rule can lock a joint out, the split speed limit can cause false stops, and the lock plus 1 s of listening misses the forgotten program it was meant for.

| Finding | Change | Verdict | Main evidence |
|---|---|---|---|
| 1, 2, 3 | Drive refuses orders without a valid number, and all but reading on the text channel | **Uphold with correction** | Must cover every register write, must let `d stop` through, and needs the permission patch |
| 4 | Always obey a stop. Only a valid number or the board's start restarts the count | **Uphold with correction** | After an ordinary stop the board starts again without resetting the drive. The drive must watch its stop wire |
| 6 | Board: separate speed limit from bad-reading filter, measure over 20 ms | **Uphold with correction** | Split alone, a 29 mrad glitch passes the filter and reads as 1.45 rad/s. Set three numbers together |
| 11 | Sole use of the adapter, listen 1 s | **Uphold with correction** | Neither finds a program that already has the port open. Look for that first |
| 5 | Losing the HANG contact locks | **Not upheld as a change now** | Fault exists only in an undecided proposal. A button on the stand's plug needs no bridge |
| 8 | Tie the start request to this press | **Not upheld for the first joint** | A start opens no brake. Cheaper rule below |
| 11 | No motion orders from the network | **Not upheld as a change** | Our software has no network input today. Keep it as a rule |
| 7 | The drive's speed setting does not hold 0.25 m/s | **Uphold with correction** | Two settings cure the push. Correct one line in a page |
| 4 | Bench: the supply switch is the real stop | **Not upheld as a change** | `topics/FIRSTJOINT.md:167` and step 10 already say so |
| 9, 10 | Held button on legs, checklists | **Not upheld** | They ask for no change |

## Details

### 1, 2, 3. Number rule and text channel

- **It cures the fault.** A stray order without a number no longer moves the target.
- **"Orders" is too narrow.** Other registers act at once when written: `0x130` and `0x131` set the output position, `0x133` recaptures position (`vendor/moteus/fw/moteus_controller.cc:818-835`). None needs a mode order. So while running, refuse *every* write in a frame without a valid number.
- **Put the number first in the frame.** Registers are written one after another as the frame is read. The maker's own `discard_all_` shows the pattern: a mismatch drops the rest, not what came before (same file, `Write` and `kUuidMask1`).
- **"Everything but reading" would refuse `d stop`,** the text form of stop (`board_debug.cc:441`). That contradicts change 2 of the report. Allow stop as well.
- **Closing the channel only while running is not enough alone.** `conf set` before the start can still switch the permission off. The cure is already proposed: read the settings back before each first torque ([patch page](../../patches/whole.md), item 5 of its changes).
- **It depends on the permission.** The number travels in the permission register. A drive without that patch gains nothing.
- **Cost:** recording and tuning through the maker's tools while running gets harder. Calibration is done from "stopped" and is not touched.
- *Confidence:* high for the code paths, medium for the size of the work.

### 4. Who may restart the count

- **The cure is right in aim.** "Any stop clears the number" gives the drive to whoever speaks next.
- **The board's start procedure is invisible to the drive in one common case.** After a planned stop the joint is in the board's state LIMP. A new start goes from LIMP to READY, and the reset output stays off in both (`studies/boardfirmware/fw/decide.h`, first branch of `sb_joint`; `stopboard.c`, `sb_wires`).
- **New failure as worded:** the robot program is restarted during that pause and begins at a new random number. The drive refuses it, and pressing the start button does not help.
- **A shorter gap does the same.** At one number each 2 ms, eleven lost orders put a healthy sender outside the window of 10. Its next *stop* then has no valid number either.
- **Correction, no new wire:** the drive forgets the number at a reset *and* when its stop wire goes from open to closed. The board opens that wire in LIMP and closes it in READY. Only the board can do this.
- **On a bench without the board:** forget the number only at power-up. Restarting the program then means switching the supply off and on. Write that down.
- *Fits the planned restart lock* ("off until the host sends stop"): the first stop after the count was cleared unlocks the drive and sets the number.
- *Confidence:* high for the board's states, medium for the lockout, not run.

### 6. Slow limit in the board

- **The coupling is real, and it has a use.** The filter lets a jump through if it is under 3 × `over` × 1 ms. Over the 5 ms window that reads as at most 3 ÷ 5 = 0.6 of `over`. So today a passed glitch can never reach the limit at rest.
- **Splitting removes that protection.** Filter left at 10 rad/s, limit 0.9: a 29 mrad jump passes. Over 20 ms it reads 0.029 ÷ 0.020 = 1.45 rad/s. If it lasts two looks, the board brakes and resets a healthy joint.
- **Hand rule for the filter:** (limit − allowed speed) × window. Here (0.9 − 0.625) × 20 ms = **5.5 mrad**, or 3.6 angle steps of 1.53 mrad. With 5 ms it would be 1.4 mrad, under one step, so 5 ms cannot work.
- **A shrunk filter alone is milder than the report suggests.** One bad reading is only skipped. Five in a row stop the joint (`stopboard.c`, `w->bad >= 5`).
- **What a builder should do:** do not lower `over` to 2.3 as `library/specs/joint-mechanics.md:87` asks until limit, window and filter are set together. That row allows orders up to 2.0 rad/s. The room is then 0.3 rad/s, but one angle step over 5 ms already reads 0.31. Two such looks in a row stop a healthy joint. Over 20 ms the room is 6 mrad, about four steps.
- **Not needed for the first joint** at today's 10 rad/s.
- *Confidence:* high for the sums; real angle noise is unknown.

### 11. Being alone on the bus

- **`TIOCEXCL` blocks later opens only.** The [man page](https://man7.org/linux/man-pages/man2/TIOCEXCL.2const.html) speaks of further opens and says nothing about ports already open. Our [review](REVIEW.md), D, says the same.
- **Listening may not hear that program either.** If it uses the same USB adapter, its orders go out through that adapter. The adapter's [protocol text](https://raw.githubusercontent.com/mjbots/fdcanusb/master/README.md) promises lines for *received* frames and does not say that sent ones come back. **Unverified.**
- **The drives do not give it away.** Before a start our board keeps them in reset or without supply, so nobody answers.
- **So the one real case, a forgotten window on the same computer, can pass both walls.**
- **Correction, a few lines:** before opening the port, look in Linux's list of open files for any other holder. If there is one, refuse and name it. Then lock, then listen. Listening stays useful for a second adapter or computer.
- With Linux CAN sockets it is the other way round: sent frames are shown to other programs by default ([kernel page](https://docs.kernel.org/networking/can.html)), so listening works there and the lock does not exist.
- **The number rule is the backstop** if all this fails.
- *Confidence:* high for the lock, medium for the adapter.

### 5. Key and held button

- **The fault is true for the proposed key.** But neither key nor held button is in the design, and the vote on the key is open.
- **The cure is harmless:** a loose contact locks a robot that hangs.
- **Cheaper:** put the held button's two contacts in the stand's plug, in series with the stop wires. Without the stand, a plug with two links takes its place. Pulling either plug opens the stop wires. There is no bridge to close by mistake and no third key position.
- **Its own weak spot:** the link plug used while hanging. The stand contact K1, K2 must therefore sit in the same plug.
- Decide this when the held button is decided.

### 8. Start request tied to the press

- **An old request wakes the drive, not the joint.** READY keeps the brake closed. It needs a separate "open brake" order and falls back after 10 s (`decide.h`, `S_READY`, `T_READY`).
- **A person has just pressed start,** so a start is what they asked for.
- **The change is also incomplete.** "Open brake" can be repeated in the same way and carries no number either (`stopboard.c`, `hear`).
- **What is worth noting:** the board's answer does not say that the button was pressed. A program can only guess, and the easy guess is to repeat the request for ever.
- **Cheaper now:** our program sends "start" once for each act of the operator and drops it at any stop. Later, show a press count in the answer and demand it in *both* orders.

### 7. The drive's own speed setting

- **The sum is right:** 3.5 turns/s ÷ 15 × 6.283 × 0.4 m = 0.59 m/s.
- **Cheaper than new code:** `servo.max_velocity` 1.0 and `servo.max_velocity_derate` 0.5. The push is then gone at 1.5 turns/s, 0.25 m/s at the hand (`bldc_servo_control.h:984-1000`).
- **It still does not brake a falling load,** so it does not replace the board's limit.
- **Remember to undo it.** Left in place, it takes push away from normal moves.
- Affects `library/guide/safety-B.md:84`.

## Contradictions table of the report

- **`topics/STOPBOARD.md:244` is worth correcting now.** It still says releasing the stop button is enough. A builder who wires from that page leaves out the start button.
- The other rows follow from the points above.

## What I did not check

- Findings 9 and 10 at their sources, and finding 8's contest and aircraft cases. They change nothing in the design here.
- Whether the USB adapter shows its own sent frames. *Light card:* open a pretend port twice, take the lock in the second program, and see whether the first can still write. The adapter question itself needs the device or its source code.
- I did not read SECOND-1 or SECOND-2.
