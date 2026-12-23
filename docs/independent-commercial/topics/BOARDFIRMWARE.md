# The stop board's program now exists: the compiled code decides exactly like the source in the virtual joint, and the search for holes found six

Until now the board that everything relies on was only rules inside a simulation. Now it is one C program for the processor the board needs.

- **Same decisions.** The compiled machine code ran in an emulator on readings recorded in the virtual joint. In every step it gave the same orders as the source inside the joint, and its memory was the same bit for bit.
- **Same stops as the modelled board**, on RUNMACHINES machines and CASECOUNT faults. The table is below.
- **It fits.** The longest step we could make takes 320 µs of the 500 µs it has.
- **Six holes found and closed.** The worst: one wrong bit in memory undid a stop, with nobody at the button.
- **56 rules are proved** for the two functions that may start, stop and cut. The part that judges motion is not proved, only tried.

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
<!-- end -->

Each old rule is still in the source behind a switch. A test turns it on and checks that the hole comes back.

**One rule we changed did not help.** The modelled board cuts the supply of the whole branch when a stopped joint still turns after 9 ms. Ours waits until the brake had time to grip and then looks at how far the joint moved. In the table for three joints the neighbours did no better with it.

## Same source, same decisions

<!-- emulator -->
<!-- end -->

The peripherals in the emulator are our model, written from the reference manual. A signal reaches the program only if the program set up the right pin, clock and mode. So a wrong pin shows as a dead input.

## Time and memory

<!-- cost -->
<!-- end -->

The longest step is the longest we **found**, with thousands of made-up bus loads. It is no proof. If a step ever took too long, the alive timer (2.25 to 3.75 ms) would close the brakes.

## In the virtual joint, against the modelled board

<!-- joint -->
<!-- end -->

"Farthest moved" counts from the fault to rest. Both boards follow the same rules, so equal results show that the translation into a real program is right. They do not show that the rules are good.

Three joints on one branch, the middle drive freezes:

<!-- leg -->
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
- **JOINTSTATE**

## Repeat it

`independent/commercial/studies/boardfirmware/run_all.sh program`, then `run_all.sh joint`. Files and choices: [README](../../../independent/commercial/studies/boardfirmware/README.md).
