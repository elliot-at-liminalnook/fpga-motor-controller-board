# A compiled test runner handles 48 joints in 10 µs per cycle, and a standing robot shows failures one joint cannot

**The program is no longer the bottleneck.** The C++ runner needs 5 µs of processor time per control cycle for 24 joints. The Python one needs 1.3 to 2.1 ms of its 2 ms, depending on what else the computer does. It gives the same result as the Python version, bit for bit, in all 70 comparisons. Twenty-one of those test the safety code.

**The robot-scale tests found a fault in our own demonstration.** If just one *wrist* drive loses its connector, the program stops every drive, and the standing robot has fallen 0.31 s later. On one joint that hangs straight down, stopping everything is the safe answer. A joint that holds a load up drops it unless a brake holds.

Everything here is **our simulation**, except runs marked "maker's code", which also execute the drive maker's control source. No hardware exists. Written 2026-12-22 09:14 UTC.

**Corrected after an outside review on 2026-12-22.** The reviewer broke 14 pieces of safety code and the old 49 comparisons noticed none of them. We added the missing comparisons. The compiled runner needed two small repairs to its error texts, and no number changed. Three claims about voltage, falling time and custom hardware were too wide, and are narrowed below.

## Speed

One cycle: read the answers, work out the next targets, write the messages. The budget is 2,000 µs (500 cycles a second). Processor time, 5,804 cycles each, on a shared Ryzen 7 7800X3D with a load of about 7 jobs.

| Joints | Middle | 99th percentile | Worst | Python, middle | Simulation speed | Python |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.9 µs | 1.5 µs | 4 µs | 141 µs | 75.4× real time | 5.5× |
| 3 | 1.2 µs | 2.4 µs | 79 µs | 248 µs | 30.7× | 3.6× |
| 24 | 5.2 µs | 8.6 µs | 454 µs | 1,254 µs | 4.4× | 0.8× |
| 48 | 10.3 µs | 14.3 µs | 250 µs | not timed | 2.1× | 0.4× |

- **No compiled cycle went over budget.** An earlier run at load 38 took twice as long, and a few of its cycles went over by the wall clock. A real robot needs a computer that reserves time for this program.
- **Python is at the edge at 24 joints.** Today 1% of its cycles went over. At load 38 it was 98%, and an [earlier measurement](../../../independent/commercial/openstack/README.md) gave 14–58%.
- **You can still write tests in Python.** A Python script on the compiled robot runs 24 joints at 1.4× real time.

The drive model and the body model were already C++, and are compiled from the same files. The gain comes from removing Python between them and from a stronger compiler setting. Never add `-ffast-math`: one trial with it gave a knee angle of 0.03 rad instead of 0.79, without any error.

## Same results as Python

Python still reads the scenario files, starts the parts and scores the result, with the existing code. Only the loop is compiled.

| Compared | Result |
|---|---|
| Runs: every existing scenario, 48 joints, delays, lost messages, robots with unequal joints, and 21 safety cases | 70 of 70 equal |
| Messages, byte by byte and in order | 512,526 identical |
| Recorded numbers (tolerance 1 part in 10⁹) | 11.7 million, largest difference 0 |
| Ending, reason, check results | identical |

**The safety cases** are targets past an end stop, too fast, infinite or not a number; negative stiffness; speed and torque limits; a reversed joint; a drive that reports overtemperature, voltage, encoder or unknown trouble, times out, switches itself off, never switches on, or answers under a wrong address.

**Would a missing piece be noticed?** We broke 18 pieces of the compiled safety code, one at a time ([`mutants.py`](../../../independent/commercial/openstack/fast/mutants.py)). The safety cases noticed all 18. Two of the reviewer's changes are not in that list:

- *The limit on late cycles.* Simulated time is never late, so neither runner can reach this code. It is **untested**, and must be tested before the compiled runner drives real hardware.
- *A second address check in the drive's half.* The engine checks the address too, so removing this copy changes nothing.

A planted error, commands acting 50 µs late, is caught. If you edit one of the five scripts that have a compiled copy, the runner notices and uses your Python file instead.

## Robot test 1: one drive drops off the bus while the robot stands

The 24-joint robot stands on its feet. At 0.6 s one drive neither hears nor answers. The program notices after 0.1 s.

| Lost drive | Program does | Lost drive does by itself | Result |
|---|---|---|---|
| Wrist | stops all drives (today's demonstration) | damps | **fallen after 0.31 s** |
| Left knee | stops all drives | damps | fallen after 0.38 s |
| Wrist | carries on without it | damps | stands |
| Left knee | carries on, but its position guard stops all drives 1.16 s after the loss | damps (factory setting) | **knee sinks, fallen after 1.35 s** |
| Left knee | carries on, position guard switched off | damps | knee sinks, fallen after 1.51 s |
| Left knee | carries on without it | holds its angle | stands |
| Whole bus: left hip and knee, 4 joints | carries on without them | hold their angles | stands |

"Fallen" means the trunk sank 0.1 m or leaned 20°. Six robots with unequal joints gave the same outcome in each of five cases tried. With the maker's code in the left knee, both "carries on" knee rows came out the same.

**`carry_on.py` can still stop everything.** It does so when any joint is 0.1 rad from its target. When it did, the trunk had sunk only 9 mm, so the program finished a fall that the knee had begun. A standing robot needs its own rule here. We have not written one.

**Two changes are needed together.** The program must not stop everything: [`carry_on.py`](../../../independent/commercial/openstack/fast/scripts/carry_on.py). And each leg drive needs `servo.timeout_mode = 10`, "decelerate to 0 velocity and hold position" ([maker's manual](../../../independent/commercial/vendor/moteus/docs/reference/configuration.md), line 361).

**Holding has a price.** The manual says only the current limit then restrains the drive, and a drive that is off the bus cannot be told to stop. It needs a stop that does not use the bus: close the brake first, then pull the [reset line](RESETSTOP.md). **Reset makes the drive let go, so without a working brake the load falls.** *Corrected on 2026-12-23:* we had named the reset line alone.

*By hand:* a knee carries half of 159 N on a 35 mm lever, 2.8 N·m (simulated 2.6). Less friction, against 6.4 N·m·s/rad of damping, it sinks at 0.12 rad/s (simulated 0.13). A stopped robot cannot fall 0.1 m before 0.24 s (simulated 0.31).

## Robot test 2: six arm joints brake at once on one supply

Until now every simulated drive had its own perfect battery. Here all 24 share one 33.6 V supply, 0.05 Ω and 1 mF, plus 0.47 mF at each drive. These joints use the project's heavy motor H, because the demonstration's small motor returns almost nothing. The supply refuses returned current, like many bench supplies or a battery whose protection blocks charging.

The last column asks about the check that the [guard study](GUARD.md) adds inside each drive. It shorts the motor windings when the drive's supply is 8 V above the battery, here 41.6 V.

| Case | Highest supply voltage | Healthy drives that check would trip |
|---|---:|---:|
| Old environment, all six brake (highest voltage at any drive) | 33.8 V | – |
| One heavy knee alone on a bench, same kind of supply | 53.7 V | – |
| One elbow of the robot brakes | 35.2 V | 0 |
| **All six brake, factory settings** | **53.3 V** | **24 of 24** |
| All six, 4 mF on the supply instead of 1 mF | 51.4 V | 24 |
| All six, 20 mF | 43.4 V | 24 |
| All six, `servo.max_voltage` 54 V, the c1's factory setting | 51.5 V | 24 |
| All six, 1 Ω resistor switched in above 40 V | 45.4 V | 24 |
| **All six, 0.5 Ω resistor switched in above 36 V** | **39.9 V** | **0** |
| All six, each drive's `servo.max_voltage` set to 40 V | 37.5 V | 0 |
| All six, battery that takes current back | 34.1 V | 0 |

- **53.3 V is mostly a setting.** The simulated drives are n1 boards. Their factory setting makes them turn braking energy into motor heat from 53 V. With a small capacitor the supply climbs until that starts. With 20 mF it does not get there.
- **Two factory settings lie above the maker's own limits.** The n1 ships set to 56 V with a 54 V maximum, and the c1 to 54 V with a 51 V maximum ([settings](../../../independent/commercial/vendor/moteus/fw/bldc_servo_structs.h), line 518; [limits](../../../independent/commercial/vendor/moteus/docs/reference/hardware.md), lines 17–21). Set them yourself. We simulated n1 drives, and no c1.
- **A one-joint bench does not tell you which.** Alone, a joint fills only its own small capacitor. In the robot, 24 capacitors absorb one elbow easily, but not six joints. What matters is braking energy per capacitance.
- **Starting is the larger current:** 28 A drawn, against 10 A returned.

### One voltage list for this page and the guard study

| Above the full battery | What happens | Here |
|---|---|---:|
| +2.4 V | A resistor on the common supply switches in. 0.5 Ω kept this robot below +6.5 V at every drive | 36 V |
| +7 V | Each drive starts to heat its motor (`servo.max_voltage` 3 V higher) | 40.6 V |
| +8 V | The guard's check shorts the windings | 41.6 V |

**Do not combine the 40 V drive setting with the guard's check.** It keeps a healthy robot safely below 41.6 V. But it also hides a cut supply wire: the falling load feeds the drive, the drive holds its voltage under the check, and the fault is noticed after 161 ms instead of 22 (maker's code, [`voltage.json`](../../../independent/commercial/studies/guard/results/voltage.json)). Without that check, the 40 V setting is the simplest cure **on this 33.6 V supply**. **Never use 40 V with the recommended 9-cell battery.** It is 37.8 V when full, and the drives would start heating their motors at 37 V, even standing still. There the value is 47.8 V ([Package](PACKAGE.md#why-478-v)). [Braking energy](REGEN.md) covers much harder braking, where the same kind of setting makes limbs go limp.

We ran the resistor row with factory drive settings, not with the full list at once.

*By hand:* the battery case is 33.6 V + 0.05 Ω × 10.4 A = 34.1 V. One frictionless knee stopping into 10.5 mF raises it 7.65 V by energy, 7.62 V simulated.

## What appears only at robot scale

| Failure | One hanging joint on a bench | Robot |
|---|---|---|
| Stopping everything is itself the accident | Safe: the joint coasts to rest | Falls |
| Braking joints raise the voltage at drives that are doing nothing, such as a standing leg | No other drives | All 24 see it, up to 53.3 V |
| A timed-out drive that only damps lets the load sink | Not seen. A *loaded* single joint would show it | Falls |
| The Python program runs late | No | 1% to 98% of cycles at 24 joints, by computer load |
| A stiff gear on a 15 g finger link breaks the simulator's 50 µs step | No fingers | The run stops with an error. We softened the 20 finger gears |

## Adding a second drive or another physics engine

Everything is in one C header, [`fast.h`](../../../independent/commercial/openstack/fast/fast.h). [`example/second.c`](../../../independent/commercial/openstack/fast/example/second.c) implements all three parts in 40 lines for a made-up drive and a made-up engine, and the tests run it. Functions return 0 for "done". SI units.

**A drive needs two halves.**

| `fast_codec`: what our program says to it | |
|---|---|
| `command(tag, target, out)` | Write one message. Target: position, speed, torque, stiffness and damping shares, torque limit, time-out. At the motor shaft |
| `stop(tag, out)`, `ask(tag, out)` | Transistors off; or no command, only "answer me" |
| `read(in, state)` | Decode an answer: position, speed, torque, current, voltage, temperature, fault, running or not. Nonzero if damaged |
| `tags` | How many marks tell answers apart. 1 if the drive has none |

| `fast_drive`: the simulated drive, motor and gear | |
|---|---|
| `advance(t_end, q, qd, tau)` | Move to `t_end` with the joint held at `q`, `qd`. Return the **mean** gear torque |
| `push(in)`, `pop(now, out)` | Receive a message; hand over one answer that is due |
| `fault(kind, on, value)` | Return nonzero for a fault it cannot imitate. Never ignore one |
| `truth(out)` | 11 hidden values for the recording |
| `power(out)`, `set_power(rail, cap)` | Its share of a common supply. Leave empty if it has none |

**A physics engine needs one part, `fast_body`:** live pointers `q` and `qd` in URDF joint order, `step(h, tau)`, `push(link, force, point)`, `felt(force)` for contact, `base(position and rotation)`, and `inverse(q, qd, qdd, tau)`, which gives the torque for a wanted motion.

To run it, pass the filled structures: `fast.execute(scenario, robot, drive={"left_knee": d}, codec={"left_knee": c}, body=b)`. The scenario files, scripts and scoring stay as they are. A new drive also needs its entry in `interface/load.py`, which today lists only moteus boards.

**MuJoCo is the natural second engine, and needs the owner's approval first.** We fetched nothing. The adapter would be one C file: `step` sets the time step, applies `tau` as joint forces and advances once; `felt` adds up contact forces; `inverse` uses a second copy of the state. Three traps to test: MuJoCo's joint order, its rotation order (we put w last), and its softer contact, which will not match ours. The first test should be the knee against the pendulum formula, as in our example, within 0.1 mrad. MuJoCo's own function names and behavior are unverified here.

## Run it

From the repository root. The first run compiles for about 20 s.

```sh
L="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast"
$L.robotscale                     # both robot tests, 1-2 minutes, into robotscale.json
$L.perf                           # speed table, about a minute, into perf.json
for p in small robot big switch mixed cable units safety; do $L.equal $p; done; $L.equal     # against Python, into equal.json
$L.mutants                        # 18 planted changes, 2 minutes, into mutants.json
```

Your own test: `fast.execute("path/to/scenario.toml")` in Python. New words in scenario files: the fault `drive_lost`, and a `[supply]` table ([example](../../../independent/commercial/openstack/fast/scenarios/brake.toml)). The Python runner refuses files that use them.

## What this does not show

- **Nothing about real hardware.** Equality with Python proves the copy, not the model. The two share the drive and body sources, so an error there is invisible to this comparison.
- **Nothing about bought against custom drives.** Every robot test uses the short drive model, apart from the left knee in two rows. No custom drive was run.
- **The limit on late cycles is untested**, as explained above.
- **No cable time.** Handing 48 messages to a real adapter, and waiting for it, is not in the cycle times. There is no hardware link for the compiled runner yet.
- **Standing is not balancing.** Stiff joints hold a still pose. Losing a knee in mid step was not tested.
- **The shared supply works only with the short drive model**, not with the maker's code. How the drives turn voltage into heat is our reading of the maker's source. No transistor, diode or suppressor is modelled, and only one pattern of braking was run, on one nominal robot.
- **A small known error in returned energy.** *Added on 2026-12-22.* The short drive model charges the supply for volts that dead time takes away ([STEPPING](STEPPING.md)), so it understates what braking sends back. These runs used n1 boards with 118 ns of dead time. By hand the error is about 0.15 W per ampere, or 5 W for a joint at 30 A. That is too little to change the table. We did not run it again. On the x1, with 875 ns, the same error is about eight times larger.
- **How the robot lands.** The trunk has no shell in this model, so only the time to fall counts.
- **Robot masses, gears, supply resistance and capacitance are estimates.** The 48-joint robot exists to load the program. Its fingers are not realistic.
- **Torque-only commands, live USB links and the compiled-firmware level** still need the Python runner.
- **Found on the way:** our first shared supply counted part of the charge twice, which gave 53.8 V instead of 53.3 V. The charge-balance test caught it.
