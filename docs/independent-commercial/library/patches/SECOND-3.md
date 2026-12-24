# Second review 3 of 3: three of the seven patch changes should alter what we do, and all three need a correction

**Desk review, 2026-12-23. Files were read and sums were done by hand. Nothing was run, built or measured. The two other second reviews were not read.**

I assumed each finding is true. I then asked four things. Does the change fix it? What does it break? Do we already handle it? Is there a cheaper way?

## The answer

1. **Lock the drive after every start.** This is the one firmware change to make before a motor follows a stream of orders. It brings a new trap: motion orders sent before the stop make our stop board reset the drive again.
2. **Compare the settings at every start.** Our own program already has most of this. Add the guards to its list. That makes the "guards not set" fault unnecessary as a gate.
3. **Refuse a wrongly typed read.** Do not convert it. This matters only from `motor.patch` on.
4. **Teach the emulator what a pin reset is** before anyone tests the lock.

The other changes are already our practice, or the lock already covers them.

## Verdicts

**Terms.** *Lock:* a restarted drive stays off until it gets a stop. *Host:* the robot computer. *Ready:* the stop board's state after it releases the reset, with the brake still closed.

| Finding | Change | Verdict | Evidence in one line |
|---|---|---|---|
| 1 | Lock after every start | **Uphold with correction** | One line in `Boot()`. The host must send stop, then settings and position, then motion |
| 2 | "Guards not set" becomes a fault | **Not upheld** as a gate | No health pulse means the brake stays shut. The settings compare covers the rest without firmware |
| 3 | Timeout in current mode, or never use it | **Not upheld** as firmware | "Never use it" is already our rule and our code |
| 4, 7 | Leave rules 74 and 75 off on a real motor | **Not upheld** as a change | They are off by default and not in any file we advise loading |
| 5 | Answer registers in the type asked for | **Uphold with correction** | Refuse the read. A raw 32-bit record has no 8-bit form |
| 6 | Compare all settings at every start | **Uphold with correction** | `openstack/path/conf.py` already does it for listed names. The guards are not listed |
| 6 | Checksum in saved settings, later | **Not upheld** | The compare finds the same loss |
| 1 | Stop wire stays open until the position is set | **Not upheld** | The lock covers the same moment |
| 8 | Current check at 2 times, no field weakening | **Not upheld** as a change | `CURRENTCHECK.md` already says exactly this |
| 9 | Reflex direction, limits, retreat | **Not upheld** as a change now | The reflex and its retreat are off by default |
| 10 | Health wire shows the mode, not torque | **Not upheld** as a design change | Correct the page. The board's motion rule covers the case |
| 11 | Emulator labels a pin reset wrongly | **Uphold** | Confirmed in the code |

## Details

Paths starting with `studies/`, `joint/` or `openstack/` are under `independent/commercial/`. J:n is a line of `joint/image/combined/joint.patch`. All evidence is code or page reading.

### Lock after every start (finding 1): uphold with correction

- **It fixes the fault.** `Boot()` locks only on the two watchdog flags (J:879). Setting the lock at every start covers the reset pin, a supply dip and a software reset.
- **The need is real off the stop board.** On the bench, only the robot program stands between a restarted drive and an old order. One lost turn is 360° / 15 = 24° at the joint, or 0.4 m × 0.419 rad = 0.17 m at the hand.
- **New failure it brings (medium confidence, read only).** A motion order to a locked drive gives fault 63 (J:142-144). The stop board treats a reported drive fault as a reason to act (`studies/boardfirmware/fw/stopboard.c:121`). In "ready", once its watcher has warmed up for 150 ms, that means another reset (`decide.h:58`). A person must then start again. So a host that streams motion during the release can never start the joint.
- **What the lock does not fix.** Any stop opens it (J:65). Our own driver sends a stop as its normal start (`openstack/interface/drive.py:64`). A stop does not restore the turn count.
- **Correction, the order after every drive start:** send no motion. Send stop. Write and compare the settings. Set the position from the output angle. Only then send motion. After fault 63, never go back to the old stream.
- **Why settings belong in that order.** `openstack/path/conf.py` writes settings to working memory only. A restart loses them.

### Guards not set (finding 2): not upheld as a gate

- **On a loaded joint the health wire already answers it.** With lost settings there is no pulse, so the brake stays shut (`FAULTWIRE.md:49`). The start test then opens the stop wire and looks for the pulses to end (`STOPBOARD.md`, "Test at every start").
- **What that misses:** permission, the current check and the limits. The settings compare below finds them.
- **Cost of the firmware rule:** the maker's calibration needs an override. An override is one more setting that can be left on.
- **What would change my mind:** a loaded joint used with a host that does not compare settings.

### Current mode (finding 3): not upheld as firmware

- **The finding is right.** Only position and stay-within modes time out (`bldc_servo_control.h:1805-1808`).
- **We already avoid it.** `MEASURE.md:72` forbids current mode with a motor attached. `topics/NEEDS.md`, R05, forbids any mode without a timeout.
- **Our driver already obeys.** It sends torque as a position order with zero gains and a timeout (`openstack/interface/drive.py:70-74`).
- **The stop board also acts.** It pauses a joint after 100 ms without the host (`STOPBOARD.md:285`; `stopboard.c:133`). `whole.md`, finding 5, says no written rule catches a dead host. That is wrong.
- **Text to add:** PATCHREVIEW and PACKAGE should repeat the rule. It should also name PWM, voltage and zero-velocity modes, and position orders with no timeout.

### Rules 74 and 75 (findings 4 and 7): not upheld as a change

- Both are off until set (`WEAKOUT.md`, "The two moteus rules").
- `WEAKOUT.md` already says not to add them to `motor-and-check.patch`. RECOMMENDATION line 89 says neither fix is ready.
- So nobody who follows our pages turns them on. Moving them after the voltage write is right before any later use.
- **15 kHz is not a free way out.** Half a period is then 170 MHz / 15 kHz / 2 = 5,667 cycles, more than the 4,554 needed. But PACKAGE chose 20 kHz for its power reserve.

### Wrongly typed read (finding 5): uphold with correction

- **Confirmed.** The reply size is checked with the asked type (`micro_server.cc:747-782`). Our `ExtRead` returns 4 bytes whatever was asked, except for 0x1e0 (J:1255-1264).
- **By hand, three registers read as 8-bit:** checked as 1 + 2 + 3 = 6 bytes, written as 1 + 2 + 12 = 15. That overruns when 6 to 14 bytes are left, which is 50 to 58 used.
- **Correction: refuse, do not convert.** 20 ms of permission sent as a whole number of seconds is 0. A recorder word cut to 8 bits is nonsense. A read error is short and the library handles it. `0x1e0` already answers in the asked type and stays as it is.
- **Not urgent for `first.patch`.** The finding does not list that file.

### Settings compare and checksum (finding 6): compare upheld with correction, checksum not

- **Most of it exists.** `openstack/path/conf.py` sends stop, writes the listed settings, reads each one back and refuses a mismatch.
- **Two gaps.** Only a test calls the write-and-compare step. I found no start-up program that does. The robot file I opened lists control gains only, no guard and no current limit.
- **Correction: compare a short list, not all.** The full list is 78 kB (`IMAGE.md:7`). Use every `ext_` value in the loaded image, the current and speed limits, the position range, and the timeout and its mode.
- **The lost address shows itself.** A drive that fell back to address 1 does not answer at its own, and the start test asks each drive. If joint 1 is on the same bus, two drives answer there. Give no joint address 1. That is free.
- **Why no checksum.** It changes the maker's saved format, and the compare already finds a lost group before the brake opens.

### Stop wire open until the position is set (finding 1): not upheld

- **The finding is right.** In "ready" the board releases the reset and closes the stop wire together (`stopboard.c:146`).
- **The lock covers it.** With change 1 the released drive is locked anyway.
- **The board has two more layers.** The brake is still closed in "ready", and movement against it causes a reset (`decide.h:54`). In running, one lost turn is 0.42 rad, over the board's 0.10 rad path limit (`stopboard.c:15`, `:128`).
- **Cost:** a new input that says "position set". It would come from the same host whose mistake we fear.
- **Until the lock is in,** the rule for the host is the same: no motion orders before the position is set.

### Findings 8, 9 and 10: no change to what we do

- **8.** `CURRENTCHECK.md`, its list for x1, already says 2 times, two steps, field weakening off.
- **9.** The force input is off, and the retreat is 0 A for 0 s, by default (J:702-714). Leave the retreat at 0 on any joint with a health wire, because a trip ends the pulses and closes the brake (J:127). Fix direction and limits before the reflex is first used.
- **10.** The page should say "mode is on". If a drive pulses but makes no torque, the joint sinks and the board's 12 ms motion rule closes the brake. I did not check the maker's start-up race.

### Emulator reset label (finding 11): uphold

- `studies/watchdog/prepare.py:262-266` gives every unknown cause flag 30, the window watchdog.
- `joint/image/joint.rs:93` uses the cause "reset lead", and it uses the watchdog study's emulator state. So it very likely gets that false flag too. I did not trace the build.
- **Cheap fix:** set only the pin flag, bit 26, for a pin reset. Then the planted failure is the lock test on today's patch: it must fail before the repair and pass after it.

## What I did not check

- Whether the stop board's program ever ran against a drive that reports fault 63 in "ready". The trap above is from reading.
- The cycle counts in finding 4 beyond the arithmetic.
- How often any of these faults would occur.
