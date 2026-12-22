# A second open drive: VESC beside moteus

09:42 UTC 2026-12-22. Simulation only; no hardware exists. Code: [openstack/second](../../../independent/commercial/openstack/second/README.md). All numbers: [report.md](../../../independent/commercial/openstack/second/report.md).

## Finding

**The environment is no longer tied to one maker. VESC's own position loop does more than we first said, but it still does not replace moteus in a leg.** The same scripts, test files and scoring now run on both.

- With its settings chosen for the joint, VESC followed a motion, was stopped after a slipped sensor, and let the program notice half a lost bus, on the knee and on the leg.
- **It still fails two things a leg needs.** It cannot change stiffness while running. And when the bus is lost in mid swing, its brake did not hold back the leg: 0 of 4 simulated legs passed, against 4 of 4 with moteus.
- Working out the stiffness on the computer instead, over the bus, shook at full stiffness. It was quiet only at about an eighth of it, and then it failed almost every test.
- With **our own stiffness law added inside VESC**, it passed every test with nearly the same numbers as moteus. The maker does not deliver that, and it has never run on a board.

So the gap is in what the firmware offers, not in its motor control. This is one maker's code against another's in one simulated joint design.

## What a review corrected

An independent reviewer found four places where the first version blamed VESC for our own choices. All four were right.

| First version said | Correct |
|---|---|
| VESC hides half a lost bus | Our program's mistake. VESC also answers questions, and only an answer proves that it hears. The program now asks and marks its questions, and notices after 0.10 s, like moteus |
| VESC lets the knee fall after a lost bus | We had left its brake at 0, the factory value. At 10 A, 4 of 4 single knees passed. The leg still fails |
| Our law needs its own speed estimate, because VESC's makes the joint shake | VESC's own estimate works once it is set faster. By hand it lags 67 ms behind a changing speed as the factory sets it, and 0.7 ms at our setting |
| VESC's motion error is 9 to 10 mrad | That is at the stiffness the joint file asks for. With twice that stiffness it is 5.3 to 7.9 mrad |

Each has a test that fails if the old behaviour returns.

## Words used

- **Drive:** the board that runs one motor. **Bus:** the wires that carry messages between the computer and the drives.
- **Stiffness:** how much torque the joint gives for each radian away from its target. **Damping:** the same for speed. The **stiffness law** adds the two.
- **Time-out:** a drive ends its own effort when commands stop, here after 0.1 s.
- **mrad:** a thousandth of a radian, 0.06 degrees.

## The same tests on both

*Our simulation, vendor code executed. One nominal simulated joint design. Torque is at the gear output, force is at the foot.*

| Test, one knee | moteus | VESC, own position loop, 10 A brake | VESC with our law inside |
|---|---|---|---|
| Normal motion, error RMS (10 mrad allowed) | pass, 5.3 mrad | pass, 9.3 mrad | pass, 5.3 mrad |
| Contact, soft while running | pass, 9.2 N | **cannot**: no stiffness in a command | pass, 9.1 N |
| Slipped sensor, stopped after | pass, 28 ms | pass, 26 ms | pass, 26 ms |
| Lost bus in mid swing | pass, ends at 0.81 rad, slow | pass, ends at 0.55 rad, slow | pass, ends at 0.81 rad, slow |
| Half lost bus: drives hear nothing but still talk | pass, noticed after 0.10 s | pass, noticed after 0.10 s | pass, noticed after 0.10 s |

**The three-joint leg gave the same results but one.** After a lost bus with VESC's own loop, the knee of the nominal leg fell at 1.8 rad/s. Our limit is 1.

Four other simulated units each, not used for choosing settings:

| Passed | moteus | VESC, own loop, 10 A brake | VESC with our law inside |
|---|---:|---:|---:|
| Motion | 4 of 4, worst 5.6 mrad | 4 of 4, worst 9.6 mrad | 4 of 4, worst 5.6 mrad |
| Lost bus, one knee | 4 of 4 | 4 of 4 | 4 of 4 |
| Lost bus, leg | 4 of 4 | **0 of 4** | 4 of 4 |

- **VESC's motion pass is narrow.** On one of the three units used for tuning the error was 10.1 mrad, just over the limit.
- **More stiffness helps the motion but not the safety.** With twice the stiffness and an added integral term, the worst of the four was 7.9 mrad. But the lost bus then passed on only 2 of 4 knees and 2 of 4 legs. It is also a stiffer joint than the file asks for. At four times the stiffness the error fell further and the gears shook almost twice as much as with moteus.
- Set soft before the run, VESC passed contact on the knee (5.8 N) but not on the leg (0.7 N).

## Why VESC's brake does not hold the leg

VESC can apply a braking current after a time-out. We tried 0 to 20 A on three development units.

- **10 or 12 A stopped the single knee every time.** Less was too weak. At 15 A or more it could push the joint further than it had gone: a constant current is a torque, not a stop. In our conformance check the brake still gave 1.9 N·m on a joint that was standing still.
- **On the leg no setting passed on all three**, not even with a different current for each joint.
- **The cause is in the firmware.** It first ties the motor wires together, and regulates the current only once that current reaches the set value ([mcpwm_foc.c:3336-3355](../../../independent/commercial/vendor/bldc/motor/mcpwm_foc.c)). A slowly falling knee makes too little. By hand, at 1.6 rad/s the most is about 5 A, so 10 A is never reached. In the run it was under 1 A.
- **The brake can miss on a single knee too.** When the drive went deaf while the knee stood still, two of four knees fell at 2.6 rad/s. The half-lost-bus test still says "pass", because it asks only whether the program noticed.

## Other differences

| Difference | What it caused |
|---|---|
| VESC's position message carries an angle and nothing else ([comm_can.c:1617-1650](../../../independent/commercial/vendor/bldc/comm/comm_can.c)). No speed, no extra torque, no torque limit, no stiffness | More lag. With full damping the error was 26 to 28 mrad. By hand: damping / stiffness = 12.5 ms, times 1.9 rad/s, is 24 mrad. We reached 9.3 by setting damping to a quarter, which moteus did not need |
| It broadcasts readings by itself, while moteus answers questions | **A stream of readings does not prove that a drive hears you.** The program must ask, and wait for the answer |
| The bus carries every step of a stiffness law run on the computer | At least 2 ms late. By hand, full damping needs an answer within 1.1 ms |

## What VESC cannot do as delivered

Read in the vendor source, firmware 8.00 test 1, a development build:

1. Take stiffness, damping, target speed, extra torque or a torque limit with a position command.
2. Say in its regular messages that it is off, faulted or timed out. It must be asked separately ([commands.c:384-483](../../../independent/commercial/vendor/bldc/comm/commands.c)).
3. Say which command an answer belongs to. A question can carry a mark, which comes back (`commands.c:384-392`).
4. Stay off after a time-out. The next command starts it again.
5. Send readings at all until set up. Broadcasts are off, the bus runs at 500 kbit/s and the time-out is 1 s (`appconf_default.h:27-76`).

Its script language (LispBM) can set currents, read the angle and send messages. A stiffness law might run there without new firmware. We did not try it, and do not know if it is fast enough.

**Bus room (calculated):** about 3 joints on one 1 Mbit/s bus at 500 cycles a second, or 5 with our message layout.

Neither drive reported the slipped sensor; our program stopped the joint. VESC has an optional slip check. In an [earlier simulation](../../../independent/commercial/adapters/vesc/README.md) it took 0.5 s and worked only at high speed.

## The smallest drive-neutral interface

Everything is in SI units **at the gear output**.

| | Must contain |
|---|---|
| Command | Target angle, target speed, extra torque, share of full stiffness, share of full damping, torque limit, time-out |
| Reply | Angle, speed, torque, motor current, supply voltage, temperature, state, fault, and which command it answers |
| Stiffness | The joint file states full stiffness in N·m/rad and damping in N·m·s/rad. A command sends a share. The driver converts to the drive's own units |
| State | Off, holding, timed out, fault |
| Fault | One of our common names plus the maker's own code. All 34 VESC codes have one |
| Card | What the drive **cannot** do, stated beforehand: stiffness per command, speed and torque beside the angle, torque limit, what it does at a time-out, whether it says so, whether it stays off, marked answers, slip detection |

A driver must refuse what its drive cannot do, or count what it dropped. It must never quietly do something else.

## What a third drive or your own board must implement

1. Run the stiffness law **on the drive**. In our runs 2,000 times a second was as calm as moteus, and 1,000 shook at least twice as much. It also needs a fast speed estimate. VESC's own shook at the factory setting and was as calm as ours at a bandwidth (how fast it reacts) of 3000 rad/s or more.
2. Obey the torque limit sent with the command.
3. End its own effort at the time-out, say so, and stay off until told to start again. Resist motion rather than go limp if the joint carries weight.
4. Answer each command, with its mark.
5. Name every fault.

[own_board.py](../../../independent/commercial/openstack/second/own_board.py) is a worked example on a short motor model, with an open 8-byte message layout.

**The check you can run** has 15 points and takes a few seconds in simulation:

```
independent/commercial/bin/light python3 -B -m independent.commercial.openstack.second.conform own_board
```

| Drive | Meets | Says it cannot | Breaks its word |
|---|---:|---:|---:|
| moteus | 14 | 1 | 0 |
| VESC, own position loop, 10 A brake | 7 | 7 | 1 |
| VESC, stiffness from the computer | 6 | 5 | 4 |
| VESC, our law inside | 14 | 1 | 0 |
| Example own board | 14 | 1 | 0 |

The second row breaks its word because the brake keeps pushing a joint that already stands still. With the factory time-out it meets that point, and lets the joint fall. For the third row, one of the four could not be judged because the joint was shaking. The one thing nobody meets is noticing a slipped sensor. We planted five mistakes in the example board (wrong sign, wrong unit, ignored limit, ignored time-out, wrong mark) and the check found all five. It trusts the torque a drive reports, so it cannot catch a drive that reports torque wrongly in a consistent way. That needs a load cell.

## What to do with this

- Keep moteus as the first drive. Write robot scripts against this interface, so that a new drive needs only a new driver.
- Treat VESC as a fallback **that needs our law first**. Its firmware offers loadable programs with the calls we used ([vesc_c_if.h](../../../independent/commercial/vendor/bldc/lispBM/c_libs/vesc_c_if.h)), so a new firmware image may not be needed. That is untried.
- We did not check whether VESC boards or their processor can be bought. **This does not yet solve the 52-week lead time.**

**Licence.** Our code compiled with VESC firmware, including the added law, is in `second/vesc/` under GPL-3.0-or-later. The rest is MIT and talks to it as a separate program. That separation is our reading, not legal advice.

## What this does not show

- **Any real board.** Motor, gears, bodies and bus are ours. Both drives use the same simulated motor, sensor and power stage, so nothing here compares the makers' hardware.
- **That VESC with our law equals moteus.** We gave both the same law and gains, so similar numbers were expected. Processor load on a real VESC is unknown.
- **A real bus.** Messages arrived at once. Delay, loss and three VESCs sharing one wire were not simulated. This flatters the law run on the computer most.
- **The best either maker can do.** We chose VESC's settings on three development units with small grids, and moteus kept the settings it already had. The rule for "quiet", and the cap of twice the stiffness, were written after seeing those grids.
- **Whether a faster speed estimate stays calm with a real sensor.** Making it react faster lets more sensor noise through. Our simulated sensor is cleaner than a real one may be.
- **Every test rule fixed beforehand.** We wrote the two lost-bus tests here, and corrected how one should end after its first run.
- **Many units.** One nominal unit, plus four selection units. The confirmation units stay unused.
- **Walking, heat, noise, other faults, or a released VESC firmware version.**
