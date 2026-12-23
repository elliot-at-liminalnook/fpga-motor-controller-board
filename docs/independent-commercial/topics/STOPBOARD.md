# The stop board as one design: five of the breaks we listed remove the stop for a while, and a brake that does not grip stays hidden until the next start

**We broke 128 wires and parts on paper, one at a time.** 97 keep the full stop, 28 leave a slower or weaker one, and 3 take it away. 91 are noticed within about a second, 1 when the joint next moves, and 30 at the next start. 6 are never noticed. None of those 6 weakens the stop by itself.

**We also put 26 wrong numbers into the processor's memory.** 2 take the stop away, for up to a second. A checksum finds all 26.

**The breaks that take the stop away:**

- The brake does not grip. Only the test at the next start finds it. Until then even a planned stop can drop the load (rule 3 in [how a stop runs](#how-a-stop-runs)).
- The output angle chip freezes. It looks like a joint at rest until the joint moves.
- The processor runs but decides nothing, or one of two stored limits is far too large. For up to one second, until the robot computer's question gets a wrong answer, nobody stops some bad drives.

**This covers our list, not every part.** Anything missing from the [list of parts](#each-part-broken) is untested.

**The logic board matches the plan.** It adds up to 445 hours, or 545 with an expected replacement, against the plan's 360 to 550. The plan left out the branch board, which adds 162 to 202 hours. [SCHEDULE](SCHEDULE.md) now charges every route for both boards, using these hours.

Written 2026-12-22 10:01 UTC. Corrected after review 2026-12-22 11:41 UTC. Corrected again 2026-12-23: the title, stop rules 3 to 5 and the brake test. This is a **PROPOSAL** on paper. Nothing was drawn, bought, built or measured. Moteus version `b4a9646`, plus the two-wire firmware patch from [FAULTWIRE](FAULTWIRE.md).

## Terms

- **Branch:** one supply cable feeding a few drives. Heavy: 2 joints. Arm: 4. Fingers: 8.
- **Reset lead:** a cable to the drive's debug plug. Pulling its reset pin to ground switches the motor off, whatever the drive's program does.
- **Health wire:** the drive changes its level at every healthy control step. **Stop wire:** the drive runs only while it is low.
- **Holding brake:** a spring closes it. Current keeps it open.
- **Clamp:** a switch and resistor that burn returned braking energy. Also a diode that limits a coil's voltage.
- **Hidden break:** nobody notices it while the robot runs.
- **Checksum:** a short number worked out from a table. If the table changes, the number changes.

## The two boards

One pair per branch, for up to four joints. The fingers need two logic boards.

```text
battery - contactor - fuse -+- branch switch Q7 --+-- drives
                            |                     +-- clamp Q8 + 1 ohm
                            +- 24 V  - brake coils, two switches each
                            +- 12 V  - 5 V - 3.3 V - processor, timer chips

processor alive -> U1 -> run U2 -> U3 (45 ms) -> U4 (4 ms) -> branch switch opens
stop button ----------->   |        |
                    brakes close   every drive reset, stop wires open
```

**The right-hand chain needs no program if the processor freezes with its pins held.** Timer chips then close the brakes, reset the drives about 45 ms later and cut the supply 4 ms after that. **If the processor lets go of its pins, or the board loses power, all three come at once.** A loaded joint then falls until the brake grips, 24 to 32 ms later. Not solved yet.

| Block | What it does | Failure that needs it |
|---|---|---|
| Processor, three bus chips | Compares order, drive report and output angle. Decides | Program alive but wrong, sensor slip |
| Alive timer U1, run latch U2, power watcher U11 | Drop "run" when the processor stops toggling, the button opens or the board's power sags. Only a new start sets it | Dead or frozen processor, stop button |
| First delay U3, second delay U4 | Reset after the brake grips. Cut at least 3 ms after reset | Joint dropped before the brake grips. Voltage spike ([RESETSTOP](RESETSTOP.md)) |
| Health filter U6, health timer U5 | Close the brake if pulses stop, without the processor | Frozen drive |
| Reset transistor Q1, permit transistor Q2, permit gate U12, second reset transistor Q3 | Two ways to reset. Q1 is held on by the drive's own 3.3 V, so an unpowered board means "reset" | Wrong program. Dead board |
| Stop wire transistor Q4 | Ordinary stop that keeps the turn count | Planned stop |
| Brake gates U7, U8 and switches Q5, Q6, diode D5, clamp D6 | Two switches in line, on both sides of the coil. D5 carries the coil current between pulses. D6, from the minus wire to ground, makes it die fast | One stuck switch or one shorted wire |
| Output angle chip | Shows what the joint really does | A drive that lies |
| Branch fuse, driver U9, transistors Q7, precharge transistor Q9 | Open on a short in under 2 µs, or on order | Shorted transistor, damaged drive pin |
| Clamp comparator U10, transistor Q8, resistor | Burns returned energy when the battery cannot take it | Overvoltage |
| Contactor loop | Drops the whole battery if Q7 does not open. Also ends the push of a shorted transistor, but 13 ms later than Q7, and stops the whole robot | Stuck branch switch |
| 24 V rail, 3.3 V rail with a fuse and clamp | Feed the brakes and chips. A runaway converter blows the fuse, which is safe | Every output stuck at "run" |

## Wires, pins and levels

| Wire | At the board | At the far end |
|---|---|---|
| Reset lead | Q1 and Q3 pull it down through 100 Ω. 330 kΩ to ground | Debug plug pin 2. 25–55 kΩ to 3.3 V inside the processor. Low is under 0.99 V |
| Drive 3.3 V lead | Holds Q1 on. Measured | Debug plug pin 6 |
| Lead ground | Through 10 Ω, so it burns before the drive's plug does | Debug plug pin 4 |
| Health wire | 1 kΩ to ground, 10 kΩ and 2.2 nF, then U6 | AUX1 pin E (PB3) through 100 Ω. 0 or 3.3 V |
| Stop wire | Q4. Low is "run" | AUX1 pin D (PA15) through 100 Ω, pulled up inside the drive |
| Brake plus, minus | Q5 and Q6. 24 V to open, then switched to an average of 8 V | Coil, about 9.5 Ω for the 4 N·m brake |
| Angle signal, supply | Timer input, 3.3 V | MA600, 1 kHz pulses whose width is the angle |
| Bus wire | TCAN1042HGV. A listener on each drive bus | CAN |
| Drive supply plus, minus | Q7 and the star point | Drive power input |
| Emergency loop | 24 V out, 24 V back means "run" | Two normally closed contacts of the stop button |
| Contactor loop | A switch in line with the coil | Main contactor coil |

**Check pin 2 with a meter first.** The maker's drawings of the n1 and r4 label it ground. The board files say reset.

**The small processor does not fit.** We counted 48 pins for two joints and 68 pins for four ([`signals.csv`](../../../independent/commercial/studies/stopspec/signals.csv)). The STM32G474CE in [MINCUSTOM](MINCUSTOM.md) has 42 at most. The 64-pin part has 52, the 100-pin part 86 (ST DS12288 p. 16). We have not assigned pin numbers.

## Each wire, broken four ways

First word: the stop when the drive fails *afterwards*. "Weaker" means over 5 ms slower, or left to the supply cut alone. Then: when somebody notices.

| Wire | Broken | To ground | To 3.3 V | To battery |
|---|---|---|---|---|
| reset lead | weaker, at once | kept, at once | weaker, at once | kept, at once |
| drive 3.3 V lead | kept, at once | kept, at once | kept, next start | weaker, at once |
| lead ground | kept, never | normal state | kept, at once | kept, at once |
| stop wire | kept, at once | kept, next start | kept, at once | weaker, at once |
| health wire | kept, at once | kept, at once | kept, at once | weaker, at once |
| brake plus | kept, at once | kept, at once | kept, at once | weaker, at once |
| brake minus | kept, at once | weaker, at once | weaker, at once | kept, at once |
| angle signal | weaker, at once | weaker, at once | weaker, at once | weaker, at once |
| angle supply | weaker, at once | weaker, at once | normal state | weaker, at once |
| bus wire | kept, at once | kept, at once | kept, at once | kept, at once |
| drive supply plus | kept, at once | kept, at once | kept, at once | weaker, next start |
| drive supply minus | kept, at once | normal state | kept, at once | kept, at once |
| emergency loop | kept, at once | kept, at once | kept, at once | kept, next start |
| contactor loop | weaker, at once | kept, next start | kept, next start | kept, next start |

**Battery voltage on a drive's signal pin** is assumed to destroy the drive with its motor pushing. Only the supply cut ends that. Keep signal wires in a separate cable from battery wires.

**The processor may use only what its pins can read.** Our first model let its rules ask which part was broken. A reviewer found that 19 of its 77 quick detections rested on that. Now every reading is tied to a line of [`signals.csv`](../../../independent/commercial/studies/stopspec/signals.csv). No pin had to be added. What changed:

- **A brake plus wire touching the battery** is seen as too much brake current, not as a voltage we cannot measure.
- **The same wire touching 3.3 V** pushes 24 V into the 3.3 V rail. The rail's clamp should blow the fuse, which stops the joint. Not simulated as a circuit.
- **A clamp stuck on** is seen after 20 ms as branch current that no drive reports. This relies on the drives reporting their power (maker's `registers.md`, 0x007).
- **An open lead ground and an open D6 are no longer counted as noticed.** No pin sees them.
- **The board cannot tell a pushed joint from a falling one.** So it cuts the branch 9 ms after a reset if the joint still moves. With a loaded joint that happens in every fault stop, and the branch's other joints drop onto their brakes too.

## Each part, broken

| Part | How it broke: the stop afterwards, when noticed |
|---|---|
| processor | dead, pins let go: kept, at once. frozen, pins stay: weaker, at once. runs but decides nothing: lost, at once |
| alive timer U1 | high: kept, next start. low: kept, at once |
| run latch U2 | high: kept, next start. low: kept, at once |
| first delay U3 | high: kept, next start. low: kept, at once |
| second delay U4 | high: kept, next start. low: kept, at once |
| permit gate U12 | high: kept, next start. low: kept, at once |
| health timer U5 | high: kept, next start. low: kept, at once |
| health filter U6 | high: kept, at once. low: kept, at once |
| brake gate U7 plus side | high: weaker, at once. low: kept, at once |
| brake gate U8 minus side | high: weaker, next start. low: kept, at once |
| brake switch plus Q5 | on: weaker, at once. off: kept, at once |
| brake switch minus Q6 | on: weaker, next start. off: kept, at once |
| brake clamp D6 | open: kept, never. short: weaker, at once |
| brake freewheel D5 | open: kept, at once. short: kept, at once |
| brake current resistor | open: kept, at once. short: kept, at once |
| brake | does not grip: lost, next start. does not open: kept, next start |
| reset transistor Q1 | on: kept, at once. off: kept, next start |
| permit transistor Q2 | on: kept, next start. off: kept, at once |
| second reset transistor Q3 | on: kept, at once. off: kept, next start |
| reset resistor 100 ohm | open: weaker, next start. short: kept, never |
| reset pull-down 330 kohm | open: kept, at once. short: kept, at once |
| stop wire transistor Q4 | on: kept, next start. off: kept, at once |
| health pull-down 1 kohm | open: kept, never. short: kept, at once |
| branch driver U9 | high: weaker, next start. low: kept, at once |
| branch transistors Q7 | on: weaker, next start. off: kept, at once |
| precharge transistor Q9 | on: weaker, next start. off: kept, next start |
| branch current resistor | open: kept, at once. short: kept, next start |
| branch output diode | open: kept, never. short: kept, at once |
| branch fuse | open: kept, at once |
| clamp transistor Q8 | on: kept, at once. off: kept, next start |
| clamp comparator U10 | high: kept, at once. low: kept, next start |
| 3.3 V rail | high: kept, at once. low: kept, at once |
| 12 V rail | high: kept, at once. low: kept, at once |
| 24 V brake rail | high: kept, at once. low: kept, at once |
| rail clamp | open: kept, never. short: kept, at once |
| angle chip | frozen: lost, next move. dead: weaker, at once |
| bus chip | dead: kept, at once |
| power watcher U11 | high: kept, next start. low: kept, at once |

**Not on the list:** timer resistors and capacitors of the wrong value, plugs, the 5 V converter by itself, the small parts around each chip, faults in the drive beyond the four below, and mistakes in the board's own program.

**The six that nobody notices** are harmless alone. Two of them, the open D6 and the open rail clamp, remove a protection for the next failure. Check them by hand when the board is open.

**A brake switch stuck on slows the brake.** Q5 also cuts 24 V down to an average of 8 V. Stuck on, it lets the coil current rise to three times its holding value, and the brake then needs up to 81 ms instead of 32. With battery voltage on the plus wire it needs up to 138 ms. The board now closes the brake when the current passes 1.45 A, after about 50 ms. If the drive fails just before that, the brake grips after 43 to 71 ms.

## How a stop runs

Simulated, with nothing broken on the board. Times start when the drive fails.

| Drive failure | Push ends | By | Brake grips |
|---|---:|---|---:|
| Program frozen | 4.0 ms | reset | 32.5 ms |
| Program wrong, pulses go on | 12.5 ms | reset | 44.0 ms |
| Transistor shorted | 13.0 ms | supply cut | 32.5 ms |
| Drive lets go, pulses go on | nothing pushes | – | 44.0 ms |

**The last row is new.** Our first rules looked only for a push, so a drive that dropped its load was never noticed. Now any motion that was not ordered counts, for 12 ms. That time was found for pushes. A joint that only falls starts more slowly and may take longer to notice.

1. **Pulses missing:** the brake closes at once. The board asks the drive on the bus for 3 ms. If it answers that it is well, only the wire is broken: the joint pauses. If not, reset.
2. **Joint does not do as ordered for 12 ms,** pushed or falling: brake and reset together.
3. **Planned stop or pause:** brake first. After 45 ms, lower the drive's torque slowly and watch the joint angle. If the joint sinks, keep the drive holding and report a bad brake. Open the stop wire only when the brake carries the load alone. If pulses then go on, reset. **Not built yet:** our simulated board opens the stop wire after 45 ms without looking. With a brake that did not grip, the arm fell on 16 of 16 simulated machines ([VIRTUALJOINT](VIRTUALJOINT.md)).
4. **Still moving 9 ms after a reset, or the reset lead did not go low:** cut the branch. Drop the contactor, which opens 12 ms later, only if current still flows *out of the battery* into that branch 1 ms after the cut.
5. **Board frozen, pins held:** brake now, reset 34–56 ms later, supply cut 3.2–5.3 ms after that. Pins let go, or no power: all at once.

**Do not judge the cut by the branch voltage.** *Corrected on 2026-12-23.* Our first rule 4 did, and it would cut power to the whole robot at most fault stops of a loaded joint. The capacitors at the drives keep a branch near 37 V after a good cut: by hand, draining 1 mF to the 20 V limit within 1 ms takes about 500 W. Our break-by-break walk still uses the voltage and lets it vanish at once, so its contactor results are not reliable. The current rule ran only in [VIRTUALJOINT](VIRTUALJOINT.md). It misses a stuck switch while nothing draws current.

Between reset and brake grip the joint is free. That gap is about 28 ms here for a frozen program. [PROTECTION](../PROTECTION.md) would wait for the brake before that reset. The two are not reconciled yet.

## Brake drive

**Without a high-voltage clamp the brake is over three times slower.** Mayr's 20 ms holds only if the coil may rise to as much as 1,200 V while its current dies (B.8981.EN p. 18). With a plain diode the maker gives 90 ms at nominal torque.

| Size 80 brake, 4 N·m | Grips after | If stopped while still opening |
|---|---:|---:|
| Diode only | 90–108 ms | 136–283 ms |
| 36 V clamp | 28–38 ms | 41–90 ms |
| **SMCJ58A clamp, chosen** | **24–32 ms** | 33–64 ms |

*Our simulation. Within 0.1% of the hand sum.* The maker does not publish the coil's inductance. We worked it out from his switch-off times with and without a diode, so it is an **estimate**, with a wide guess for the current at which the brake lets go.

- **The "20 ms brake" used in [PROTECTION](../PROTECTION.md) and [PACKAGE](PACKAGE.md) is more like 24–32 ms** with this clamp.
- **No motion for 0.6 s after opening.** Until the current settles, a stop is much slower.
- Open one brake at a time. The 24 V converter gives 3 A for sure, and one coil takes 2.5 A.
- A stop during opening puts up to 3.5 J into D6, against 0.4 J when holding. The maker's curve ends at 10 ms, and this lasts longer. **Unproven.**

## Reset lead

- Reset is accepted 11 µs after the order, 28 µs with slow parts and the slowest path. By hand 11.3 and 22 µs. The hand sum for the slow path treats the transistor as a perfect switch.
- **New: the board can see a broken lead while running.** A good lead sits at 86–93% of the drive's 3.3 V. A broken one reads 0%, one touching 3.3 V reads 100%.
- It fails if the board's ground sits 0.98 V above the drive's. Take both grounds from one point.

## Health and stop wires

A broken health wire beside a motor cable must not look like pulses. We assumed 2 m of cable at 50 pF per metre.

| Receiver | Highest voltage from motor switching | Counted as pulses? |
|---|---:|---|
| No pull-down, no filter | 18 V | **Yes** |
| Pull-down only | 17 V | **Yes** |
| 1 kΩ, 10 kΩ and 2.2 nF, one motor lead | 0.15 V | No |
| Same, three leads at once | 0.44 V | No. The limit is 1.48 V |

**The coupling is a guess, so compare a real cable with this number:** with three leads the noise first counts as pulses at 183 pF per metre. Our first filter, 1 nF, failed at 84, too close to the guess of 50. Use shielded wire if a cable comes near the limit.

A healthy pulse at the c1's rate still arrives at 2.18 V, above the 1.92 V it needs. The raw wire sees up to 28 V for a moment. The 10 kΩ resistor protects the chip.

## Supply branch

Unchanged from [SHORT](SHORT.md) and [PACKAGE](PACKAGE.md).

| Branch | Peak draw | Sense resistor | Switch trips | Fuse |
|---|---:|---:|---:|---|
| Heavy, 2 joints | 77 A | 0.25 mΩ | 140–180 A | Eaton JJN-60 |
| Arm, 4 joints | 23 A | 0.3 mΩ | 117–150 A | JJN-30 |
| Fingers, 8 joints | 4.2 A | 0.3 mΩ | 117–150 A | JJN-15 |

- **The switch already contains the "diode back to the battery"** that [WATCHER](WATCHER.md) asks for. A transistor of this kind conducts backwards by itself, so returned energy still reaches the battery with Q7 open.
- Fit an output diode, at least 1 mF at the drives and the 1.0 Ω clamp, all on the drive side of Q7.
- Feed the board's own power after the fuse and before Q7.

## Power-up and restart

1. The board wakes with brakes closed, drives in reset, branch and precharge off.
2. The start test runs. Any failure stops here.
3. Precharge through 15 Ω for 110 ms, then Q7.
4. Reset is released one drive at a time. **Each drive has forgotten which turn it is on**, so its position is set again from the output angle before any position order.
5. Brakes open one at a time. Wait 0.6 s.

**Nothing restarts by itself.** After any stop, a person releases the button and asks again. Never reset a drive while it saves settings.

## Test at every start

- [ ] Branch reads 0 V before switch-on, and no 3.3 V comes from any drive.
- [ ] Contactor drops when asked. Branch voltage arrives after precharge, and Q7 opens again.
- [ ] Each drive answers. The reset lead sits at 86–93%.
- [ ] Q3 alone silences the drive. The permit gate alone does too.
- [ ] Pulses arrive at chip and processor. Opening the stop wire ends them at both.
- [ ] The processor stops toggling: "run" drops, reset comes, then the cut, in that order.
- [ ] Brake current flows. Each switch alone stops it, and it stops quickly.
- [ ] Brake carries at least the largest load it must hold, 17.3 N·m at the heavy joint. Raise the drive's push slowly, with the arm supported or close to a stop, and count gravity in. A small push proves only that the brake closed. Then a small motion is seen by both angle sensors.
- [ ] Clamp draws current for 1 ms and stops.
- [ ] Rails in range, power watcher trips on its test input.
- [ ] The processor answers a trick question and gives the right checksum of its limits.
- [ ] Once a day: press and release the stop button.

Our model now runs every check above from pin readings, but its brake either grips fully or not at all. So a weak brake was never tried. In the first version, 8 breaks rested on checks we had only listed.

## All limits and times

One file, [`limits.json`](../../../independent/commercial/studies/stopspec/limits.json). A test fails if they fall out of order.

| Name | Value (range) | Unit | What | Label | Source |
|---|---:|---|---|---|---|
| battery_full | 37.8 | V | nine full cells | choice | PACKAGE |
| clamp_on | 40.8 (40.4–41.2) | V | braking resistor switches on. Off again 1 V lower | choice | studies/package/supply.py CLAMP_ON |
| clamp_peak | 42.3 | V | highest branch voltage with the 1.0 ohm clamp, every drive braking at its limit | our simulation | studies/package/supply.json rows 9 |
| diode_conducts | 44.4 (44.4–49.1) | V | lowest SMCJ40A at a drive starts to conduct, 25 C | documented by vendor | Vishay SMCJ p. 2 |
| drive_burns | 44.8 | V | drive starts to burn energy in the motor: 3 V under its setting | choice | moteus fw/bldc_servo_structs.h:518-526 |
| drive_max_voltage | 47.8 | V | servo.max_voltage on x1 and n1: battery + 10 V, as GUARD ran it. PACKAGE now says the same | choice | GUARD, ENGINE voltage list |
| drive_check | 45.8 | V | guard check inside the drive: full battery + 8 V | choice | GUARD |
| supply_gap | 2.5 | V | drive reports this much more than the board measures, for 5 ms: its supply wire is cut | choice | this study, not simulated on a joint |
| dead_clamp_peak | 52.9 (50.1–52.9) | V | highest with a dead clamp, warm diodes | our simulation | studies/package/supply.json rows 9 |
| drive_limit | 54 | V | x1 and n1. The c1 has 51 V: feed it from its own 24 V | documented by vendor | moteus docs/reference/hardware.md |
| health_gap | 0.103 | ms | longest quiet spell of a healthy drive | vendor code executed | FAULTWIRE |
| health_lapse | 0.23 (0.17–0.29) | ms | pulses missing this long: brakes close. 200 kohm, 1 nF, factor 1.15 read by eye from SN74LVC1G123 fig. 8-5, 25% allowed | estimate | this study |
| ask_drive | 3 | ms | then reset, unless the drive has answered that it is well | choice | GUARD |
| stop_wire | 0.14 | ms | stop wire opened to transistors off, x1, at most | vendor code executed | FAULTWIRE |
| notice_wrong | 12 (3.5–12) | ms | watcher finds a drive that pushes wrongly | our simulation | GUARD |
| bus_quiet | 8 | ms | no answer on the bus, pulses present: pause | our simulation | PROTECTION |
| host_quiet | 100 | ms | no word from the robot computer: pause | our simulation | GUARD |
| brake_hot | 1.45 | A | brake current above this while holding: plus side stuck at 24 V. Healthy is 0.84 A, stuck is 2.5 A. Not checked in the first 0.6 s after opening | choice | mayr B.8981.EN p. 15: 8 V and 24 V into 9.55 ohm |
| brake_short | 5 | A | above this only the battery can feed it: cut the branch | choice | 37.8 V into 9.55 ohm is 4.0 A |
| clamp_extra | 20 | A | branch current above what the drives report. The clamp draws 37.8 A | choice | this study, spread of the reports not studied |
| clamp_time | 20 | ms | that long: the clamp is stuck on. By hand it has burned 29 J, against the 50 to 72 J it is rated for | choice | this study |
| reset_acts | 0.0113 (0.0113–0.0277) | ms | order to reset accepted by the drive | our simulation | circuits.json |
| reset_ratio_low | 0.83 | share | lowest healthy share of the 3.3 V on the reset lead | choice | circuits.json, 3% taken off |
| reset_ratio_high | 0.955 | share | highest healthy share | choice | circuits.json, 3% added |
| ground_shift | 0.981 | V | board ground this far above the drive's: reset no longer sure | our simulation | circuits.json |
| alive_lapse | 3 (2.25–3.75) | ms | processor silent: run drops, brakes close | choice | this study |
| brake_grip | 31.9 (24.3–31.9) | ms | mayr size 80, order to 90% torque, slow end | our simulation | circuits.json from mayr B.8981.EN p. 15, 18 |
| brake_grip_slow | 108 (89.9–108) | ms | same, when only the plus-side switch opens | our simulation | circuits.json |
| brake_to_reset | 45 (33.9–56) | ms | then every drive is reset | our simulation | circuits.json |
| reset_to_cut | 4 (3.23–5.34) | ms | then the branch switch opens. Never under 3 ms | our simulation | circuits.json, RESETSTOP |
| contactor | 12 | ms | main contactor lets go | documented by vendor | SHORT, Sensata GV24 p. 2 |
| brake_open | 140 | ms | 24 V on the coil, then a third of it. One brake at a time | documented by vendor | mayr B.8981.EN p. 18 |
| brake_settle | 600 | ms | no motion until the coil current has fallen to its holding level | estimate | hand calculation in the test |
| precharge | 110 | ms | 15 ohm into 2.4 mF, to 95% | our simulation | MINCUSTOM |

**The drive's voltage limit is settled at 47.8 V.** *Corrected on 2026-12-22.* [PACKAGE](PACKAGE.md#why-478-v) said 46 V and now agrees. The guard check sits at 45.8 V. With 46 V the drive would already burn energy almost fully there and could hide a cut supply wire. [GUARD](GUARD.md) ran that check with the setting 10 V above the battery, which is 47.8 V here. With all clamps dead the drives switch off at either value ([ROBOTPACK](ROBOTPACK.md)). PACKAGE's bench rows with a dead clamp have not been run again at 47.8 V.

**A second way to find a cut supply wire:** the drive reports over 2.5 V more than the board measures. Not simulated on a joint.

## Parts

| Place | Part | What we rely on | Source |
|---|---|---|---|
| U1 U3 U4 U5 timers | SN74LVC1G123 | restarts on every edge. Pulse = factor x R x C, factor only as a typical curve | TI SCES586E p. 15 |
| U6 receiver | SN74LVC1G17 | 3 V: rises at 1.48 to 1.92 V, falls at 0.89 to 1.20 V | TI SN74LVC1G17 p. 6 |
| Q1 Q2 Q3 Q4 | BSS138 | 50 V, threshold 0.8 to 1.5 V | onsemi BSS138 p. 2 |
| Q5 brake plus side | TPS1H200A-Q1 | 4 to 40 V, so only on the 24 V rail. 2.5 A | TI SLVSEE0E p. 4 |
| Q5 input | TPS1H200A-Q1 | low below 0.8 V, high above 1.8 V, own pull-down | TI SLVSEE0E p. 6 |
| Q6 brake minus side | DMN10H120SE | 100 V, 122 mohm at 6 V gate, threshold 1.5 to 3 V: drive it from 10 V, not 5 V | Diodes DMN10H120SE p. 2 |
| U8 gate for Q6, U10 gate for Q8 | UCC27517 | supply 4.5 to 18 V, input high above 2.4 V at most | TI SLUSAY4D p. 6 |
| D6 brake clamp | SMCJ58A | 64.4 to 71.2 V, 1500 W for 1 ms | Vishay SMCJ p. 2 |
| brake coil | mayr ROBA-servostop size 80 | 24 V opens it, 8 V holds it, 6.7 W | mayr B.8981.EN p. 15 |
| brake times | mayr ROBA-servostop size 80 | 20 ms at up to 1200 V across the coil, 90 ms with a diode | mayr B.8981.EN p. 18 |
| U9 branch switch driver | TPS48111-Q1 | 3.5 to 80 V, precharge output, trips in under 1.6 us | TI SLUSEE5E p. 8 |
| Q7 branch switch, Q8 clamp | CSD19532Q5B | 100 V, 4 mohm | TI SLPS414B p. 1 |
| U10 clamp comparator | TLV3202 | two comparators | TI TLV3202 p. 1 |
| U13 24 V brake rail | LM5013 | 6 to 100 V in, 3 to 3.5 A out | TI SNVSCB3 p. 6 |
| processor | STM32G474 | reset low below 0.3 VDD, pull-up 25 to 55 kohm, 350 ns always accepted | ST DS12288 Rev 6 p. 133 |
| bus chips | TCAN1042HGV-Q1 | bus pins survive 70 V | TI TCAN1042HGV-Q1 p. 1 |
| output angle chip | MA600 | PWM angle output, 1 kHz, 12 bit | MPS MA600 Rev 1.0 p. 7 |
| D5 brake freewheel | ES1D | 200 V | Vishay ES1 p. 1 |

Fuse, contactor, sense resistor and output diode: see [SHORT](SHORT.md). D6's voltage range is at 25 °C. The timer chip gives its pulse length only as a typical curve, so we allowed 25% each way.

## What each safeguard is worth

We left out one at a time and walked all breaks again.

| Left out | Stops newly lost | Breaks with a worse result | Opens a hole |
|---|---:|---:|---|
| read the reset lead's voltage while running | 0 | 5 | no |
| second reset transistor, worked by the processor directly | 0 | 6 | no |
| reset transistor held on by the drive's own 3.3 V | 0 | 12 | no |
| second brake switch, on the plus side | 6 | 8 | no |
| measure brake current at the minus switch | 0 | 21 | no |
| processor times the health pulses itself, beside the timer chip | 0 | 2 | no |
| timer chip on the health wire | 0 | 2 | no |
| timer chip that watches the processor | 1 | 1 | no |
| electronic switch for the supply branch | 12 | 19 | no |
| measure the branch voltage | 4 | 8 | no |
| loop to the main contactor | 4 | 7 | no |
| the test at every start | 0 | 30 | yes |
| robot computer asks the board a trick question once a second | 0 | 23 | yes |
| checksum over the stored limits, in that answer and at every start | 0 | 22 | yes |
| fuse and clamp on the 5 V rail | 2 | 2 | no |

**Hidden pairs.** We also tried two hidden breaks together: 12 of 590 take the stop away, and the start test finds all 12. All 12 are "supply cannot be cut". So start the robot, and test it, at least once per working day.

**A mistake this found.** With the angle wire broken, our first rules closed the brake but left the drive pushing against it. A pause now opens the stop wire and resets the drive if it does not obey. Those breaks moved from "lost" to "weaker".

## Left unsolved: 19

1. A brake that no longer grips is found only at the next start. The careful planned stop in rule 3 is not built.
2. A frozen angle chip on a joint at rest.
3. A confused processor, or a wrong stored limit, for up to one second.
4. The supply cut does not stop a heavy joint already falling faster than about 4.9 rad/s.
5. A cut branch also drops its healthy joints onto their brakes. On a standing robot that can be a fall ([ENGINE](ENGINE.md)). With loaded joints every fault stop now does this.
6. False stops: no rate is known. A stop board that trips often makes falls more likely.
7. How GUARD's "pause with the drive holding" and this board's "brake first" compare on a moving arm.
8. Coil inductance and real brake times.
9. D6 during a stop while opening.
10. The 5 V fuse and clamp, not simulated.
11. Battery voltage on a signal pin: assumed worst, not prevented.
12. Whether a reset drive blocks its CAN bus for 1.2–4 ms.
13. Pin 2 of the debug plug on real boards.
14. Processor pin numbers and package.
15. How fast a falling joint is noticed, and whether drive power reports are good enough to find a stuck clamp.
16. The 24 V that a shorted brake wire pushes into the 3.3 V rail.
17. A gear that slips or a coupling that breaks. The brake sits on the motor side and cannot hold the load then ([VIRTUALJOINT](VIRTUALJOINT.md)).
18. A processor that lets go of its pins, or a board without power: reset and cut come together, before the brake grips. Pull-ups that hold the permit and branch orders until the timers act might cure the first. Not designed.
19. The start test also reads the branch voltage after a cut. It must first drain the capacitors, for example through the clamp.

## Hours

**Estimate** by judgment, for a beginner, from 15 blocks ([`hours.csv`](../../../independent/commercial/studies/stopspec/hours.csv)).

| Board | Low | Likely | High | Likely, with expected replacement |
|---|---:|---:|---:|---:|
| Logic board, reset leads, brakes, program, fault box | 233 | 445 | 1004 | 545 |
| Branch board: fuse, switch, clamp, contactor loop | 84 | 162 | 383 | 202 |
| **Both** | 317 | **607** | 1387 | **747** |

Averaging low, likely and high gives about 957 hours, because surprises run long. [SCHEDULE](SCHEDULE.md) has used these hours for both boards on every route since 2026-12-22. A drive with its own stop input pays 60% of the logic board. Before that, its moteus route left the branch board out.

**Draw the logic board first.** With a current-limited bench supply and a contactor it can guard a first joint without the branch board.

## Repeat it

From `independent/commercial`. Each takes about a minute or less.

```bash
bin/light python3 -B -m studies.stopspec.circuits        # ngspice
bin/light python3 -B -m studies.stopspec.limits
bin/light python3 -B -m studies.stopspec.walk            # exits 1 if there is a hole
bin/light python3 -B -m studies.stopspec.walk --sweep 0      # and 1 to 4
bin/light python3 -B -m studies.stopspec.parts           # needs the stored data sheets
bin/light python3 -B -m studies.stopspec.hours
bin/light python3 -B -m unittest tests.test_stopspec
```

## What this does not show

- **That a real board would do this.** The walk is a logic model of one joint. We wrote both the design and the model, so it cannot find a failure we did not think of. A reviewer found two that our first list had missed.
- **How likely any break is.** We counted kinds of break. They are not equally likely.
- **Half-broken parts:** loose contacts, slow drift, heat, water, noise on the board, or one event that breaks several things at once.
- **That the program is right.** The processor's rules are about 45 lines of Python here. The checksum catches a changed number, not a wrong rule. The real program is not written.
- **Real cable noise.** The coupling is a guess.
- **Safety approval.** This is not a certified stop and is not meant to protect a person inside the robot's reach.
