# What a changed copy of the open moteus board would be

**For fingers, the smallest useful copy of the moteus c1 moves three resistors, adds three amplifier chips and adds a stop circuit of three small chips. For arms and legs, a copy of the x1 needs only the stop circuit, and it earns its place only if the reset wire fails on a bought board.** In our runs the maker's firmware worked with the new stop circuit unchanged.

**Do not start either copy yet.** Bought boards already give most of the benefit: larger resistors fitted by hand ([QUIETHW](QUIETHW.md)), a stop through the reset wire ([RESETSTOP](RESETSTOP.md)), and our stop wire on two spare pins ([FAULTWIRE](FAULTWIRE.md)). That stop wire also makes the motor let go when it falls out, keeps the position count and waits for a fresh command. A copy adds only two things:

- a finger drive with large resistors that keeps its driver chip inside its limits when a motor lead is shorted, in simulation,
- the same kind of stop without about 170 added lines of firmware, and one that still works when the drive's program is wrong. The reset wire also covers a wrong program, but loses the position count.

This is a written specification with simulations. No board was drawn, bought or tested. Written 2026-12-22 09:53 UTC. Corrected after review 2026-12-22 11:31 UTC, and on 2026-12-23 to say that "stop" does not hold a load.

## Words used here

- **Copy:** a new board made by editing the maker's published design files.
- **Sense resistor:** a tiny resistor. The voltage across it tells the drive the motor current.
- **Gate driver:** the chip that switches the power transistors on and off.
- **Latch:** a one-bit memory. Here it remembers that a stop happened.
- **RUN:** our name for the new wire that gives permission to run. No voltage means stop.

## The c1 copy, for fingers

References are to the c1 r1.2 files at commit `dfd74db`.

| Change | Where | Why | Area |
|---|---|---|---:|
| Move the three sense resistors into the motor leads, 20 mΩ | R6, R9, R12 (2 mΩ), `h_bridge.kicad_sch` | Finer current steps, and a shorted lead no longer hurts the driver's sense pins | about 0, same size |
| Add three INA296A2 amplifiers, gain 20, on the 3.3 V supply | Outputs to R13, R14, R15, `current_sense.kicad_sch`. Tie the driver's own sense inputs to ground and leave its outputs open. Put the amplifier's plus input on the transistor side, so the current keeps its sign | Reads a resistor that swings with the motor voltage | 38 mm² |
| Add the stop circuit below | Cuts two wires, `MOTOR_ENABLE` and `MOTOR_HIZ`, between U3 and U4 | A stop that does not pass through the processor | 116 mm², with connector |

The board has about 660 mm² free on top and 996 mm² below, counting part outlines only. So the parts fit by area. That does not prove they can be wired.

### Why the resistor moves

[SHORT.md](SHORT.md) found that 20 mΩ in the old place breaks the driver chip's limits in a shorted lead, unless you add 15 protective parts. We compared the choices with a copy of its circuit. **Our simulation**, trip at 260 mV and 2 µs:

| Resistor and protection | Failed, 36 planned shorts | Failed, 180 random shorts | Driver pins passed with under 20% to spare | Added area |
|---|---:|---:|---:|---:|
| 20 mΩ in the motor lead, INA296 | 0 | 0 | 0 | 38 mm² |
| 40 mΩ in the motor lead, INA296 | 0 | 0 | 0 | 38 mm² |
| 20 mΩ in the old place, six small and three large diodes | 0 (SHORT.md) | 0 | 12 | 176 mm² |
| 5 mΩ in the old place, six small diodes | 0 (SHORT.md) | 0 | 8 | 62 mm² |

The motor-lead arrangement comes from Revision E. It uses fewer parts and leaves more margin **on the driver chip's pins**. On the supply it is a little worse.

**The supply comes close to its limits, and we had not said so.** Highest voltage in the same 180 random shorts:

| 20 mΩ | At the capacitors. The board's limit is 51 V | At the transistors. The driver chip's limit is 65 V |
|---|---:|---:|
| In the motor lead | 46.4 V. 2 runs above 80% of the limit | 50.9 V |
| In the motor lead, stronger supply diode (SMCJ28A) | 44.7 V. 1 run | 50.9 V |
| In the old place, with diodes | 41.3 V. 1 run | 44.9 V |

- **No run passed either limit**, but the capacitors came within about 9% of theirs.
- **The two columns differ** because a spike of some nanoseconds appears across the short board trace between them. The 51 V limit is for the board's supply (maker's `hardware.md`), the 65 V limit for the chip (DRV8323 p. 12).
- **A stronger supply diode hardly helps.** It sits at the wrong end of that trace. Keep the capacitors close to the transistors.

**It costs you three things.**

- **One trip instead of two.** The driver can no longer trip on the sense resistor, only on transistor voltage. All 216 shorts at 20 mΩ still tripped.
- **New noise.** From the data sheet, the amplifier alone adds about 3.2 mA of random error per reading at 20 mΩ. That is 1.6 converter steps (hand estimate). A noise test on a stock c1 does not cover this. The next section tests what it costs.
- **About 10 mA more** from the 3.3 V supply. We did not check that supply's spare capacity.

**Start with 20 mΩ.** It reads to ±3.5 A in 2.0 mA steps. With the same amplifier, 40 mΩ gives 1.0 mA steps but only ±1.75 A. Give the resistor a footprint that takes either.

### Does the new amplifier's noise spoil the fingertip?

**A little, and only on hard objects.** Our first version quoted 44 of 48 passes from QUIETHW. That run did not contain this amplifier's noise. We ran it again with the noise added. **Vendor code executed** on our simulated finger, 12 fingers on each of four objects:

| Noise | Passed | On the hardest object |
|---|---:|---:|
| Fast noise only, as QUIETHW ran it | 44 of 48 | 9 of 12 |
| The same, with the amplifier's noise on top | 40 of 48 | 5 of 12 |
| The same, with twice the amplifier's noise | 34 of 48 | 3 of 12 |
| **QUIETHW's deciding test, noise repeats in a cycle** | 46 of 48 | 10 of 12 |
| **QUIETHW's deciding test, noise new at every reading** | 46 of 48 | 12 of 12 |

- **The deciding test counts more.** It includes slow noise and searches for good force settings with this board's own noise. There QUIETHW's 20 mΩ board at amplifier setting 40 passed 48 of 48 both times, and Revision E 35 and 43. The gap between 46 and 48 is not more than luck.
- The 12 fingers are the ones QUIETHW used, so this is a fair comparison but not a fresh one.
- **The amplifier's jump after each switching edge is not in these runs.** In a typical graph its output dips by about 0.1 V, some 125 steps, and recovers in about 1 µs (INA296 p. 13, read by eye). At half voltage the reading is taken about 8 µs after an edge, so the dip should be over. Near full voltage it may not be. Measure this first.

## The x1 copy, for arms and legs

**Change one thing: add the same stop circuit.** It cuts the same two wires, here between U4 and U5. The x1 has about 1,470 mm² free on top.

Start from the x1, not the n1. The n1 files contain part drawings marked "all rights reserved" and are in another drawing program ([MINCUSTOM](MINCUSTOM.md)). The x1 also passed the arm duty in [PACKAGE.md](PACKAGE.md).

Keep its 0.5 mΩ resistors. SHORT.md found the x1's trip settings were the weakness, not its resistors. Settings are free.

## The stop circuit

**"Stop" on this page means the motor lets go. It does not hold the joint.** A raised arm or a loaded leg falls until its brake grips, about 24 to 32 ms after the order ([stop board](STOPBOARD.md)). A brake on the motor side does nothing if the gear or coupling slips ([virtual joint](VIRTUALJOINT.md)).

| Part | Job |
|---|---|
| 10 kΩ in, 10 kΩ and 10 nF to ground, 5.1 V zener (BZX84C5V1) | Filters RUN and limits a wrong voltage |
| SN74LVC1G17 | Turns the slow edge into a clean yes or no |
| SN74HCS74 | Latch. Cleared when RUN is missing. Set again only when the processor raises its enable pin |
| SN74HCS08, gate 1 | Driver enable = processor's enable **and** latch |
| SN74HCS08, gate 2 | All-off line = processor's all-off **and** RUN itself |
| SN74HCS08, gate 3 | HEALTH out = position chip's select pulses **and** driver enable, through 100 Ω |
| 100 kΩ to ground on both processor lines | Holds them low while the processor starts |
| Four-pin JST GH connector | RUN, HEALTH and two grounds |

**Both lines must be cut.** We checked every state of the circuit (our model, using the driver data sheets, DRV8323 p. 32 and DRV8353 p. 30):

- **All-off line only:** fails if the driver has lost its settings. It then wakes in a mode where the all-off line does not work.
- **Enable line only:** stops, but a frozen processor starts driving again when RUN returns.
- **Both, with the latch on one:** stops in every state. In the driver's normal mode it still stops with any one gate or the latch stuck on.

**It does not cover everything.** RUN shorted to a supply, or the input chip stuck on, defeats it. So does a failed driver chip or a shorted transistor. Keep the supply cut and the brakes.

### Speed and noise

**Our simulation**, checked by hand to 3%:

| Event | Time until the circuit says stop |
|---|---:|
| RUN driven low | at most 60 µs |
| RUN wire falls out | at most 120 µs |
| RUN driven low, stop board's ground 1.7 V higher | at most 210 µs |
| Ground 2.0 V higher | **may never stop** |

These use the slowest parts we allow: 1% resistors, a 10% capacitor and a 5.25 V supply. With average parts the first two are 52 and 103 µs.

- **A lower ground at the stop board causes false stops.** By hand, "run" is no longer sure once that ground sits 1.2 V below the drive's, or 0.9 V with a 4.75 V supply. This fails safe. Take both grounds from one point.
- **Drive RUN at 5 V.** At 3.3 V the input may never see "run".
- **A broken wire beside a motor lead stays off:** 0.20 V of noise against a 0.89 V limit. With a 1 nF capacitor it does not, so do not shrink it.
- **48 V on RUN by mistake** leaves 5.1 V at the chip, which it accepts. The input resistor then carries 0.18 W, so use a large one. The drive reads this as "run".

## What the maker's firmware does with it

**Vendor code executed**, unchanged, in the maker's emulator for c1 and x1. The circuit and the driver's sleep are our model.

| Test | Result on both boards |
|---|---|
| RUN removed while the host keeps commanding | Off at once, and stays off |
| RUN missing for only 10 µs | Off, and stays off |
| Program frozen, RUN removed, RUN returns | Stays off. Without the latch it drove again |
| Host sends stop, then a new command | Runs again |
| Host sends stop for only 1.5 ms, then a command | **Stays off.** The drive had not finished its own shutdown |
| Power-up without RUN | Reports a driver fault. Needs a stop, then a command |

**Three rules for your robot software:**

1. After a stop, send "stop" for at least 20 ms, then command again. As delivered, the shutdown took up to 9.7 ms on c1 and 18.2 ms on x1.
2. Do not rely on the drive to report the stop. The data sheet gives only a longest time for the driver's fault signal. If it never comes, the firmware believes it is still driving. Watch HEALTH.
3. HEALTH pulses arrive every 31 µs on c1 and 65 µs on x1 at the shipped settings. A restart leaves a gap of about 2 ms, and power-up about 18 ms. HEALTH shows that the control loop is running, not that it is right.

### Firmware settings to change

- **Pin table and board family:** no change. Keep the resistor that tells the firmware which board it is.
- **c1 copy:** set `servo.current_sense_ohm` to 0.02, or 0.04. If you forget, the drive misreads current by 10 or 20 times. Keep the gain at 20.
- **Both:** use the list in PACKAGE.md. Measure where the board trips before you use the lower trip settings in SHORT.md. *Added on 2026-12-22:* harsh healthy work passed the earliest trip in most simulated drives ([current check](CURRENTCHECK.md)).
- **Heat model:** its constants were measured on the maker's board (`moteus_hw.cc:508-560`). Measure them again after any layout change.

## Changes we dropped

| Idea | Why not |
|---|---|
| Fuse or supply switch on the board | SHORT.md found it does not save the drive. Put it in the cable, where one design serves every drive |
| Another processor | The STM32G473 has the same pins (data sheets p. 48 and 49). It was also out of stock with a 52-week wait ([OPEN-HARDWARE](../OPEN-HARDWARE.md)). List it as an untested alternative |
| Spare sensor input | The second connector already takes one. The stop circuit leaves the first connector's pins free |
| Stop wire on the stock spare pins, in firmware | Needs no copy, and does most of what the stop circuit does. See [FAULTWIRE](FAULTWIRE.md) |
| Finer current sensing on x1 | No arm or leg test asked for it |
| New board family in the firmware | Adds code to maintain and gains nothing |

Everything else stays untouched: power transistors, driver, regulators, CAN, position chip, connectors and mounting holes.

## Cost

**All estimates.** The first row comes from earlier studies, which assumed a similar list of changes. The x1 row is our new guess.

| | Your hours | Money once | Per board |
|---|---:|---:|---:|
| c1 copy | 610 (240–1,500) | $1,500 (900–3,000) | $64 per joint ([QUIETHW](QUIETHW.md)) |
| x1 copy, stop circuit only, after the c1 copy | 300 (150–700) | about the same | not priced |
| x1 copy with watcher boards and clamp | 1,340 (620–3,100) | in [MINCUSTOM](MINCUSTOM.md) | $278 at 5 boards |

SCHEDULE.md puts the chance that a first copy works at about 55%.

## Or improve Revision E instead?

| | c1 copy | Revision E |
|---|---|---|
| Hours to a first card | 610 | 1,110 for its small card |
| Firmware | The maker's, used by others | Your own, to be proved |
| Runs in simulation today | Yes, the maker's real program | Yes, your own code |
| Processor supply | Tied to one maker, out of stock | Free to choose |
| Control over the design | What you change | Everything |

**For a robot soonest, copy. To own every part, or to escape the processor shortage, Revision E.** Neither is needed first.

**Reuse your own work in either case:**

- the resistor in the motor lead with an INA296, and the warning that this amplifier's output jumps after each switching edge (`docs/rev-e/READOUT.md`),
- the stop rules in `docs/rev-b/POWER.md`: a latched stop, broken wiring means stop, and a fresh command before restart. The circuit above follows them,
- the logic chips that accept slow edges, already in the Revision B data sheets.

**Worth checking in Revision E:** that its stop acts on two separate lines into the gate driver. We did not check.

## Licence duties

This is our reading, not legal advice.

- **Apache 2.0:** include the licence, keep the notices and mark the files you changed. The licence note is on the top drawing only, so add your own to the layout.
- **Names:** both layouts print the maker's product name ("moteus-c1 r1.2", "moteus-x1 r1"). Remove it. The maker's policy needs written permission to sell under it.
- **Part drawings from SnapEDA:** a finished board may carry any licence. Sharing the drawings themselves needs credit and has limits ([OPEN-HARDWARE](../OPEN-HARDWARE.md)).

## What the maker's files leave out

- Factory files and a parts list. KiCad can export both, but some parts carry one assembler's private numbers ([BUILDOPEN](BUILDOPEN.md)).
- The test fixture and test procedure. You would write your own.
- Noise, heat and interference measurements for the c1.
- Any safety evidence.

## Measure on a stock board first

| Measure | Copy is justified if |
|---|---|
| Is pin 2 of the debug connector really reset? | It is not, or it cannot be used |
| Does reset stop a frozen drive in time, without false stops? | It fails and a simple fix fails |
| Current noise of the c1, fast and slow, three leads | 20 mΩ fitted by hand still misses your force target, or you need it to survive a short |
| Do the lower trip settings trip falsely? | They do, and simulation says they may in hard work ([current check](CURRENTCHECK.md)). **This hurts the copy too**, because it uses the same trip |
| Do the enable and select lines behave as in the emulator? | They must. If not, change the stop circuit first |

Also get the c1 transistor's data sheet. The simulated short reached 341 A with 20 mΩ in the motor lead. **We could not read the transistor's pulse limit.** A copy that keeps it keeps that doubt.

## Run it again

From `independent/commercial`:

```
bin/light python3 -B -m studies.forkspec.logic
bin/light python3 -B -m studies.forkspec.nets
bin/light python3 -B -m studies.forkspec.stopin
bin/light python3 -B -m studies.forkspec.short grid
bin/light python3 -B -m studies.forkspec.short draws 0      # and 1, 2
bin/light python3 -B -m studies.forkspec.short supply 0     # and 1, 2, after draws
studies/forkspec/emu/cargo build --release --locked
bin/light python3 -B -m studies.forkspec.firmware
bin/light python3 -B -m unittest tests.test_forkspec
```

The noise runs start from the repository root. The top of `noise.py` has the commands.

Results are the `.json` files in `independent/commercial/studies/forkspec/`. Data sheets and pages are in its `sources.tsv`. The short-circuit files in `snap/` are copies from `studies/short`, with their hashes.

## What this does not show

- **That the copy works.** Nothing was laid out or built. Real wiring adds noise and stray effects that no run here contains.
- **That the new amplifiers are quiet enough.** Their noise is a data-sheet figure and the rest of the board's noise is a guess. Their jump after each switching edge was not simulated.
- **That a short is survivable.** The circuit's parts are partly guesses, and the transistor limit is unread. The "random" shorts vary our own guesses, so 0 of 180 is not a failure rate.
- **That the driver sleeps as we modelled.** The emulator does not model it. We added it from the c1 driver's data sheet (DRV8323 p. 51 and 52). The x1's DRV8353 lists the same longest sleep and wake times (p. 12), but we did not find its fault-signal timing and assumed the same.
- **That the chips work at 3.3 V exactly as assumed.** Their data sheets give limits at 3.0 V or at 2, 4.5 and 6 V. We read between them.
- **That one stop circuit is enough for safety.** It is not certified, and one shorted wire defeats it.
- **Prices or stock today.** We did not refresh them.
