# The wire and permission patches hold up inside a control step, but not across a restart

> **Corrected 2026-12-23:** whether a second reset really wipes the lock (finding 2) is open. The reset pin may need 1 to 7 ms to rise ([REVIEW](REVIEW.md), A). [REPORT](REPORT.md) and [SECOND](SECOND.md) count where the pages differ.

**Desk review, read line by line. Nothing was run, built or measured.** Written 2026-12-23. Every timing below is from an emulator, a data sheet or a hand sum, as marked.

**The worst find is the restart lock.** After a restart our patch makes the drive wait for a stop command, but only if one of the chip's own watchdogs caused the restart. A restart by the reset lead, by a supply dip or by a software command leaves it unlocked. Our own stop board uses the reset lead. If the computer is still sending positions when the drive starts again, the drive obeys them, although it has forgotten which turn it is on. The stop board's program covers most of this by holding the drive in reset until a person starts it. A drive on a bench has no such cover.

**Four more things should change before a loaded joint:**

1. The stop wire is still dead for a moment after an AUX setting changes. Fix 0101 made that short. It did not remove it.
2. The health wire reports the drive's *mode*, not its torque. A drive told to make no torque still says "healthy".
3. The contact reflex has no setting for the direction of the force sensor, accepts force limits that can never be reached, and pushes against the brake that its own trip closes.
4. One message, "stop", clears every lock at once. A stop sent to all drives also unlocks a drive that has just lost its position.

**What held:** I found no race that leaves the motor on with the stop wire open and correctly set up. The order at start-up is safe. A half-written settings page fails towards "brakes closed".

## Terms

- **Control step:** one run of the code that sets the motor voltages, every 33 to 67 µs. It interrupts the main loop.
- **Main loop:** the rest of the program: bus, settings, starting the driver chip.
- **Race:** a fault that appears only when an interrupt lands between two particular instructions.
- **Lock:** our rule that a restarted drive stays off until the computer sends a stop.
- **Permission (lease):** the right to make torque, which ends unless renewed.
- **Reset lead:** the wire from our stop board to the processor's reset pin (NRST).
- **Reset flags:** bits in the chip that say what caused the last restart (register `RCC_CSR`).
- **Brown-out:** the supply dips so low that the chip restarts.

Line numbers `J:n` are lines of `independent/commercial/joint/image/combined/joint.patch`. Files `fw/...` are the maker's, moteus `dfd74db`, in `independent/commercial/vendor/moteus/`. The lines quoted for findings 1 and 2 are also in `first.patch` and `motor.patch`, those for finding 5 in `motor.patch`.

## What it would change in our design

| # | Change | Size | Before |
|---:|---|---|---|
| 1 | Start locked after **every** restart. Keep a copy of the reset flags in a readable register | about 3 lines | anything that moves |
| 2 | The control step itself checks that the stop pin is still an input. If not, it counts as open | about 2 lines, one more register read per step | a loaded joint |
| 3 | Unlock with a number the drive gave out at this start, not with any stop | about 10 lines | a robot with a stop-to-all message |
| 4 | Reflex: a direction setting, refusal of unreachable limits, no retreat when a health wire is set | about 6 lines | any use of the reflex |
| 5 | A longest permission, refused above it. Whole numbers of 32 bits only | about 4 lines | a loaded joint |
| 6 | Computer reads the settings back at every start and compares them, before it opens a brake | robot program | a loaded joint |
| 7 | Pages: say that the health wire means "mode is on", not "torque is right" | text | now |

Changes 1 and 2 belong in the first set. **I would not call that set ready for an unloaded motor under a streaming computer until change 1 is in.** A bare board is not affected. This is a review opinion, not approval to program a board.

## Findings

### 1. The restart lock misses the reset lead, a supply dip and a software reset

- **Claim:** `locked_` is set only from the two watchdog flags (J:879). A restart from the reset pin, a brown-out, power-on or the maker's `d reset` command starts unlocked.
- **Value:** 2 of the 7 flagged causes lock. The missed ones include pin, brown-out and software.
- **Consequence, by hand:** with the 15:1 gear, one lost motor turn is 360° / 15 = 24° at the output. With the hand 0.4 m out that is 0.4 m x 0.419 rad = 0.17 m. In an earlier emulator run the drive turned three whole motor turns after a reset ([RESETSTOP](../../topics/RESETSTOP.md), rule 1). On this joint three turns would be 72°.
- **Why the other guards do not help by themselves:** the computer sends permission with every order, so permission comes back too. The stop wire helps only while it is open. After a supply dip that restarts only the drive, it is still closed.
- **What does cover it today:** a restarted drive sends no pulses for a while, so the stop board should notice. Its written program then holds the drive in reset until a person starts it again (`studies/boardfirmware/fw/decide.h`, state `S_RESET`), and the start rules set the position first. That is one layer. It does not exist on a bench without the stop board. And when the board lets go of the reset lead, the drive is unlocked, so only the robot program stands between it and an old order.
- **Source:** J:875-892; RM0440 Rev 9, 7.1.2 and 7.4.28 (flags); `fw/board_debug.cc:979`.
- **Evidence:** code reading, our emulator for the three turns. **Confidence:** high, the condition is one line.
- **Affects:** `studies/image/patches/0001`, `first.patch`, `motor.patch`, `joint.patch`, WATCHDOG.md, PATCHREVIEW.md.

### 2. In our recommended set-up a second reset wipes the lock

- **Claim:** the patch clears the reset flags as soon as it has read them (J:880). If the stop board then pulls the reset lead, the next start sees only the pin flag and is unlocked.
- **Sequence:** the drive freezes. Its watchdog restarts it after 0.24 to 0.29 ms. The stop board sees no pulses, closes the brake, asks the drive for 3 ms, and gets no answer, because the drive needs 15 to 18 ms to answer. It resets the drive.
- **By hand:** the second reset comes about 3 ms after the first. The flags are read right after the clock is set up, early in those 15 to 18 ms. I did not find a time for that point, so "before 3 ms" is likely, not shown.
- **Source:** J:875-885; STOPBOARD.md "How a stop runs" rule 1; WATCHDOG.md "After a reset"; RM0440 7.4.28: a system reset does not clear these flags, only a power reset or software does.
- **Evidence:** code reading plus our emulator times. **Confidence:** high for the mechanism, medium for the timing.
- **Fix for 1 and 2:** `locked_ = true` at every start, and store the flags for reading. **Cost:** the computer must send one stop after power-on. Of the maker's 12 Python examples, 7 contain a stop. An example that sends motion without one would report fault 63.

### 3. VESC has the same gap

- **Claim:** VESC, another open drive, also reports a fault only after a restart by its watchdog. It does keep a copy of the flags, which ours does not.
- **Source:** `vendor/bldc/timeout.c:181-185` and `motor/mcpwm_foc.c:580-585`.
- **Evidence:** code reading. **Confidence:** high for these lines; I did not trace what VESC does after a pin reset.
- **Meaning:** a common practice, not proof that it is enough. The maker's current moteus main program reads no reset flags and starts no watchdog (read today).

### 4. After an AUX change the stop wire still reads "run" for a moment

- **Claim:** changing an AUX setting makes the pins analog at once (`fw/aux_port.h`, end of the reset block in `HandleConfigUpdate`). An analog pin reads 0, and 0 means "run". Our check runs only in the main loop, once a millisecond (J:97, J:1070-1078). Until then `refuse_` is not set.
- **Value:** normally about 1 ms plus the time of the settings command. At most about 30 ms: a main loop stuck longer trips the watchdog's fault 64.
- **Second detail:** inside that check `refuse_` is set and, if the pin is found again, cleared a few lines later in the same call. So the "refuse" state exists for microseconds, not "until they are back".
- **How bad:** low on its own. Settings are changed by a person or a tool, and the health pulse ends at the same moment, so the brakes close. It matters if only the stop wire is fitted.
- **Fix:** let `ISR_MustStop` read the pin's mode bits as well as its level.
- **Evidence:** code reading. **Confidence:** high. **Affects:** `patchreview/patches/0101`.

### 5. The reflex cannot be told which way the sensor points, and can be set so that it never trips

- **Direction:** the retreat current is `-copysign(retreat_A, force)` (J:804). `copysign` keeps only the size of `retreat_A`, so a negative value changes nothing. A negative `force_scale_N` is refused as a bad setting (J:733-737). If the sensor's sign is opposite to the motor's, **the retreat pushes further into the contact**, and no setting of ours corrects it. Swapping the sensor's signal wires would.
- **Unreachable limit:** the reading runs from 0 to 1. With the default zero of 0.5 and scale of 100 N, the largest force it can show is (1 - 0.5) x 100 = 50 N. A limit of 60 N is accepted and never trips. Fix 0102 refuses a missing limit, not an impossible one.
- **Dead sensor:** with the same defaults a reading of 0 means -50 N. That trips any limit below 50 N, which is the safe side.
- **Evidence:** code reading and hand sum. **Confidence:** high for the code. Whether a given sensor is reversed depends on its wiring.
- **Affects:** `image/patches/0003`, `patchreview/patches/0102`, PATCHREVIEW.md hazards 11 and 13.

### 6. A retreat works against the brake that it causes

- **Claim:** at a trip the health pulse stops at once, retreat included (J:127). The stop board then closes the brake.
- **By hand:** pulses are missed after 0.17 to 0.29 ms and the brake grips after 24 to 32 ms. A 50 ms retreat then pushes against a gripped brake for the last 50 - 32 = 18 ms to 50 - 24 = 26 ms.
- **Choice:** either no retreat on joints with a health wire, or a retreat well under 24 ms. Letting the pulse go on during a retreat is worse: it would hide a trip.
- **Source:** J:127, J:761-782; STOPBOARD.md inputs `health_lapse` and the brake table. **Evidence:** code reading, our simulation, hand sum. **Confidence:** high that they conflict, medium for the times.

### 7. The health wire reports the mode, not the torque

- **Claim:** the pin changes in four modes: current, position, zero velocity, stay within bounds (J:1124 and `kHealthy`). Nothing looks at the current itself.
- **Examples that still pulse:** a current order of 0 A; a position order with its torque limit at 0; a drive that is limiting its current because it is hot. In each the load can sink with the brakes held open.
- **What covers it:** the stop board's rule for motion that was not ordered, after 12 ms in our simulation.
- **Evidence:** code reading. **Confidence:** high for the first example. The other two I read less far, through the maker's limits. **Affects:** FAULTWIRE.md line 45.

### 8. "Stop" is also the key to every lock

- **Claim:** any command with mode 0 clears the restart lock (J:65, J:892). It also clears faults 64 to 68, 74 and 75, as in the maker's design. A stop sent to all drives does this everywhere.
- **Scenario:** one drive restarts and locks. The robot program sees an error and sends "stop" to all, then resumes. The lock is gone, and nobody noticed that the turn count was lost.
- **Fix:** the drive counts its starts or makes a number at each start. The computer must read it and write it back. Until then the robot program must check fault 63 *before* it sends a stop.
- **Evidence:** code reading. **Confidence:** high for the code, medium that a robot program would do this.

### 9. Permission: too long, wrong number type, and not for every mode

- **Too long:** the length is the low 16 bits, so up to 65,535 ms. Our design uses 20 ms. A mistake can be 3,277 times too long, and nothing refuses it.
- **Negative short numbers:** the register accepts every number type (J:1242). A -1 sent as 8 or 16 bits becomes all ones: a permission of 65.5 s.
- **Decimal numbers:** a 32-bit float holds 24 exact bits. With trip number 0x2000 and 20 ms the value is near 2^29, where floats are 64 apart, so 20 becomes 0. That is the safe side, but 40 becomes 64.
- **Not every mode:** the check applies only when current control runs (J:278). The maker's raw voltage modes, which the bus can order, make torque without permission. The health wire is silent in them, so the brakes stay closed. The comment in our header, that no current is made at all without a lease, is too strong.
- **Our own programs are not affected:** `joint/image/chip.py`, `image.rs` and `review.rs` send 32-bit whole numbers.
- **Evidence:** code reading and hand sums. **Confidence:** high.

### 10. One rare race while the driver chip starts

- **Claim:** `PollMillisecond` reads the mode, spends time talking to the driver chip, then writes "calibrating" without looking again (`fw/bldc_servo.cc`, `PollMillisecond`). A fault that a control step set in between is overwritten.
- **Which faults:** the lock and an open stop wire are checked again in every step, so they come straight back. A fault that is reported once, such as the gate guard's 65, is lost. So is a stop wire that opened and closed again within that moment.
- **Worst result I can construct:** if the zero-current check also happens to pass, the driver chip is off while the program goes on to a running mode and pulses. There is no torque, and the brakes are open.
- **By hand:** the window holds one 16-bit message to the driver. At the 1 MHz set in `fw/drv8323.cc` that is 16 µs plus a little, once per start.
- **Origin:** the race is the maker's. Our patches add new faults that can fall into it.
- **Fix:** write the new mode only if it is still "enabling", with interrupts off. `Fault()` in the same file already works that way.
- **Evidence:** code reading. **Confidence:** high that the window exists, low that it will ever be hit.

### 11. The two readings of the stop wire are not independent

- **Claim:** the wire is read once per control step, always at about the same point of the switching period. Up to 30 kHz, one step is one period. Noise from the motor's switching therefore looks the same in both readings.
- **Result:** "two in a row" filters rare random noise. It does not filter noise that repeats with the switching.
- **Pull-up:** the chip's own is 25 to 55 kΩ (DS12288 Rev 6, 40 kΩ typical). PATCHREVIEW.md asks for an extra resistor. **It must sit at the drive's end of the cable.** At the stop board's end, a broken wire would leave only the weak one.
- **Evidence:** code reading and data sheet. **Confidence:** high for the timing, unknown for real noise.

### 12. A cut-off settings save fails safely for the wires, with one small hole

- **Claim:** settings groups are written in the order in which they were registered (`mjlib` `pool_map.h`, `persistent_config.cc`). `ext_wire` comes after the motor limits, the checks and the permission. If power fails before it is written, the wires return to "not used": no pulse, so the brakes stay closed.
- **A damaged number:** pin number 0xFFFFFFFF finds no pin. For the stop wire that means refused, motor off. For the health wire it means no pulse.
- **The hole:** only `id` and `can`, two very small groups, come after `ext_wire`. If the cut falls there, the wires work but the drive answers to **number 1**, the maker's default. It would then obey orders meant for joint 1. This is a small part of a save of about 0.1 s.
- **Fix:** compare each drive's own serial number (`uuid`) at every start. Never save on a loaded joint, as PATCHREVIEW.md says already.
- **Not covered:** the unreadable flash word of PATCHREVIEW.md hazard 9.
- **Evidence:** code reading. **Confidence:** high for the order, medium for what a real chip leaves behind.

### 13. Protections can be switched off while the motor runs

- **Claim:** `conf default`, `conf load` or `conf set` take effect at once, motor on or off (`persistent_config.cc`, `Default`, `DoLoad`, `Set`). After `conf default` the stop wire is unused, permission is not needed and the current check is off. No fault is reported.
- **What covers it:** the same command ends the health pulse. A single `conf set ext_reflex.require_lease 0` does not: the pulse goes on.
- **On n1 and x1** the lost settings also give the two wire pins back to the serial port, which is the maker's default there (`docs/reference/configuration.md:497-500`). The stop board must therefore demand a steady pulse rate, not just some edges.
- **Evidence:** code reading. **Confidence:** high. **Affects:** COMMISSIONING.md: add a read-back at every start.

### 14. The brown-out level is probably the lowest one

- **Claim:** the chip's lowest brown-out setting restarts it at 1.60 to 1.69 V falling, about half of its 3.3 V. The highest setting is 2.76 to 2.86 V. I found nothing in the maker's `fw/` that sets it. What the maker programs at the factory is unknown.
- **Why it matters:** between 3.3 V and that level the program runs on. The current and voltage readings use the same supply as their yardstick, so they would shift with it. How fast a real board passes through this range is unknown.
- **Source:** DS12288 Rev 6 Table 19; RM0440 option byte `BOR_LEV`. **Evidence:** maker's specification and code search. **Confidence:** medium.

## What I checked and found sound

| Question | Result |
|---|---|
| Motor on before the wire settings are used? | No. The wires are set up earlier in the same millisecond call that starts the driver chip (J:97 comes before `StartEnable`) |
| Settings loaded late? | No. `Load()` runs before the control interrupt starts (`fw/moteus.cc`) |
| Pins before set-up | PA15 has a pull-up and reads "stop"; PB3 floats (RM0440 9.3.1). The health pin becomes an output at 0. The stop board's 1 kΩ to ground holds it before that |
| Stop during a stuck main loop | Works. It is read in the control step |
| Stop with a position order still waiting | Stays off. A fault is left only through a stop |
| Unlock and new order swapped by timing | Safe side. If stop and order arrive within one step, the fault stays |
| Trip at the moment of renewal | Fixed. `Arm` tests the trip with interrupts off (J:746-757) |
| Gate guard fires inside a control step, which then turns the outputs on again | Possible for at most one step. The next step sees the flag and reports 65 |
| Switching off at once, without first bringing the current to zero | The driver chip wants its inputs low within 40 µs of "enable" falling (DRV8323 p. 51). The all-off line follows a few instructions later. The high-side inputs follow at the next timer update, at most 33 µs at 15 kHz |
| Update program and the watchdogs | Entered from a fresh start, with no watchdog running |
| Loading over SWD while a watchdog runs | OpenOCD's `program` begins with a reset, which ends the watchdogs |

One theoretical point: the pin's address is an ordinary variable and its mask is `volatile` (J:1103-1104). The language lets a compiler swap the two writes. One control step could then read a wrong address, without harm to the outputs. I did not look at the finished program.

## Contradictions with our pages

| Page | It says | The source says |
|---|---|---|
| `topics/WATCHDOG.md:145` | After a reset it stays off and reports fault 63 | Only after a *watchdog* reset (J:879). RESETSTOP.md's rule 1 describes the other case correctly |
| `topics/PATCHREVIEW.md:87` | Watchdogs with fix 0104: go for an unloaded motor | Finding 1 should come first if a computer streams positions |
| `topics/PATCHREVIEW.md`, hazard 1 | Answered by fix 0101 | Shortened from "for ever" to about a millisecond (finding 4) |
| `patchreview/patches/0101`, header | Until the pins are back the motor may not run | The refusal starts only at the next main-loop check, and is cleared in the same call |
| `topics/PATCHREVIEW.md`, hazard 13 | Fixed: no torque | Fixed for a missing limit, not for one that cannot be reached |
| `topics/FAULTWIRE.md:45` | Pulses only while making commanded torque | Pulses while in one of four modes |
| `image/patches/0003`, comment | Without a lease no current is made at all | Raw voltage modes are not covered |

## What remains unknown

- How a real chip sets its flags when a watchdog reset and the reset lead overlap. ST says internal resets also pull the reset pin low for at least 20 µs, so the pin flag may appear with the others.
- Whether the stop board can see that 20 µs pulse and so notice a drive that restarted itself. The board adds 0.1 µF to that line.
- The time from restart to the line that reads the flags.
- Real noise on the stop wire, at the moment it is read.
- The brown-out setting on delivered boards.
- Two chip errors our patches do not handle: a lost first write to memory after a reset (ES0430 2.2.6) and random backup registers after power-on (2.2.5). ST's cure for the first is one dummy read per memory block. More watchdog resets give it more chances.
- Whether others have reported a moteus obeying a streaming computer after a restart. One web search found no report. That is a weak search, not proof.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Restart lock, every cause.** Question: does the drive move after each kind of reset under a streaming computer? Why: findings 1 and 2. Method: emulator, position orders with permission every 2 ms, then reset by watchdog, pin, software and power, and by watchdog followed by the pin 1, 3 and 10 ms later. The emulator must model the flags as RM0440 7.4.28 does. Expected by hand: only the plain watchdog reset stays off. The pin after 3 ms moves. Would change our minds: any other row staying off. Load: light to medium. **Priority 1.**

**B. The same with the lock always on.** Expected: no row moves until a stop, and fault 63 in all. Would change our minds: the maker's own tools no longer working. Load: light. **Priority 1.**

**C. Stop wire during AUX changes.** Question: how long is it dead? Method: emulator, wire open, change `aux1.pins.0.pull` on a holding motor at 100 random moments, record the first step that sees "stop". Expected: up to about 1 ms plus the command's own time, never over 42 ms. With the mode check in the control step: at most two steps, 133 µs on x1. Load: light. **Priority 2.**

**D. Reflex direction and range.** Method: our header on a computer. Give a force of each sign with `retreat_A` of +3 and -3, then a limit of 60 N on a 50 N range. Expected: both signs of `retreat_A` give the same retreat, and the last case never trips. Load: light. **Priority 2.**

**E. Reflex with the brake.** Method: the virtual joint, a trip at contact, retreat of 0, 10, 20 and 50 ms, health wire fitted. Expected: beyond 24 to 32 ms the retreat adds winding heat and no motion. Would change our minds: less contact force with 50 ms than with 20. Load: heavy. **Priority 3.**

**F. Overwritten fault at start.** Method: emulator, set fault 65 at each instruction between the mode read and the mode write. Expected: the fault is lost and the mode becomes "calibrating". Load: light. **Priority 3.**

**G. Supply dip on a bare board.** Method: motor not connected, bench supply, slow and fast dips of the logic supply. Read the reset flags and the program's voltage reading. Expected: restart near 1.6 to 1.7 V if the level is the lowest. Load: hardware, no motor and no joint. **Priority 3.**

## Sources opened

| Source | What I read |
|---|---|
| `joint/image/combined/joint.patch` | All of it. The watchdog, wire, permission and hook parts line by line; the current rules only where they share code |
| `patchreview/patches/0101`, `0104`; `patchreview/build.py`; `joint/image/build.py`, `settings.py`, `shim/` | Fixes, order of the patches, settings, host stand-ins. `0102` and `0103` were not opened by themselves; `0102` is inside `joint.patch`, `0103` is not and was not reviewed |
| `patchreview/combined/*.patch` | Searched for the lines of findings 1, 2, 4 and 5 |
| [moteus](https://github.com/mjbots/moteus) `dfd74db`: `moteus.cc`, `bldc_servo.cc`, `bldc_servo_control.h`, `aux_port.h`, `drv8323.cc`, `moteus_hw.cc`, `moteus_controller.cc`, `stm32g4_flash.h`, `moteus_hardfault_handler.cc`, `moteus_assert.cc`, `board_debug.cc`, `flash.py` | The parts that start, stop, lock, set pins or save |
| moteus `main` today: [moteus.cc](https://raw.githubusercontent.com/mjbots/moteus/main/fw/moteus.cc) | Through an automatic summary: no reset flags, no watchdog |
| mjlib `persistent_config.cc`, `pool_map.h`, `micro_server.h` | Load, save, defaults, order of groups, default number |
| VESC `timeout.c`, `mcpwm_foc.c` | Restart by watchdog |
| ST [RM0440](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) Rev 9, local copy | 7.1.2, 7.4.28, 9.3.1, 9.3.12, `BOR_LEV` |
| ST [DS12288](https://www.st.com/resource/en/datasheet/stm32g474ce.pdf) Rev 6, local copy | Tables 18 and 19, pull-up on NRST and pins |
| ST [ES0430](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) Rev 10, local copy | 2.2.3, 2.2.5, 2.2.6 |
| TI [DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf) data sheet SLVSDJ3D, local copy | p. 51 and 52, enable and sleep |
| OpenOCD [startup.tcl](https://raw.githubusercontent.com/openocd-org/openocd/master/src/flash/startup.tcl) | Through an automatic summary: what `program` does first |
| Our pages PATCHREVIEW, IMAGE, FAULTWIRE | Whole |
| Our pages WATCHDOG, RESETSTOP, STOPBOARD, BOARDFIRMWARE, FIRMWARE; `studies/boardfirmware/fw/decide.h` | Parts |

Every source I tried opened. The finished program file was not inspected.
