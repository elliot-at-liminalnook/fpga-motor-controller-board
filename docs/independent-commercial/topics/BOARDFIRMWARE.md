# The stop board's program exists, and the compiled code decides exactly like the source in the virtual joint. Checking it turned up ten holes, all closed

Until now the board that everything relies on was only rules inside a simulation. Now it is one C program for the processor the board needs.

- **Same decisions.** The compiled machine code ran in an emulator on readings recorded in the virtual joint. In every step it gave the same orders as the source inside the joint, and its memory was the same bit for bit.
- **Same stops as the modelled board, and the same misses**, on 7 fresh machines and 10 faults. Neither board noticed a slipped motor angle sensor on 2 of the 6 machines where it did something. Provisional: the virtual joint is not final.
- **Ten holes found and closed**, four of them only by a second person's review. The worst: a loose contact in the stop button wire undid a stop, with nobody there. The board now needs a **start button of its own**.
- **The solver now also checks that the board does stop when it must.** The first version checked almost only that it never starts wrongly. A script then planted small mistakes everywhere to see what the checks miss.
- **The part that judges motion is not proved**, only tried.

Nothing here has run on a real processor. The program is **our design**; the drive in the virtual joint is a **reproduced algorithm**.

## Words

- **Stop board:** closes the brake, resets a drive or cuts its supply when something is wrong. See [STOPBOARD](STOPBOARD.md).
- **Virtual joint:** our simulation of one robot joint with drive, motor, gear and brake. See [VIRTUALJOINT](VIRTUALJOINT.md).
- **Emulator:** a program that executes another processor's machine code. We use the one the maker of moteus wrote for his own firmware.
- **Watchdog:** a timer that acts unless the program keeps resetting it. Here there are two: the alive timer, a chip beside the processor, and one inside it.
- **Solver:** a program (z3) that either finds values which break a rule or shows that none exist.
- **Ready:** the drive may run, the brake is still closed.
- **Start button:** a push button beside the stop button. It has two contacts: pressing opens one and closes the other.

## What the program does

Every 0.5 ms it reads the health wires, the angle chips, 16 voltages and currents, 5 state pins, the start button and three buses. It decides. Then it sets the brakes, reset leads, stop wires and supply switches, and turns the pin that keeps the alive timer content.

- **No interrupts, no heap, no recursion, no wait without a limit** except the one for the next step. If that one never ends, both watchdogs act.
- **Every stage is a 32 bit code word, stored twice.** The two brake switches are worked out from different copies.
- **Its own limits are checked against a checksum** all the time.
- **It sends one kind of bus frame:** the answer to the robot computer's trick question.

**The processor is the STM32G474VE** with 100 pins. [STOPBOARD](STOPBOARD.md) had already found that the 48 pin part is too small and that four joints need 68 pins. All signals this program uses now have a pin from the maker's data sheet, and so have reset, crystal, debug plug and the pin that chooses the start-up program: [`pins.csv`](../../../independent/commercial/studies/boardfirmware/pins.csv). **One pin could keep the program from starting:** if PB8 floats, the chip may start the maker's loader instead. It needs a resistor to ground and two settings in the chip: [`option_bits.csv`](../../../independent/commercial/studies/boardfirmware/option_bits.csv).

## What failed, and the repair

<!-- found -->
| What failed | Found by | Repair |
| --- | --- | --- |
| **A loose contact undid a stop.** The stop button wire open for 105 ms, then closed, passed for a person. So did a supply of that wire that came 115 ms late | review | A start button of its own with two contacts. One must go high and the other low |
| One wrong memory bit undid a stop with nobody at the button: 9 of 8,032 bits | turning every bit, with a robot computer that keeps asking | The two notes that can wake a joint are now 8 bit code words. 0 of 8,032 bits |
| A joint ran on with its branch switched off by damaged memory | solver | Branch not on: brake |
| In "ready", a drive could push its joint through the closed brake for 10 s and nobody looked | writing the rule down, then search and solver | More than 0.05 rad, or a serious word from the watcher: reset |
| In "ready", a drive stayed awake for ever if nobody asked for its brake | search | Back to reset after 10 s |
| A brake could open before the motion watcher had warmed up | search | The order waits for watcher and angle |
| The watcher never saw the angle if its pulses always came in the other half millisecond. The brake then never opened | four-joint recording for the emulator | A pulse from the last 2 ms counts |
| In "ready", a missing joint angle blinded the rule against pushing. The drive stayed awake for 10 s | review | No angle for 20 ms, or a watcher word that asks for more than a closed brake: reset |
| 1 of 864 bits in the stored limits, the number of joints, left four drives awake with no rule looking at them | review | A joint that runs but is not in the list counts as damage. All drives are reset once the brakes had their time |
| One of the two brake switches could open up to 5 ms late, because its timer took a new order only at the end of its period | review, in the reference manual | The order counts at once. The emulator now copies this timer rule and catches the old setting |
<!-- end -->

Each old rule is still in the source behind a switch. A test, the search or the solver turns it on and must find the hole again.

**One rule we tried did not help, and is no longer used.** The modelled board cuts the supply of the whole branch when a stopped joint still turns after 9 ms. We tried to wait until the brake had gripped. The neighbours then moved up to 3.3 mm farther (three-joint table below), and the supply peak was only 0.8 V lower. The program now follows the modelled board.

## Who may start the robot again

A stop ends only when a person holds the start button for 100 ms and lets go, with the stop button released, **and** the robot computer asks for the start. Before, pressing and releasing the stop button was enough, and a loose wire looks exactly like that.

The start button has two contacts on two pins. Pressed means "one high, the other low". One broken, shorted or loose wire changes only one of them.

<!-- wires -->
| Trouble, with nobody at the button | Tried | A drive woke | With the old rule |
| --- | --- | --- | --- |
| One wire gives way or shorts for 1 ms to 2 s, then recovers, after a planned stop of four joints | 128 | 0 | 4 |
| A supply of the button wires comes 5 to 500 ms late at power-up | 12 | 0 | 4 |
| The processor restarts | 392 | 0 | not tried |
<!-- end -->

**This costs** one button with a changeover contact, two more pins (they are free) and two more wires. [STOPBOARD](STOPBOARD.md) does not have it yet.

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
| Longest step, four joints, 12 full frames (random valid pieces) | 323 µs | 500 µs |
| Deepest stack, measured | 476 bytes |  |
| Deepest stack, added up from the compiler's own figures | 480 bytes |  |
| Memory for data | 2,068 bytes | 81,920 bytes |
| Program | 14,792 bytes | 524,288 bytes |
| Power-up to the first step | 0.62 ms |  |
| Program hangs: the processor's own watchdog bites after | 5.12 ms | 5.12 ms by hand |
<!-- end -->

The longest step is the longest we **found**, with thousands of made-up bus loads. It is no proof. If a step ever took too long, the alive timer (2.25 to 3.75 ms) would close the brakes.

## In the virtual joint, against the modelled board

<!-- joint -->
| Fault | Stopped, of the machines where it had an effect: model / program | Farthest moved: model / program | Largest difference on one machine | Largest difference in when it was noticed |
| --- | --- | --- | --- | --- |
| none, then a planned stop | 0 / 0 before the planned stop | 70.4 / 70.4 mm | 0.0 mm |  |
| drive program frozen | 7 / 7 of 7 | 59.2 / 59.2 mm | 0.0 mm | 0.2 ms |
| strong wrong voltage | 7 / 7 of 7 | 59.9 / 60.0 mm | 0.0 mm | 0.1 ms |
| motor angle sensor slipped | 4 / 4 of 6 | 60.1 / 60.1 mm | 0.0 mm | 0.1 ms |
| robot computer silent | 7 / 7 of 7 | 96.3 / 96.3 mm | 0.0 mm | 0.2 ms |
| health wire stuck healthy | 7 / 7 of 7 | 147.6 / 147.7 mm | 0.0 mm | 0.5 ms |
| watcher program frozen | 7 / 7 of 7 | 75.1 / 75.1 mm | 0.0 mm | 0.0 ms |
| joint angle sensor dead | 7 / 7 of 7 | 75.1 / 75.1 mm | 0.0 mm | 0.0 ms |
| drive answers nothing | 7 / 7 of 7 | 88.6 / 88.6 mm | 0.0 mm | 0.0 ms |
| output stage ignores off | 7 / 7 of 7 | 147.6 / 147.7 mm | 0.0 mm | nobody noticed |
| drive repeats its last answer | 7 / 7 of 7 | 88.6 / 88.6 mm | 0.0 mm | 0.0 ms |
<!-- end -->

Seven machines, one moment each. "Farthest moved" counts from the fault to rest, along the path as well as off it. Both boards follow the same rules, so equal results show that the translation into a real program is right. They do not show that the rules are good.

**Here they are not good enough:** on two machines the motor angle sensor slipped while the joint stood still, and neither board noticed. The hand left its path by 27 mm and 7 mm. On a third machine the slip did nothing. The program follows the rules here. The rules do not see it.

Three joints on one branch, the middle drive freezes:

<!-- leg -->
| Freeze at | Board | Frozen joint, beyond a planned stop | Other joints, beyond a planned stop | Supply cut after |
| --- | --- | --- | --- | --- |
| 0.65 s | model | 24.1 mm | 5.4 mm | 13 ms |
| 0.65 s | program | 24.1 mm | 5.4 mm | 14 ms |
| 0.65 s | program, later cut | 24.1 mm | 5.7 mm | 72 ms |
| 0.75 s | model | 38.5 mm | 10.5 mm | 12 ms |
| 0.75 s | program | 38.5 mm | 10.9 mm | 14 ms |
| 0.75 s | program, later cut | 38.5 mm | 14.2 mm | never |
| 0.85 s | model | 29.1 mm | 2.7 mm | 12 ms |
| 0.85 s | program | 29.1 mm | 2.7 mm | 14 ms |
| 0.85 s | program, later cut | 29.1 mm | 2.9 mm | 74 ms |
<!-- end -->

## Rules that hold

**Proved** with the real times and full timers, for any number of steps and any input, about the two functions that start, stop and cut:

- **A stop never becomes weaker without a new start.** A new start needs a hand on the start button for 100 ms, then off it. The hand is an input of its own in the proof. In every step one wire of the button may read anything, and the stop button wire may do what it likes.
- **Each bad reading leads to its stop**: brake, reset, supply cut or main contactor, within the time we set. A healthy joint keeps running.
- A brake opens only on an order, with the watcher warm and the angle seen.
- A drive awake against a closed brake is put in reset if the joint moves, after 20 ms without an angle, and after 10 s in any case.
- No timer goes round.
- One wrong bit in any number these two functions keep wakes no stopped joint and starts nothing in the step that follows.

**How good are these checks?** A script changed the two functions in one place at a time: a condition always true, half of an "and" gone, a limit one step off, a line left out. Then it asked the solver again.

<!-- cover -->
| Solver | Number |
| --- | --- |
| Rules: a stop must follow | 43 |
| Rules: a healthy joint may work | 14 |
| Rules: timers count what they should | 10 |
| Rules: what must never happen | 28 |
| Checks with wrong bits | 34 |
| **Mistakes planted by a script, one at a time** | 508 |
| Noticed by at least one check | 491 |
| Not noticed, and the solver shows that nothing the board does would change | 16 |
| Not noticed, and something would change | 1 |
<!-- end -->

The changes nobody noticed are listed one by one in [`not_noticed.json`](../../../independent/commercial/studies/boardfirmware/not_noticed.json). The one that would change something: a start asked for in the very step in which a press runs out would still count, 0.5 ms after the 10 s.

This measures the rules, not the program. A mistake of another kind, such as a rule that nobody thought of, is not in the list.

**A healthy neighbour holds its load only while the branch has supply.** It is told to brake, and its drive would hold for 45 ms until the brake grips. But when any joint asks for a supply cut, that hold ends 0.5 ms after the order to brake, and the neighbour falls until its brake grips. A cut is asked for:

- at once: a shorted brake coil, a clamp fault;
- 4 ms after a reset: the drive still pulses, or its reset lead is still high;
- 9 ms after a reset: the joint still turns. **A loaded joint nearly always does**, so most resets take the branch down;
- 45 ms after the brake closed: a joint in reset gives no angle.

**Tried in every order.** A second search ran the compiled functions through every order of the inputs listed in [`search.c`](../../../independent/commercial/studies/boardfirmware/fw/search.c), with the waiting times cut to a few steps:

<!-- tried -->
| Joints | States reached | Rules checked | Rules broken |
| --- | --- | --- | --- |
| one | 1,362,887 | 15 | 0 |
| two | 3,258,197 | 15 | 0 |
| old or planted mistakes, each alone |  | 8 mistakes | 8 found |
<!-- end -->

**Power-up and brown-out:** the emulator saw no pin order anything before the first step, also with random memory.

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

A stop for nothing is the price of the double storage.

<!-- stored -->
| One wrong bit in the stored limits, four joints running | Slowest found | By hand, at most |
| --- | --- | --- |
| Every brake ordered closed | 16.5 ms | 27.0 ms |
| Every drive told to let go | 61.5 ms | 72.5 ms |
| Bits missed | 0 of 864 |  |
<!-- end -->

The program reads its limits from flash. The processor corrects single wrong bits there by itself (RM0440 Rev 9, section 3.3.2), so this is a second safeguard.

## What this does not show

- **No hardware.** The emulator has no noise, no bad solder joint, no analog error, no bus bit errors and no real brown-out inside the chip. The brown-out level is a setting in the chip that this program does not write.
- **The motion watcher is not proved.** It uses fractional numbers, which the solver does not read. It was compared, and tried with wrong bits at two moments of one motion.
- **The rules may still be the wrong rules.** The proof shows that the program keeps them. [VIRTUALJOINT](VIRTUALJOINT.md) shows what they miss: if the gear slips or the brake does not grip, this program can do nothing.
- **The start button's wires in hardware.** Two wires broken in the right way, or a short from one contact's wire to 3.3 V while the other breaks, look like a press.
- **Two wrong bits at once**, and wrong bits in the pin settings of the processor, were not tried. The program writes its orders again every step, but not the pin settings.
- **The test at every start is missing.** STOPBOARD asks for one: brakes, clamp, both watchdogs. So are both temperatures, the supply switch's own fault line and the voltage before that switch.
- **A bus that shuts itself off** after many errors is not switched on again. The joints then stop as if the drives were silent. Not tried.
- **A flooded bus.** The program looks at 12 frames in a step at most and drops the rest. A drive that is not heard counts as silent, so its joint stops.
- **A flash fault before power-up** gets into the checksum the program compares with. Only the robot computer can see it, in the answer to its question.
- **The virtual joint was not final** when we compared the boards, so the joint tables are provisional. The hashes of its files are stored with the result.

## Repeat it

`independent/commercial/studies/boardfirmware/run_all.sh program`, then `run_all.sh joint`. Files and choices: [README](../../../independent/commercial/studies/boardfirmware/README.md).
