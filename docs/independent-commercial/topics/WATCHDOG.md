# In emulation, timers already in the chip stop a frozen moteus in 0.2 ms

**Stock moteus can freeze with its outputs still running. Our firmware patch caught every freeze we injected.** If motor control froze, all six power transistors were off within 0.2 ms. A stopped processor clock took 0.8 to 1.06 ms. If only the main loop froze, motor control stayed alive and switched off after 35 to 43 ms. We ran the maker's firmware in a copy of the maker's emulator. No real drive was tested.

**The first version of this patch would have wiped a drive's settings at every save.** An independent reviewer found this after our own tests had passed. See [the settings mistake](#the-settings-mistake).

**The second version stopped a healthy motor.** Listing all the settings, as the maker's `moteus_tool --dump-config` does, holds up the main loop for up to 12 ms. Our limit was 5 ms. The [combined image study](IMAGE.md) found this. The limit is now 30 ms. **Every number below is from the third version,** with all firmware tests repeated. See [false stops](#does-it-ever-trip-by-mistake).

**So "the processor may freeze" is not, by itself, a reason to build custom hardware.** That holds only if the repaired patch also works on a real board. **Do not load this patch by itself.** *Added on 2026-12-23:* use the repaired `first.patch` from the [safety review](PATCHREVIEW.md), which adds the wires to the brakes. Two limits remain either way:

1. **A watchdog cannot see a program that runs but is wrong.** If such a program puts full voltage on the heavy joint, the hand goes 58 mm further, with or without this patch ([simulation](FAULTWIRE.md#two-faults-that-a-pulse-does-not-report)). A [current check](CURRENTCHECK.md) in firmware, now written, cuts that to about 10 mm in simulation. It misses weaker wrong outputs: at 30% of full voltage the hand still goes up to 137 mm further. Those need something outside the processor.
2. **Transistors off is not the same as safe.** A loaded joint without a brake falls. With a brake, it falls until the brake hears about the fault, so the drive must [tell it by wire](FAULTWIRE.md). A frozen drive holds a joint only if it was standing still. **A loaded joint that was lowering keeps sinking**, at about 3 rad/s in our [fault study](../PROTECTION.md).

Written 2026-12-22 03:06 UTC. Corrected 2026-12-22 08:32 UTC and 2026-12-22 10:10 UTC.

## Terms

- **Watchdog:** a timer that resets the processor unless the program keeps restarting it.
- **Control interrupt:** the code that runs 15,000 to 30,000 times a second and sets the motor voltages. The **main loop** does everything else, including the bus.
- **All-off line:** one processor pin that turns off all six power transistors when low.
- **Flash:** the chip's permanent memory. It has two halves, called banks. moteus keeps its program in both and its settings at the end of the second.
- Currents are peak phase values.

## What the patch adds

| Part | Time | Works without | What it does |
|---|---|---|---|
| Gate guard: timer 6 and one memory-copy channel | 200 µs | the program | Pulls the all-off line low |
| Window watchdog | 241–289 µs | the program | Resets the chip |
| Independent watchdog | 0.82–1.08 ms | the program **and the main clock** | Resets the chip |

Only the control interrupt restarts them, and only while the main loop is still counting. If the main loop stalls for 30 ms, the interrupt turns the motor off in the normal way, which takes another 6 to 13 ms. After 150 ms it lets the chip reset.

The patch uses the STM32G474's own parts ([RM0440](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) Rev 9, p. 1556–1569; [DS12288](https://www.st.com/resource/en/datasheet/stm32g474ce.pdf) Rev 6, p. 122 and 170).

## How fast each failure is stopped

Vendor code executed, on c1, n1 and x1 at 30 kHz PWM, and on c1 at 15 and 60 kHz.

| Failure | Stock moteus | Patched, time to all off | Patched runs |
|---|---|---|---:|
| Main loop stuck, interrupts off | **Never** | 154–200 µs | 140 |
| Control or timer interrupt stuck | **Never** | 154–200 µs | 280 |
| Processor core locked up | **Never** | 135–200 µs | 140 |
| Control interrupt switched off | **Never, and it still answers the bus** | 195–199 µs | 6 |
| Main clock stopped | **Never** | 0.82–1.06 ms | 140 |
| Main loop stuck, interrupts alive | Outputs stay on. The drive's own command timeout stops the motion | **35–43 ms** (10–18 ms with the old limit) | 18 |
| Crash the processor detects (hard fault) | 4 µs, then silent until power-off | 4 µs, then resets | 140 |
| Program reports a fatal error (assertion) | 4 µs, **but see below** | 4 µs | 140 |
| Wrong number in memory, program alive | **Not seen** | **Not seen** | 3 |

"Never" means not within the time watched: 4 ms for most rows, 20 ms for the clock, 150 to 250 ms for the interrupt switched off and the stuck main loop. Stock had 92 runs for most rows.

The switched-off interrupt matters most to a robot builder. **"It still replies" does not prove a stock moteus is in control.**

The clock-failure alarm in this chip (CSS) does not help. It watches only an external crystal (RM0440 p. 280), and moteus runs from the internal oscillator.

### A small fault in the stock crash code

In 18 of 92 injected fatal errors, stock firmware turned the outputs back on for about 0.4 ms. It lowers the all-off line first and disables the control interrupt second. An interrupt in between raises the line again. The driver chip keeps following its inputs for 50 µs after its enable pin falls ([DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf) p. 51). Swapping the order fixed it: 0 of 140. How often a real drive would hit this is unknown. We have not reported it to the maker.

## What it means at a joint

Our simulation, with moteus code running until the freeze. Worst of eight rotor angles, for the finger, arm and heavy joints used in the other studies.

**Program frozen, motor timers alive.** The last voltage stays on and acts like a brake:

| Joint holding still | Stock, never stops | Patched, brake grips 20 ms later | Patched, no brake |
|---|---:|---:|---:|
| Finger, pressing | 0.00 rad | 0.01 rad | same, no load |
| Arm, 3.2 N·m load | 0.00 rad | 0.02 rad | **falls 4.1 rad in 0.4 s** |
| Heavy, 17.3 N·m load | 0.00 rad | 0.03 rad | **falls 6.0 rad in 0.4 s** |

A real joint would hit its end stop first.

**These rows are for a joint at rest. Lowering is worse.** In the fault study, a stock drive that froze while lowering let the arm and heavy joint move over 50° in 0.4 s. A separate supervisor, reset and brake cut that to 12–13° of travel. **We have since run the patch there, and alone it makes the heavy joint fall further:** 67 mm of extra hand travel against 6 mm for stock when the program freezes, with a 20 ms brake. The motor lets go at once, but the brakes hear of it only when the bus goes silent. With a [health wire](FAULTWIRE.md) to the brakes it is 5 mm. If the output also jumps to full voltage it is 9 mm, or 27 mm if the clock stops. All of these come on top of a healthy stop, which itself ends up to 35 mm past the plan with this brake and 70 mm with a 28 ms one. **So do not fit this patch to a loaded joint without that wire.**

When moving, the freeze itself brakes hard: stock peaks at 31 A in the arm and 118 A in the heavy joint. The patch cuts those to 10 A and 35 A.

**Clock stopped.** The output pins stay where they were, so full supply voltage can sit on the motor:

| Joint, worst case | Never stopped | 17.6 ms (VESC's nominal time) | Independent watchdog, 1.1 ms |
|---|---:|---:|---:|
| Finger | 37 A | 37 A | 15 A |
| Arm | 191 A | 191 A | 135 A |
| Heavy | 461 A | 461 A | 425 A |
| Simulated transistor past 175 °C, heavy joint | after 7 ms | after 7 ms | no |
| Simulated transistor past 175 °C, arm | after 38 ms | no | no |
| Furthest travel while holding | 0.06 rad | 0.34 rad | 0.10 rad |

**We do not know whether a drive survives 425 A.** Only transistor heating was judged. The motor's inductance is held constant, so a motor whose iron saturates would draw more. Current shunts, copper and connectors are not modelled.

**The driver chip's own current trip is not in this table.** It works without the processor. In a [separate simulation](RESETSTOP.md), lowering its saved setting held a stuck heavy drive to about 214 A, where the maker's setting may never act. We have not run the two together, and false trips are untested.

A bad stop is a matter of luck. With a lightly loaded motor, all 232 randomly timed clock stops froze with the windings shorted, which is harmless. We then stopped the clock at the worst moment on purpose, 30 times. The current reached 247 to 273 A before the reset, against 354 to 371 A in stock firmware.

## The settings mistake

While one bank of the flash is erased or written, any read of that bank stops the processor until it ends (RM0440 p. 103). An erase takes up to 24.5 ms per page (DS12288 p. 124), and a save erases two. moteus reads constants from the second bank in every control step, so a save stops motor control. Our 0.2 ms limits then reset the chip in the middle of the erase.

Our emulator had left this rule out, and it erased the wrong page as well. With both corrected:

| Saving over earlier settings | Stock moteus | Our first memory layout | Repaired patch |
|---|---|---|---|
| Different runs | 64 | 20 | 32 |
| Settings kept | 62 of 64 | **None: back to defaults** | All |
| Longest stop of motor control | 24.5 ms | Reset after 0.2 to 0.3 ms | None |
| Motor holding during the save | Dropped with fault 37 in 30 of 32 | Reset | Kept holding, 16 of 16 |

The runs cover c1, n1 and x1, three PWM rates, and typical and slowest erase times. Twelve of the repaired runs also had a Hall, Orbis or BiSS-C encoder set up.

**The repair is still firmware only.** The linker script, which decides what goes where in memory, now puts all constants and nearly all code in the first bank. The build fails if they no longer fit; 11 kB is left. The six [firmware additions](../FIRMWARE.md) are not in this build. A later [combined image](IMAGE.md) holds both, with 3,648 bytes of the first bank left. A search of the finished program finds nothing in the second bank that the control interrupt reaches, apart from the crash report. Calls through pointers are not searched, only tested.

**ST's list of chip errors held a second trap.** Reading one bank while writing the other can corrupt the data cache, a small fast copy of flash ([ES0430](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) Rev 10, 2.2.2). The repaired patch turns that cache off during a save. Stock moteus leaves it on for all 356 writes. The emulator counts these writes but does not model the damage.

**Stock moteus has its own problem here, if the emulator is right.** In 2 of 32 saves with the motor stopped, it hung in its timer interrupt, stopped answering the bus and lost its settings. Owners would probably have noticed a fault that common, so the emulator may exaggerate. A real board can settle it: save settings while holding, and look for fault 37. Until then, **save only with the motor stopped and the joint supported, then read the settings back.**

A freeze or power loss during the roughly 0.1 s of a save can still lose the settings, with either firmware. We did not run that case.

## Does it ever trip by mistake?

**The version before this one did, in ordinary use.** With its 5 ms limit, listing all settings stopped a healthy holding motor with fault 64 in 3 of 5 board and rate settings. Our own test had read only the start of the list.

The repaired patch did not trip in 65 runs of 13 activities on five board and PWM settings, nor in 15 full listings. No resets, and no new faults.

| Activity | Longest wait | Limit |
|---|---:|---:|
| Heaviest control calculation, bus never empty | 94 µs between restarts | 200 µs |
| Reloading all settings | 103 µs | 200 µs |
| Saving settings, control interrupt | 69 µs | 200 µs |
| Main loop, encoder calibration | 2.8 ms | 30 ms |
| **Main loop, listing all settings** | **8.8 ms** | 30 ms |
| Same, with the heaviest control work | **12.1 ms** | 30 ms |
| Saving settings, main loop | 109 ms | 150 ms |

**What the longer limit costs:** a main loop that sticks is caught about 25 ms later. The motor keeps following the last command meanwhile. The drive's own command timeout, 100 ms as delivered, does not act sooner.

These are short runs, not days of use. A freeze that starts during a save can take up to 150 ms to be caught.

**Cost:** 74 to 133 processor cycles per control step at the median. The slowest step goes from 3,928 to 4,016 of 5,666 available. The program grows by 824 bytes, 0.3%. The patch adds 194 lines, of which 120 are the linker script, mostly a copy of the one the maker's build generates. One further file has 113 lines of code.

## After a reset

- The drive answers the bus again after **15 to 18 ms**, with its saved settings, unless the reset fell within a save.
- It stays off and reports fault 63, even with commands still arriving, until the host sends **stop**. We checked 1.5 s of continued commands.
- **It has forgotten which motor turn it is on.** The host must find the position again. [RESETSTOP.md](RESETSTOP.md) shows what happens otherwise.
- Firmware updates still reach the bootloader, 7 ms later than before. No watchdog runs during the update itself.

## Our patch was wrong six times

1. It took the end of a settings save for a freeze and dropped the motor.
2. After a reset it obeyed the still-streaming host and started moving again.
3. After a short freeze it briefly turned the outputs back on to cool down. We found this one by reading.
4. It lost all settings at every save. A reviewer found this one.
5. It left the data cache on while writing. We found this in ST's error list.
6. It stopped a healthy motor when all settings were listed. A reviewer of the [combined image](IMAGE.md) found this one.

All six now have tests. **Treat this patch as a tested idea, not a finished safety feature.** The fourth mistake passed every test we had, because our model of the chip was wrong. The sixth passed because our test stopped reading too early. Another one may be hiding the same way. Anyone who uses the patch must try it on a real board and carry it through each vendor update.

## VESC already has a watchdog, but a slower one

We ran VESC's own `timeout.c`, unmodified, on a simulated clock, 2,000 runs per row.

| Failure | Nominal clock | Over the chip's full clock range |
|---|---:|---:|
| Whole processor frozen | 7.6–17.6 ms | 2.0–33.2 ms |
| Motor control interrupt dead | 17.6–27.6 ms | 12.0–43.0 ms |
| Bus thread dead | 13.9–23.9 ms | 8.3–39.4 ms |

- That is fast enough for a program freeze. In our heavy joint it is too slow for a stopped clock.
- While saving settings the limit becomes 22 to 60 s, but VESC releases the motor first (`conf_general.c:306-313`).
- After a watchdog reset it reports a fault and ignores commands for 0.5 s by default. From reading the code, it then obeys again.

## What still needs something outside the processor

| Failure | Why no on-chip watchdog helps | Least outside help |
|---|---|---|
| Program alive but wrong: bad number, wrong encoder offset | It keeps restarting the watchdogs | Independent output encoder and a small supervisor on the [reset pin](RESETSTOP.md) |
| Encoder or current sensor lies | Same | Same |
| All-off pin or processor damaged | The order never leaves the chip | Supply cut-off |
| Driver chip failed, or lost its settings | It ignores or misreads the all-off line | Supply cut-off |
| Power transistor shorted | Nothing left to switch | Supply cut-off |
| Main clock and watchdog clock both dead | No timer runs | Reset pin or supply cut-off |
| Freeze before the watchdogs start | Not started yet, but the outputs are off | None needed |
| Loaded joint falls once off | The watchdog causes this | Brake or balance |

**None of these needs a custom motor controller.** They need a few outside parts, the same ones the earlier studies recommend.

## Review objections

All six were checked against ST's documents, the source and new runs. All six were right, and none was rejected.

| Objection | What we did |
|---|---|
| A save resets the drive and loses its settings | Confirmed in 20 of 20 runs. Emulator, patch and tests changed |
| The emulator erased program memory, not the settings page | Confirmed. Every save run now checks that no program byte changed |
| Writing single words also uses up the time limit | Confirmed. With erases made instant, word writes alone still dropped the motor in 2 of 6 runs. In an earlier build they dropped it in one and reset the drive in another. The same repair removes them |
| "Closes it at no hardware cost" claimed too much | Reworded, and made conditional on a real board |
| Stock motor control also stops during a save | Added above |
| 391 A "no transistor passes 175 °C" reads as survival | Rerun at the full voltage a stuck pin can apply: 425 A. Survival is stated as unknown |

## Repeat it

Commands: [studies/watchdog/README.md](../../../independent/commercial/studies/watchdog/README.md). Numbers: `studies/watchdog/results/`. Checks: `tests/test_watchdog.py`, `tests/test_watchdog_flash.py` and `tests/test_watchdog_listing.py`, up to two minutes each on a busy computer. The last one keeps the false stop as a failing case and checks that this patch and the one in the combined image stay the same. The study used a quick development build. The vendor's own build system gave the same results in 14 spot checks, with times a few microseconds apart (`results/clean_check.json`). A stopped clock differed by up to 89 µs, because that timer runs on its own clock.

## What this does not show

- **Nothing about a real board.** The watchdog, timer, reset and flash models are ours. The watchdog times match ST's published examples. The flash stop follows one sentence in ST's manual, and we assume the whole processor waits.
- That the emulator has no other gap like the one the reviewer found.
- Encoders sending real data during a save. The Hall, Orbis and BiSS-C runs had the code active but no working sensor attached.
- The independent watchdog's exact shortest time. We let it run up to one count short. ST only says its timing is uncertain by about one clock period (DS12288 p. 170).
- Two rare chip errors after a reset: a lost first write to memory (ES0430 2.2.6) and unpredictable backup registers after power-on (2.2.5). The patch does not handle them. ES0430 lists nothing for either watchdog or timer 6.
- The real switch-off delay of the pins. The model uses zero, and RESETSTOP.md estimates about 15 µs.
- Certified safety, or protection against a deliberately changed program.
- r4 and r5 boards, and ODrive.
