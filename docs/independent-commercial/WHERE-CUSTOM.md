# Where custom hardware helps, and by how much

**No single limit below needs a complete new controller.** The strongest reasons for custom hardware are quieter current sensing for gentle fingers, a stop input that is designed in, and a drive that stops itself on a strong wrong output. Each has a smaller fix.

Everything is simulation or estimate unless a source says otherwise. Distances are the worst simulated hand travel. Revision E's fault results use its early control loop (commit `b4a9646`), without the separate fault monitor its team added later.

## The physical limits

| Limit | Size of the effect | Smallest hardware that removes it |
|---|---|---|
| **Current noise** | Above about 6 to 8 mA of slow noise per phase, gentle force suffers, if Revision E has 3 mA. One-gram steps suffer from about 6 mA | A revised c1 with its sense resistors in the motor leads. It passed 46 of 48 simulated fingers in one noise test and 40 of 48 in another. **Do not just swap the resistors:** a shorted lead then overloads the driver chip ([copy](topics/FORK.md), [short](topics/SHORT.md)) |
| **A processor that has failed** | moteus has no connector made for stopping it. Its reset pin should empty the gates in about 15 µs, untested | A lead to each drive's debug connector, a watcher and a brake ([reset stop](topics/RESETSTOP.md)) |
| **A drive that freezes** | Compared with a healthy emergency stop, the hand moves up to 9 mm further on moteus with our watchdog and fault wire, 8 mm on Revision E. If the clock stops too, 27 mm on moteus. 8:1 gears, 20 ms brake | Firmware and one wire. Never load the watchdog alone on a loaded joint ([fault wire](topics/FAULTWIRE.md)) |
| **A strong wrong voltage** | Past the plan at full voltage, 15:1 gears: 52 mm on moteus as sold, 19 mm with our check, 17 mm on Revision E. At half voltage: 45, 39 and 17 mm | A firmware current check. It stopped 1 of 400 healthy x1 machines with heavy motors below top speed. It is no good for small motors near top speed, with field weakening or with a jumping supply ([current check](topics/CURRENTCHECK.md)) |
| **A weak wrong voltage** | Past the plan at 30%, 15:1 gears: 77 to 78 mm on moteus and on Revision E's early loop. With 8:1 gears, 128 and 134 mm. **Revision E's newest loop with its monitor** noticed 960 of 960 on a falling joint and stayed within 4 mm of a healthy stop | A firmware rule did the same on moteus, in simulation only. It is slower at its worst: the joint turned up to 86 mm further along its path, against 8 mm on Revision E ([weak wrong voltage](topics/WEAKOUT.md)) |
| **A dead current sensor** | Revision E's second sensors stopped 18 of 18 simulated runs at once. A firmware rule cannot see it, and 7 of 18 moteus runs were never stopped. One reviewer's runs, not yet a stored test | Second sensors, on any board or in an outside watcher |
| **A hard short inside a drive** | Reset cannot stop it on any design | A fuse and a branch cut-off. Our cut-off switch is unproven: in simulation its pins move faster than its driver chip allows ([check](topics/LATEST.md)) |
| **Noticing faults** | With extra sensors, Revision E's monitor noticed half of 160 faults within 0.063 ms, and the slowest in 18 ms. Our outside watcher takes 9 to 65 ms | Depends on how far your joint may move. Nobody has set that yet ([what changed](topics/REVENEW.md)) |
| **Shaking a light finger hard on a very stiff wall** | The only task a 60 kHz loop decided | Two bought drives with raised settings also pass ([fast loop](topics/FASTLOOP.md)) |
| **A tiny ironless motor near 10,000 rpm** | Needs very fast switching | A bought 200 kHz drive, on paper ([ripple](topics/RIPPLE.md)) |
| **Supply of parts** | The processor on every moteus board we checked has a 52-week lead time. A board you build from the open files needs the same one | Spare drives, bought early ([supply](topics/SUPPLY.md)) |

## Bought drive plus boards, or one new drive?

**One drive with the stop built in sounds simpler. By our estimates it is not.** It still needs the second angle sensor, the watcher and the brakes. A stop input saves about 40% of the watching board and none of the supply-cutting board. That does not count a fault monitor that needs less outside help. Designing the drive takes 610 hours for a changed copy, or 1,110 for a full design, for one clean try. Revision E's full card would take about 4,000 with failed boards and a beginner's pace ([stages](OPEN-HARDWARE.md), [schedule](topics/SCHEDULE.md)).

## When is a revised finger board worth it?

**Only if a real c1 is noisy, and gentle fingertips are worth a lot to you.** Counting your design time as a cost, that means roughly $100,000 or more. If the design work is free to you, a reviewer's rerun put it at roughly $25,000. The first board to try is the open c1 with better sensing and protection. It is a finger drive, not a universal controller.

## Assumptions we tested by removing them

| Assumption | What happens without it |
|---|---|
| Programmable logic (FPGA) | 0 of 48 of the project's own lift results changed. It helps only a friction-free finger at sub-gram force ([smooth finger](topics/SMOOTHFINGER.md)) |
| Custom power electronics | Nothing lost for motors needing 100 A or less: small bought drives reached every gear ratio a perfect drive did ([gearing](topics/GEARING.md)) |
| Extraordinary current resolution | On a geared heavy joint, 20 mA is 0.013 N·m, against 1.24 N·m of friction. On a gentle fingertip, *noise* matters, not step size |
| Very fast switching | At most 3 W of heat in the ordinary robot motors we checked ([ripple](topics/RIPPLE.md)) |
| A dedicated processor per limb | One ordinary processor has enough computing for a finger's four motors ([hand](topics/MULTIAXIS.md)) |
| A custom network | A $39 adapter per six-joint limb at 250 commands a second adds under 1% to the force error geared joints already have, if each drive holds its own stiffness ([fleet](FLEET.md)) |
| Expensive sensors | A $7–15 load cell, about $40–77 per joint with its bracket and electronics, cut torque error 10 to 17 times on finger and arm joints, if its mount hardly sticks ([torque sensing](topics/TORQUECELL.md)) |

## What this does not show

- Any real drive, motor or board. The [measurement plan](MEASURE.md) says what to test first.
- Either fix for a weak wrong voltage on a hot motor or a real chip. In a reviewer's runs, both stopped some healthy hot machines.
- How often a program would put out a wrong voltage at all. Nobody knows, and it decides how much several rows matter.
