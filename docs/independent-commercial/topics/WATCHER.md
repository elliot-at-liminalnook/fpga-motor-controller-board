# The watcher notices most faults quickly, but stops a healthy arm far too often

**We wrote the supervisor program and ran it against moteus drive code. On the three-joint arm it does not pass.** In our simulated working day it wrongly took torque away 48 times in 1,000 hours. That is 24.0 per 500 hours, and we are 90% confident the true rate lies between 18.6 and 30.5. The [fault tree](FAULTTREE.md) says watching stops helping above 0.6 to 2.0 per 500 hours with a reset lead on a 24-joint robot, and 0.2 to 0.7 with a supply-cut card. We are roughly 10 to 40 times over the easier limit.

**Corrected 2026-12-22 after review. Our earlier 4.5 per 500 hours is withdrawn.** That count let the arm carry on as if nothing had happened after a stop. An independent reviewer found this and got 16.0 (11.6 to 21.6) with their own correction. Our own count comes out higher. We have not traced the whole difference.

**The main cause is a pause that does not stay a pause.** 44 of the 48 began as a harmless stop with the motor still holding. While the joint was coming to rest the watcher took its last movement for a runaway and reset the drive.

**A small rule change helps but is not enough.** Giving the joint time to come to rest brings the arm to 4.5 (2.3 to 7.9) per 500 hours. By chance this is the same figure as the one we withdraw. It is a new count, with a new rule. The reviewer's version of such a rule gave 9.4 (5.1 to 16.0), so treat ours as the hopeful end.

**On legs, one of the watcher's rules needs a correction. Do not widen its limit.** *Added on 2026-12-22.* The watcher compares the angle sensors before and after the gears. Its limit is 0.020 rad on heavy joints and 0.018 on arms. A loaded gear twists by more than that, so in a deep crouch it stopped 24 of 24 healthy simulated robots, and they fell ([whole robot](ROBOTPACK.md)).

- **Keep the tight limits and take off the expected twist first.** Twist is the drive's reported torque divided by that gear's measured stiffness. On 12 healthy robots the largest reading then fell from 0.051 to 0.013 rad on heavy joints.
- **A wide limit hides a wrong gear.** At 0.08 rad, knees with 13:1 gears that the computer took for 14:1 were not noticed, and the robot fell while standing.
- **Check the ratio at set-up.** Lift the leg off the ground, fold each knee by 1 rad and divide motor turns by joint turns. Match the two sensors' counts at joint angle zero, not at the pose where the robot wakes up.

This twist rule is only in our test program so far, not in the watcher itself.

**A better design exists on paper.** The [guard study](GUARD.md) puts checks inside the drive. Its two best arrangements took no torque from 1,400 fresh simulated arms. Those arms had older motors. On the ones we now recommend, one of its checks stops healthy arms and needs [a new limit](FALSESTOP.md). That does not prove they meet the mark.

**Noticing is fast enough for a runaway, and too slow for a frozen angle sensor.** A drive stuck at full voltage was noticed within 4 ms. A frozen sensor on a moving heavy joint took up to 16 ms, against the 9.8 ms in [NEEDS](NEEDS.md).

**Brake time decides how far a falling joint travels.** It matters more than the drive does.

**There is a stop order that survives a dead supervisor. None survives a dead brake.**

Written 2026-12-22 07:34 UTC. Everything here is our simulation. Rows marked moteus run the maker's own control code. Nothing was measured, and pushes, friction, lost messages, brakes and masses are estimates.

## Terms

- **Supervisor, or watcher:** a small separate computer with its own angle sensor on each joint. It listens to the drives' messages and can stop the limb.
- **Drop:** a false stop that takes torque away, so only the brake holds the joint.
- **Pause:** a false stop where the brakes close but the drive keeps holding. Harmless only if it stays a pause. See below.
- **Reset lead:** a wire to the drive's reset pin. Pulling it turns the motor off.
- **Rail:** the supply voltage at the drives.
- **Range:** we are 90% confident the true rate lies inside it.

## False stops

The limits were chosen on other simulated machines. Each hour below is a different, fresh machine. Six drives share the bus at 250 questions a second, as [FLEET](../FLEET.md) allows. After a stop the simulation closes the brakes, slows the plan, waits until everything is still and starts again. One incident counts once.

| | Hours | Drops | Drops per 500 h (range) | Pauses per 500 h |
|---|---:|---:|---:|---:|
| Three-joint arm | 1,000 | 48 | 24.0 (18.6 to 30.5) | 459 |
| The same, calmer rule | 1,000 | 9 | 4.5 (2.3 to 7.9) | 475 |
| The same as first row, 500 questions a second, four drives per bus | 300 | 11 | 18.3 (10.3 to 30.3) | 475 |
| One heavy joint | 1,000 | 2 | 1.0 (0.2 to 3.1) | 50 |
| The same, calmer rule | 1,000 | 1 | 0.5 (0.0 to 2.4) | 50 |

**The heavy joint is not shown to pass.** Our first report said 0 in 1,000 hours, with the same wrong count. The reviewer found 1 in 994 hours. The pushes here are the arm's, 60 N at most. Forces from a foot hitting the ground are not included.

**How a pause becomes a drop.** The brakes need 20 ms to grip. In a fast lift the plan stops quicker than the joint can. The speed rule sees a joint that is too fast for its command and resets the drive. In the fast lifts we tried, that came 12 to 16 ms after the pause began. A second rule expects every joint to stand still 40 ms after the stop. The arm often still moves then.

| Healthy pause at a random moment of a random move | Arm | Heavy joint |
|---|---:|---:|
| Maker's code, first rules | 26 of 200 became a drop | 2 of 60 |
| Maker's code, calmer rule | 0 of 200 | 0 of 60 |
| Simple model used for the hours, first rules | 8% | 4% |
| Simple model, calmer rule | 0% | 0% |

In the arm the maker's code lost the motor more often than the simple model did, so the hours above may flatter the first rules.

**The calmer rule** does not let the speed rule strengthen a pause for 40 ms, and gives joints 100 ms to come to rest. All other rules can still reset at once. We ran six kinds of real fault with it on the maker's code, alone and starting 5 or 20 ms after a healthy pause, 540 runs with both rules together. No hand went more than 1 mm further past its plan than with the first rules. We did not test a pause that slowly turns into a fault.

**Hard pushes are one cause among several.** 21 of the 48 drops came during a push or within half a second of one. We withdraw "hard pushes are the main cause".

What changes the drops, with the first rules, 60 hours per row for the arm and 40 for the heavy joint:

| Change | Arm, drops | Arm, per 500 h (range) | Heavy joint, drops |
|---|---:|---:|---:|
| As assumed | 2 | 16.7 (3.0 to 52.5) | 0 |
| No pushes | 1 | 8.3 (0.4 to 39.5) | 1 |
| Pushes five times as often | 4 | 33.3 (11.4 to 76.3) | 0 |
| Pushes twice as hard | 20 | 166.7 (110.5 to 242.2) | 0 |
| 1 in 100 messages lost, not 1 in 10,000 | 9 | 75.0 (39.1 to 130.9) | 2 |
| Bus blocked for 20 ms at a time, not 4 ms | 15 | 125.0 (77.1 to 192.5) | 8 |
| Friction three times higher when cold | 35 | 291.7 (215.6 to 386.7) | 0 |
| Angle noise 10 times | 1 | 8.3 (0.4 to 39.5) | 0 |

The ranges are wide. Only large differences mean something. Stiff cold friction, harder pushes, lost messages and long bus blocks all hurt the arm. Long bus blocks also hurt the heavy joint. We did not repeat this table with the calmer rule.

**The lost-message row holds.** *Corrected on 2026-12-22:* the model kept one "time since the last order" for all three joints. So an order that reached one joint also reset the clock of a joint that lost its order. The program is repaired, and [another study](FALSESTOP.md) recounted on 200 arm-hours with each version. With 1 message in 100 lost, 36 false stops became 37, or 90 and 92.5 in 500 hours. With the calmer rule 23 became 24. At our normal 1 in 10,000 it is 8 and 8. One heavy joint had 2 and 2 in 100 hours. So the mistake hardly moved the numbers. The stored results behind this table were not rerun.

**A few machines may cause many stops.** The ranges treat every stop as independent. In the first row above, 48 drops came from 44 of 1,000 machines, so there is little bunching there. The guard study met a stronger case: 10 stops from 3 of 320 machines.

**The drive's own error limit is worse than the watcher.** Here we let moteus switch itself off at 0.12 motor turns of error in the shoulder and elbow, tighter than the 0.16 in [PROTECTION](../PROTECTION.md). The healthy arm passed our limits 266 times per 500 hours. Without the drive's limits, a slipped sensor on the heavy joint was noticed 4 ms later and cost about 15 mm more hand travel. So make that limit wide on joints that get pushed, and let the watcher pause first. **Do not switch it off:** in [GUARDPACK](GUARDPACK.md) nothing else stopped 5 faulted runs within half a second. [PACKAGE](PACKAGE.md) gives values for our working parts: 0.5 turns on the heavy motor and 0.2 on the arm's, wider for walking. *Corrected on 2026-12-23.*

**Do not ask a joint for more than it has.** A fast lift with 1 kg needs more than the elbow's 30 A. On 6 of 6 machines the drive switched itself off mid-lift. Our hours assume a planner that never does this.

## Time to notice, and extra travel

Extra travel is hand movement beyond a healthy stop at the same moment. Worst of all runs, lifting, lowering and holding, with a 20 ms brake. The heavy joint's hand is 0.4 m out.

| Fault | Heavy joint, moteus | | Heavy joint, Revision E | | Arm, moteus | |
|---|---:|---:|---:|---:|---:|---:|
| | notice | extra | notice | extra | notice | extra |
| Stuck at full voltage | 3 ms | 36 mm | 15 ms* | 61 mm | 4 ms | 49 mm |
| Angle sensor slips | 5 ms | 9 mm | 5 ms | 12 mm | 5 ms | 3 mm |
| Angle sensor freezes while moving | 16 ms | 41 mm | 15 ms | 41 mm | 23 ms | 23 mm |
| Processor freezes | 15 ms | 9 mm | 15 ms* | 58 mm | 15 ms | 10 mm |
| Bus cable cut | 16 ms | 46 mm | 16 ms | 28 mm | 16 ms | 3 mm |
| Host stops | 252 ms | 134 mm | 252 ms | 29 mm | 252 ms | 65 mm |

**Do not compare the two drives on the last two rows, or on the slipped sensor.** *Corrected on 2026-12-22.* moteus ran with its gentle factory braking (`servo.default_accel_limit` 50), and our Revision E program forgot to short the motor's windings. With both repaired, the two stop within 20 mm of each other in every heavy-joint fault ([guard](GUARD.md)).

*Revision E turns its own motor off in 0.2 ms. The supervisor only learns of it from silence, 12 to 15 ms later, and closes the brakes then. The load falls freely in between.

**A fault wire from the drive to the brakes fixes this.** We tested one on fresh machines, for the faults that Revision E's own watch circuit sees. Worst extra travel:

| Drive | Heavy: processor freezes | stuck | stuck, reversed | Arm: processor freezes | stuck | stuck, reversed |
|---|---:|---:|---:|---:|---:|---:|
| moteus | 9 mm | 18 mm | 33 mm | 10 mm | 36 mm | 32 mm |
| Revision E | 75 mm | 68 mm | 78 mm | 18 mm | 15 mm | 16 mm |
| Revision E with a fault wire | 4 mm | 2 mm | 6 mm | 0 mm | 3 mm | 5 mm |

**Without a fault wire Revision E is worse on the heavy joint. With one it is clearly better on these three faults than a moteus as sold.** A [later study](FAULTWIRE.md) gives moteus such a wire through its firmware. On the arm it is better either way when the drive is stuck. This is a small test: 4 heavy joints and 1 arm. The faults that this circuit cannot see, such as a slipped sensor, do not change.

Units: 4 heavy and 2 arms with moteus, 2 heavy with Revision E. The Revision E columns run this project's code. We also ran Revision E, without the wire, on one arm. There its worst extra travel was 23 mm, against 49 mm for moteus, because a stuck drive did less before its own cut.

**Three faults get past it:**

1. **A lowering joint whose drive loses its supply wire.** The falling load powers the drive, which carries on. It took up to 191 ms to notice on the heavy joint, and 10 of 42 arm runs were never noticed. The voltage at that drive reached 70 V, above the 54 V limit of the x1 and n1. The supervisor sees only the shared rail. It should also check the voltage each drive reports.
2. **A sensor that freezes while the joint is still.** Nothing disagrees until the joint moves.
3. **One dead current reading.** Mostly unnoticed. The joints finished their moves.

At 500 questions a second, a frozen processor was noticed in 10 ms instead of 15, and a frozen sensor in 12 ms instead of 16. That is still over 9.8 ms. The bus allows it for four drives, not six.

## Brake time

Heavy joint caught while lowering. Two machines with moteus, one with Revision E.

| Brake closes in | Healthy stop, travel | Healthy stop, past the plan | Worst extra, moteus | Worst extra, Revision E, no fault wire | **Worst total past the plan, moteus** |
|---:|---:|---:|---:|---:|---:|
| 10 ms | 17 deg | 12 mm | 36 mm | 58 mm | **47 mm** |
| 20 ms | 24 deg | 31 mm | 36 mm | 63 mm | **67 mm** |
| 28 ms | 30 deg | 63 mm | 37 mm | 66 mm | **97 mm** |
| 40 ms | 39 deg | 119 mm | 39 mm | 69 mm | **153 mm** |
| 60 ms | 55 deg | 218 mm | 43 mm | 71 mm | **250 mm** |

**Read the last column for clearance.** "Extra" leaves out the distance that the brake itself needs, so it hides most of what a slow brake costs. "Past the plan" is how far the hand goes beyond where the move would have ended.

NEEDS allows 50 mm extra with this load. moteus stays under that at every brake time. Revision E without a fault wire does not at any. We did not rerun this table with the wire. Rotor inertia from 0.00031 to 0.00059 kg m2 changed travel by less than 2.5 degrees.

**Even a perfect drive cannot fix a slow brake.** Going from 10 to 60 ms adds 38 degrees to a healthy stop.

## A stop order that works when the supervisor dies

1. The supervisor toggles one wire every millisecond. If it stops, a timer closes the brakes. They close by spring, so losing power closes them too.
2. A second timer resets every drive once the brakes grip. *Corrected on 2026-12-23:* ours acted 27 to 47 ms later, a spread that comes from the loose parts we assumed. That is too early for a brake that needs up to 32 ms. The [stop board](STOPBOARD.md) now uses 45 ms, 34 to 56 with part spread.
3. A third timer cuts the supply. **It must start from the reset line itself, not run beside the second timer.** Started together, 29% of boards would cut less than 1 ms after the reset, or before it. That is the worst moment. Chained, the gap is never under 3.7 ms.
4. Put **a diode across the supply switch, pointing back to the battery, and at least 1 mF next to the drives.** Then, while the battery is connected, no order we tried took the supply above about 50 V. That is under the limit of the x1, n1 and c1. **It is above the 44 V limit of the r4.11, so do not use an r4.11 on a 42 V battery.**

Highest rail in ngspice from a 42 V battery, supply cut 5 ms before to 20 ms after the reset:

| Parts added | Drive stuck at full voltage | Neighbour braking with 250 W |
|---|---:|---:|
| None | 179 V (both together) | 198 V (cut 5 ms early) |
| 1 mF | 59 V | 64 V |
| Diode | 111 V | 43 V |
| **Diode and 1 mF** | **50 V** | **43 V** |

The makers' limits, as quoted in [RESETSTOP](RESETSTOP.md) and [ARCHITECTURE](../ARCHITECTURE.md), are 54 V for x1 and n1, 51 V for c1 and 44 V for r4.11. So c1 has 1 V to spare. The r4.11 would see 50 V from this battery, which is too much, and 40 V from a 33.6 V one.

**With one thing broken**, heavy joint, 36 to 42 runs each:

| Broken | Furthest past the plan | Joint stopped? |
|---|---:|---|
| Nothing | 64 mm | yes |
| Reset lead | 92 mm | yes, by the brake and the supply cut |
| Supervisor dies 5 ms before the fault | 35 mm, on 2 machines with one brake | yes |
| **Brake** | **1.2 m** | **no, the load swings down** |

**How far a dead supervisor lets the joint go depends on the brake.** On 3 fresh heavy joints, lowering, 540 runs, all stopped:

| Brake closes in | Furthest past the plan, ours | Reviewer's own runs |
|---:|---:|---:|
| 20 ms | 29 mm | 48 mm |
| 40 ms | 96 mm | 131 mm |
| 60 ms | 191 mm | 220 mm |

Plan with the larger figures. The two sets used different machines and moments. A reset timer stretched to suit a slower brake did not change our distances by more than 3 mm. Still fit the timer to the brake, so that a healthy drive holds the load until the brake grips.

**A joint that must not fall needs a support or a second brake.** No timing replaces it.

**A drive that fails short needs a fuse.** We calculate about 930 A from the battery until the supply is cut. Reset cannot stop it. We have not chosen a fuse, or checked that a supply switch can break that current.

## What this changes

- **Do not arm the watcher on the arm yet.** Run it with its outputs disconnected and count, as the fault tree advises. Measure real pushes, lost messages and stopping times first.
- **Use the calmer rule.** It costs nothing in our fault runs and removes most of the drops that began as a pause. More work on the rules is needed before the arm can pass.
- **On false stops this is no argument for custom hardware.** Revision E would use the same watcher, with the same false stops.
- **On a drive's own failure it is one, a small one.** A drive that turns itself off in 0.2 ms and tells the brakes by wire falls less than moteus does. A bought drive with a fault output wired the same way might do as well. We have not tested that here. A [later study](FAULTWIRE.md) does, in simulation.

**Where the 0.6 comes from.** It is one figure of several in the fault tree, for false stops per branch in 500 hours at which the watcher does as much harm as good:

| Watcher acts by | One joint | 24 joints, as found | 24 joints, cheap steps done |
|---|---:|---:|---:|
| Reset lead | 1.14 to 1.87 | 2.04 | **0.632** |
| Supply-cut card | 1.15 to 1.88 | 0.744 | **0.221** |

## Mistakes we found and kept as tests

- **We counted what happens at a stop and not after it.** The arm carried on for 25 ms on its plan, so a pause never turned into a drop, and one incident could count several times. Of our first 9 drops the reviewer found 7 to be such repeats. The old results are kept as `old_count_*.json`.
- **We called a pause a nuisance.** The maker's code shows it can cost the motor.
- We blamed pushes from the wrong count ("48 of 51"). Withdrawn.
- We compared Revision E without the fault wire that it needs, and called its fast cut a weakness.
- Our first count ran random events ten times faster to save time. That halved the pauses, because load changes and motion were not sped up. All counts now run at normal speed.
- An early 200-hour check showed no drops at all. It was luck.
- A joint more than half a turn from zero at power-on was stopped at once.
- With 500 questions a second, the silence rule never fired, and 3 of 12 cut cables went unseen. Fixed and rerun.
- One bad sensor reading could start a chain of rejected good ones.

## Reproduce

From the repository root:

```
independent/commercial/studies/watcher/run.sh        # everything; or one of: limits real reve long repair short
independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_watcher
```

The program is [watcher.c](../../../independent/commercial/studies/watcher/watcher.c), 2.4 kB when compiled for a Cortex-M4. Results are in [results/](../../../independent/commercial/studies/watcher/results), condensed in `summary.json`.

## What this does not show

- **Real false stops.** The hours use a simple drive model, not the maker's code. Without pushes, and within the joints' torque, its readings mostly exceeded the maker's code. The exceptions were speeds, up to 9% low. We compared the two for planted pauses, above, but never during pushes.
- **An elbow end stop.** Our elbow can be pushed past straight. A real one would hit a stop.
- **Faults that begin as a pause and then get worse.** We only planted a pause and a sudden fault.
- **Loads from legs.** No ground contact is in the heavy joint's hours.
- **Whether pushes should stop the arm.** A push that flings the elbow may deserve a stop. We counted them all as false.
- **Six joints or a whole robot.** We ran one joint and three.
- **A real stop board.** The timers, diode and capacitors are values in a simulation. No part is chosen, and the diode's current rating is not checked.
- **A disconnected battery.** Then the diode does nothing. A braking neighbour reached 48 V with 1 mF when the reset came first, and 68 V when it came 5 ms late. The clamp in [REGEN](REGEN.md) is still needed.
- **Other gear ratios,** or how travel changes with notice time alone.
