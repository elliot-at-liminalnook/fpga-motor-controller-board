# The service patches need another repair round before a loaded joint. The worst gap is in saved settings, not in the control step

> **Corrected 2026-12-23** after [the review](REVIEW.md), [SECOND](SECOND.md) and the [citation audit](../audit/patches.md). A cut save does not give unlimited *driving* current. Register `0x1e0` answers in the type asked for. [REPORT](REPORT.md) counts where the pages differ.

**Two of our own faults and one weakness of the maker's code matter most.**

1. **One wrongly typed question can switch a drive off.** All our registers except `0x1e0` answer with 4 bytes whatever size was asked for. Asking for 16 or more of them as 8-bit or 16-bit numbers overruns the reply and stops the program. A loaded joint then falls until its brake closes. This is in `motor.patch` and `motor-and-check.patch`, and in a small form in `joint.patch`. `first.patch` is not affected.
2. **A save that is cut short can leave a drive without its guards, or with the bus address of another joint.** Driving current falls to 0 A, but current against the motion is unlimited. The maker's format has no checksum over the values. Our safety settings and the address are written last, so they are lost first. Our own stop board resets the drive, and a reset can cut a save short.
3. **The recorder is wiped at every start.** A watchdog reset or a stop-board reset therefore destroys the record of its own cause.

The review also found that timed commands can starve, that the shared clock has no expiry, that the reflex can push the wrong way with no setting to correct it, and that the self-check can switch off a healthy motor after about 40 to 80 hours of holding.

**What looks sound:** the recorder's memory does not overlap anything, reading a record cannot tear, the step counter is simple and correct, the dead-time correction stays inside the duty limits, and all settings fit in the 4,096 bytes reserved for them.

All of this is code reading and hand arithmetic, done on 2026-12-23. **Nothing was compiled, run or measured for this page.** Numbers called "our simulation" come from earlier emulator runs.

## Terms

- **Control step:** one pass of the code that reads the currents and sets the motor voltages. It interrupts the main loop.
- **Main loop:** the rest of the program, including the bus.
- **Settings group:** a named set of saved settings, such as `servo`.
- **Tearing:** reading data while another part of the program is half way through changing it.
- **Lease:** permission to make torque that runs out unless the computer renews it.
- **NaN:** "not a number". Every comparison with it is false, so a limit that is NaN limits nothing.

## What this would change in our design

| Change | Why | Size |
|---|---|---|
| Refuse a read of our registers unless a 4-byte type is asked for. `0x1e0` is the exception | Finding 1 | A few lines in `ExtRead` |
| Give the drive a register with a checksum of all settings now in use. The computer compares it before it allows torque, at every start | Findings 2 to 4 | Small. Work it out in the main loop, on request |
| Write a checksum with the saved values. If it is wrong, start with a fault that a stop cannot clear | Findings 2 and 3 | Needs a change in the maker's library, so offer it to the maker |
| The stop board must not reset a drive during a save. Simplest rule: no save unless the joint is supported and the stop board is told | Finding 2 | A rule, no parts |
| Keep the record through a reset | Finding 5 | A header in the 2,384 free bytes |
| Give timed commands a queue, or state the rule "send only when the last one has run" | Finding 6 | The rule is free |
| Let the clock expire, for example 0.5 s after the last clock message. Report a refused command | Findings 7 and 8 | A few lines |
| Let a sign setting choose the retreat direction. Refuse a force limit that the sensor cannot reach | Findings 9 and 10 | A few lines |
| Add the self-check's wrapping counter to its repair list | Finding 12 | One comparison |

**`first.patch` may keep its "go" for a bare board.** Findings 2 to 4 apply to it, but they also apply to the maker's own program. This is a review opinion, not approval to program a board.

## Findings

Patch lines are in `independent/commercial/studies/image/patches/` unless said otherwise. Vendor lines are in `independent/commercial/vendor/`, moteus `dfd74db`. "Code reading" means we followed the code by eye.

### 1. A wrongly typed read of the recorder stops the drive

- **Claim:** our registers, except `0x1e0`, always return a 4-byte value, but the maker's server has already told the reader, and checked the free space, for the type that was asked.
- **Value:** a CAN reply holds 64 bytes. Asking for 16 recorder words as 8-bit numbers is checked as 1 + 1 + 2 + 16 = 20 bytes. We then write 1 + 1 + 2 + 16 × 4 = 68 bytes. Fifteen words come to exactly 64, so they fit. With other answers in the same frame, fewer words are enough.
- **What happens:** the value is copied first and the check comes after it, as an assertion. The assertion turns the outputs off and loops for ever. The watchdog then resets the chip after its nominal 241 to 289 µs, and the drive waits with fault 63. The reply buffer is 256 bytes, so even 32 words (132 bytes) do not overwrite other memory.
- **A smaller read** does not stop the drive, but the reply is labelled wrongly and the reader decodes nonsense.
- **Source:** `0002-counter.patch:68-69` ("whatever type was asked for"), `0004-recorder.patch:342-344`; `mjlib/mjlib/multiplex/micro_server.cc`, `ProcessSubframeRead`, whose own comment warns of this case; `mjlib/mjlib/multiplex/stream.h`, `WriteScalar`; `mjlib/mjlib/multiplex/micro_server.h:81`; `moteus/fw/moteus_assert.cc:33-58`.
- **Type:** code reading. **Confidence:** high for the overrun and the assertion. Medium for the time to reset, which was not run for this path.
- **Affects:** `studies/patchreview/combined/motor.patch`, `motor-and-check.patch`, [PATCHREVIEW](../../topics/PATCHREVIEW.md).

### 2. A save cut short can load limits that limit nothing

- **Claim:** the saved form of a group is its name, a checksum of its *layout*, its size, then its values. There is no checksum of the values. If power or a reset stops the save inside a group, the start of the group is valid and the rest is blank flash.
- **Value:** blank flash is all ones. As a 4-byte number that is NaN. A NaN `servo.max_current_A` survives the start-up check, because `min(NaN, limit)` returns NaN as written. The limiter then compares with NaN and passes any current. But the speed limit is stored after it and is lost too, and that sets *driving* current to 0 A ([REVIEW](REVIEW.md), I). Current against the motion stays unlimited. A NaN `max_voltage` also disables the over-voltage fault.
- **How long the window is:** erasing two pages takes at most 2 × 24.47 = 48.9 ms. Our emulator put the whole save at 98 to 128 ms. The `servo` group is about 250 of at most 3,470 bytes, so it takes roughly 7% of the writing time, a few milliseconds.
- **ST's warning:** flash contents are "not guaranteed if a device reset occurs" during a flash operation (RM0440 Rev 9, p. 102).
- **Source:** `mjlib/mjlib/micro/persistent_config.cc:338-398` (load) and `409-436` (save); `moteus/fw/bldc_servo.cc:306-313`; `moteus/fw/bldc_servo_control.h:74-80` and `1786`; STM32G474 datasheet DS12288 Rev 6, table 47; `studies/image/results/save.json`.
- **Type:** code reading, maker's specification for the times, our simulation for the total. **Confidence:** high that nothing detects a torn group. Medium for the NaN result, because we read the C++ and not the compiled code. Low for how often it would happen.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md) hazard 9, which covers only an *unreadable* word.
- **This is the maker's behaviour, not ours.** The newest library source, read today, is the same.

### 3. The address and our safety settings are written last

- **Claim:** groups are saved in the order in which the program registers them: `uuid`, `clock`, `aux1`, `aux2`, `motor_position`, `motor`, `drv8323_conf`, `servo`, `servopos`, then ours, then `id` and `can`. A cut save loses everything after the cut, and lost groups take their defaults without a word.
- **Value, by the moment of the cut:**

| The save stops | What the drive has at the next start |
|---|---|
| During the erase, about the first 49 ms | All defaults. The motor has 0 poles, so it refuses to run. Safe, but the address is 1 |
| After `motor`, before `servo` | It can run. The limit is the board's default, 120 A on x1 |
| Inside `servo` | Limits may be NaN: no driving torque, but unlimited braking current (finding 2) |
| After `servo`, before `servopos` | Position range ±0.01 turn. Usually a start fault. Current mode is not protected |
| After `servopos` | Lease off, stop wire "not used", health wire "not used", address 1 |

- **Why address 1 is a hazard:** if another joint uses address 1, two drives obey its commands.
- **The health wire helps:** if its setting is lost, no pulse is sent, so a brake on that wire stays closed.
- **Source:** `mjlib/mjlib/micro/pool_map.h`, `insert` (keeps the order); `moteus/fw/moteus.cc:354-359`; `moteus/fw/moteus_controller.cc:509-553`; `moteus/fw/bldc_servo_structs.h:443`, `673-679` and `783-785`; `studies/faultwire/patches/`, `health_pin = 0` and `stop_pin = 0`.
- **Type:** code reading. **Confidence:** high for the order and the defaults.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md), [ROBOTSTOP](../../topics/ROBOTSTOP.md), [WATCHDOG](../../topics/WATCHDOG.md).

### 4. "OK" after a save does not mean that it was saved

- **Claim:** the code ignores the result of every flash write and never reads the data back. It also never checks for the end of the reserved area.
- **Value:** the area is 4,096 bytes. We counted at most 3,467 bytes for `motor-and-check.patch`, so at least 629 remain. The sum is below.
- **What others do:** VESC checks a checksum over its settings at start, loads defaults if it is wrong and records a fault. ODrive's older open firmware stores a checksum and marks new data valid only after it is written.
- **Source:** `moteus/fw/stm32g4_flash.h:28-34` and `82-87`; `mjlib/mjlib/micro/flash.h`, `FlashWriteStream`; `bldc/conf_general.c:358-372` and `460-475`; `ODrive/Firmware/MotorControl/nvm_config.hpp:41-169`; `ODrive/Firmware/Drivers/STM32/stm32_nvm.c:12-30`.
- **Type:** code reading and estimate. **Confidence:** high.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md), "Updating a real board".

**The count.** We allowed 4 bytes for every single value, which is too many for most, and 1 for each entry of the byte tables.

- Maker's values: `uuid` 16, `clock` 4, two `aux` groups 2 × 49 × 4 = 392, `motor_position` 52 × 4 + 768 = 976, `motor` 1,318, gate driver 23 × 4 = 92, `servo` 61 × 4 = 244, `servopos` 8, `id` 4, `can` 4. Sum: 3,058.
- Ours: torque 22 × 4 = 88, reflex 8 × 4 = 32, dead time 8, wires 8, current check 8. Sum: 144.
- Names, layout checksums and sizes for 16 groups, plus the end mark: 265.
- Total: 3,467 bytes.

### 5. The recorder forgets exactly when it is needed

- **Claim:** the recorder's constructor clears its 14,000 bytes at every start. Its bookkeeping lies in ordinary memory, which starts from zero too.
- **Consequence:** after a watchdog reset or a reset by the stop board, nothing is left. The computer sees fault 63 and no history.
- **It could survive:** the manual describes an erase-at-reset option for the CCM memory and we found none for SRAM2, where the record lies. The free space is 16,384 − 14,000 = 2,384 bytes, enough for a header with a checksum. A power cut would still erase it.
- **Source:** `0004-recorder.patch:175`, `:294-301` and `:73-75`; RM0440 Rev 9, section 2.4 (p. 88) and 2.4.4 (p. 90).
- **Type:** code reading. **Confidence:** high that it is wiped. Medium that it would survive if not wiped.
- **Affects:** [IMAGE](../../topics/IMAGE.md), [TELEMETRY](../../topics/TELEMETRY.md), [ROBOTSTOP](../../topics/ROBOTSTOP.md).

**Two smaller points about the recorder.** With fix 0102, a trip without a retreat is a fault in the same step, so the record shows cause 67 and not 201 or 202. Ask register `0x181` as well. And a lapsed lease now fills the only record, so a real fault soon after it is only counted.

### 6. Timed commands can starve

- **Claim:** only one timed command can wait. Each new command, timed or not, cancels the one that waits.
- **Value:** if the computer sends every 1 ms for a time 3 ms ahead, each command is cancelled 2 ms before it is due. None ever runs. The drive keeps its last command until the maker's 100 ms timeout.
- **Nothing reports it:** there is no counter for cancelled commands. Only the count of executed ones (`0x1d1`) stands still.
- **Our test could not see it:** it sent one command each 5 ms, due before the next one was sent.
- **Source:** `0005-sync.patch:52-57` and `:71-77`; `independent/commercial/firmware/crate/ext.rs:489-513`.
- **Type:** code reading. **Confidence:** high.
- **Affects:** [IMAGE](../../topics/IMAGE.md), [FIRMWARE](../../FIRMWARE.md).

### 7. The shared clock never expires

- **Claim:** the drive does not check how old its last clock message is.
- **Value:** the time sum is converted to a 32-bit count of 170 MHz cycles. That overflows at 2³¹ ÷ 170,000,000 = 12.6 s after the last clock message. Around that moment, for about 0.2 s, a command is still accepted but its due time is stuck at 12.63 s. Example: a command sent at 12.70 s for 12.75 s runs at once, 50 ms early. After that, commands are refused until the counter comes round again 25.3 s later.
- **Before that:** the clock runs on its last rate estimate. An error of 0.06% gives 7.6 ms after 12.6 s.
- **Source:** `0005-sync.patch:256-268`. Fix 0103 does not touch it.
- **Type:** code reading and hand arithmetic. **Confidence:** high that no age is checked. Medium for the exact behaviour at overflow, which C++ leaves undefined.
- **Affects:** `studies/patchreview/patches/0103-timed-stop.patch`.

### 8. A refused motion command is still dropped in silence, and the clock needs time to settle

- **Claim:** fix 0103 repairs only the stop. A timed motion command without a valid clock is still ignored. It is counted in `0x1d5`, but there is no fault and no error in the reply.
- **Settling:** two clock messages are enough to be accepted. Fix 0103 allows a first rate error of up to 5%, which is 2.5 ms for a command 50 ms ahead. By our estimate the loop needs about 41 messages to bring that down to 1% of its first size. Our test skipped its first 60 rounds, so it never showed this.
- **Rate of clock messages:** arrival is known only to one control step, 67 µs on x1. We estimate a steady rate error of 0.064% with one message each 1 ms, and 0.013% with one each 5 ms. For a command 50 ms ahead that is 32 µs and 6 µs. **Send the clock each 5 ms or slower, not each 1 ms.**
- **Source:** `studies/patchreview/patches/0103-timed-stop.patch:17-37` and `:47-56`; `0005-sync.patch:185-186`, `:244-251` and `:262`; `ext.rs:510`. The estimate uses the usual noise formula for a filter with gains 0.2 and 0.02, and an even spread of arrival within a step.
- **Type:** code reading, and estimate for the settling. **Confidence:** high for the silent refusal, medium for the numbers.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md) hazards 4 and 16.

### 9. The reflex may retreat into the contact

- **Claim:** the direction of the retreat comes only from the sign of the sensor reading. `copysign` takes the size of `retreat_A` and discards its sign. A negative `force_scale_N` makes the limit negative, and fix 0102 then refuses torque.
- **Consequence:** if the sensor is wired the other way round, the "retreat" pushes harder into the contact. The only cure is to swap the sensor wires. We found no page that says so.
- **Source:** `0003-reflex.patch:247-252`; fix 0102, lines 62-65. The meaning of a positive current was checked in `moteus/fw/bldc_servo_control.h:907`: it pushes towards positive output speed.
- **Type:** code reading. **Confidence:** high.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md), [FIRMWARE](../../FIRMWARE.md).
- **The speed trip is right:** it brakes against the motion.

### 10. A force limit can be set where the sensor cannot reach

- **Claim:** the pin reads 0 to 1. With the default zero of 0.5 and 100 N per unit, the reading can show at most 50 N. A limit of 60 N is accepted and never trips.
- **Worse with an uneven zero:** at a zero of 0.9, only 10 N can be shown in one direction. A limit of 20 N then works one way only.
- **Also:** a zero that is NaN never trips. A save cut short can cause that (finding 2).
- **What is right:** a pin that was never set to analog reads 0, which trips at once if the limit is within reach.
- **Source:** `0003-reflex.patch:163-166` and `:216-219`; fix 0102, line 62; `moteus/fw/aux_port.h:289-299`.
- **Type:** code reading and hand arithmetic. **Confidence:** high.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md) hazard 13.

### 11. The lease does not cover every way of driving the motor

- **Claim:** the lease and the reflex act on the current command. The voltage modes (raw duty, phase voltage, voltage by angle, d/q voltage) and the inductance test do not pass through it. Fix 0102 raises its fault only in current-controlled modes.
- **Consequence:** the calibration and diagnostic commands can turn a motor whose lease has run out. The patch text says that without a lease "no current is made at all". That is not so in these modes.
- **The health wire is still right:** it goes silent in those modes, so a brake on it closes.
- **A lease must outlast the main loop's longest silence.** Our simulation measured up to 7.8 ms on n1, 6.1 ms on x1 and 23.9 ms on c1 at 30 kHz, while all settings were listed. A 20 ms lease can therefore run out on that c1. Since fix 0102 that is a fault that needs a stop.
- **Write the lease as a 32-bit whole number.** As a float it loses its low bits once the counter in its upper half passes 256.
- **Source:** `0003-reflex.patch:107-111` and `:173-174`; fix 0102, lines 34-37; `moteus/fw/bldc_servo_control.h:501-527` and `1844-1888`; [IMAGE](../../topics/IMAGE.md) lines 51-56.
- **Type:** code reading and our simulation. **Confidence:** high.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md).

### 12. The self-check switches off a healthy motor after days of holding

- **Claim:** with its timed self test off (`probe_every_s` = 0, the default), a counter still goes up each control step. After 2³² steps it returns to 0, equals the setting, and starts the self test. The default test current is 0 A, so a quiet motor does not move and the drive reports "encoder stuck", fault 62.
- **Value:** 2³² ÷ 30,000 per second = 39.8 hours at 30 kHz, 59.7 hours at 20 kHz, 79.5 hours at 15 kHz. The motor must have been under current control all that time. Encoder noise of 8/65,536 turn or more hides it.
- **Consequence:** the patch is not "off until limits are configured", as its header says.
- **A second fault of scale:** the step size is a whole-number division, 65,536 ÷ steps per turn. The review found that it gives 0 above 65,536 steps. It is also wrong for any count that does not divide evenly. For 10,000 steps it gives 6 where 6.55 is right.
- **Source:** `0008-supervisor.patch:256`, `:263`, `:314-317` and `:338-358`.
- **Type:** code reading and hand arithmetic. **Confidence:** medium. C++ leaves the overflow of this counter undefined, so the compiled code could differ.
- **Affects:** the repair list of the self-check. It is already left out of the combined files.

### 13. The step counter is sound. Ask for it as 32 bits

- **Claim:** one 32-bit value, written only by the control step and read in one go, cannot tear.
- **Value:** as 8 bits it comes round after 256 steps: 8.5 ms at 30 kHz, 12.8 ms at 20 kHz, 17.1 ms at 15 kHz. A computer that asks at just that interval sees it "stand still". As a float it loses single steps after 2²⁴ steps, 9.3 minutes at 30 kHz.
- **As a signed 32-bit number** it turns negative after 19.9 hours at 30 kHz. Subtract with wrap-around.
- **A jump back to a small number means that the drive restarted.** That is useful, and 8 bits cannot show it.
- **It counts control steps, not control of the motor.** It also goes up while the drive is stopped or in fault.
- **Source:** `0002-counter.patch:25-26` and `:91`; `moteus/fw/moteus_controller.cc:49-59`.
- **Type:** code reading and hand arithmetic. **Confidence:** high.
- **Affects:** [IMAGE](../../topics/IMAGE.md), PROTECTION.md.

### 14. The recorder's memory and reading are sound

- **Claim:** it uses 14,000 bytes from 0x20014000. The maker's stack starts just below that address and grows away from it. None of the wire, current-check or review patches uses the block.
- **No tearing:** a record can be read only when it is frozen, and the control step does not write to a frozen record. Giving it back is done with interrupts off and needs the record's number.
- **Limits of the stored numbers:** ±327 A, ±327 V and ±327 turns a second. All are far above this joint. Position steps get coarser than 1/65,536 turn beyond 256 turns, because of the maker's 4-byte number.
- **Source:** `0004-recorder.patch:157-170`, `:211-232`, `:239` and `:249`; `moteus/fw/stm32g474.ld:61-68`; RM0440 Rev 9, p. 88.
- **Type:** code reading. **Confidence:** high.
- **Affects:** [IMAGE](../../topics/IMAGE.md).

### 15. The dead-time correction cannot break the current reading

- **Claim:** the correction is added before the maker's limit on duty, so the time needed for current sensing is kept. A change of settings while running gives at worst one step with a mixed value, and that value is still bounded.
- **Open:** nothing refuses a very large or NaN `time_ns`. We did not trace what a NaN duty does.
- **Source:** `0006-deadtime.patch:60-70` and `:119-127`; `moteus/fw/bldc_servo_control.h:570-572` and `847-854`.
- **Type:** code reading. **Confidence:** high for the limit.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md) hazard 18, which still stands.

### 16. The time budget is tight only on c1 at 30 kHz

Longest control step, from our simulation (`studies/patchreview/results/regression.json`). The shares are worked out here.

| Build | c1, of 5,666 cycles | n1, of 8,500 cycles |
|---|---:|---:|
| `first` | 4,047 (71%) | 4,065 (48%) |
| `motor` | 4,762 (84%) | 4,745 (56%) |

- **Left on c1 with `motor`:** 5,666 − 4,762 = 904 cycles, 5.3 µs. The main loop gets only that in the worst mode.
- **Fast memory is the harder limit:** 32 bytes are left in `motor`. The repairs for findings 1, 5, 7 and 8 can live in slower memory. A sign for the retreat can too, because it belongs in the trip code that is already there.
- **Type:** our simulation. **Confidence:** medium, because the emulator's timing was never checked against our own chip.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md), "What to load".

### 17. After an update, our settings need their own check

- **Claim:** the maker's tool writes each old setting back as text, then saves. If some are refused, it prints them and saves anyway.
- **Going back to the maker's program loses ours for good.** Its first save erases the whole area and writes only the groups it knows. A later return to our program starts with the lease and both wires off.
- **There is a second window:** after flashing, the drive restarts with the new program and runs before the settings are written back. A group whose layout changed has defaults during that time.
- **Source:** `moteus/lib/python/moteus/moteus_tool.py:1300-1325`, `1388-1391` and `1443-1457`; `persistent_config.cc:371-387` and `409-431`.
- **Type:** code reading. **Confidence:** high.
- **Affects:** [PATCHREVIEW](../../topics/PATCHREVIEW.md), "Back to the maker's program".

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `topics/PATCHREVIEW.md:91` | Recorder: "No hazard found" | Finding 1 stops the drive. Finding 5 loses the record |
| `topics/PATCHREVIEW.md:92` | Shared clock: go for an unloaded motor with fix 0103 | Findings 6 to 8 remain after the fix |
| `topics/PATCHREVIEW.md:47` | Fix 0102 answers a force input that never trips | A limit out of reach still never trips (finding 10) |
| `topics/PATCHREVIEW.md:43` | Power loss in a save: an *unreadable* word may brick the drive | A *readable*, half-blank save is worse to live with: the drive starts and runs (findings 2 and 3) |
| `topics/PATCHREVIEW.md:145` | Saving with the motor off avoids hazards 8 and 9 "in one habit" | It avoids the fall. It does not avoid a torn save |
| `topics/WATCHDOG.md:144` | After a reset the drive has its saved settings "unless the reset fell within a save" | True, but the page does not say what then happens: address 1, and limits that may be missing |
| `topics/IMAGE.md:128` and `FIRMWARE.md:63` | Timed commands: none missed, nothing lost | True for one command at a time, after 60 clock messages |
| `0003-reflex.patch:173` | Without a lease no current is made at all | Not in the voltage modes (finding 11) |
| `0008-supervisor.patch:5` | Off until limits are configured | A counter can start its self test (finding 12) |

## What remains unknown

- **Whether a half-written save really loads NaN limits.** Nobody has cut the power during a save, not even in our emulator.
- **How often a save is cut short in practice.** One web search for moteus settings lost by a power cut found no report. That is weak evidence.
- **Whether the record survives a real reset** if the start-up code leaves it alone.
- **What the compiler does with the two overflows** in findings 7 and 12.
- **Whether reading 32 mistyped words has other effects.** We followed only the assertion.
- **The torque and friction patch** was read only for its settings. Its control effect belongs to another page.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Mistyped read.** *Priority 1.*
- Question: does one wrong question stop the drive?
- Why: any program on the bus could drop a loaded joint.
- Method: on the emulator with `motor.patch`, make a record while holding, then read 15 and 16 words from `0x1a0` as 8-bit numbers.
- Expected by hand: 15 words give a wrongly labelled reply of 64 bytes. 16 words give an assertion, outputs off, a reset and fault 63.
- Would change our minds: a normal reply to 16 words.
- Load: light.

**B. Save cut short.** *Priority 1.*
- Question: which settings does a drive have after a cut save?
- Why: it decides whether a settings checksum is a must.
- Method: on the emulator, reset the chip at 40 moments spread over a save. Restart, dump the settings and note address, current limit, lease and wire pins.
- Expected by hand: before about 49 ms all defaults. Later, address 1 in every case except the last fraction of a millisecond. A few cases with a NaN limit.
- Would change our minds: no case with a missing limit or a changed address.
- Load: light, 40 short runs, one after another.

**C. Early sending.** *Priority 2.*
- Question: do commands sent faster than their lead time ever run?
- Why: it is the natural way to use a shared clock.
- Method: clock each 5 ms, commands each 1 ms, due 3 ms ahead, for 200 ms.
- Expected by hand: the count in `0x1d1` stands still, and the timeout follows after 100 ms.
- Would change our minds: more than a few commands executed.
- Load: light.

**D. Clock loss.** *Priority 2.*
- Question: what happens to timed commands 12 to 13 s after the last clock message?
- Method: stop the clock messages. Send one command each 20 ms, due 10 ms ahead. Log due and actual time. Starting the test with the processor's cycle counter moved on would avoid simulating 12 s.
- Expected by hand: accepted until about 12.7 s, wrong by tens of milliseconds near the end, then refused.
- Would change our minds: a clean refusal at a fixed age.
- Load: heavy if all 13 s are simulated, light with the moved counter.

**E. Counter wrap in the self-check.** *Priority 3, only before that patch is used again.*
- Method: compile the header on a computer with the counter set just below its wrap and all settings at default. Feed a motor at rest.
- Expected by hand: "stuck" after the wrap and one test pattern of 8 ms.
- Would change our minds: no fault, or a compiler that removes the wrap.
- Load: light.

**F. Record through a reset.** *Priority 2, on a bare board.*
- Question: does the recorder's memory keep its contents through the reset pin and through a watchdog reset?
- Method: write a pattern to 0x20014000, reset, and read it before anything clears it. 20 times for each kind of reset.
- Expected: kept every time. Lost after a power cut.
- Would change our minds: any changed byte after a reset without a power cut.
- Load: hardware. No motor connected.

## Sources opened

| Source | What was read |
|---|---|
| `studies/image/patches/0001` to `0006` and `0008` | All lines. `0007` read once, for its settings |
| `studies/patchreview/patches/0101` to `0104` | All lines |
| `studies/faultwire/patches/` | The two wire patches |
| `independent/commercial/firmware/patches/ext_recorder.patch` | The first version of the recorder. It kept two records and has the same start-up wipe |
| `studies/currentcheck/patches/0004` | Only its settings and registers |
| `firmware/crate/ext.rs` | The clock test |
| `studies/image/results/save.json`, `settings.json`, `record.json`, `counter.json`, `size.json`; `studies/patchreview/results/build.json`, `regression.json` | Selected rows |
| [moteus](https://github.com/mjbots/moteus) at `dfd74db` | `moteus.cc`, `bldc_servo.cc`, `bldc_servo_control.h`, `bldc_servo_structs.h`, `motor_position.h`, `aux_port.h`, `fdcan.cc`, `stm32g4_flash.h`, `stm32g474.ld`, `moteus_assert.cc`, `moteus_controller.cc`, `moteus_tool.py`, `protocol.py`: the parts named above |
| [mjlib](https://github.com/mjbots/mjlib), local copy | `persistent_config.cc` in full; `pool_map.h`, `flash.h`, `micro_server.cc`, `stream.h`, `buffer_stream.h`, `binary_write_archive.h` in part |
| [mjlib `persistent_config.cc`, newest](https://raw.githubusercontent.com/mjbots/mjlib/master/mjlib/micro/persistent_config.cc) | Read through a web summary on 2026-12-23: still 16 groups, no value checksum, no read-back |
| [VESC firmware](https://github.com/vedderb/bldc), local copy | `conf_general.c:355-372` and `458-475` |
| [ODrive open firmware](https://github.com/odriverobotics/ODrive), local copy | Matching lines of `nvm_config.hpp` and `stm32_nvm.c` |
| ST RM0440 Rev 9, local copy | p. 88, 90, 97 and 102 |
| ST DS12288 Rev 6 (STM32G474), local copy | Table 47, flash times |
| ST ES0430, local copy | Section 2.2.2, data cache during a write. Patch 0001 follows it: cache off before the write, reset before it is turned on again |

**Not opened:** the older forms of the sync, reflex, dead-time and self-check patches in `firmware/patches/` were not compared line by line with the newer ones. No source refused access.
