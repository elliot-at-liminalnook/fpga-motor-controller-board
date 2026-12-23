# The stop board's program now exists: the compiled code decides exactly like the source in the virtual joint, and the search for holes found six

Until now the board that everything relies on was only rules inside a simulation. Now it is one C program for the processor the board needs.

- **Same decisions.** The compiled machine code ran in an emulator on readings recorded in the virtual joint. In every step it gave the same orders as the source inside the joint, and its memory was the same bit for bit.
- **Same stops as the modelled board**, on 6 fresh machines and 10 faults. The table is below.
- **It fits.** The longest step we could make takes 320 µs of the 500 µs it has.
- **Six holes found and closed.** The worst: one wrong bit in memory undid a stop, with nobody at the button.
- **All 56 checks of the solver hold** for the two functions that may start, stop and cut. The part that judges motion is not proved, only tried.

Nothing here has run on a real processor. The program is **our design**; the drive in the virtual joint is a **reproduced algorithm**.

## Words

- **Stop board:** closes the brake, resets a drive or cuts its supply when something is wrong. See [STOPBOARD](STOPBOARD.md).
- **Virtual joint:** our simulation of one robot joint with drive, motor, gear and brake. See [VIRTUALJOINT](VIRTUALJOINT.md).
- **Emulator:** a program that executes another processor's machine code. We use the one the maker of moteus wrote for his own firmware.
- **Watchdog:** a timer that acts unless the program keeps resetting it. Here there are two: the alive timer, a chip beside the processor, and one inside it.
- **Solver:** a program (z3) that either finds values which break a rule or shows that none exist.
- **Ready:** the drive may run, the brake is still closed.

## What the program does

Every 0.5 ms it reads the health wires, the angle chips, 16 voltages and currents, 5 state pins and three buses. It decides. Then it sets the brakes, reset leads, stop wires and supply switches, and turns the pin that keeps the alive timer content.

- **No interrupts, no heap, no recursion, no wait without a limit** except the one for the next step. If that one never ends, both watchdogs act.
- **Every stage is a 32 bit code word, stored twice.** The two brake switches are worked out from different copies.
- **Its own limits are checked against a checksum** all the time.
- **It sends one kind of bus frame:** the answer to the robot computer's trick question.

**The processor is the STM32G474VE** with 100 pins. [STOPBOARD](STOPBOARD.md) had already found that the 48 pin part is too small and that four joints need 68 pins. All pins are now assigned from the maker's data sheet: [`pins.csv`](../../../independent/commercial/studies/boardfirmware/pins.csv).

## What failed, and the repair

<!-- found -->
| What failed | Found by | Repair |
| --- | --- | --- |
| One wrong memory bit undid a stop with nobody at the button: 9 of 8,032 bits | turning every bit, with a robot computer that keeps asking | The two notes that can wake a joint are now 8 bit code words. 0 of 8,032 bits |
| A joint ran on with its branch switched off by damaged memory | solver | Branch not on: brake |
| In "ready", a drive could push its joint through the closed brake for 10 s and nobody looked | writing the rule down, then search and solver | More than 0.05 rad, or a serious word from the watcher: reset |
| In "ready", a drive stayed awake for ever if nobody asked for its brake | search | Back to reset after 10 s |
| A brake could open before the motion watcher had warmed up | search | The order waits for watcher and angle |
| The watcher never saw the angle if its pulses always came in the other half millisecond. The brake then never opened | four-joint recording for the emulator | A pulse from the last 2 ms counts |
<!-- end -->

Each old rule is still in the source behind a switch. A test, the search or the solver turns it on and must find the hole again.

**One rule we changed did not help.** The modelled board cuts the supply of the whole branch when a stopped joint still turns after 9 ms. Ours waits until the brake had time to grip and then looks at how far the joint moved. In the table for three joints the neighbours went up to 3.7 mm farther with it. Only the supply peak was a little lower. On this evidence the old rule is as good or better; which one to keep is open.

## Same source, same decisions

<!-- emulator -->
| Recording | Steps | Steps with another order | Steps with other memory |
| --- | --- | --- | --- |
| healthy lowering | 3,000 | 0 | 0 |
| planned stop | 3,000 | 0 | 0 |
| drive program stops; clock counter goes round | 3,000 | 0 | 0 |
| motor angle jumps | 3,000 | 0 | 0 |
| four joints, 9 kinds of full bus | 12,360 | 0 | 0 |
| random memory at power-up, 3 times | 3,360 | 0 | 0 |
<!-- end -->

The peripherals in the emulator are our model, written from the reference manual. A signal reaches the program only if the program set up the right pin, clock and mode. So a wrong pin shows as a dead input.

## Time and memory

<!-- cost -->
|  | Found | Room |
| --- | --- | --- |
| Longest step, one joint, normal bus | 55 µs | 500 µs |
| Longest step, four joints, 12 full frames (random valid pieces) | 320 µs | 500 µs |
| Deepest stack, measured | 468 bytes |  |
| Deepest stack, added up from the compiler's own figures | 472 bytes |  |
| Memory for data | 2,068 bytes | 81,920 bytes |
| Program | 13,880 bytes | 524,288 bytes |
| Power-up to the first step | 0.62 ms |  |
| Program hangs: the processor's own watchdog bites after | 5.12 ms | 5.12 ms by hand |
<!-- end -->

The longest step is the longest we **found**, with thousands of made-up bus loads. It is no proof. If a step ever took too long, the alive timer (2.25 to 3.75 ms) would close the brakes.

## In the virtual joint, against the modelled board

<!-- joint -->
| Fault | Stopped, of the machines where it had an effect: model / program | Farthest moved: model / program | Largest difference on one machine | Largest difference in when it was noticed |
| --- | --- | --- | --- | --- |
| none, then a planned stop | 0 / 0 before the planned stop | 68.3 / 68.3 mm | 0.0 mm |  |
| drive program frozen | 6 / 6 of 6 | 52.8 / 52.8 mm | 0.0 mm | 0.3 ms |
| strong wrong voltage | 6 / 6 of 6 | 52.5 / 52.5 mm | 0.0 mm | 0.0 ms |
| motor angle sensor slipped | 5 / 5 of 5 | 22.5 / 22.5 mm | 0.0 mm | 0.1 ms |
| robot computer silent | 6 / 6 of 6 | 90.4 / 90.4 mm | 0.0 mm | 0.2 ms |
| health wire stuck healthy | 6 / 6 of 6 | 159.3 / 159.3 mm | 0.0 mm | 0.5 ms |
| watcher program frozen | 6 / 6 of 6 | 73.2 / 73.2 mm | 0.0 mm | 0.0 ms |
| joint angle sensor dead | 6 / 6 of 6 | 71.4 / 71.4 mm | 0.1 mm | 0.5 ms |
| drive answers nothing | 6 / 6 of 6 | 84.8 / 84.8 mm | 0.0 mm | 0.0 ms |
| output stage ignores off | 6 / 6 of 6 | 159.3 / 159.3 mm | 0.0 mm | nobody noticed |
| drive repeats its last answer | 6 / 6 of 6 | 84.8 / 84.8 mm | 0.0 mm | 0.0 ms |
<!-- end -->

Six machines, one moment each. "Farthest moved" counts from the fault to rest, along the path as well as off it. The slipped sensor had no effect on one machine, and neither board stopped it. Both boards follow the same rules, so equal results show that the translation into a real program is right. They do not show that the rules are good.

Three joints on one branch, the middle drive freezes:

<!-- leg -->
| Freeze at | Board | Frozen joint, beyond a planned stop | Other joints, beyond a planned stop | Supply cut after |
| --- | --- | --- | --- | --- |
| 0.65 s | model | 24.1 mm | 5.4 mm | 13 ms |
| 0.65 s | program | 24.1 mm | 5.7 mm | 72 ms |
| 0.65 s | program, old cut rule | 24.1 mm | 5.4 mm | 14 ms |
| 0.75 s | model | 38.5 mm | 10.5 mm | 12 ms |
| 0.75 s | program | 38.5 mm | 14.2 mm | never |
| 0.75 s | program, old cut rule | 38.5 mm | 10.9 mm | 14 ms |
| 0.85 s | model | 29.1 mm | 2.7 mm | 12 ms |
| 0.85 s | program | 29.1 mm | 2.9 mm | 74 ms |
| 0.85 s | program, old cut rule | 29.1 mm | 2.7 mm | 14 ms |
<!-- end -->

## Rules that hold

**Proved** with the real times and full timers, for any number of steps and any input:

- A stop never becomes weaker without a new start. A new start needs a person who pressed the button for 100 ms and let go since the last start.
- No start while any joint is not at rest.
- A brake opens only on an order, with the watcher warm and the angle seen. It stays open only with the branch on, the run latch set, the angle present and the limits undamaged.
- Without pulses a brake closes in the same step. A drive that never pulses gets its brake closed after 20.5 ms.
- A drive that is fine holds the load until its brake had 45 ms to grip. Another joint's trouble does not change that. This is what "stops do not fight" means here.
- The supply is cut only after every joint has been told to brake.
- A drive awake against a closed brake is put in reset if the joint moves, and after 10 s in any case.
- No timer goes round.
- One wrong bit in any number these two functions keep wakes no stopped joint and starts nothing in the step that follows.

**Tried in every order:** 355,285 states for one joint and 1,831,985 for two joints on one branch, with the waiting times cut to a few steps. No rule broke. The planted mistakes were all found, by the search, the solver or both.

**Power-up and brown-out:** the emulator saw no pin order anything before the first step, also with random memory. A restart at any of 392 moments, with a robot computer that kept asking, released no drive.

## One wrong bit

<!-- bits -->
| Moment | Wrong bits tried, one at a time | Brake ordered open | Stop missed | Stopped for nothing |
| --- | --- | --- | --- | --- |
| before the first start, the robot computer keeps asking | 24,160 | 0 | no stop due |  |
| ready, brake closed, no order to open | 8,608 | 0 | no stop due |  |
| after the stop, the robot computer keeps asking | 24,160 | 0 | no stop due |  |
| running, then the drive program stops 10 ms later | 8,608 | already open | 0 | 368 |
| running, then the motor angle jumps 10 ms later | 8,608 | already open | 0 | 368 |
<!-- end -->

A stop for nothing is the price of the double storage. Wrong bits in the stored limits closed the brake within 25.5 ms at the latest.

## What this does not show

- **No hardware.** The emulator has no noise, no bad solder joint, no analog error, no bus bit errors and no real brown-out inside the chip. The brown-out level is a setting in the chip that this program does not write.
- **The motion watcher is not proved.** It uses fractional numbers, which the solver does not read. It was compared, and tried with wrong bits at two moments of one motion.
- **The rules may still be the wrong rules.** The proof shows that the program keeps them. [VIRTUALJOINT](VIRTUALJOINT.md) shows what they miss: if the gear slips or the brake does not grip, this program can do nothing.
- **Two wrong bits at once**, and wrong bits in the pin settings of the processor, were not tried. The program writes its orders again every step, but not the pin settings.
- **The test at every start is missing.** STOPBOARD asks for one: brakes, clamp, both watchdogs. So are both temperatures, the supply switch's own fault line and the voltage before that switch.
- **A flooded bus.** The program looks at 12 frames in a step at most and drops the rest. A drive that is not heard counts as silent, so its joint stops.
- **A flash fault before power-up** gets into the checksum the program compares with. Only the robot computer can see it, in the answer to its question.
- **The virtual joint was still under review** when we compared the boards. The hashes of its files are stored with the result.

## Repeat it

`independent/commercial/studies/boardfirmware/run_all.sh program`, then `run_all.sh joint`. Files and choices: [README](../../../independent/commercial/studies/boardfirmware/README.md).
