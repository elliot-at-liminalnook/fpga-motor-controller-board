# With firmware alone a bought moteus can tell the brakes when it freezes, and when it pushes hard in error. A weak wrong push still goes unreported

**If the drive freezes, a bought moteus with a health wire falls about as short a way as Revision E.** In simulation, with a brake that grips after 28 ms on the heavy joint, the hand ended up to 74 mm past its planned path on either drive. **The brake sets most of that:** a healthy stop already ends up to 70 mm past it. The fault itself adds at most 10 mm on moteus and 8 mm on Revision E. If the processor clock stops, it adds 27 mm (20 ms brake). Let the wire's receiver pull the drive's reset lead, and it is 12 mm either way.

**Do not load the two patches on this page as they are.** A later [safety review](PATCHREVIEW.md) found that after any change of an AUX setting the stop wire goes dead without a word: the motor runs on with the wire open. Use the repaired `studies/patchreview/combined/first.patch`, on a bare board first. After every AUX change, switch the power off and on and test the stop wire again.

**Those worst cases need two failures in the same instant:** the output jumps to full voltage and the program freezes. A plain freeze is much milder. On the heavy joint the bare drive then brakes itself, and usually falls *less* than any wired drive, Revision E included.

**If the output goes to full voltage while the program lives, the wire does not help.** The pulse goes on. The hand went 58 mm further, with or without the wires. Revision E went 7 mm: its current left the range its converter can read, it refused that sample and shut off within about 1 ms. This takes one failure, not two, so we think it the likelier way to get full voltage. Our first report did not say so. *Corrected on 2026-12-22:* we had credited Revision E's angle check.

**That gap was a missing firmware rule, not missing hardware. The rule is now written** ([current check](CURRENTCHECK.md)). It switches off when the measured current passes 2 times the limit. In simulation the hand then goes at most 10 mm further, from 70% of full voltage up. Use 2 times and not the 1.5 we first gave, which stopped healthy heavy joints. It has not run on hardware and is not cleared for a loaded joint.

**A weaker wrong output is worse, and neither drive reports it.** At 30% of full voltage the hand went up to 137 mm further on moteus, with the check or without it, and 139 mm on Revision E. Only the outside watcher ends that, and late.

**Never fit our watchdog patch to a loaded joint without the health wire.** Alone it makes the heavy joint worse: 72 mm. The motor lets go in 0.2 ms, but the brakes only hear about it 11 to 15 ms later.

**So these wires are no reason to copy the open board or build our own.** Two spare pins on moteus c1, n1 and x1 can do both jobs, with 170 added lines of code. This rests on an emulator. No real drive was tested.

Written 2026-12-22 09:14 UTC. Corrected after review 2026-12-22 10:10 UTC, and on 2026-12-23: the warning about the patches, the order of a planned stop, and the brake time in the headline.

## Terms

- **Health wire:** an output that changes level at every healthy control step. When the changes stop, the brakes close.
- **Stop wire:** an input that the robot holds low to let the motor run.
- **Control step:** one run of the code that sets the motor voltages: every 33 µs on c1, 50 µs on n1 and 67 µs on x1, as delivered.
- **Receiver:** a small timer circuit on the robot's stop board that watches the health wire. We have not designed it.
- **Reset lead:** a wire to the reset pin on the drive's debug connector. Pulling it turns the motor off.
- **Watchdog patch:** our earlier firmware change that turns off a frozen drive in 0.2 ms ([watchdog](WATCHDOG.md)).
- **Main loop:** the part of the program that answers the bus. The control step runs apart from it, so one can stop while the other goes on.
- **Extra travel:** hand movement beyond a healthy stop at the same moment, as in the [watcher study](WATCHER.md).

## Which pins

| | Processor pin | Connector | Setting |
|---|---|---|---|
| Health, out | PB3, aux1 pin E | AUX1, through 100 Ω | `ext_wire.health_pin 14` |
| Stop, in | PA15, aux1 pin D | AUX1, through 100 Ω | `ext_wire.stop_pin 13` |

- **Same pins on all three boards** (`fw/moteus_controller.cc:418` and `:420`; traces followed in the maker's board files `hw/c1/r1.2`, `hw/n1/r1.3`, `hw/x1/r1`). The built-in angle sensor uses aux1 A, B and C, so these two are free. An MA600 output sensor fits on aux2.
- **On n1 and x1 you give up the serial port.** It uses these pins as delivered (`docs/reference/configuration.md:497-500`). Set `aux1.uart.mode 0`. You also lose an RS-422 encoder on aux1, because the RS-422 chip shares them. Our patch refuses the pins if `aux1.rs422` is on.
- aux2 A and D also work, tested on all three boards. r4 and r5 are not covered.

## What the patches do

**Health is a pulse, not a level.** A frozen processor leaves a level as it was. The pin changes only at the end of a finished control step, and only while the drive is making commanded torque with no fault.

**Stop acts inside the control step.** If the wire reads open or high twice in a row, all six transistors go off and the drive reports fault 66. It stays off until the host sends stop and then a new command. A broken wire therefore stops the motor. One wrong reading does not.

**The two check each other.** Opening the stop wire also ends the pulse. Do it once at every power-up and both wires and the code between them are proven. If the settings are lost, the motor can run but there is no pulse, so the brakes stay shut. If the drive refuses the stop pin at start-up, the motor does not run. A later change of an AUX setting is the exception, see the warning at the top.

## How fast

Vendor code executed with our patches in our copy of the maker's emulator, on c1, n1 and x1 at their delivered rates. Times are from the fault.

| Failure | Last pulse | Transistors off | Runs |
|---|---:|---:|---:|
| Program frozen: main loop, interrupts or core | at once | 0.14–0.20 ms | 240 |
| Processor clock stopped | at once, 0.01 ms at most | 0.80–1.06 ms | 75 |
| Crash, or the program's own fatal error | 0.02 ms at most | 0.03 ms at most | 120 |
| Control interrupt switched off, bus still answering | at once | 0.18–0.20 ms | 9 |
| Main loop stuck, motor control alive | 29–30 ms | 35–43 ms | 9 |
| **The same, without the watchdog patch** | **99–100 ms** | **never** | 10 |
| Driver chip reports a fault, supply too high or low | 0.06 ms at most | 6–13 ms, see below | 27 |
| Host sends stop | 0.2 ms at most | 7–13 ms | 9 |
| Commands stop arriving | 100 ms, the drive's own limit | stays on, holds speed at zero | 9 |
| Angle sensor slips, error limits set | 0.3–0.4 ms | 7–13 ms | 9 |
| Angle sensor freezes, error limits set | 25 ms | 31–38 ms | 9 |
| **Angle sensor freezes, limits as delivered** | **never** | **never** | 9 |
| **Wrong number in memory, program alive** | **never** | **never** | 3 |
| **Stop wire opened** | 0.08 ms at most | **c1 0.07, n1 0.10, x1 0.14 ms** at most | 80 |

- **"At once" means no change after the fault.** After a chip reset the pin lets go, which can look like one last change. One change is not a pulse train.
- **The stop time matches a hand calculation.** Two readings in a row take one to two control steps from a random moment: at most 2 × 66.7 = 133 µs on x1, plus up to 15 µs to act.
- **After a fault it notices itself, the maker's code first brings the current to zero.** That takes 192 steps. The pulse stops before that, so the brakes hear first.
- **Without the watchdog patch the wire still reports a frozen control step.** It went quiet at once in all 106 such runs. The transistors then stay on, unless the program crashed.
- **It does not report a stuck main loop.** The drive goes on following its last command, speed included, until its own command time limit: 0.1 s as delivered. Silence on the bus gives this away first, after 11 to 15 ms.

**False alarms.** All numbers are the longest wait between two changes of the pin.

| Healthy work | Both patches | Health wire only |
|---|---:|---:|
| Holding, full bus, streaming, listing all settings | 103 µs | 101 µs |
| Saving settings on a holding motor | 69 µs | **0.2 s: fault 37, the motor lets go** |

The longest wait came from x1 with the heaviest control work. A receiver set between 0.2 and 0.3 ms leaves room. **Without the watchdog patch, never save settings on a holding joint.** That is the maker's own behaviour, not the wire's ([watchdog](WATCHDOG.md#the-settings-mistake)). Changing the PWM rate or the aux settings on a running motor ends the pulse in every case.

**Cost:** 25 to 38 processor cycles of about 5,700 per step on c1, and 96 bytes of fast memory. Both patches also fit on top of the [image with eight additions](IMAGE.md), with 88 bytes of fast memory left. That is nearly full. The stop input worked there too.

## What it is worth on a falling joint

Our simulation. The three faults of the watcher study, lifting, lowering and holding, with brakes gripping 10 to 60 ms after the order. moteus runs the maker's control code. Revision E runs this project's (pin `b4a9646`). Machines are new: 4 heavy joints and 2 arms (the second arm only with the 20 ms brake). There were 4,214 runs and no errors.

**In the "stuck" columns the output jumps to 95% voltage and the program freezes, both at once.** They show the worst a frozen drive can do, not the usual freeze.

Worst extra travel, 20 ms brake. The brake on our [stop board](STOPBOARD.md) takes 24 to 32 ms, and 90 ms or more if its coil has only a plain diode, so the 28 ms column further down is nearer to it.

| Drive | Heavy: program freezes | stuck at full voltage | stuck, reversed | Highest current | Arm: freezes | stuck | stuck, reversed |
|---|---:|---:|---:|---:|---:|---:|---:|
| moteus as sold | 6 mm | 17 mm | 33 mm | 306 A | 11 mm | 37 mm | 52 mm |
| moteus, watchdog patch, **no wire** | 67 mm | 61 mm | 72 mm | 251 A | 20 mm | 23 mm | 25 mm |
| **moteus, watchdog patch and health wire** | 5 mm | 3 mm | 9 mm | 251 A | 1 mm | 5 mm | 6 mm |
| **moteus, health wire and reset lead, no watchdog patch** | 5 mm | 3 mm | 12 mm | 286 A | 1 mm | 3 mm | 8 mm |
| Revision E with its wire | 5 mm | 3 mm | 8 mm | 233 A | 0 mm | 3 mm | 4 mm |

*Highest current: peak phase, heavy joint, any of the three faults.* **Every one is far above the x1's 120 A ([package](PACKAGE.md)).** The travel holds only if the transistors survive. The driver chip has its own short-circuit trip, somewhere in 81 to 208 A at its lowest usable setting. We did not simulate it. It might shorten the fall or stop healthy work.

Heavy joint, worst of the three faults, at every brake time. In brackets: how far past the end of the plan the hand went in all.

| Drive | 10 ms | 20 ms | 28 ms | 40 ms | 60 ms |
|---|---:|---:|---:|---:|---:|
| moteus as sold | 31 (37) mm | 33 (61) mm | 39 (86) mm | 46 (140) mm | 64 (235) mm |
| moteus, watchdog patch, **no wire** | 66 (47) mm | 72 (92) mm | 76 (130) mm | 80 (187) mm | 83 (284) mm |
| **moteus, watchdog patch and health wire** | 9 (17) mm | 9 (38) mm | 10 (74) mm | 11 (130) mm | 12 (226) mm |
| **moteus, health wire and reset lead, no watchdog patch** | 10 (14) mm | 12 (45) mm | 12 (81) mm | 14 (137) mm | 15 (233) mm |
| Revision E with its wire | 7 (16) mm | 8 (38) mm | 8 (74) mm | 9 (129) mm | 10 (225) mm |
| *A healthy stop, for scale* | (14) mm | (35) mm | (70) mm | (125) mm | (221) mm |

- **The wire is what counts, not whose board it is.** moteus with the wire and Revision E with its wire differ by at most 3 mm in the worst case of any fault and brake time. Four joints cannot show that such a difference is real.
- **moteus as sold is good at a plain freeze.** The last voltage brakes the motor. On the heavy joint with a 20 ms brake, half the runs ended 11 mm or more *short* of a healthy stop. Every wired drive, Revision E included, ended about 1 mm further. A reviewer's six other machines agreed. With brakes of 28 ms or slower even the worst bare run beat every wired drive. The wire earns its place on the stuck faults, and on the arm.
- **A stopped clock is the weak case of the watchdog patch,** because the chip needs up to 1.08 ms to notice. Worst extra travel with the wire: heavy joint 27 mm with a 20 ms brake and 37 mm with 60 ms; arm 14 and 22 mm. With the reset lead it does not matter which part of the drive has stopped. We did not model a clock failure in Revision E, so no comparison covers it.
- **The brake still sets most of the distance.** Look at the numbers in brackets.

The wire is modelled as two measured delays. With the watchdog patch, transistors off 0.2 ms after the fault and brakes ordered 0.1 ms later. With the reset lead, both at 0.36 ms: 0.3 ms for the receiver to give up and 0.06 ms for the reset. The hand calculation for a held load, free fall and then the brake, agrees within 15% plus the gear play.

## Two faults that a pulse does not report

Our simulation, added after review: the same machines and moments, 1,302 runs without an error, and 182 more for the current check. Worst extra travel, 20 ms brake. In brackets: how far past the end of the plan in all, where a healthy stop reaches 35 mm on the heavy joint.

| Drive | Heavy: full voltage, program alive | the same, reversed | Main loop stuck | Arm: full voltage, alive | reversed | Main loop stuck |
|---|---:|---:|---:|---:|---:|---:|
| moteus as sold | 31 (11) mm | 58 (83) mm | 51 (16) mm | 33 mm | 40 mm | 6 mm |
| moteus, health wire and reset lead | 31 (11) mm | 58 (83) mm | 51 (16) mm | 34 mm | 40 mm | 6 mm |
| Same, plus a current check at 1.5 times, **as a rule in the simulator** | 3 (33) mm | 8 (38) mm | not run | 4 mm | 4 mm | not run |
| Revision E with its wire | 3 (34) mm | 7 (37) mm | 26 (2) mm | 3 mm | 11 mm | 6 mm |

- **Full voltage, program alive:** the voltage turns with the motor, so it keeps pushing. That is worse than a frozen output, which holds still. Our outside watcher noticed the supply current after 2.4 to 3.5 ms and pulled the reset lead. The current reached 309 A. The maker's own error limits, which we had set, acted too late for the wire to gain anything. Without them the reversed case is 71 mm.
- **Revision E noticed by itself.** Its current reading left the 100 A its converter can show, the program refused the sample, and the drive shut off. We saw that in all 24 runs we looked into ([current check](CURRENTCHECK.md)). *Corrected on 2026-12-22:* from reading the code we had said its angle check did it. Like any check inside the drive, it works only while that part of the program is sound.
- **The current check is our proposal.** Two control steps in a row above a multiple of the current limit turn everything off and end the pulse. The row above used 1.5 times, and none of 42 healthy moves tripped it. That was far too few to judge. In harsh but healthy work the written patch at 1.5 stopped 99 of 200 heavy joints, and at 2 times 1 of 200, then 0 of 200 fresh ones. **So use 2 times on x1.** On small motors near top speed no limit we tried is free of false stops.
- **The rows above are all at full voltage. Weaker wrong outputs go further.** Worst extra travel at 30%: 137 mm on moteus with or without the check, 139 mm on Revision E. At 40% it is 76 mm with the check at 2 times and 33 mm on Revision E. Below about a quarter of full voltage a joint at rest never reaches either drive's limit.
- **Main loop stuck:** the wire and the watchdog patch change nothing, because the bus falls silent first. The large extra travel is mostly the rest of the planned move: the hand ended nearer the plan than after a healthy stop. Setting the drive's command time limit to 20 ms gave 43 mm in place of 51 mm. Revision E's row uses 20 ms.

## What firmware can never cover

| Failure | Why | What does cover it |
|---|---|---|
| Program alive but wrong, or a sensor that lies | It still sends pulses. The wire says what the drive *believes*. The [current check](CURRENTCHECK.md) catches a strong wrong output, not a weak one | Output sensor and outside watcher, then the reset lead |
| Stop code or its setting broken | The order is not read | Power-up test, then the reset lead |
| Processor damaged, or its all-off pin stuck high | The order cannot leave the chip | A gate on the board, for this pin only. Otherwise a supply cut |
| Main clock and watchdog clock both dead | Transistors stay on. The pulse still stops | Reset lead |
| Driver chip failed or lost its settings, transistor shorted | It ignores the all-off line | Supply cut and brake |
| Stop wire shorted to ground | Reads as "run" | Power-up test. The reset lead while running |
| Broken health wire beside a motor cable | Switching noise might look like pulses. **Untested** | Receiver that checks the rate, and a pull-down |

**Every answer here only takes the torque away. A loaded joint then hangs on its brake alone, and falls freely until the brake grips,** 24 to 32 ms on our stop board. A brake on the motor side cannot help if the gear slips or a coupling breaks. In the [virtual joint](VIRTUALJOINT.md), 102 of 112 runs in which the only holding part broke were not stopped. Keep people out of reach.

## Against the smallest board change

**The smallest useful change is one logic gate.** On c1, n1 and x1 the all-off line is a bare trace from processor pin PC15 to the three driver inputs INLA, INLB and INLC (maker's board files). Cut it and add a two-input AND gate, with the stop wire as its second input.

| | Firmware wires | Plus reset lead | One gate on a changed board |
|---|---|---|---|
| Stops a healthy or frozen drive | Yes, 0.14 ms at most | Yes | Yes |
| Stops a program that runs but is wrong | No | **Yes**, about 15 µs, up to 60 ([reset stop](RESETSTOP.md)) | Yes, by design. Not simulated |
| Stops a stuck all-off pin | No | Not if the pin is damaged | **Yes** |
| Keeps count of motor turns | Yes | No | Yes, if the processor lives |
| Failed driver chip or shorted transistor | No | No | No |
| New power board to own | No | No | **Yes** |

The gate wins one row outright: a damaged all-off pin. It has a trap of its own. The all-off line works only while the driver chip still has its settings ([reset stop](RESETSTOP.md)).

**PROPOSAL, not tested as a whole:**

1. Fit the health wire, the stop wire and the reset lead.
2. If the pulse stops, close the brakes and pull the reset lead. We ran this one on the simulated joints. Do the same when the drive stops answering the bus.
3. To stop on purpose, **close the brakes first and let the healthy drive go on holding.** Open the stop wire only once the brakes have had time to grip: 45 ms on our [stop board](STOPBOARD.md). Opening it at the same moment would drop the load for about 30 ms. If the pulse has not ended 0.3 ms after the wire opened, pull the reset lead. Ordinary stops then keep the turn count, and a wrong program is still stopped.
4. Add the [current check](CURRENTCHECK.md), which is now written and ends the pulse when it trips. Set it to 2 times the current limit on heavy joints, not 1.5. Bare board first, then an unloaded motor. Keep the outside watcher for weak outputs.
5. **The watchdog patch is optional here.** Without it the joint falls no further in any case we ran, and there is less code to trust. The price: never save settings on a holding joint, and if the reset lead is broken, a frozen drive stays on.

Check with a meter that the debug connector's pin 2 really is reset before relying on it. The maker's drawing of the n1 labels it ground ([smallest custom](MINCUSTOM.md)).

## What this does not show

- **Anything about a real board.** Pin timing, noise, wire length and the RS-422 chip on the same pins are not simulated.
- **A receiver.** We give the moment of the last pulse and assume it is noticed 0.3 ms after the fault at the latest.
- **How often the wires cause false stops.** Our healthy runs last seconds. The [watcher study](WATCHER.md) shows that false stops decide whether such protection helps.
- **Better handling of faults that the drive cannot see.** A slipped or frozen sensor travels as far as before, unless the drive's own error limits catch it.
- **Certified safety.** One processor reads the stop wire. The patches have run only in the emulator, as a development build.
- **What the power stage survives.** The stuck and full-voltage cases draw up to 2.6 times the x1's rated current.
- **That the current check is free of false stops.** It now runs in the maker's firmware, but only in an emulator ([current check](CURRENTCHECK.md)).
- Two faults at once, beyond the stuck cases above.

## Review objections

An independent reviewer repeated the firmware runs at other rates and the joints on nine other machines. The order of the drives held. All five objections were right.

| Objection | What we did |
|---|---|
| The headline used two failures at once and hid "full voltage, program alive" | Confirmed. Simulated it, and found it worse than the reviewer estimated: 58 mm, not 17 to 33 mm. Headline changed |
| Without the watchdog patch, a stuck main loop keeps the pulse going for 0.1 s | Confirmed on all three boards. Rows added, and the fault run on the joints. It does not change the proposal |
| "It did not cry wolf" is false without that patch: saving settings drops the motor | Confirmed on all three boards. Table split |
| The headline left out the stopped clock, 27 mm | Added |
| No mention of current | Added |

## Repeat it

Commands and files: [studies/faultwire](../../../independent/commercial/studies/faultwire/README.md). Checks: `tests/test_faultwire.py`.
