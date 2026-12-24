# Drive firmware changes: what to change in our moteus patches, and in which order

**Proposal, not an owner decision.** 2026-12-23, corrected the same day after review. Reading and hand sums only. Nothing here was compiled, run, built or measured. Cycle counts are from our emulator, not from a drive.

**Do this first: repair the emulator's reset label. Then make the drive refuse motion until it has had a stop *and* a position.** Five more changes follow. None clears a drive for a loaded joint, and none is enough at a joint without the matching changes in the stop board and the robot computer.

## Purpose

This page turns the patch findings that survived review into work that someone can write and test. It covers the program inside the bought moteus drive, and the duties of the robot computer and stop board that this program depends on. Each change comes with a test that must fail on today's patch first.

## Words

- **Lock:** a restarted drive refuses motion until it gets a stop message.
- **Host:** the robot computer.
- **Health wire / stop wire:** the drive pulses the first while it works; opening the second switches the motor off.
- **Guard:** a protection that is delivered switched off: both wires, permission, current check.
- **Permission:** the right to make torque, sent with each order. It runs out after 20 ms.
- **Current check:** fault 68, a phase carries over 2 times the current limit.
- **"Asked" rule / voltage rule:** faults 74 and 75. The current does not match the order, or the voltage.
- **Home state:** the maker's register 0x00c. 0: position unknown. 1: known within one motor turn. 2: position set.
- **PROVE:** a new stop board state proposed in [start-sequence](start-sequence.md). The drive is awake, but the stop wire stays open until settings and position are proven.
- **Control step:** one pass of the motor control code, 20,000 a second in our settings. That is 8,500 processor cycles.
- **NaN:** "not a number". Every comparison with it is false.

`J:n` is a line of `independent/commercial/joint/image/combined/joint.patch`. `fw/` is `independent/commercial/vendor/moteus/fw/`, moteus commit `dfd74db`. Other code paths are under `independent/commercial/`. "Kept" means the vote in [patches/SECOND](../patches/SECOND.md) or [field/SECOND](../field/SECOND.md).

## Order of work

| Step | Change | File loaded | May first run on |
|---:|---|---|---|
| 0 | R1 emulator reset label | none, a test tool | the computer only |
| 1 | R2 lock, R3 start report, R5 for the two wires, R8 position first | `first.patch` | **bare board**, then unloaded motor |
| 2 | R5 for the current check | `first-and-check.patch` | bare board, then unloaded motor |
| 3 | R5 for permission, R6 typed reads, R7a | `joint.patch` | bare board, then unloaded motor, rules 74 and 75 off |
| 4 | R7b, **only if the log in R7 shows it is needed** | `joint.patch` | emulator, then unloaded motor |
| 5 | Stop board state PROVE and host duties H1 to H8 | board and host programs | emulator, then bench without a joint |

- Each step needs its own tests green on the emulator before the next begins.
- **Step 5 comes before any joint with a brake.** With today's stop board, R5 would refuse every start, because that board never shows the drive an open stop wire (see R5).
- **A loaded joint stays "no-go".** [PATCHREVIEW](../../topics/PATCHREVIEW.md) sets the conditions: tests on a real unloaded motor, a hundred power-ups with both wires checked, and a brake seen to close on a missing pulse.
- **Pause `motor.patch` and `motor-and-check.patch`.** The virtual joint uses `joint.patch`. The other two add functions that the joint does not use, leave 32 bytes of fast memory, and need their own set of tests. This is our proposal.
- Write each change as a new small patch, then rebuild the combined files. Do not edit a combined file by hand.

## Requirements

The numbers are kept from the first version. R4 was dropped and R8 is new.

### R1. The emulator labels a pin reset as a pin reset

- **Behaviour:** the cause "reset lead" sets the pin flag only, bit 26 of `RCC_CSR`. An unknown cause name is an error, not a guess.
- **Where:** `studies/watchdog/prepare.py:262-266`, function `system_reset`. Used by `joint/image/joint.rs:93`.
- **Value, tolerance:** bit 26 set, bits 29 and 30 clear. Exact.
- **Reason:** today every unknown cause gets the window-watchdog flag. The lock then closes in the model but not on the chip.
- **Source:** kept 3–0. RM0440 Rev 9, 7.4.28, pp. 327-328, as read in [lock-after-reset](../followup/lock-after-reset.md).
- **Failing test first:** with today's `joint.patch`, reset by lead while position orders arrive every 2 ms. Expect the motor to start. The present model wrongly reports fault 63.
- **Timing cost:** none in the drive.
- **Interaction:** must come before every test of R2.

### R2. Lock after every start

- **Behaviour, in order:**
  1. `Boot()` copies the reset flags to a variable, then closes the lock, whatever the flags say. Then it clears the flags.
  2. Any order other than "stop" gives fault 63 and no gate switching.
  3. A stop opens the lock, but only after the stop has replaced the old order.
  4. The text of fault 63 becomes "restarted, send stop first".
- **Where:**
  - `fw/ext_watchdog.h`, `Boot()`: J:879 (`first.patch:318`).
  - `fw/bldc_servo.cc`, `Command()`: move J:65 (`first.patch:43`) behind the final swap of the order buffers.
- **Value, tolerance:** the lock closes for each of the seven reset flags, and also when no flag is set. Today it closes for 2 of 7. No tolerance.
- **Reason:** our stop board's own reset leaves the lock open today. A host that is still streaming then starts a drive that has forgotten its whole motor turns. One turn is 360° / 15 = 24° at the joint, or 0.4 m × 0.419 rad = 0.17 m at the hand.
- **Source:** kept 3–0. [lock-after-reset](../followup/lock-after-reset.md), findings 1, 2, 4 and 9.
- **Failing tests first, two:**
  - *Real causes:* card A there. Restart by pin, both watchdogs, software and power, then watchdog followed by pin after 0.5, 1, 3, 4 and 8 ms. Today the pin, software and power rows must start the motor. Afterwards every row gives fault 63 and zero gate switchings.
  - *Flags by hand:* set each of the seven flags alone, then none, before `Boot()`. Eight of eight starts must lock. This covers the low-power and option-byte resets, which the first test cannot cause.
- **Timing cost:** none in the control step, because the lock test is already there (J:113-116).
- **Interaction:** the lock alone does not protect the position. Any stop opens it, and our host's normal start *is* a stop (`openstack/interface/drive.py`, `_start`). That is why R8 exists.

### R3. The drive says why it started and what holds it back

- **Behaviour:** one new read-only register, proposed number 0x1e1. No patch of ours uses that number.

| Bits | Meaning |
|---|---|
| 0–6 | the seven reset flags, copied before they are cleared |
| 8 | locked |
| 9 | the stop wire has been read open since this start |
| 12, 13, 14, 15 | guard missing: stop wire, health wire, permission, current check |
| others | 0 |

- **A guard that the image does not require reads 0.** Otherwise the host could not compare images.
- **Where:** `fw/moteus_controller.cc`, `ExtRead` (J:1255-1266), with a small reader in `ext_watchdog.h`.
- **Value, tolerance:** exact bits. 32-bit integer only. Other types are refused (R6).
- **Reason:** a locked drive with no order yet reports plain "stopped", so the host cannot see the lock.
- **Source:** [lock-after-reset](../followup/lock-after-reset.md), finding 6, upheld by its review. The register number and bit layout are our design decision.
- **Failing test first:** after a pin reset with no orders, ask for 0x1e1. Today it is an error.
- **Timing cost:** none in the control step. The bus side answers one more register.
- **Interaction:** the host must read it before the first motion order (H1). If it only looks afterwards, the stop board may already have reset the drive, and the reason is gone.

### R4. Dropped: refusing old n1 boards in the program

- The advice stands: **never use an n1 r1.2 with these wires** (kept 3 of 3). On that board two 2 kΩ resistors join the two pins, and an ordinary stop is ignored.
- It is now one line in the host's comparison (H2). The drive already reports its board family and revision (`fw/firmware_info.cc`; revision 0 is r1.2 and 1 is r1.3, `fw/moteus_hw.cc:243-253`).
- **Why dropped:** the rule guarded against a board that we will not buy, it could be tested in the emulator only, and the first joint uses an x1.

### R5. "Guards not set" is a fault

- **Behaviour:**
  1. Once a millisecond, after the wires are looked up, the main loop notes which required guards are missing. Until the first look, all count as missing.
  2. **The stop wire counts as missing until the drive has read it open since this start,** twice in a row, as `ISR_MustStop` does (J:1112-1118).
  3. If any guard is missing, every order other than "stop" gives a new fault, proposed number 69. It must not overwrite a fault that is already shown.
  4. **Fault 69 sets the wind-down counter to 0**, so the outputs go off in the same step.
  5. Which guards are required is fixed in each image, not a setting. A lost setting must not remove its own check.
- **Required guards:**

| Image | Stop wire | Health wire | Current check | Permission |
|---|---|---|---|---|
| `first.patch` | yes | yes | not in it | not in it |
| `first-and-check.patch` | yes | yes | yes | not in it |
| `joint.patch` | yes | yes | yes | yes |

- **Where:** `fw/bldc_servo.cc`: look in `PollMillisecond()` behind J:97; act in `ISR_ExtNotAlive()` (J:142-154), below the lock. The test that calls it (J:113-116) must include the new conditions. `fw/error.h` for the number.
- **Start values:**

| Setting | Value | Why |
|---|---|---|
| `aux1.uart.mode`, `aux1.pins.3.mode`, `aux1.pins.4.mode` | 0 | The wires are refused if another function holds the pins (`Find()`, J:1149-1164). As delivered, the serial port does on n1 and x1 ([FAULTWIRE](../../topics/FAULTWIRE.md)) |
| RS422 on aux1 | off | Same test in `Find()` |
| `ext_wire.stop_pin`, `ext_wire.health_pin` | 13, 14 | `joint/image/settings.py` |
| `ext_current.ratio`, `ext_current.steps` | 2, 2 | same |
| `ext_reflex.require_lease` | 1 | same. 20 ms with each order ([permission-time](../followup/permission-time.md)) |
| `servo.cooldown_cycles` | 64 | See "Switching off" below |

- **Not required:** the reflex, and rules 74 and 75. The vote left these out.
- **Tolerance:** for the check, any ratio above 0 counts as present; the host compares the exact value (H2).
- **Reason for the guards:** all four start switched off, and torque does not depend on them. A lost health wire shows itself, because the brake stays shut. The other three are lost in silence.
- **Reason for point 2:** a stop wire shorted to ground reads "run" for ever. Taking over the pin proves nothing about the wire.
- **What point 2 needs:** today's board closes the stop wire in the same step in which it releases the reset (`stopboard.c`, `sb_wires`; `decide.h`). The drive needs 15 ms or more to wake, so it would never see the wire open. PROVE (H7) cures this. On a bench a hand switch to ground does.
- **What it does not prove:** that the health wire reaches the stop board, or that the stop wire still works later.
- **Source:** the fault was kept 2–1, corrected. Points 2 and 4 come from the review of this page and have had no vote.
- **Failing tests first:**
  - One run for each guard at its delivered value, then a position order. Today all run. Afterwards all give 69.
  - Stop wire at ground from the start, never opened. Today the motor runs. Afterwards 69.
  - Remove a guard while the motor turns, with `servo.cooldown_cycles` at the delivered 256. Expect no switching after the step that shows 69.
- **Timing cost:** a few more values in an existing test, about 5 to 10 cycles with R8 (our estimate).
- **Interaction:** no new settings group. The maker's library takes 16.
- **No override exists.** Calibrate with the maker's own program, then load ours. The first version had a "bench pass" register for this. It was one more thing that could be left on. See "Calibration" below.

### R6. Never answer with more bytes than were asked for

- **Behaviour when read:**

| Register | 8-bit | 16-bit | 32-bit | Float |
|---|---|---|---|---|
| 0x180, permission left, in seconds | refuse | refuse | refuse | answer |
| 0x181, cause of the last trip | answer in that type | same | same | same |
| 0x182, number of trips | refuse | answer | answer | answer |
| 0x1e0, step counter | unchanged | unchanged | unchanged | unchanged |
| 0x1e1, start report (R3) | refuse | refuse | answer | refuse |
| *Paused images only:* 0x190, 0x192, 0x193, 0x1a0 to 0x1bf, 0x1d0, 0x1d1, 0x1d4 to 0x1d6: whole numbers | refuse | refuse | answer | refuse |
| *Paused images only:* 0x1d2, 0x1d3, 0x1d7: decimals | refuse | refuse | refuse | answer |

- **Behaviour when written:** every register of ours is accepted as a 32-bit integer only. That is 0x180 in `joint.patch`, and also 0x190, 0x191, 0x194, 0x1d0 and 0x1d1 in the paused images.
- **Where:** `fw/moteus_controller.cc`, `ExtWrite` and `ExtRead` (J:1246-1266), and the same functions in `motor.patch` (from line 1676) when that image is taken up again.
- **Value, tolerance:** bytes written = bytes checked, for all four types. Exact.
- **Reason for the read rule:** the maker's library checks the size asked for but writes the real one. In the joint image, reading 0x180 to 0x182 as 8-bit writes 1 + 2 + 12 = 15 bytes where 6 were checked. It overruns if 50 to 58 bytes of the 64-byte frame are already used, and the program stops. In the paused images 16 mistyped words make 1 + 1 + 2 + 16 × 4 = 68 bytes.
- **Reason for the write rule:** every write goes through one conversion to a whole number (`ExtInt`). 0x180 holds a counter and a time in one number. Sent as a float, a 20 ms permission can become 0 or 40 become 64 ([patches/REVIEW](../patches/REVIEW.md), wires 9, upheld). 0x1d0 and 0x1d1 carry times through the same conversion.
- **Source:** kept 3–0. `vendor/mjlib/mjlib/multiplex/micro_server.cc:749-782` (check) and `:796-817` (write). The table is our reading of "refuse where a smaller type makes no sense".
- **Failing tests first:** fill a reply to 50, 54 and 58 bytes, then ask for 0x180 to 0x182 as 8-bit. Today the program stops. Afterwards an error comes back and the step counter goes on. Then write 0x180 as a float: today it is taken, afterwards refused.
- **Timing cost:** none in the control step.
- **Interaction:** after a refused read the library **skips the rest of that frame** (`micro_server.cc:351-356`, `:808-813`). So put the permission and the order before any read in each frame. `joint/image/chip.py`, `position`, already does.

### R7. Rules 74 and 75: repair now, move only if the log says so

Both rules stay off in the first motor tests. With both off, `ISR_ExtAsked()` returns on its first line (J:175) and costs almost nothing. So R7 has two parts.

**R7a, with step 3: the logic.**

1. Turn both comparisons round: trip **unless** the error is proven small. NaN then trips. `fw/ext_asked.h`: J:510 and J:526.
2. **Keep the on/off test outside.** The form is "limit above 0, and not (error within limit)". A limit of 0 means "off". Without this test a rule that is off would trip at once.
3. Add the mode "stay within bounds" to the modes that the rules watch (J:176).

- **Failing test first:** on a computer, feed the voltage rule one NaN voltage, then good values with a real 4 V fault. Expected today: silence until the motor is next switched off, which clears the rule. Afterwards: a trip.
- **Then:** each limit at 0 in turn, with NaN and with a large error. The rule that is off must stay silent. A healthy run with both rules on must not trip, because a NaN that is harmless today would now stop the motor.

**R7b, step 4: the move. A gate decides.**

- **Gate:** log the cycle of the voltage write in the joint image at 20 kHz with the rules on. The write must end before cycle 4,250, half the period. Expected today: 4,554 − 210 = 4,344 to 4,554 − 139 = 4,415 in a usual step. **If the latest logged write ends before cycle 3,950, do not move anything.** That keeps 300 cycles to spare, which is our choice.
- **If it is late,** in each control step:
  1. Before the control calculation, copy what the rules need from the last step: mode, current ordered, current wanted, and voltage put out.
  2. Run the maker's calculation. It writes the new voltage.
  3. Run both rules on the copies.
  4. On a trip: always set the wind-down counter to 0 and call `DoHardStop()` at once. **Write mode and fault only if no fault is shown and the mode is not "stopped".** Otherwise a trip could hide fault 67, a driver chip fault, or a stop that the host has just ordered.
  5. Only then give the health pulse.
- **Where:** `fw/bldc_servo.cc`: move the call at J:118 to between J:119 and J:127; body `ISR_ExtAsked()` (J:174-187), which today writes mode and fault without looking (J:184-185).
- **Reason:** with the rules first, the write probably comes 94 to 165 cycles late and acts 25 µs later.
- **Failing test for the order:** plant a trip in the same step as a host stop, as fault 67, and as a driver chip fault. The first cause must stay on show and the outputs must be off.
- **Interaction:** load with field weakening off. The current check still acts at the start of the step, so it is not delayed.
- **Source for R7:** kept 2–1. The added mode was upheld in [patches/REVIEW](../patches/REVIEW.md) and in [weakout-REVIEW](../code-studies/weakout-REVIEW.md), N7.

**Start values on x1:**

| Setting | First motor tests | Later, before use on a loaded joint |
|---|---:|---:|
| `ext_asked.error_A` | 0 (off) | 50 A |
| `ext_asked.steps` | 12 | 12 |
| `ext_asked.error_V` | 0 (off) | 1.7 V |
| `ext_asked.error_ratio` | 0.05 | 0.05 |
| `ext_asked.filter_s` | 0.0003 s | 0.0003 s |
| `ext_asked.error_ohm` | 0.5 | 0.5 |

**Caution:** the later values were chosen at 15 kHz (`studies/weakout/results/limits.json`). At 20 kHz, 12 steps last 0.6 ms, not 0.8. Open question 2.

**Hand sums for the move, x1, 20 kHz.** The room is 4,250 less (whole step − 868 − 139).

| Case | Whole step today | Kind of number | Without rules, to the write | Room |
|---|---:|---|---:|---:|
| **Joint moving, longest step** | **4,760** | longest of 8,527 healthy steps, permission on | 3,753 | **497** |
| Joint moving, usual step | 4,566 | middle value, permission on | 3,559 | 691 |
| Speed- and acceleration-limited move | 4,703 | longest, permission off | 3,696 | 554 |
| Jerk-limited, field weakening on (not our setting) | 5,120 | longest, permission off | 4,113 | 137 |

- Read the first row. The others are there to show the spread. The sources are `joint/image/results/levels.json` (rows 1 and 2) and `timing.json` (rows 3 and 4).
- 868 = 4,554 − 3,686 cycles. Both come from runs with a planted fault, and they are middle values. The rules may cost more in their longest step, which would add room.
- 139 is the smaller of two known gaps between write and end of step (139 and 210). Both come from other images. So these rows stay estimates until the write is logged.
- The copies cost perhaps 30 cycles (our estimate). They come off the room: 497 − 30 = 467, still above the 300 we want.
- **With the rules off, today's order is early enough.** By the same sum the write comes at about 3,547 cycles in a usual step and 3,753 in the longest.
- **Price of the move:** a trip comes later by one control calculation, at most 3,686 / 170 MHz = 22 µs. At full wrong voltage the current grows by up to 19.2 V / 9.9 µH × 22 µs = 43 A in that time. At a 1.7 V fault it is 4 A. The voltage rule already smooths over 300 µs.

### R8. No motion until the position has been set

- **Behaviour:** while the home state is not 2, every order other than "stop" gives a new fault, proposed number 70. It sets the wind-down counter to 0. The order of the start tests is 63 (lock), then 69 (guard), then 70. It must not overwrite a fault that is already shown.
- **Where:** `ISR_ExtNotAlive()`, beside R5. The value exists: `position_.homed` in `fw/motor_position.h` (list at `:325-335`).
- **Value, tolerance:** exactly 2.
- **What sets it:** the host writes a position to register 0x130 ("nearest") or 0x131 ("exact"). **Use 0x130 at the joint.** It moves the reading by whole motor turns only, so a slipped magnet still shows in the later fit check. 0x131 would overwrite that evidence.
- **Trap 1:** 0x130 is ignored without an error if the drive has no absolute angle source (`:455-467`). So the host must read the home state back.
- **Trap 2:** any write to the settings groups `motor` or `motor_position`, and any change of an AUX setting, sets it back to 0 (`:377-395`, `:534-537`). So all settings work comes before the position.
- **Trap 3:** if `motor_position.output.reference_source` is set, the drive reaches 2 by itself (`:965-979`). In our joint the joint sensor belongs to the stop board, so this setting stays −1. The host compares it (H2).
- **Reason:** the lock opens on any stop. Then a drive that has lost its turns obeys in a wrong frame, 24° for each turn. Neither the host nor the stop board prevents this today.
- **What it does not catch:** a position that was set wrong by whole turns. Only the memory check in [start-sequence](start-sequence.md), requirement 9, looks for that.
- **Source:** patches/SECOND, "Clashes settled": a stop opens the lock with the position unknown. Making the drive refuse is a proposal from the review of this page. It has had no vote.
- **Failing test first:** emulator with R1 and R2. Turn 3 motor turns, reset by pin, send a stop, then order the old position. Without R8 the joint should move 3 × 24° = 72°. With it: fault 70 and no gate switching. Then set the position and repeat: it must run.
- **Timing cost:** in the 5 to 10 cycles of R5.
- **Interaction:** if the angle is lost while the motor turns, 70 may stand where the maker's own angle fault would have stood. Both switch off.

## Switching off: which faults act at once

**Every fault of ours should stop the switching in the same step, whatever the settings say.** Today this is not so.

- After a fault the maker's code first brings the current to zero. With the delivered `servo.cooldown_cycles` 256 it goes on switching for 256 − 64 = 192 steps, which is 192 / 20,000 = **9.6 ms** (`fw/bldc_servo_structs.h:694-695`, `fw/bldc_servo_control.h:1565-1572`).
- With the value 64 the outputs go off at once. Our model uses 64 (`joint/outside/data.py`).

| Fault | Sets the counter to 0 today | Proposed |
|---|---|---|
| 65 gate guard, 66 stop wire, 68 current check, 74, 75 | yes | keep |
| 63 locked | no, but the counter is 0 after a restart | keep |
| **64 main loop stuck, 67 permission over** | **no** | **set it to 0** |
| 69 guard missing, 70 no position | new | set it to 0 |
| The maker's own faults | no | leave; the host checks the setting is 64 (H2) |

- **Reason for 64 and 67:** the health pulse stops in the same step, so the brake is closing anyway. With our setting of 64 nothing changes. Only a lost setting makes a difference, and then it is the safer one.
- **Price:** the winding current runs out through the transistors' diodes into the supply, without control. That already happens with the setting at 64.
- **Test:** each fault with the setting at 256. Expect no switching after the step that shows the fault. Today 64 and 67 should switch on for about 9.6 ms.
- **Evidence:** code reading, high confidence. The change for 64 and 67 is our proposal, not reviewed.

## Calibration without an override

The maker's calibration turns the motor with modes that R5 and R8 refuse. The proposed way round needs no extra code:

1. Load the maker's program. Calibrate, on an unloaded motor.
2. Load ours with the maker's tool. It reads all settings as text first and writes them back afterwards (`moteus_tool.py:1364-1391`, `:1443`).
3. Write our guard settings and save. Going through the maker's program loses them, because it does not know them. Until they are back the drive gives 69, which is the safe side.
4. Compare the whole list (H2).

- **Price:** two program loads for each new calibration.
- **Unverified:** that all calibration values come back exactly. Open question 4 tests it before anyone relies on it.

## The start order, and duties outside the drive

The firmware is safe only with these. Their exact form belongs to the specifications of the start sequence and the stop board. **None of H1, H4 or H7 exists in code today.**

| # | Who | Duty | Why |
|---|---|---|---|
| H1 | Host | After every drive start, no motion. Send a stop, compare settings, set the position, **read 0x1e1 and 0x00c and log them**. Send no motion while bits 8 or 12 to 15 are set or the home state is not 2 | A motion order gives 63, 69 or 70. Once its watcher is warm (150 ms), the stop board answers a fault in READY with a reset. The person then sees "drive fault" at every start and never the reason |
| H2 | Host | Compare the settings with the file and refuse a difference. Include every guard, `servo.cooldown_cycles` 64, the three aux1 settings, `reference_source` −1, and an n1 revision of at least 1 | `openstack/path/conf.py` compares listed names only |
| H3 | Host | **Compare, do not write, at a start.** Settings are written and saved once, at set-up. If one must be written, do it before the position, and begin again | Writing at each start would hide a damaged save. Writing some groups also wipes the position (R8, trap 2) |
| H4 | Host | Write the position to 0x130 after **every** restart, then read back home state 2 | `bot.py` does not do this. It shifts a zero offset inside the host, and only while `_homed` is false. A search of `openstack/` and `joint/` found no use of 0x130 or 0x131 |
| H5 | Host | Only position and stay-within modes, always with a time limit | Current, zero-velocity, PWM and voltage modes ignore silence (`fw/bldc_servo_control.h:1805-1808`) |
| H6 | Host | No joint uses address 1 | A damaged drive falls back to it |
| H7 | Stop board | In the new state **PROVE**: stop wire open, and a drive fault is no reason to reset. Close the wire only when home state 2 is seen, then enter READY and count the motor turns afresh | Today's board has no such state. It closes the wire as it releases the reset |
| H8 | Host and board | Prove the stop wire at every start, as in start-sequence, requirement 10: with the wire open, one "hold" order must give fault 66 and no pulse | R5 shows that the wire *was* open. This shows that it stops the drive |

- **H7 catches a forgotten position, not a wrong one.** The board works out the turns from the drive's own report (`stopboard.c`, `w->turns`). A position set wrong by whole turns fits that sum perfectly.
- **How the board sees the home state:** it is in the drive's reply only if the host asked for it. Our host asks in two of its four request forms (`drive.py`, `k & 2`). The board's reader accepts the register but ignores it today.
- **If the home state never becomes 2,** the start ends after a time limit with the brake closed. PROVE needs a limit of its own; today's 10 s limit belongs to READY.
- [start-sequence](start-sequence.md) is under review too. If it changes, its wording of PROVE wins.

## States and timing

| State | Enters when | Motor | Health pulse | Leaves when |
|---|---|---|---|---|
| Reset | Pin low | Off, pins float | none | Pin rises, 0.9 to 8.0 ms |
| Locked | Program starts | Off | none | A stop arrives |
| Stopped, not ready | A guard is missing, the stop wire was never open, or no position | Off | none | All present |
| Stopped, ready | All present | Off | none | Motion order |
| Waking | Motion order | Off | none | Driver chip awake and current zero measured |
| Running | Zero measured | On | every control step | Stop or fault |
| Fault | Any rule | Off in the same step for our faults, once 64 and 67 are changed | none | Stop received |

| Event | Time | Kind of number |
|---|---:|---|
| Program start to answering the bus | 15 to 27 ms | our emulator |
| Driver chip woken | 3 to 5 ms | code reading |
| Current zero, 256 steps at 20 kHz | 12.8 ms | hand sum |
| Release to first gate switching, lock open, 20 kHz | 32 to 55 ms | hand sum |
| Stop board's motion watcher awake after release | 150 ms | code reading |
| Motor control frozen: outputs off | 0.2 ms | our emulator |
| Main loop stuck: fault 64 | 30 ms limit, 35 to 43 ms seen | our emulator |
| Host silent: permission ends | 20 ms after the last order | setting |
| Pulses end: stop board resets the drive | 3.5 to 4 ms | code reading |
| Brake grips after the order | 24 to 32 ms | our estimate |

32 to 55 ms is 0.9 + 15 + 0 + 3 + 12.8 to 8.0 + 27 + 2 + 5 + 12.8. The follow-up page's 59 ms uses 15 kHz.

## What fails, who notices, what happens

"Drive" means after these changes.

| What fails | Who notices | What happens |
|---|---|---|
| Host streams motion during release | Drive, fault 63 | Motor stays off. Once warm, today's stop board resets again. A person must ask for a new start |
| Host sends a stop but no position | Drive, fault 70 | No motion |
| **Position set wrong by whole turns** | **Nobody in the drive or in H7** | The joint may be wrong by 24° a turn. Only the memory check can catch it |
| Stop to all drives at once (address 0x7f) | Drive, fault 70 at the next motion order | All locks open, but no motion without a position |
| Stop wire setting lost | Drive, fault 69 | No motion |
| Stop wire shorted to ground before the start | Drive, fault 69; H8 | No motion |
| Stop wire shorted to ground while running | Nobody until the next start | The stop board still has the reset and the brake |
| Health wire setting lost | Drive, fault 69; stop board, no pulse | No motion, brake shut |
| Serial port left on at aux1 | Drive, wires refused | Motor stays off |
| Current check changed from 2 to 20 | Host comparison only | Drive runs with a weak guard if H2 is skipped |
| `servo.cooldown_cycles` back at 256 | Host comparison only | Our faults still act at once. The maker's own go on switching for 9.6 ms |
| Whole settings group lost at an update | Drive 69, host comparison | No motion |
| Mistyped read | Drive, error answer | That read, and the rest of that frame, is lost |
| Permission placed after a refused read | Drive, fault 67 | Motor off, brake closes |
| NaN in the voltage or speed | Drive, fault 74 or 75, once the rules are on | Motor off, brake closes |
| Program runs but the angle is wrong | None of these changes | Outside watcher only |
| Failed transistor | None of these changes | Supply cut only |

**New ways to fail that we add:** a healthy drive that refuses to start (63, 69 or 70); **new drive firmware with an old stop board, which never starts**; a false trip of rule 74 or 75; an old script that reads or writes our registers in the wrong type.

## Cost

| Item | Cost | Basis |
|---|---|---|
| Parts | none | |
| Settings groups | none | R5 and R7 use groups that exist |
| Fast memory | a few bytes. Free now: 1,872 (`first`), 1,472 (`joint`), 32 (the two paused images) | stored builds. Put new code in ordinary memory |
| Program text | about 150 lines of firmware and as many of tests | our estimate |
| Control step | R5 and R8: 5 to 10 cycles. R7b, if needed: about 30 | our estimates |
| Emulator time | 4 to 27 s a case in stored joint runs. About 60 cases: 4 to 27 minutes, builds extra | `joint/image/results/levels.json` |
| Two program loads per calibration | minutes, not timed | |
| Stop board and host changes, step 5 | **not estimated here** | they belong to the other specifications |
| Hours of work | **unknown.** Nobody timed the earlier patches | record it at step 1 |
| Bench | bare board, SWD programmer, oscilloscope, a hand switch for the stop wire; later an unloaded motor | |

## Deliberately left out

| Left out | Why |
|---|---|
| A bench pass that allows motion without guards | Calibration can use the maker's program. An override can be left on |
| A firmware check of the n1 revision | One line in H2 does it (R4) |
| A time limit for current mode in the firmware | H5 costs nothing, and permission covers that mode. Fell in review |
| A checksum over saved settings | H2 finds the same loss. Fell |
| A new meaning for the health pulse | It shows the mode, not torque. Correct the page only. Fell |
| Reflex direction, limits and retreat | It is off. Repair before first use. Fell for now |
| "Room" 0 for a hot winding | The "asked" rule acts first, at 50 A × 0.0351 Ω = 1.8 V. Fell |
| Current check at another factor | 2 times stays, with field weakening off |
| Motor sensor constant 3435 in the firmware | A setting does it: `servo.motor_thermistor_ohm` near 15,800 on the M8325s. Never do both ([heat/SECOND](../heat/SECOND.md)) |
| A gentle stop when the host goes silent | It needs a changed stop board first ([permission-time](../followup/permission-time.md)) |
| Oversampling and the self-check | Known faults of their own (PATCHREVIEW, hazards 5 and 15) |

## Open questions

| # | Question | Cheapest test | Load, priority |
|---:|---|---|---|
| 1 | Does the voltage write really miss its moment with the rules on? | The gate of R7b | Light to medium, 1 before the rules go on |
| 2 | 20 or 15 kHz? The limits of all three rules were chosen at 15. At 15 the deadline is 5,667 cycles, but ripple heating rises about 1.8 times | Repeat the false-stop count at 20 kHz. Work out ripple heat by hand | Heavy, 2 |
| 3 | Does a forgotten position really move the motor after R2? | First run of the R8 test. Expected 72°. No motion would mean R8 is not needed | Light, 1 |
| 4 | Do calibration values survive maker's program → ours → maker's program? | Emulator or bare board: compare the full settings text before and after. Expected: only our own groups differ. If not, an override comes back | Light to medium, 1 |
| 5 | Can a one-time fault be lost while the driver chip wakes? The maker's code writes "calibrating" without looking again ([wires](../patches/wires.md), finding 10) | Plant a gate-guard fault in that 16 µs window. Repair: write only if the mode is still "enabling" | Light, 2 |
| 6 | Should our program refuse PWM, voltage, current and zero-velocity orders altogether? With calibration done in the maker's program nothing of ours seems to need them | List which maker's tools use them | Reading, 3 |
| 7 | A broken motor sensor reads about −40 °C, and the drive never cuts. Add a fault for it? | Bare x1, no motor, input open: read register 0x00a | Hardware, 2 |
| 8 | Which base version? Our wires need `dfd74db`. The maker has since repaired a size check for very long bus messages | Read that one change against our copy | Reading, 2 |
| 9 | Does a real chip lock after a real pin reset? | The card below | Hardware, 1 after step 1 |
| 10 | What do the outputs do with a NaN voltage? | Emulator: plant one, log the timer values. Then a bare board | Light, 3 |
| 11 | Do the new drive program and a stop board with PROVE start together? They were never run as a pair | Board program against the patched drive in the emulator. Expected: a healthy start reaches RUN; each left-out host step ends with the brake closed | Medium, 1 in step 5 |

## Experiment card: step 1 on a bare board

- **Question:** do the lock, the start report, the guard fault and the position rule work on a real chip?
- **Why it matters:** everything so far is an emulator that once gave the wrong answer here.
- **Method:** no motor fitted, supply limited, stop wire on a hand switch to ground. Load `first.patch` with R2, R3, R5 and R8. Stream position orders. Restart by reset pin **80 times**, and by power, by software command and by a planted freeze (a test build) 20 times each. Then remove one wire setting at a time, start once with the stop wire already grounded, and start once without a position. Without a magnet 0x130 may be ignored, so use 0x131 here.
- **Expected by hand:** 140 of 140 restarts give fault 63 and no gate switching. Each missing wire setting, and the wire never opened, gives 69. No position gives 70.
- **Would change our minds:** one gate switching before a stop, or a reset flag in 0x1e1 that does not match the planted cause.
- **What it cannot show:** 0 of 80 still allows about 3 / 80 = 4% for the reset pin (95% confidence), and 0 of 20 allows 3 / 20 = 15% for each other cause. The pin gets the most tries because it is the case that fails today and the one our stop board uses.
- **Load:** hardware. **Priority:** 1, after the emulator tests.

## Sources opened for this page

| Source | Used for |
|---|---|
| [patches/SECOND](../patches/SECOND.md), its three reviews, [REVIEW](../patches/REVIEW.md); [field/SECOND](../field/SECOND.md), [SECOND-2](../field/SECOND-2.md); [heat/SECOND](../heat/SECOND.md) | What survived |
| [lock-after-reset](../followup/lock-after-reset.md) and its review; [permission-time](../followup/permission-time.md), first half | R2, R3, 20 ms |
| [start-sequence](start-sequence.md) and its review, in part | PROVE, compare or write |
| `joint.patch`; `first.patch`, `motor.patch` in part | Every line number |
| moteus `dfd74db`: `bldc_servo.cc`, `bldc_servo_control.h`, `bldc_servo_structs.h`, `motor_position.h`, `moteus_controller.cc`, `moteus_hw.cc`, `firmware_info.cc`, `drv8323.cc`, `moteus_tool.py`, in part ([maker's repository](https://github.com/mjbots/moteus)) | Where each change goes; calibration |
| `micro_server.cc`, in part ([maker's repository](https://github.com/mjbots/mjlib)) | R6 |
| `studies/boardfirmware/fw/stopboard.c`, `decide.h` | Stop board behaviour |
| `openstack/interface/drive.py`, `bot.py`, `openstack/path/conf.py`; `joint/image/chip.py`, `settings.py`, in part | What the host does today |
| `joint/image/results/timing.json`, `levels.json`, `build.json`; `studies/image/results/timing.json`; `studies/patchreview/results/build.json` | Cycles, memory |
| [PATCHREVIEW](../../topics/PATCHREVIEW.md), [WEAKOUT](../../topics/WEAKOUT.md), [CURRENTCHECK](../../topics/CURRENTCHECK.md), [FAULTWIRE](../../topics/FAULTWIRE.md) in part | Go or no-go, limits, pins |

**Not opened for this page:** the ST manual itself, the finished program files, and the maker's current main branch. Those statements rest on the reviewed pages named beside them.

## Changed after review

The [review](drive-firmware-changes-REVIEW.md) made 21 points. I opened the code behind the disputed ones. All 21 led to a change.

| Point | Settled how |
|---:|---|
| 1 | **Accepted.** New R8: the drive refuses motion until the position is set. H7 no longer claims to catch a wrong position |
| 2 | **Accepted.** `bot.py` only shifts an offset in the host. H4 now names register 0x130 and says why not 0x131 |
| 3 | **Accepted.** Reading 0x1e1 before the first motion order is now duty H1 |
| 4 | **Accepted, and taken further.** 69 and 70 clear the wind-down counter. I propose the same for 64 and 67, so that no fault of ours depends on a setting |
| 5 | **Accepted with a warning that the review lacks.** Today's stop board closes the wire as it releases the reset, so the drive would never see it open and never start. The rule needs PROVE, or a hand switch on the bench |
| 6 | **Accepted: compare, do not write.** The code gives a second reason: writing `motor` or `motor_position` settings wipes the position |
| 7, 8 | **Accepted.** PROVE is named, and step 5 covers the stop board and the host |
| 9 | **Accepted.** The three aux1 settings are start values |
| 10, 11 | **Accepted.** R7 is split. The move happens only if the log shows a late write |
| 12, 13 | **Accepted.** A trip no longer hides an earlier cause, and a limit of 0 stays "off" |
| 14 | **Accepted.** The table leads with the longest healthy step: 497 cycles of room, not 691 |
| 15, 16 | **Accepted.** 80 pin resets; the seven flags are also set by hand |
| 17, 20 | **Accepted.** R4 is dropped and becomes a line in H2 |
| 18 | **Accepted.** Bits of guards that are not required read 0 |
| 19 | **Accepted on one condition.** The bench pass is gone, if open question 4 shows that calibration values survive |
| 21 | **Accepted.** `first`, `first-and-check` and `joint` go on; the two `motor` images are paused |
| R6 gap | **Accepted and widened.** All our registers accept writes as 32-bit integers only |

R8, the "seen open" rule, the counter change for 64 and 67, and the pause of two images have had no second vote.
