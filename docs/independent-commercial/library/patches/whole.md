# The combined image as one program: every guard except the watchdogs is optional, and nothing checks that they are on

> **Corrected 2026-12-23** after [the review](REVIEW.md) and [SECOND](SECOND.md). With our cooldown setting of 64 the outputs go off at once, not after 12.8 ms. The fault erased at start is not a closed path for a loaded joint. A dead robot computer is covered by the stop board. [REPORT](REPORT.md) counts where the pages differ.

**The main unguarded path is an ordinary one: a drive whose motor settings are present and whose guard settings are not.** The stop wire, health wire, permission, contact reflex and current check all start switched off. The program makes torque without them and reports no fault. Only the watchdogs need no setting, and our own [fault wire](../../topics/FAULTWIRE.md) page says never to run those alone on a loaded joint.

**Three more paths let the motor push with a guard missing:**

1. **Reset by the stop board, or a deep supply dip.** The restart lock ("stay off until the host sends stop") looks only for a watchdog reset. After any other reset, a computer that is still sending position commands gets torque back, and the drive has forgotten which motor turn it is on. Our stop board can also erase a lock that a watchdog reset had just set.
2. **Lost bus in current mode.** The maker's command timeout covers position and stay-within modes only. In current mode the drive repeats the last current for ever, and the health wire says "healthy".
3. **Voltage and PWM modes.** Permission and the reflex do not act there. The stop wire, watchdogs and current check do, if they are switched on.

**Power-up itself is sound.** If the settings are right, the watchdogs and stop wire are armed before the first torque is possible.

Everything here is code reading. Nothing was compiled, simulated or measured for this page. "The image" means `motor-and-check.patch` in `independent/commercial/studies/patchreview/combined/`, on moteus `dfd74db`. It is the largest repaired set. The older eight-patch image in [IMAGE](../../topics/IMAGE.md) is already marked "do not load".

## Terms

- **Host:** the robot computer that sends commands.
- **Permission (lease):** the right to make torque, which ends by itself unless the host renews it.
- **Current mode:** the host asks for a motor current directly (mode 9). **Position mode** is mode 10.
- **Settings group:** settings saved together under one name, such as `servo` or `ext_wire`.
- **Health wire, stop wire:** see [fault wire](../../topics/FAULTWIRE.md).
- **Restart lock:** our variable `locked_`. While it is set, any command except stop gives fault 63.

## What it would change in our design

In order of value. None of this is written or tested.

1. **Make "not armed" a fault.** Before any torque mode, check that the watchdogs run, both wire pins are in use, permission is required and the current check is on. Otherwise give a new fault. The safe answer must be the default, so that lost settings mean "no torque". A bench override must be typed on purpose.
   - Cost: the maker's calibration uses PWM and voltage modes, so it needs the override.
   - Put the override in an existing `ext_` group. The image already uses all 16 groups.
2. **Lock after every start, not only after a watchdog reset.** Set `locked_ = true` at boot. This also removes the race with the stop board. Cost: one stop message at each start. The maker's simple examples already send one.
3. **Refuse an absolute position until the drive knows its output position.** The drive already keeps this fact (`homed`). A stop message alone does not cure the wrong turn. Cost: a joint must set its position, or have an output sensor configured, first.
4. **Let permission cover all torque modes.** Test `torque_on()` instead of `current_control()` where fault 67 is set. Cost: calibration again needs the override.
5. **Until 1 to 4 exist, four rules for the host and stop board:**
   - Use position mode with zero gains and a feedforward torque, not current mode.
   - Read back every `ext_` setting and the wire test before each first torque, and refuse to start on any mismatch.
   - Keep the stop wire open during every reset and until the position has been set again.
   - Stop sending motion commands before a reset is released.

**This does not argue for a custom drive.** All four paths are missing rules in our own additions or settings. A custom program would need the same rules. It does argue against calling the image "guarded" because it was loaded.

## The seven walks

Lines marked P are in `motor-and-check.patch`. Other files are in `vendor/moteus/fw/`.

### 1. Power-up

| Step | What the source does | Guards |
|---|---|---|
| 1 | `Boot()` reads and clears the reset cause (P1440-1450) | Lock only if a watchdog caused the reset |
| 2 | Settings load. A group that is missing or has another layout is skipped in silence (`mjlib/micro/persistent_config.cc`, `DoLoad`) | Missing `ext_` groups mean "off" |
| 3 | The control interrupt starts, in mode "stopped" | None needed |
| 4 | The watchdogs start, before the main loop's first pass (P1784-1785) | Watchdogs armed |
| 5 | First millisecond task: the wire pins are set up, then any enabling goes on, in that order (P155-157) | Stop wire armed |

**Take away:** torque needs several passes of step 5, so the stop wire always wins the race. This path is closed.

### 2. First enable

1. The first torque command changes "stopped" to "enabling".
2. The driver chip wakes in about 4 or 5 millisecond tasks (`drv8323.cc:117-165`).
3. The current sensors are zeroed over 256 control steps (`bldc_servo.cc:57`). On x1 that is 256 / 15,000 per second = 17 ms.
4. The commanded mode starts. **No line asks whether any optional guard is on.**

**Take away:** this is where an "armed" check belongs.

### 3. Fault

1. The mode becomes "fault", and the health pulse ends in the same step.
2. For stop wire, gate guard and over-current (66, 65, 68) the outputs go off at once.
3. For 63, 64, 67 and the maker's own faults, the current loop first runs with a target of zero. That is 256 − 64 = 192 steps, 12.8 ms on x1. This holds for the delivered setting. Our setting `servo.cooldown_cycles` 64 makes it 0 ms.
4. Only a stop command clears the fault.

**Take away:** faults hold. But with the delivered setting, for up to 12.8 ms the current loop still controls the outputs. If its sensor is what failed, that is not "off".

### 4. Reset by the stop board while turning

1. The reset pin goes low. All outputs let go.
2. On release, `Boot()` sees a pin reset, not a watchdog reset. **The lock stays open.**
3. Stop wire low and commands arriving: the drive enables and obeys. [RESETSTOP](../../topics/RESETSTOP.md) saw three full motor turns in this case with the maker's firmware.
4. Stop wire open while a command arrives: fault 66 holds until a stop. This is why the wire should stay open.

**How soon could torque return?** About 15 to 27 ms to start (our emulator, two studies), plus 4 to 5 ms to wake the driver, plus 17 ms of zeroing. Sum: 36 to 49 ms, and the reset pin itself needs 1 to 8 ms more to rise. Our brake grips in 24 to 32 ms. So a brake ordered at the same moment should already hold, but the drive would push against it.

### 5. Supply dip

| Depth | What happens | Restart by itself? |
|---|---|---|
| Driver chip's supply below about 8.0 to 8.8 V on x1 (DRV8353S) | The chip turns the transistors off and pulls its fault line. Firmware gives a driver fault | No. Needs stop |
| Bus below 4 V, processor alive | Undervoltage fault (`bldc_servo_control.h:1790`) | No. Needs stop |
| Processor supply lost | Full restart, cause "brown-out" or power-on. **The lock stays open** | **Yes, if commands keep coming** |

**Take away:** the deepest dip is the only one that restarts by itself. The maker's x1 drawing shows a DRV8353S, and 8.0 to 8.8 V is that chip's own supply lockout. The c1 uses the DRV8323: 5.4 to 5.8 V. We did not trace what feeds the chip's supply pin on x1.

### 6. Firmware update

1. `d flash` switches the outputs off and restarts into the update program. The motor cannot push there.
2. After the new program starts, settings with an unchanged layout load again. **Coming from the maker's firmware, the motor settings load and all `ext_` groups are at "off".**
3. The maker's tool writes the old settings back. It prints lines that fail, then saves and restarts anyway (`moteus_tool.py:1300-1325`, `:1443-1460`).
4. Going back to the maker's firmware removes every guard and keeps the motor settings.

**Take away:** a spare or freshly updated drive runs the motor normally with five guards off.

### 7. Lost bus

| Last command | Permission off (default) | Permission on |
|---|---|---|
| Position, stay-within | Timeout mode after 50 ms in our settings. Mode 10 then holds position with no end. Health pulse ends | Fault 67 when permission ends |
| **Current** | **Same current for ever. Health pulse goes on** | Fault 67 |
| Zero velocity | Holds zero speed for ever. Health pulse goes on | Fault 67 |
| PWM, voltage, inductance test | Goes on for ever. No health pulse | **Goes on for ever** |
| Position with "no timeout" (NaN), the default for typed `d pos` commands | Goes on for ever. Health pulse goes on | Fault 67 |

**`first.patch`, the set we recommend loading first, has no permission in it.** There, only the "off" column applies.

## Findings

Every finding is **code reading** unless stated. Links: [moteus at dfd74db](https://github.com/mjbots/moteus/tree/dfd74db), [mjlib](https://github.com/mjbots/mjlib), [RM0440](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf).

**1. Five guards are off by default and torque does not depend on them.**
- Value: `health_pin = 0`, `stop_pin = 0`, `require_lease = false`, `ratio = 0`, no force or speed limit.
- Source: P1621-1622, P961, P585, P952-953. The enable path is `bldc_servo_control.h`, `ISR_MaybeChangeMode`.
- Confidence: high. The defaults are plain, and no test of them exists on the enable path.
- Affects: PATCHREVIEW, FAULTWIRE, STOPBOARD.

**2. The restart lock covers two reset causes only.**
- Value: independent and window watchdog. Not the reset pin, brown-out, software reset or power-on.
- Source: P1443. The causes have separate flags in RM0440 Rev 9, 7.4.28, p. 327.
- Confidence: high for the code. The real chip is untested.
- Affects: WATCHDOG, RESETSTOP, STOPBOARD.

**3. The stop board can erase the lock.**
- Value: a frozen drive resets itself after 0.2 to 0.3 ms. The stop board pulls the reset pin at about 4.0 ms (our simulation, STOPBOARD:167). `Boot()` clears the flags as almost its first act (P1444), so the second start sees no watchdog flag.
- If the pin falls before `Boot()` has run, the flag survives, because only a power reset or that clearing removes it (RM0440 7.4.28). So the outcome depends on timing.
- Confidence: medium. The logic is clear. How long the chip takes to reach `Boot()` was not measured.
- Affects: WATCHDOG, STOPBOARD.

**4. The command timeout does not cover current mode.**
- Value: only `kPosition` and `kStayWithinBounds` can time out.
- Source: `bldc_servo_control.h:1805-1808`. The maker's main branch, read on 2026-12-23, has [the same condition](https://raw.githubusercontent.com/mjbots/moteus/main/fw/bldc_servo_control.h).
- Confidence: high.
- For comparison: VESC's timeout thread calls its brake function whatever the mode (`bldc/timeout.c`). ODrive's watchdog belongs to the axis, but must be enabled (`axis.hpp:87`).
- Affects: PROTECTION, PACKAGE, FAULTWIRE.

**5. The health wire reports "healthy" in current and zero-velocity mode with a dead host.**
- Source: P1695-1698. The comment there excludes only the position timeout, "in which the host has gone".
- Confidence: high.
- What may still catch it: with the whole bus dead, the stop board pauses a joint after 8 ms without an answer (STOPBOARD:284). If only the host dies, the board pauses the joint after 100 ms (STOPBOARD:285).
- Affects: FAULTWIRE, STOPBOARD.

**6. Permission does not cover PWM, voltage or inductance-test modes.**
- Source: P411 tests `current_control()`, which is false for them (`bldc_servo_control.h:501-527`). They also bypass `ISR_DoCurrent`, where the reflex acts (P391).
- The health pulse is off in these modes, so brakes on that wire stay closed.
- Confidence: high.
- Affects: PATCHREVIEW.

**7. Power lost during a save can keep the motor settings and lose the guards.**
- Settings are erased first, then written in the order the program registers them: `uuid, clock, aux1, aux2, motor_position, motor, drv8323_conf, servo, ext_current, servopos, ext_torque, ext_reflex, ext_deadtime, ext_wire, id, can`.
- On loading, the reader stops at the first blank part and keeps what came before.
- So a cut after `servo` and before the end of `ext_wire` leaves a working motor without all its guards.
- The bus address (`id`) is then lost too and becomes 1 (`micro_server.h:126`). **The drive would answer orders meant for joint 1.**
- This needs a clean cut between two flash words. A half-written word may instead stop the drive for good (PATCHREVIEW hazard 9).
- Confidence: medium. The order was read from the declarations and constructors, not from a saved image.
- Affects: PATCHREVIEW.

**8. Guards can be switched off while the motor runs.**
- `conf set ext_wire.stop_pin 0` drops the stop wire at the next millisecond without a fault (P1658-1671). `require_lease` can be cleared the same way.
- Confidence: high. It takes a deliberate or mistaken message, so it is less likely than finding 1.
- Affects: PATCHREVIEW, STOPBOARD.

**9. Permission gives no protection after a reset.**
- After a start no trip is stored, so the first renewal is accepted whatever its number (P993-1005). A host that renews in every message restores torque at once.
- Confidence: high.
- Affects: PATCHREVIEW.

**10. A stop message opens the lock but does not restore the position.**
- Source: P81. The drive tracks `homed` (`motor_position.h:335`, `:421`, `:470`, `:934`), but the enable path never reads it.
- A host whose recovery is "on any fault, send stop, then carry on" defeats the lock.
- An output sensor set as `reference_source` does set the position again in the code (`motor_position.h:962-980`).
- Confidence: high for the code. That recovery habit is our assumption.
- Affects: WATCHDOG, RESETSTOP.

**11. A timed command can start after the bus has gone.**
- A command may wait up to 100 ms, and its own timeout starts only when it acts (P171-176, P1185-1194).
- Worst case with our 50 ms timeout: 100 + 50 = 150 ms after the last message, against 50 ms without a time.
- Confidence: high for the code. It matters only if the host plans that far ahead.
- Affects: PACKAGE, IMAGE.

### Paths checked and found closed

- **A fault raised while the driver wakes up: closed for torque only.** With a loaded joint it is open: the brakes may open with the driver chip off, and the load falls ([wires](wires.md) finding 10). The main loop can overwrite the fault with "calibrating". But the fault step has already pulled the driver's enable pin low, and only "enabling" raises it again. We see no way to torque.
- **A waiting timed command after a stop.** The stop cancels it.
- **A timeout that ends when the bus returns.** Timeout mode holds until a stop.
- **An AUX setting changed while running.** Fix 0101 finds the lost stop pin at the next millisecond task, so the wire is blind for about 1 ms at most.
- **Entering the update program.** The outputs are off before and after the restart.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| `topics/FAULTWIRE.md:65` | When commands stop arriving, the last pulse comes at 100 ms, "the drive's own limit" | True for position and stay-within only. In current and zero-velocity mode the pulse never ends |
| `topics/PACKAGE.md:140`, `PROTECTION.md:156` | `default_timeout_s` acts when the host goes silent | Same limit. Add "in position mode" |
| `topics/WATCHDOG.md:145` | After a reset the drive stays off until the host sends stop | Only after a watchdog reset, and only if no second reset follows |
| `topics/PATCHREVIEW.md:22` | Permission is "the right to make torque" | It does not cover PWM, voltage and inductance-test modes |
| `topics/PATCHREVIEW.md:89` | "Always both wires" | The program does not enforce it. One wire, or none, also runs |
| `topics/FAULTWIRE.md:49` | If settings are lost there is no pulse, so the brakes stay shut | Correct, and it is the only thing left. The motor then pushes against a closed brake |

One maker's page is also wider than its code. The [register page](https://github.com/mjbots/moteus/blob/main/docs/protocol/registers.md) describes the 0x027 timeout without limiting it to a mode. The configuration page does say "position mode commands".

[FASTLOOP](../../topics/FASTLOOP.md) (line 144) models moteus in current mode behind our own joint law. Anyone building that would meet finding 4.

## What remains unknown

- **Whether any of this happens on a real board.** Nothing was run.
- **When `Boot()` runs after a watchdog reset,** compared with the stop board's 4 ms.
- **What the program does if the chip is reset twice within a few milliseconds.**
- **Whether x1's 3.3 V survives a given dip.** That needs its regulator and capacitors, which we did not read.
- **A dip shorter than one control step.** The driver chip releases its fault line by itself when the supply recovers. The firmware reads the line only once per step, 67 µs on x1, so it might miss it.
- **Whether others have met finding 4.** One web search for a report on current mode and the timeout found none. That is a thin search.
- **Tools other than the maker's.** We did not check whether any host library uses current mode by default.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Reset while commands keep coming**
- Question: does the image obey after a pin reset, and after a watchdog reset followed by a pin reset?
- Why: findings 2 and 3 decide whether the lock can be relied on.
- Method: emulator. Hold at 3.2 turns, keep sending position. Pull reset at 0.5, 1, 2, 4 and 20 ms after a freeze. Repeat with the stop wire open.
- By hand: pin reset alone, torque 36 to 49 ms after the program starts. Double reset at 4 ms, the same. Stop wire open, fault 66.
- Would change our mind: fault 63 after the double reset at 4 ms.
- Trap: our watchdog emulator records every cause other than "IWDG" and "software" as a window watchdog reset (`studies/watchdog/prepare.py:262-266`). A pin reset tested that way would look locked when it is not. Add a real pin-reset cause first.
- Load: heavy. Priority: 1.

**B. Lost bus in every mode**
- Question: which modes keep pushing, and what does the health wire show?
- Why: findings 4, 5 and 6.
- Method: emulator. Send one command in each writable mode, then silence for 1 s. Run with permission off and on.
- By hand: the table in walk 7.
- Would change our mind: current mode stops by itself.
- Load: heavy. Priority: 1.

**C. Guards missing**
- Question: does a drive with motor settings and default `ext_` groups enable without a fault?
- Why: it is the main path, and the failing case for an "armed" rule.
- Method: emulator. Save settings with the maker's firmware, load the image, send a position. Then repeat with the new rule.
- By hand: torque now; the new fault afterwards.
- Would change our mind: any fault before torque today.
- Load: heavy. Priority: 1.

**D. Save cut short**
- Question: which groups survive a cut at each point of a save?
- Why: finding 7, including the lost bus address.
- Method: host program. Write the 16 groups to a buffer, blank it from each 8-byte word onward, load it, list what remains.
- By hand: cuts after `servo` keep the motor and lose later groups. All cuts before the end lose `can`, and nearly all lose `id`.
- Would change our mind: the loader rejects a list without its end mark.
- Load: light. Priority: 2.

**E. Dip on a bare board**
- Question: at what bus voltage and length does the processor restart?
- Why: it separates a held fault from a restart by itself.
- Method: bare board, no motor, bench supply with steps to 0 V of 0.1 to 100 ms. Read the fault and reset cause.
- By hand: not possible without the board's regulator and capacitor values.
- Would change our mind: every dip that stops the driver also holds a fault.
- Load: hardware. Priority: 3.

## Sources opened

| Source | What was read |
|---|---|
| `studies/patchreview/combined/motor-and-check.patch` | All of it except most of the recorder |
| `studies/patchreview/combined/first.patch` | Searched only, for permission (absent) and the lock (present) |
| moteus `dfd74db`: `fw/moteus.cc`, `bldc_servo.cc`, `bldc_servo_control.h`, `drv8323.cc`, `moteus_controller.cc`, `board_debug.cc`, `motor_position.h`, `aux_port.h`, `stm32g4_flash.h`, `can_bootloader.cc`, fault handlers | Start-up, enabling, modes, faults, commands, home state, saving, the reset commands. Parts of each file |
| moteus `lib/python/moteus/moteus_tool.py`, `moteus.py`, examples | Update and restore steps, current command, first message in the examples |
| moteus `docs/protocol/registers.md`, `docs/reference/configuration.md` | Modes, 0x027, timeout settings |
| moteus main branch, `bldc_servo_control.h`, through a page reader | The timeout condition only |
| mjlib `persistent_config.cc`, `pool_map.h`, `format.h`, `micro_server.h` | Load, save, order and default address |
| ODrive `axis.cpp`, `axis.hpp`; VESC `timeout.c` | Their command timeouts |
| ST RM0440 Rev 9 | 7.1 (p. 270-271), 7.4.28 (p. 326-327) |
| ST STM32G474 data sheet | Table 19, brown-out levels. Not used in a finding, because we did not read the board's option setting |
| TI DRV8323 (SLVSDJ3D) and DRV8353 (SLVSDY6A) data sheets | Supply lockout values and section 8.3.6.1 of each |
| moteus `hw/x1/gate_driver.kicad_sch` | Searched for the driver chip's name only |
| Our pages PATCHREVIEW, IMAGE, FIRMWARE | Whole |
| Our pages FAULTWIRE, RESETSTOP, STOPBOARD, WATCHDOG, PACKAGE, PROTECTION, BOARDFIRMWARE, FASTLOOP | Parts, or searched |

No source refused to open. We did not trace the x1 drawing, or open ST's errata.
