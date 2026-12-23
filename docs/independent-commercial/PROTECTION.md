# A bought drive plus a small safety card catches most faults, but a joint caught while lowering still drops

**Holding still, no loaded joint moved more than about 11° under any fault we simulated.** A slipped encoder, which makes a drive push the wrong way, moved them under 2°. This needs a moteus drive set up properly, a small separate safety card, and a brake.

**Caught while lowering its load, the heavy joint travels much further.** After a slipped encoder it turned 25° before stopping, 6° of that outside its normal range. The worst fault turned it 57°. Our first version tested only holding and raising, and its "9.7° and 4.3°" headline was wrong.

**The brake sets that distance, not the electronics.** By hand, even a perfect cut with a brake that grips after 20 ms takes 26°. A brake that gripped at once would take 12°. The brake on our [stop board](topics/STOPBOARD.md) needs 24 to 32 ms, which gives 30 to 36°. Custom motor electronics would not change this.

**A weaker brake makes it worse.** We assume 37.8 N·m at the heavy joint and 7 N·m at the arm. With the 28.8 N·m brake in [Architecture](ARCHITECTURE.md), the same perfect cut takes 40°.

**Where this stands now:** these joints use 8:1 gears at 42 V. [Package](topics/PACKAGE.md) tested faults again with our working parts, 14:1 at 37.8 V. Its distances and settings replace these for those parts. No 14:1 gear was found for sale, so [the leg starts at 15:1](topics/LEGRATIO.md).

**Whether the card pays off is open. A simple version does not.** It helps only if it rarely stops a healthy joint: below about 0.2 false stops per supply branch in 500 hours, or 0.6 with a reset lead to each drive ([fault tree](topics/FAULTTREE.md)). Corrected on 2026-12-22: a [simulated count](topics/WATCHER.md) ([code](../../independent/commercial/studies/watcher)) gave a simple card **24 false drops** per 500 hours on a healthy arm (18.6 to 30.5), and 4.5 (2.3 to 7.9) with a calmer rule. A mere pause can become a drop: 44 of its 48 drops began as one. A newer design with checks inside the drive took no torque from 1,400 simulated arms ([guard](topics/GUARD.md)). Those arms had older motors. On the ones we now recommend, one of its checks stops healthy arms and needs [a new limit](topics/FALSESTOP.md). That neither proves nor rules out that it meets the mark.

**One hazard is only partly closed:** a wrong program that steers correctly with no current limit. A lowered trip setting in the bought drive holds a heavy joint that is standing still inside 5° when the wrong output is at full voltage. It does not always do so for the finger or arm, and a weaker wrong output may never trip it. *Added on 2026-12-22:* **do not lower it before you have measured where your board trips.** At the lowest setting it would stop many healthy joints in hard work ([current check](topics/CURRENTCHECK.md)).

This is simulation and hand calculation. Nothing was measured. The makers' own control code ran inside the moteus, VESC and ODrive cases. This is not a safety assessment, and nobody has decided how far each joint may move.

## Words used here

- **Encoder:** the sensor that tells the drive the motor angle. "Slipped" means it now reads a wrong angle.
- **Electrical turn:** the motor's magnetic pattern repeats seven times per shaft turn in these examples.
- **Supervisor:** a small separate processor on the safety card. It has its own output encoder and supply readings, and asks the drive for its state 1,000 times a second.
- **Clamp:** a resistor switched across the supply to burn returned energy.
- **Outside the range:** how far the joint went past where a healthy motion would have taken it. **Travel:** all movement after the fault.

The joints are a finger (moteus c1, 24 V, 5 A peak), an arm (n1, 36 V, 3.2 N·m of gravity, 30 A) and a heavy leg (x1, 42 V, 17.28 N·m, 60 A). Sources and estimates are marked in [joints.py](../../independent/commercial/studies/faults/joints.py). "5°" below is our example limit, not a safety value.

## With everything fitted

moteus set up as below, supervisor, stop sequence as below, and a brake on the two loaded joints. Worst of four or more rotor positions, one nominal unit.

| Fault | Finger, pressing | Arm, holding | Heavy, holding | Finger, opening: outside / travel | Arm, lowering | Heavy, lowering |
|---|---:|---:|---:|---:|---:|---:|
| Encoder slipped | 0.8° | 1.3° | 1.6° | 0.0° / 2.1° | 4.9° / 18.2° | 5.9° / 25.1° |
| Encoder reads all ones | 0.8° | 1.3° | 1.6° | 0.0° / 2.0° | 4.9° / 18.2° | 5.9° / 25.0° |
| Encoder frozen | 0.0° | 0.0° | 0.0° | 0.4° / 2.3° | 16.6° / 30° | 19.8° / 46° |
| Encoder dead, drive told | 0.8° | 10.2° | 0.4° | 10.1° / 26.2° | 14.8° / 42° | 19.7° / 57° |
| Processor frozen | 0.8° | 0.1° | 0.1° | 0.0° / 2.9° | 2.6° / 12.4° | 3.3° / 13.1° |
| Output stuck at full voltage, either way | 12.5° | 4.8° | 5.4° | 12.7° / 20.9° | 8.2° / 21.1° | 12.8° / 34° |
| One motor wire open | 0.5° | 11.1° | 11.0° | 0.1° / 15.7° | 11.6° / 41° | 15.7° / 44° |
| One current sensor dead | 0.2° | 1.4° | 1.5° | 1.4° / 17.5° | 0.8° / 31° | 2.6° / 46° |
| Host silent | 0.0° | 1.3° | 2.3° | 0.2° / 5.2° | 10.5° / 22.8° | 18.0° / 44° |

- **Raising is easier**, because gravity helps to stop the joint: at most 3.7° outside, though a dead current sensor let the heavy joint travel 46°.
- **"Outside the range" can hide a fault.** A joint that stops early scores zero, so we now report travel too.
- **Units differ.** On eight varied units, a slipped encoder took the heavy joint 5.4–6.5° outside while lowering. A frozen encoder took it up to 21°.
- **A finger with its output stuck at full voltage can coast.** It has no brake. The varied units reached 41° outside.
- **Zero does not mean noticed.** An encoder frozen at rest and a dead current sensor often went unseen. See "What this supervisor cannot see".

## With nothing fitted

Worst travel outside the range in 0.4 s, over all motions.

| Fault | Finger, as shipped | Arm, as shipped | Heavy, as shipped | Finger, set up | Arm, set up | Heavy, set up |
|---|---:|---:|---:|---:|---:|---:|
| Processor frozen, last output kept | 0.6° | 53° | 52° | 0.7° | 53° | 52° |
| Encoder slipped half an electrical turn | over 90° | over 90° | over 90° | 0.7° | over 90° | over 90° |
| Encoder frozen | 0.0° | over 90° | 85° | 0.0° | over 90° | over 90° |
| Encoder dead, drive told | 12.1° | over 90° | over 90° | 10.6° | over 90° | over 90° |
| One current sensor dead | 0.2° | 1.8° | 1.7° | 1.4° | over 90° | over 90° |
| One motor wire open | 0.4° | 2.8° | 7.6° | 0.5° | over 90° | over 90° |
| Host silent | 4.2° | 25.6° | 37° | 0.0° | 5.8° | 11.9° |

**A set-up drive notices most of these and turns off. That is not a safe state for a loaded joint.** Gear friction is 0.41 N·m against 17.28 N·m of load, so the heavy joint falls at 76 rad/s².

**A frozen processor holds a joint only if it was standing still.** The output voltage stops turning, so the motor locks like a stepper motor. A loaded joint that was lowering is dragged past that point again and again. It sinks at about 3 rad/s until something stops it. We watched for 1.2 s and it was still going. The same happened after some fast raises, but not on the finger, which carries no load. Our first version said a freeze locks the joint, without that condition.

All 624 rows cover fifteen faults, three joints, three motions and five controllers. [Results](../../independent/commercial/studies/faults/matrix.json).

## The stop sequence

This keeps the rules in [Reset stop](topics/RESETSTOP.md) and adds when to reset. Use this one sequence for both:

1. **Order the brake at once.**
2. **Reset the drive.** Do it at once if the supervisor's own sensors saw the fault. If the drive went silent or says it has already stopped, wait until the brake grips. The brake we chose needs 24 to 32 ms. The table below used 20 ms. Our [stop board](topics/STOPBOARD.md) does not wait here yet: it resets a silent drive after about 4 ms.
3. **Cut the supply 3 ms after the reset.** Never before it, and never together.
4. Forget the joint's position. The drive loses count of turns.

Heavy joint, with the board's ceramic capacitors at 40% of their marked value. The drive's own limit is 54 V. The two angle columns are worst travel outside the range.

| Order | Supply rail, stuck drive | Same, with clamp | Processor frozen | Encoder slipped | Transistors past 175 °C? |
|---|---:|---:|---:|---:|---|
| Reset, then supply 3 ms later | 47 V | 46 V | 7.8° | 8.9° | No |
| Both together | 222 V | 168 V | 7.8° | 8.9° | No |
| Supply, then reset 3 ms later | 137 V | 97 V | 6.2° | 8.2° | No |
| Brake, then reset at 20 ms, then supply | 47 V | 46 V | 2.8° | 5.9° | **Yes, at 8 ms** |

**Our first version said to cut the supply first. That was wrong.** The motor windings then empty into a few small capacitors, and the rail passes the drive's limit even with a clamp.

Waiting for the brake helps when the drive is silent, because a frozen motor still holds some of the load. It would overheat a stuck drive, so a high supply current triggers an immediate reset.

## What the messages are worth

**The drive notices a slipped encoder in under 1 ms, but the supervisor alone needs 9 to 65 ms.** So the drive must tell the supervisor. The simulation now sends that as a real message, asked for every 1 ms and read 1 ms late. Our first version only assumed it.

We use two cases in every report: **the drive reports it, about 1 to 3 ms**, and **the watcher alone, 9 to 65 ms**. At 9 ms the watcher alone barely meets the loosest of the 7 to 12 ms limits in our other studies, and usually it misses all of them.

**Asking every 1 ms limits the number of drives on a bus.** [Fleet](FLEET.md) shows the robot's computer cannot do it over USB. A card with its own place on the bus can ask four x1 or n1 drives per bus, or two c1, in the worst millisecond with a fifth of it spare ([our simulation](../../independent/commercial/studies/fleet/results/ask.json)). Fleet's six drives per bus would need slower questions, so noticing would take longer. We have not simulated that.

Without messages, a slipped encoder moved the heavy joint 10.0° while holding instead of 1.6°. While lowering it travelled 61° instead of 25°.

**Allow 8 ms of silence, not 3 ms.** We lost 1% of replies at random and blocked the bus once for 4 ms, the longest [Reset stop](topics/RESETSTOP.md) expects. A 3 ms limit then stopped every healthy run. An 8 ms limit stopped none.

**The silence check needs something moteus does not have.** Our simulated reply carries a count from the motor-control loop. In the moteus source we found no such value, only a clock that could keep running if that loop alone froze. The firmware needs a small addition.

## If the drive notices nothing

moteus as shipped, slipped encoder. Only the supervisor's output sensor can catch it. Worst travel outside the range:

| Way to remove torque | Finger, pressing | Arm, holding | Heavy, holding | Finger, opening | Arm, lowering | Heavy, lowering |
|---|---:|---:|---:|---:|---:|---:|
| Gates off in 20 µs | 22.3° | 4.7° | 13.7° | 25.5° | 14.9° | 25.4° |
| Torque-off input, 5 ms | 59° | 6.2° | 17.0° | 26.8° | 19.2° | 34° |
| Torque-off input, 10 ms | over 90° | 7.7° | 20.6° | 37° | 24.7° | 41° |
| Torque-off input, 50 ms | over 90° | 20.3° | 52° | 31° | 84° | 84° |
| Electronic supply switch, 1 µs | 32° | 5.3° | 14.9° | 25.9° | 15.8° | 23.8° |
| Contactor, 10 ms | over 90° | 8.1° | 21.5° | 27.8° | 23.9° | 41° |

**Even an instant cut misses 5° nearly everywhere.** Speed of the cut still matters: while lowering, 20 µs saves about 8° on the heavy joint over 5 ms. Our first version said 3°. Good drive settings save far more.

## A program that steers correctly with no current limit

This is the hardest fault. Time from the fault until torque must end, by hand calculation, with a brake 20 ms later on loaded joints:

| Allowed travel | Finger | Arm | Heavy |
|---|---:|---:|---:|
| 2° | 1.0 ms | 1.0 ms | 0.4 ms |
| 5° | 1.3 ms | 2.1 ms | 1.5 ms |
| 15° | 1.7 ms | 4.4 ms | 3.9 ms |

The bench agrees within 20%. Our first figures, 0.3 to 1.4 ms, let the current appear at once. Winding inductance slows it.

We planted such a program in the simulator with the joint holding still. Two devices can act: a new supervisor rule on supply current, and the driver chip's own trip, which works without the processor. The range covers the trip's tolerance.

| Protection | Finger | Arm | Heavy |
|---|---:|---:|---:|
| Supervisor supply-current rule only | 23.0° | 6.8° | 9.3° |
| Plus maker's trip level | 23.0° | 6.8° | 3.1–9.3° |
| Plus lowered trip level | 1.3–23.0° | 1.8–6.8° | 2.1–2.6° |

- **At full wrong voltage, with the joint holding still, the lowered setting kept the heavy joint within 2.6°. It does not close the hazard.** By hand, the trip needs 81 to 208 A, which is 15 to 40% of the voltage this supply can give. A weaker wrong output may never reach it, and can do more harm ([current check](topics/CURRENTCHECK.md)). A moving joint was not tested. It is one saved setting, described in [Reset stop](topics/RESETSTOP.md). **Measure first:** in harsh healthy work 173 of 200 simulated heavy drives passed 81 A, its earliest trip ([current check](topics/CURRENTCHECK.md)). Real switching noise is untested.
- **It does less on the finger or arm.** At the high end of its tolerance it acts too late or never. A trip that measures current directly would be tighter. That is the only case here for hardware inside the drive.
- **Try the cheap option on fingers first.** Normal work needs about 0.65 A from the supply. A supply limited to that can hold a stalled motor at only 1.07 times its normal peak. This is hand calculation only.

## Drive settings

They cost nothing and do most of the work. Current bandwidth is 1,100 Hz.

**These belong to the 8:1 joints simulated here.** For our working parts, 14:1 at 37.8 V, use the settings in [Package](topics/PACKAGE.md). They include a 50 ms timeout, because 20 ms stopped healthy arms when the computer paused. The voltage settings must also fit the clamp and the card's own check. [One list](topics/ENGINE.md#one-voltage-list-for-this-page-and-the-guard-study) puts them in order.

| moteus setting | Finger | Arm | Heavy | Why |
|---|---:|---:|---:|---|
| `servo.fault_position_error`, motor turns | 0.30 | 0.16 | 0.25 | Catches a slipped or frozen encoder in motion. *Added on 2026-12-22:* these are for one joint. A walking leg sags further, see [Package](topics/PACKAGE.md#walking-needs-a-wider-position-limit) |
| `servo.fault_velocity_error`, turns/s | 40 | 9 | 9 | Same, faster |
| `servo.default_timeout_s` | 0.02 | 0.02 | 0.02 | Notices a silent host |
| `servo.timeout_mode` | 10 | 10 | 10 | Then stops and holds position |
| `servo.pid_position.kp`, N·m per turn | 0.314 | 9.82 | 39.3 | Strength of that hold |
| `servo.pid_position.kd` | 0.0046 | 0.318 | 1.29 | Damping of that hold |
| `servo.max_current_A` | 5 | 30 | 60 | |
| `servo.max_velocity`, turns/s | 4.8 | 9.5 | 22.9 | 1.5 times joint top speed |
| `servo.max_voltage` | 32 | 44 | 50 | Starts burning returned energy in the motor 3 V earlier |

The supervisor trips at 10° position error on a finger, 5.7° on the arm and 7.4° on the heavy joint. The supply-current rule is 3, 18 and 45 A for 2 ms.

## Healthy motions that were stopped

| Test | Finger | Arm | Heavy |
|---|---:|---:|---:|
| Confirmation, 16 new units, rated load | 0 of 64 | 0 of 64 | 0 of 64 |
| 1.25 times rated load, 8 units | 0 of 16 | 0 of 16 | 7 of 16 |
| Pushes at half of peak torque, 8 units | 2 of 16 | 0 of 16 | 0 of 16 |

**The heavy joint has little room for overload.** With 1.25 times its rated load, seven of eight units were stopped during a fast raise, by the drive's limit as well as the supervisor's. Widen both limits if that load is real, and expect more travel after a fault.

No trips in 16 units is weak evidence: the true share could still be about 17% per joint, at 95% confidence. Our first confirmation test ran before the final settings, so we repeated it on units not used before.

## Supply and returned energy

Heavy joint lowering fast when the battery disconnects:

| Drive | 1,200 µF, no clamp | 100 µF, no clamp | 5 µs clamp |
|---|---|---|---:|
| moteus set up | 48 V, keeps control | 49 V, keeps control | 46 V |
| moteus as shipped | 54 V, keeps control | 131 V, trips | 46 V |
| VESC set up | 50 V, trips | 51 V, trips | 46 V |
| ODrive 0.5.6 set up | 60 V, trips | 61 V, trips | 46 V |

A set-up moteus burns the energy in the motor. That stops when its processor does, so fit the clamp, on the drive side of the switch.

**Keep capacitance small beside finger drives.** With 2,400 µF, a slipped finger drive ran past 90° after the supply was cut.

## What this supervisor cannot see

- **An encoder frozen at rest.** Nothing changes until the joint moves. Command a tiny test motion before each lowering.
- **A dead or half-gain current sensor, or an open motor wire, on a joint at rest.** The host can look for ripple in the reported currents. It caught a dead sensor in 23 of 24 cases, but only while holding and raising, on units that also set the limits. [Results](../../independent/commercial/studies/faults/host.json).
- **An encoder reading all ones, near motor angle zero.** The true reading there is almost the same. The set-up drive missed it only within 0.1 rad of zero. Our first version met this by accident, because its test held at exactly zero. It is not evidence for the output sensor.
- **One transistor stuck on.** The heavy joint then sinks at 7.5 rad/s even with power gone. Only a brake holds it. **We modelled the brake after the gears. The one we recommend sits on the motor, so it cannot hold the load if a gear slips or a coupling breaks** ([virtual joint](topics/VIRTUALJOINT.md)). That needs end stops, a counterweight or a brake after the gears.
- **Its own output encoder reading wrongly but plausibly.** Compare it with the drive's encoder. Not simulated.

## Is custom hardware justified?

**Not by these faults, apart from the finger and arm current trip above.** The add-on is a supervisor card, a reset wire per drive, an output encoder per joint, and a brake on each loaded joint. It contains no motor power stage. See [Architecture](ARCHITECTURE.md) for cost and [Veto](VETO.md) for the wire.

Revision E's current loop at commit `b4a9646` does not solve them either. Its newer fault monitor is [judged separately](topics/REVENEW.md). The older loop never flagged a dead current sensor, a half-gain sensor or a frozen encoder in our runs. It does notice a slipped encoder, a silent host and a lost supply. It has no position loop yet, so do not compare its travel with the others.

## What the review changed

Twelve objections. We accepted ten in full and two in part.

- **Headline:** replaced. We added lowering, total travel, varied units, real messages and the planted program.
- **Current trip, accepted in part.** The lowered setting weakens the case for custom work on the heavy joint, at full wrong voltage only. It does not on the finger and arm.
- **Stop order, accepted in part.** Our order was wrong. The suggested replacement, supply first and gates 3 ms later, is rejected: a stuck drive then reaches 137 V, or 97 V with a clamp.
- **All results** were rerun with one version of the code, except the host ripple check.
- **Corrected 2026-12-23:** the lowered trip does not close the wrong-program hazard, the chosen brake is slower than 20 ms, and it sits on the motor side.

## Repeat it

From `independent/commercial`:

```
studies/faults/run.sh 4                                        # everything, about 25 min
bin/light python3 -B -m studies.faults.tables                  # the tables above
bin/light python3 -B -m unittest tests.test_faults tests.test_faults_report
```

## What this does not show

- **That real hardware behaves this way.** Wiring, noise, brake wear and connector faults are absent. The message carrying the control count does not exist in moteus yet.
- **That 5° is safe.** We found no verified limit for travel or force.
- **Two faults at once, or a fault inside the supervisor.** [Architecture](ARCHITECTURE.md) covers the card.
- **How often the lowered trip acts by mistake.** Simulation says often in hard work ([current check](topics/CURRENTCHECK.md)). A real figure needs a bench.
- **The full spread of units.** Only lowering, with five faults, was run on varied units. The other fault tables use one nominal unit.
- **Heat beyond an estimate.** The 175 °C time uses a generic heat model.
