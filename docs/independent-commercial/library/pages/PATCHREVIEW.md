# Page corrections: PATCHREVIEW, IMAGE, FAULTWIRE, RESETSTOP, FIRMWARE

**The main advice of all five pages stands: nothing is cleared for a loaded joint, and the reset pin is a sound stop on paper. Three gaps need text now.**

1. **The restart lock works after 2 of 7 reset causes.** A reset by our own stop board leaves the drive ready to obey old orders.
2. **The health wire reports the mode, not torque.** In current mode it goes on pulsing after the robot computer has died, unless permission is required.
3. **The recorder and the shared clock are not free of hazards.** One wrongly typed read can stop the drive.

Written 2026-12-23, corrected the same day by a second reader ([list](#changed-by-the-second-reader)). Page text, library and code were read, and sums were done by hand. Nothing was run or measured. The pages were not edited.

**How to read it.** Page lines are from today's files in `docs/independent-commercial/`. Library paths are relative to `library/`. Code paths are relative to `independent/commercial/`. "Opened" names the code or data I read myself. "Library only" means that I did not reach the first source.

**Classes.** WRONG NOW: the sentence misleads as it stands. NEEDS RERUN: the number rests on a model input we no longer trust. WEAKER or STRONGER: true, but with less or more behind it. STALE LINK: it points to text or numbers that have since changed.

**Words.** *Lock:* a restarted drive refuses motion until it gets a stop. *Inertia:* how hard a body is to speed up or stop. *Go:* a review opinion about a patch on paper. It does not approve any bench test, and no bench procedure is approved for use yet.

## topics/PATCHREVIEW.md

| Line | The sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 13 | Self-check fails a good sensor, "but only one with more than 65,536 steps per turn" | Two more faults. Its scale is a whole-number division, so uneven counts are wrong too. Its self-test timer starts by itself when a counter wraps | patches/service.md 12. Opened: `studies/image/patches/0008-supervisor.patch:256, 263, 314`. By hand: 2³² ÷ 15,000 per second = 79.5 h. All three faults act only through the self test. C++ leaves the counter's overflow undefined, so the compiled code may differ | **The self-check ("supervisor")** has a self test that fails a good angle sensor with more than 65,536 steps per turn, and scales wrongly any step count that does not divide 65,536 evenly. By code reading the self test can also start by itself after 40 to 80 hours of unbroken motor control. If the motor is then nearly still, a healthy drive switches off, whatever its sensor. | WRONG NOW |
| 15 | The first set "may go on a bare board, then on an unloaded motor" | After a pin reset, a supply dip or a software reset the drive obeys orders that are still streaming | patches/SECOND.md 1; followup/lock-after-reset.md 1. Opened: `first.patch:318`, which tests the two watchdog flags only. The same line is in all four combined files. A rule for the computer cannot close this alone: orders already streaming are obeyed before it notices the restart | The first set (watchdogs, step counter, health wire, stop wire) may go on a bare board, then on an unloaded motor with nothing attached. Expect that motor to move by itself after a supply dip or a reset, because the restart lock covers only watchdog resets. When the step counter jumps back to a small number, the drive has restarted: send stop, compare the settings and set the position before any motion. | WRONG NOW |
| 22 | Permission: "the right to make torque" | It does not cover raw duty, voltage or inductance-test modes | patches/whole.md 6, patches/service.md 11. Opened: `bldc_servo_control.h:501-527`, `current_control()` is false for them, and the permission test asks for it | **Permission (lease):** the right to make torque in the current-controlled modes, which ends by itself unless the computer renews it. The raw voltage modes and the inductance test are not covered. | WEAKER |
| 35 | Hazard 1, answer: "Fix 0101" | The wire is still dead until the next main-loop check | patches/wires.md 4. Opened: `first.patch:509-546`: the check runs once a millisecond | Fix 0101. The wire is still dead for normally about 1 ms after the change, by code reading, and longer if the main loop is busy | WEAKER |
| 37 | Hazard 3, answer: "fault 67 until a stop is sent" | True. But with no trip pending, any number renews the permission, an old one included | orders/SECOND.md 1. Opened: `0102-permission-latch.patch`, `Arm`: `cause_ == kNone` accepts all | Fix 0102: fault 67 until a stop is sent. Still open: a repeated or old order also renews the permission | WEAKER |
| 43 | Hazard 9: power lost during a save can leave a word that cannot be read | A cut can also leave readable but incomplete settings. The drive then starts without our guards, and as address 1 | patches/service.md 2, 3; patches/whole.md 7. Opened: `vendor/mjlib/mjlib/micro/persistent_config.cc`, `DoLoad` and `Write`: the checksum covers the layout, not the values | *Add at the end of the first cell:* A cut can also leave settings that read well but stop half way. The drive then starts with our guards off and may answer to address 1. Nothing reports it. Compare all settings at every start. | WEAKER |
| 45 | Hazard 11, answer: "the full 50 ms" | A trip ends the health pulse, so the brake closes during the retreat. None of the reflex's settings reverses a retreat that goes the wrong way | patches/wires.md 5, 6. Opened: `0003-reflex.patch`, `ISR_Trip`: `copysign` drops the sign of `retreat_A`. By hand: 50 − 32 = 18 ms, 50 − 24 = 26 ms | *Add:* On a joint with the health wire the brake grips after 24 to 32 ms, so the last 18 to 26 ms of a 50 ms retreat push against it. If the sensor's sign is reversed, the retreat pushes into the contact. None of the reflex's settings corrects that; swapping the sensor's signal wires does. | WEAKER |
| 47 | Hazard 13, answer: "Fix 0102: no torque" | Covers a missing limit, not one out of the sensor's reach | patches/service.md 10. Opened: fix 0102, `bad_`: it asks only for a limit above 0. By hand: (1 − 0.5) × 100 N = 50 N | Fix 0102: no torque if the limit is missing or the input number is above 4. A limit out of reach is still accepted and never trips: 60 N on a sensor that can show 50 N | WEAKER |
| 49 | Hazard 15: "Leave out until the scale also works for finer sensors" | See line 13 | As line 13 | **Leave out** until the scale works for every step count and the self-test counter no longer wraps | WEAKER |
| 50 | Hazard 16, answer: "Fix 0103" | The fix limits the error of the clock rate, it does not remove it | patches/service.md 8. Opened: fix 0103, `HostTime`: it refuses only a rate error of 5% or more. By hand: 5% of 50 ms = 2.5 ms | Fix 0103. The first rate can still be up to 5% wrong, 2.5 ms on an order due in 50 ms, until more clock messages have settled it | WEAKER |
| 64 | "Add a resistor on the wire as well" | It does not say where. At the stop board's end a broken wire would leave only the weak pull-up | patches/wires.md 11. Reasoning, no source needed | Add a resistor as well, at the drive's end of the cable: the chip's own pull-up is weak, and a broken wire must still read "stop". | WEAKER |
| 87 | Watchdogs: unloaded motor "Go" | As line 15 | As line 15 | *Unloaded motor cell:* Go, with nothing attached: after a supply dip or a pin reset it obeys orders that are still streaming | WRONG NOW |
| 89 | "Always both wires" | The program does not enforce it. Both start switched off and torque does not depend on them | patches/whole.md 1. Opened: `first.patch`, `refuse = config.stop_pin != 0 && …` | No-go yet. First in line. Always both wires. The program does not check this: with neither set, the motor runs and reports no fault | WEAKER |
| 90 | Reflex and permission: unloaded motor "Go" | Direction, unreachable limit and old numbers are open | Lines 37, 45, 47 above | *Unloaded motor cell:* Permission: go. Reflex: only after checking its direction and that the sensor can reach the limit | WEAKER |
| 91 | Recorder: "No hazard found" | Reading 16 or more record words as 8-bit or 16-bit numbers overruns the reply and stops the program. The record is also wiped at each start | patches/SECOND.md 4; patches/service.md 1, 5. Opened: `motor.patch:1690-1715` (always 4 bytes); `micro_server.cc:745-806` (checks the size asked for); `0004-recorder.patch:175`. By hand: 1 + 1 + 2 + 16 × 4 = 68 bytes, frame 64 | *Loaded joint cell:* No-go yet. Reading 16 or more record words as 8-bit or 16-bit numbers stops the drive, by code reading; fewer are enough if the reply carries other data. Ask for 32-bit numbers only. A reset erases the record | WRONG NOW |
| 92 | Shared clock, with fix 0103: unloaded motor "Go" | A refused motion order is still dropped with no fault. The clock never expires. A new order cancels the one that waits | patches/service.md 6 to 8. Opened: `0005-sync.patch`, `CommandAt`, `ToCycles`; `0103-timed-stop.patch`, which leaves the order without a clock as it was. By hand the time sum overflows 2³¹ ÷ 170 MHz = 12.6 s after the last clock message | *Unloaded motor cell:* Go, with one timed order waiting at a time and the clock sent at least every second (our choice; the sum overflows after 12.6 s). Refused motion orders are counted in 0x1d5 but raise no fault | WEAKER |
| 102 | What would turn "no-go yet" into "go" | The lock repair is missing from the list | patches/SECOND.md 1, 3 | **What would turn "no-go yet" into "go":** a lock that closes after every restart, a comparison of all settings at every start, the same tests on a real unloaded motor, a hundred power-ups with both wires checked, and a brake that has been seen to close on a missing pulse. | WEAKER |
| 111 | "Download the maker's release" | It names no version. Older ones have known faults, and the newest still has one | field/SECOND.md 1; field/issues.md 1 to 3. Library only | Download the maker's release 1.2.1 or newer: both the `moteus-fw` and the `moteus-bl` file. That is your way back. Older releases have worse known faults. On n1 and x1, 1.2.1 can still misread small currents on some boards; the maker has fixed that in the source but not yet in a release. | WEAKER |
| 136 | The tool prints errors for our `ext_` settings. "That is expected" | True, but our settings are then gone. A later return starts with the guards off | patches/service.md 17. Opened: `persistent_config.cc`, `Write`: it erases all and writes only the groups it knows | *Add:* Our settings are then erased. If you load our program again, set and check every `ext_` setting first. | WEAKER |
| 141 | "try again with `--bootloader-active`" | The advice is right but incomplete. With that option the tool neither reads nor restores the settings, the same as `--no-restore-config`, which this page forbids | **New, not in the library.** Opened: `vendor/moteus/lib/python/moteus/moteus_tool.py`, `if not self.args.bootloader_active and not self.args.no_restore_config` | If the update broke off and power stayed on, try again with `--bootloader-active`. This way does not write the settings back. Dump them afterwards and compare with `before.cfg`. If they differ, load the file with `--restore-config before.cfg`. | WEAKER |
| 143 | "Then load `before.cfg` again" | On an n1 with an old file, this brings back old gate settings. The repair runs only inside the update command | field/SECOND.md, one reviewer. Opened: `do_restore_config` writes each line as it stands; `moteus_tool.py:185-187` gives 200 and 100 | *Add:* If the file was saved on an n1 with firmware older than 1.1.2, then read `drv8323_conf.idriven_hs_ma` and `idriven_ls_ma`. The maker's present values are 200 and 100. | WEAKER |
| 145 | Saving with the motor off "avoids hazards 8 and 9 in one habit" | It avoids the fall. Power can still fail during the save | patches/service.md, contradictions. Opened: `Write` erases first, then writes | **Save settings only with the motor off and the joint supported.** That avoids the fall of hazard 8. It does not prevent hazard 9: keep the power on, then read the settings back. | WRONG NOW |
| 167 | "The second version of fix 0102 has had no reader but its author" | It has since been read line by line, and the open points of lines 37, 45 and 47 came from that | patches/wires.md 5, 6 and 9; patches/service.md 9 to 11 | The second version of fix 0102 has since been read by others, who found the open points above. It has not been run again. | STALE LINK |

## topics/IMAGE.md

| Line | The sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 110 | Without the encoder check, "a frozen or slipped encoder is not noticed by the drive" | Too absolute. The maker's own error limits catch some | Opened: [FAULTWIRE](../../topics/FAULTWIRE.md) 66 and 67 | A frozen or slipped encoder is noticed only by the maker's error limits, if they are set, and not at rest | WEAKER |
| 112 | The encoder check "is also the least certain addition" | Two more faults are known | As PATCHREVIEW 13 | *Add:* By code reading it can also switch off a healthy, nearly still motor after 40 to 80 hours of unbroken control. | STRONGER |
| 127 | Recorder: 700 of 700 samples | True for a fault without a restart. A reset erases the record | patches/service.md 5. Opened: `0004-recorder.patch:175` | *Add:* A watchdog reset or a stop-board reset erases the record. | WEAKER |
| 128 | Timed commands: "None missed" | The test let each order run before it sent the next. Orders sent faster than their lead time cancel each other | patches/service.md 6. Opened: `CommandAt`; `firmware/crate/ext.rs:485-510`: one order each 5 ms, about 3 ms ahead, first 60 of 180 not scored. The image test calls the same routine (`studies/image/image.rs:551`) | None missed, with one order waiting at a time. An order sent before the last one has run cancels it. Both acted within 35 µs of each other on c1 at 25 kHz, 50 on n1 and 75 on x1, about one control step | WEAKER |

## topics/FAULTWIRE.md

| Line | The sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 3 | "the hand ended up to 74 mm past its planned path" | The heavy joint has too little inertia for a load at the hand | followup/true-arm.md and its review. Opened: `studies/watcher/sim.py:20-22`: 17.6 kg at 0.1 m, so 0.20 kg·m². By hand: 17.3 N·m from a weight 0.4 m out needs about 0.70 | *Add after the sentence:* The simulated load has 0.20 kg·m². A real weight 0.4 m out has about 0.70, so the heavy-joint distances need a rerun: probably longer after a fault at speed, shorter from rest. | NEEDS RERUN |
| 1, 13, 139 | "A weak wrong push still goes unreported"; "neither drive reports it" | Too absolute, and a later study tried a cure. At 30% of full voltage Revision E itself stopped 54 of 60 machines, and moteus with the current check 44 of 60 | Opened: [CURRENTCHECK](../../topics/CURRENTCHECK.md) 5, 7 and 93; [WEAKOUT](../../topics/WEAKOUT.md) 3 and its review list | *Line 13:* **A weaker wrong output is worse, and neither drive catches it on every machine.** *(Keep the numbers.) Add:* A later rule in the drive cut this to 4 mm off the path in simulation. A review still found 86 mm more travel along the path, and false stops with a hot motor ([weak wrong voltage](../../topics/WEAKOUT.md)). *Title:* "may still go unreported". | WRONG NOW |
| 97–116, 131–134, 139 | All heavy-joint distances | Same cause. The arm columns use a three-part arm with real masses and are not affected | As line 3 | *Add under each table:* Heavy-joint distances use a load of 0.20 kg·m² and wait for a rerun. | NEEDS RERUN |
| 39 | "Same pins on all three boards" | Same processor pins. On c1 the AUX1 connector is not fitted. On n1 r1.2 two 2 kΩ resistors join the stop and health pins, so an opened stop wire may not stop the motor | field/SECOND.md 8, 10. Opened: `hw/c1/r1.2/aux1.kicad_sch` (AUX1, POPULATE 0); `hw/n1/r1.2/moteus_n1.brd` (R33, R34 on one net); `hw/n1/r1.3/moteus_n1.brd` (diodes D13, D14 between). The r1.1 board file joins them as r1.2 does. The behaviour is a hand estimate | **Same processor pins on all three boards** (sources as now). On c1 the AUX1 connector is not fitted: solder one, or use aux2. **Do not use these pins on an n1 r1.1 or r1.2:** two resistors join them, and an opened stop wire may go unseen. Ask for r1.3. | WRONG NOW |
| 41 | "aux2 A and D also work, tested on all three boards" | True, but pin A is then lost to a sensor on SPI, the fast sensor bus. On c1 pin D belongs to the delivered serial port | field/SECOND.md 10. Opened: `fw/moteus_controller.cc:469-479` (A is an SPI2 pin, D a USART1 pin); `docs/reference/configuration.md:497-500` | aux2 A and D also work, tested on all three boards in the emulator. An output sensor on SPI needs aux2 A, so it cannot share. On c1 you give up the serial port, which is on aux2 there. r4 and r5 are not covered. | WEAKER |
| 45 | The pin changes "only while the drive is making commanded torque with no fault" | It changes in four modes, also at 0 A | patches/wires.md 7. Opened: `first.patch:563-573`, `kHealthy` | The pin changes only at the end of a finished control step, and only in current, position, zero-velocity or stay-within mode with no fault. It does not show that torque is being made: an order of 0 A still pulses. | WRONG NOW |
| 49 | "If the settings are lost, … the brakes stay shut" | On n1 and x1 the pins then return to the serial port, which may send edges | patches/wires.md 13. Opened: `docs/reference/configuration.md:499-500` | *Add:* On n1 and x1 the pins then go back to the serial port, so the receiver must ask for a steady pulse rate, not just some changes. | WEAKER |
| 65 | "Commands stop arriving: 100 ms, the drive's own limit" | Only position and stay-within modes time out | patches/SECOND.md 6. Opened: `vendor/moteus/fw/bldc_servo_control.h`, the `kPositionTimeout` test | Commands stop arriving, position mode: 100 ms, the drive's own limit. **In current or zero-velocity mode: never,** and the pulse goes on (code reading). Required permission, in `motor.patch` only, ends both | WRONG NOW |
| 76 | It follows its last command "until its own command time limit: 0.1 s" | Same | Same | *Add after "0.1 s as delivered":* , in position mode only. In current mode the maker's program has no limit; our watchdog patch switches off after 35 to 43 ms. | WRONG NOW |
| 85 | "A receiver set between 0.2 and 0.3 ms leaves room" | True only if it counts both edges. The timer later chosen for the stop board restarts on one edge direction | stopboards/relay.md 3. Opened: `docs/datasheets/sn74lvc1g123.pdf`, function table. By hand: 103 + 67 = 170 µs, and 2 × 103 = 206 µs | A receiver that restarts on every change and is set between 0.2 and 0.3 ms leaves room. One that restarts on rising edges only may wait 170 to 206 µs in healthy work, by hand. Its shortest time, with all part tolerances, must stay above that. | WEAKER |
| 105 | The trip "might shorten the fall or stop healthy work" | The second half has since been counted | Opened: [CURRENTCHECK](../../topics/CURRENTCHECK.md) 13 | It might shorten the fall. On a board that trips early it would also stop healthy hard work: 173 of 200 simulated x1 machines passed 81 A, the low end of the range. | STRONGER |
| 138, 176 | "use 2 times on x1" | Two conditions are missing | patches/SECOND.md, "No change needed". Opened: CURRENTCHECK 9, 204, 217 | *Add to both:* Leave field weakening off: with it, 2 times still stops healthy drives. This was tested at 15 kHz, not at the 20 kHz of our [parts list](PACKAGE.md). | WEAKER |
| 154 | "102 of 112 runs in which the only holding part broke were not stopped" | The linked page now has other numbers | Opened: [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) 9 and its table | In the [virtual joint](VIRTUALJOINT.md), 94 of 96 runs with nothing left to hold the arm were not stopped or not even noticed. | STALE LINK |
| 175 | Open the stop wire once the brakes have had time to grip: 45 ms | Time alone is not enough. With a brake that did not grip, the arm fell on 16 of 16 simulated machines | stopboards/against.md 10. Opened: [STOPBOARD](../../topics/STOPBOARD.md), "How a stop runs", rule 3 | To stop on purpose, **close the brakes first and let the healthy drive go on holding.** After 45 ms lower its torque slowly and watch the joint. Open the stop wire only when the brake carries the load alone. Our simulated board does not look yet. *(Keep the rest.)* | WRONG NOW |

## topics/RESETSTOP.md

| Line | The sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 5 | "15 µs adds 0.004 rad/s … 15 ms … adds 3.8 rad/s" | Same light load. The ratio of a thousand does not change | Opened: `studies/faults/joints.py:19` (j = 0.2) and `resetstop/motor.json:465-467`. By hand at 0.70 + 0.02 kg·m²: 55.7 N·m ÷ 0.72 = 77 rad/s², so 0.0012 and 1.2 rad/s | On our simulated heavy joint, falling at full torque, 15 µs adds 0.004 rad/s and 15 ms adds 3.8 rad/s, a thousand times more. With a real weight 0.4 m out it is about 0.0012 and 1.2 rad/s, by hand. | NEEDS RERUN |
| 33 | "Processor sees reset: 12.3 µs" | The filter time in it is inferred from ST's pulse widths | blind/stm32-reset-COMPARE.md. Effect under 0.3 µs | *Add under the table:* The reset pin's filter time is inferred from ST's pulse limits of 70 and 350 ns. | WEAKER |
| 48 | "One motor turn is 45° at … our arm and heavy joints" | True for the 8:1 gears here. The joint now planned has 15:1 | By hand: 360 ÷ 15 = 24°; 3 × 24 = 72° | *Add:* With the 15:1 gear now planned, one turn is 24° and three are 72°. | WEAKER |
| 52 | "The fix is in the robot's software" | True, but software alone leaves a gap. Our own restart lock does not close after a pin reset, so orders already streaming are obeyed | followup/lock-after-reset.md. Opened: `first.patch:318` | *Add:* Stop sending motion before the reset pin is released. Our firmware lock closes only after a watchdog reset; it should close after every restart ([patch review](PATCHREVIEW.md)). | WEAKER |
| 52 | A second encoder "is documented to restore the position at power-on" | It picks the nearest turn and does not report how poor the match was | angle/practice.md 8. Library only | *Add:* By code reading it takes the nearest motor turn and does not say how well it fitted. The error left over can be up to half a motor turn. | WEAKER |
| 58, 62 | "Heavy, normal 60 A … **57.2 V**" | The run had only the board's own small capacitors. With 1.2 mF at the drive it stays near the battery voltage | switch/regen.md, windings sum. Opened: `resetstop/motor.py`, `CAP` × 0.4. By hand at 37.8 V: the windings' 0.027 J on 1.27 mF gives 38.4 V. The run's own 57.2 V means ½ × 67.7 µF × (57.2² − 42²) = 0.051 J, because the turning motor adds some. That gives 38.9 V | *Add under the table:* These runs have only the board's own capacitors. With 1.2 mF at the drive, the normal heavy case is about 39 V on a 37.8 V battery, by hand. A stuck drive still passes the limit: about 63 V. | WEAKER |
| 63–65, 69 | "'Over 200 V' means the transistors break down first" | The model has no surge diode. n1 and x1 carry an SMBJ51D and c1 an SMBJ48D. The rule stands: the diode still lets more than 54 V through | field/revisions.md 11. Opened: x1, n1 and c1 board files; no clamp in `motor.py`; Vishay 87606: SMBJ51D conducts from 57.6 to 61.8 V and allows 81.2 V at 7.4 A | "Over 200 V" is what the model gives without the surge diode that n1, c1 and x1 carry. The real peak should be lower while that diode survives, but still above the maker's limit. All three stay over the limit even if the capacitors keep their full marked value. | NEEDS RERUN |
| 73 | If the drive has only gone silent, the sequence waits for the brake before the reset | True of PROTECTION, which the sentence cites. Our stop board does otherwise: it resets after about 4 ms. PROTECTION 76 already says so, this page does not | stopboards/against.md 11. Opened: STOPBOARD, "How a stop runs"; `decide.h`, `T_ASK` = 3 ms | *Add:* The [stop board](STOPBOARD.md) does not wait: it resets a silent drive after about 4 ms. The two are not reconciled. Waiting helps when a frozen motor still holds some load, and harms when the drive is stuck pushing. | WEAKER |
| 128 | "Lost ground in the lead, or lead unplugged: No, and silently" | The later stop board sees an unplugged lead at once. A lost ground stays unseen | open/SECOND.md, card B. Opened: STOPBOARD 204 and its table of broken wires | *Two rows.* Lead unplugged: **No**. Our paper stop board would see it while running; without that board it is silent. Lost ground in the lead: **No**, and silently. Test at every start | WEAKER |
| 130 | "Pin 2 really is ground on r4 or n1, as the maker's drawings say" | Two sources now say reset | field/revisions.md 2. Library only | *Last cell:* Check with a meter first. The board files and the maker's 2024 pin list both say reset | STRONGER |
| 134 | "another 75 to 87° … Starting from rest, 2.3 to 4.0°" | Same light load | followup/true-arm-REVIEW.md. By hand at 0.72 kg·m², 28 ms brake: about 165° from 12 rad/s and 0.8° from rest | *Add:* These use a load of 0.20 kg·m². With a real weight 0.4 m out it is roughly double from top speed and about a third from rest, by hand. A rerun is needed. | NEEDS RERUN |
| 166 | "At 100 µs a heavy joint gains 0.025 rad/s" | Same. The pass limit stands | By hand: 77 × 0.0001 = 0.0077 rad/s | At 100 µs our simulated heavy joint gains 0.025 rad/s, and one with a real weight 0.4 m out about 0.008 (by hand). | NEEDS RERUN |

## FIRMWARE.md

| Line | The sentence now (short) | What is wrong | Evidence | Replacement | Class |
|---|---|---|---|---|---|
| 63 | Timed commands: "Nothing was lost" | One order each 5 ms, about 3 ms ahead, first 60 rounds not scored | As IMAGE 128. Opened: `firmware/crate/ext.rs:485-510` | Two drives changed voltage within 44 µs of each other, with clocks 0.6% apart. Nothing was lost with one order waiting at a time. An order sent before the last one has run cancels it | WEAKER |
| 87 | "There were no false alarms in seven healthy cases" | The cases last seconds. The self-test counter wraps after hours | patches/service.md 12. Opened: `firmware/patches/ext_supervisor.patch:102, 153` has the same lines | *Add:* These runs were short. By code reading, a counter can start the self test after 40 to 80 hours of unbroken control and switch off a healthy, nearly still motor. | WEAKER |
| 136 | "include the licence and mark changed files" | A compiled image also holds ST files under BSD-3-Clause, which asks for its own notice | open/licences.md 2. Opened: header of `fw/stm32g4xx_fdcan_typedefs.h` | If you pass it on, include the licence and mark changed files. A compiled image also needs ST's BSD-3-Clause notice. | WEAKER |

## Checked claims that still stand

**PATCHREVIEW**
- The four opening faults and their repairs, apart from the gaps above.
- Hazard 2: 0.127 turn (`emulator.json` has 0.1275).
- Slowest steps 4,047, 4,120, 4,762 and 4,844 cycles (`regression.json`).
- Fast memory left: 1,872 and 32 bytes (`build.json`).
- Hazard 8: a save outlasts a 20 ms permission. followup/permission-time.md keeps 20 ms.
- Both wire pins fall the safe way at reset (field/revisions.md 12).
- The step counter is sound, and `first.patch` has no wrongly sized register.
- "No addition is cleared for a loaded joint today."

**IMAGE**
- "Do not load this image."
- Main loop frozen: off in 35 to 42 ms. The extra 0.08 rad at 3 rad/s: 0.025 s × 3 = 0.075.
- c1 costs: ripple up by a fifth at 25 kHz and by half at 20 kHz. Steps 7 and 17 µs later.
- 998 of 1,000 late at 30 kHz in the hardest mode (`modes.json`).
- "Do not load the lower level yet": 173 of 200 and 200 of 200 match CURRENTCHECK.
- The recorder's memory overlaps nothing (patches/service.md 14).

**FAULTWIRE**
- The stop wire acts after two high readings in a row (`ISR_MustStop`).
- Stop time on x1: 2 × 66.7 = 133 µs, plus up to 15 µs.
- "Never fit our watchdog patch to a loaded joint without the health wire."
- 99, 1 and 0 of 200 for the current check, field weakening excepted.
- The order of the drives. The true-arm study says that the arm is the same for each drive.
- The brake sets most of the distance. 24 to 32 ms stays an estimate (brakes/SECOND.md).

**RESETSTOP**
- 14.9 µs typical and 61.4 µs worst. A blind estimate gave 15.5 µs typical. Neither is measured.
- One processor pin feeds all three all-off inputs.
- The drive boots but stays stopped until told to move. It then obeys an old position order.
- Rule 2: reset first, cut at least 3 ms later.
- Rule 3: a filter, and a transistor that switches on at 1 V or more.
- The 100 µs bench limit.
- The CAN risk stays an open suspicion.

**FIRMWARE**
- All six features fit. "Do not load the patches linked here."
- 20 kHz or slower with everything on.
- A frozen encoder at rest cannot be seen without moving.
- moteus is Apache-2.0, and no VESC code is used.

## What this does not cover

- **Rests on the library only:** the rows marked so, and behaviour that nobody has run. I did open the ST manual for the seven reset flags (RM0440 Rev 9, p. 327) and for the warning about a reset during a flash write (p. 102).
- **Not recounted:** the emulator tables, beyond the values named above.
- **Not checked:** whether the healthy stop in the FAULTWIRE study lacks the slow-down torque that the virtual joint's stop lacks (code-joint/FIXLIST.md). If it does, "extra travel" moves too.
- **Not listed:** style, and claims for which the library has no evidence either way.

## Changed by the second reader

2026-12-23. I read the five pages and the code or page behind the WRONG NOW and WEAKER rows. Nothing was run or measured. Every WRONG NOW and WEAKER row stays, some in a lower class or with new text.

**Added, missed by the first reader**

- FAULTWIRE 1, 13, 139: "neither drive reports" a weak wrong output is too absolute, and a later study is not mentioned.
- FAULTWIRE 39 and 41: n1 r1.1 has the same two resistors as r1.2. On c1 the aux2 pins cost the serial port.
- FAULTWIRE 138, 176: the "2 times" setting was tested at 15 kHz, not at our 20 kHz.
- PATCHREVIEW 50: fix 0103 still lets the first clock rate be up to 5% wrong.
- PATCHREVIEW 167: fix 0102 has had other readers since.
- RESETSTOP 52: the firmware lock does not close after a pin reset.

**Replacements that said too much, now corrected**

- PATCHREVIEW 15, 87: a rule for the computer cannot close the lock gap. Streaming orders act before it sees the restart. The text now says "nothing attached".
- PATCHREVIEW 13, IMAGE 112, FIRMWARE 87: the self test switches off only a motor that is nearly still.
- PATCHREVIEW 45: swapping the sensor's wires does correct the direction.
- PATCHREVIEW 91: "No-go yet", not "No-go". The fault is small and can be repaired.
- PATCHREVIEW 111: release 1.2.1 is not free of faults on n1 and x1.
- PATCHREVIEW 143: the check matters only for a file from firmware older than 1.1.2.
- FAULTWIRE 65, 76: required permission or our watchdog patch does end some of these cases.
- FAULTWIRE 105: only boards that trip early would stop healthy work.
- RESETSTOP 5, 166: "at most" was wrong. A lighter load gains more speed.
- RESETSTOP 58, 62: about 39 V, not 38. The first sum left out the energy from the turning motor.
- RESETSTOP 128: without our stop board an unplugged lead is still silent.

**Lowered from WRONG NOW to WEAKER:** PATCHREVIEW 47 and 141, FAULTWIRE 85, RESETSTOP 73 and 128. Each sentence is true but leaves something out.

**Not opened by me:** the Vishay sheet, the maker's 2024 pin list, the release files, the ST manual and the ST licence question beyond one file header. Those rows rest on the first reader or the library.
