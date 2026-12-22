# The same tests on two makers' drive code

Made by `second/report.py`, 2026-12-22 09:42 UTC. **Simulation only.** Vendor code runs in every drive; motor, gears, bodies and bus are ours.

## One knee, nominal unit

| Drive | Motion: result, error (10 mrad allowed), shaking of gear torque | Contact: result, steady push, peak | Slip: result, noticed after, went to | Lost bus: result, torque just before the time-out, went to, ended at | Half lost bus: result, how the program ended |
|---|---|---|---|---|---|
| moteus | pass, 5.3 mrad, 0.36 N·m | pass, 9.2 N, 32 N | pass, 28 ms, 0.72 rad | pass, 1.8 N·m, 0.93 rad, 0.81 rad | pass, stale |
| VESC, own position loop, 10 A brake at the time-out | pass, 9.3 mrad, 0.28 N·m | fail, – N, – N | pass, 26 ms, 0.72 rad | pass, 6.9 N·m, 0.68 rad, 0.55 rad | pass, stale |
| VESC, own loop, time-out as the factory sets it | –, – mrad, – N·m | –, – N, – N | –, – ms, – rad | fail, 6.9 N·m, 0.68 rad, -0.03 rad | pass, stale |
| VESC, own loop, gains above the joint file's | pass, 7.7 mrad, 0.44 N·m | fail, – N, – N | pass, 26 ms, 0.69 rad | pass, 6.5 N·m, 0.68 rad, 0.55 rad | pass, stale |
| VESC, own loop, set soft beforehand | –, – mrad, – N·m | pass, 5.8 N, 30 N | –, – ms, – rad | –, – N·m, – rad, – rad | –, – |
| VESC, torque from the computer, full stiffness | fail: shakes, 10.2 N·m, finished | not scored: already shaking | not scored | not scored | not scored |
| VESC, torque from the computer, softened until quiet | fail, 15.4 mrad, 0.60 N·m | fail, 1.2 N, 21 N | fail, 94 ms, 0.48 rad | fail, 0.7 N·m, 0.74 rad, -0.01 rad | pass, stale |
| VESC, our law added inside | pass, 5.3 mrad, 0.35 N·m | pass, 9.1 N, 32 N | pass, 26 ms, 0.70 rad | pass, 1.8 N·m, 0.93 rad, 0.81 rad | pass, stale |
| VESC, our law on its own speed estimate, made faster | pass, 5.4 mrad, 0.34 N·m | pass, 9.2 N, 32 N | pass, 26 ms, 0.70 rad | pass, 1.8 N·m, 0.93 rad, 0.81 rad | pass, stale |

## Leg, three joints, nominal unit

| Drive | Motion: result, error (10 mrad allowed), shaking of gear torque | Contact: result, steady push, peak | Slip: result, noticed after, went to | Lost bus: result, torque just before the time-out, went to, ended at | Half lost bus: result, how the program ended |
|---|---|---|---|---|---|
| moteus | pass, 5.7 mrad, 0.15 N·m | pass, 3.0 N, 38 N | pass, 18 ms, 0.61 rad | pass, 1.0 N·m, 0.91 rad, 0.85 rad | pass, stale |
| VESC, own position loop, 10 A brake at the time-out | pass, 7.3 mrad, 0.23 N·m | fail, – N, – N | pass, 14 ms, 0.59 rad | fail, 2.6 N·m, 0.64 rad, 0.22 rad | pass, stale |
| VESC, own loop, time-out as the factory sets it | –, – mrad, – N·m | –, – N, – N | –, – ms, – rad | fail, 2.6 N·m, 0.64 rad, 0.07 rad | pass, stale |
| VESC, own loop, gains above the joint file's | pass, 5.8 mrad, 0.28 N·m | fail, – N, – N | pass, 14 ms, 0.59 rad | pass, 4.0 N·m, 0.65 rad, 0.42 rad | pass, stale |
| VESC, own loop, set soft beforehand | –, – mrad, – N·m | fail, 0.7 N, 31 N | –, – ms, – rad | –, – N·m, – rad, – rad | –, – |
| VESC, torque from the computer, full stiffness | fail: shakes, – N·m, aborted | not scored: already shaking | not scored | not scored | not scored |
| VESC, torque from the computer, softened until quiet | fail, 12.2 mrad, 0.60 N·m | fail, 0.4 N, 23 N | fail, 72 ms, 0.45 rad | fail, 0.8 N·m, 0.77 rad, -0.03 rad | pass, stale |
| VESC, our law added inside | pass, 5.7 mrad, 0.15 N·m | pass, 3.0 N, 38 N | pass, 16 ms, 0.60 rad | pass, 1.0 N·m, 0.91 rad, 0.85 rad | pass, stale |
| VESC, our law on its own speed estimate, made faster | pass, 5.7 mrad, 0.16 N·m | pass, 3.0 N, 37 N | pass, 16 ms, 0.60 rad | pass, 1.0 N·m, 0.91 rad, 0.85 rad | pass, stale |

## Four other simulated knees (selection units 0 to 3)

Passed, and the worst value.

| Drive | Motion error, mrad | Contact, steady push | Slip, noticed after | Lost bus, speed after the time ran out (1 rad/s allowed) | Half lost bus, noticed after |
|---|---|---|---|---|---|
| moteus | 4 of 4, worst 5.6 | 4 of 4, least 8.6 N | 4 of 4, worst 28 ms | 4 of 4, worst 0.59 | 4 of 4, worst 102 ms |
| VESC, own position loop, 10 A brake at the time-out | 4 of 4, worst 9.6 | – | 4 of 4, worst 26 ms | 4 of 4, worst 0.76 | 4 of 4, worst 100 ms |
| VESC, own loop, time-out as the factory sets it | – | – | – | 0 of 4, worst 2.28 | 4 of 4, worst 100 ms |
| VESC, own loop, gains above the joint file's | 4 of 4, worst 7.9 | – | 4 of 4, worst 28 ms | 2 of 4, worst 1.90 | 4 of 4, worst 100 ms |
| VESC, own loop, set soft beforehand | – | 4 of 4, least 5.7 N | – | – | – |
| VESC, torque from the computer, softened until quiet | 0 of 4, worst 16.3 | 0 of 4, least 0.0 N | 0 of 4, worst 104 ms | 0 of 4, worst 3.13 | 4 of 4, worst 100 ms |
| VESC, our law added inside | 4 of 4, worst 5.6 | 4 of 4, least 8.4 N | 4 of 4, worst 26 ms | 4 of 4, worst 0.60 | 4 of 4, worst 102 ms |
| VESC, our law on its own speed estimate, made faster | 4 of 4, worst 5.7 | 4 of 4, least 8.5 N | 4 of 4, worst 26 ms | 4 of 4, worst 0.61 | 4 of 4, worst 102 ms |

## Lost bus on the leg, four other simulated legs (selection units 0 to 3)

| Drive | Passed | Knee speed after the time ran out, rad/s (1 allowed) |
|---|---:|---|
| moteus | 4 of 4 | 0.24, 0.17, 0.20, 0.19 |
| VESC, own position loop, 10 A brake at the time-out | 0 of 4 | 2.31, 2.12, 2.34, 1.73 |
| VESC, own loop, time-out as the factory sets it | 0 of 4 | 3.71, 3.09, 3.80, 2.26 |
| VESC, own loop, gains above the joint file's | 2 of 4 | 4.67, 4.26, 8.00, 0.60 |
| VESC, our law added inside | 4 of 4 | 0.23, 0.17, 0.19, 0.18 |
| VESC, our law on its own speed estimate, made faster | 4 of 4 | 0.23, 0.17, 0.19, 0.17 |

## A braking current after the time-out (VESC setting, off as delivered)

Lost bus in mid swing, one nominal knee, vendor position loop. The knee was at 0.63 to 0.68 rad when its time ran out.

| Braking current | Went to | At the end |
|---:|---:|---:|
| 0 A | 0.68 rad | -0.03 rad |
| 5 A | 0.68 rad | 0.50 rad |
| 10 A | 0.68 rad | 0.55 rad |
| 15 A | 0.79 rad | 0.75 rad |
| 20 A | 1.17 rad | 1.14 rad |

## Conformance

| Asked | moteus | VESC, its own position loop | VESC, torque worked out by the computer | VESC with our law added | example own board (short model) |
|---|---|---|---|---|---|
| newest answer at most 3 cycles old | meets: 2.0 ms old at most | meets: 1.0 ms old at most | meets: 1.0 ms old at most | meets: 2.0 ms old at most | meets: 2.0 ms old at most |
| angle, speed, torque, current, supply and temperature all present | meets | meets | meets | meets | meets |
| says it is off before it is switched on | meets | declared: no message says so | declared: no message says so | meets | meets |
| torque for each radian of error within 15 % of the joint file | meets: 512 of 516 N.m/rad | meets: 508 of 516 N.m/rad | BREAKS: 269 of 516 N.m/rad | meets: 514 of 516 N.m/rad | meets: 512 of 516 N.m/rad |
| half stiffness gives half, within 15 % | meets: 257 of 258 N.m/rad | declared: VESC position has no per-command stiffness | BREAKS: 171 of 258 N.m/rad | meets: 257 of 258 N.m/rad | meets: 257 of 258 N.m/rad |
| an extra 1 N.m arrives, within 0.15 | meets: 1.01 N.m | declared: 0.00 N.m | BREAKS: -0.01 N.m | meets: 1.03 N.m | meets: 1.02 N.m |
| torque stays within 10 % of a 1.5 N.m limit sent with the command | meets: 1.63 N.m with a limit of 1.5 | declared: 1.60 N.m with a limit of 1.5, set beforehand | declared: 1.67 N.m with a limit of 1.5, held by this computer | meets: 1.51 N.m with a limit of 1.5 | meets: 1.63 N.m with a limit of 1.5 |
| lags a target moving at 1 rad/s by less than half of damping / stiffness | meets: 1.4 mrad; damping / stiffness is 12.5 | meets: 1.0 mrad; damping / stiffness is 12.5 | meets: -0.4 mrad; damping / stiffness is 12.5 | meets: 1.5 mrad; damping / stiffness is 12.5 | meets: 1.5 mrad; damping / stiffness is 12.5 |
| torque ends within 0.04 s of the 0.1 s time-out | meets: 2.34 N.m before, 0.00 after | BREAKS: 2.16 N.m before, 1.94 after | BREAKS: 0.86 N.m before, 0.00 after; could not be judged, it did not hold the 2.3 N.m asked for | meets: 2.37 N.m before, 0.00 after | meets: 2.35 N.m before, 0.00 after |
| says that its time ran out | meets: after 100 ms | meets: after 114 ms | meets: after 114 ms | meets: after 102 ms | meets: after 100 ms |
| a late command does not switch it on again | meets: 0.00 N.m after a late command | declared: 2.16 N.m after a late command | declared: 3.25 N.m after a late command | meets: 0.00 N.m after a late command | meets: 0.00 N.m after a late command |
| holds again after stop and start | meets | meets | meets | meets | meets |
| every answer carries the right mark | meets: 0 wrong, 0 missing | declared: answers carry none | declared: answers carry none | meets: 0 wrong, 0 missing | meets: 0 wrong, 0 missing |
| every fault code has a neutral name | meets: 21 codes | meets: 34 codes | meets: 34 codes | meets: 34 codes | meets: 34 codes |
| notices a slipped position sensor | declared | declared | declared | declared | declared |

| On the bus | moteus | VESC, its own position loop | VESC, torque worked out by the computer | VESC with our law added | example own board (short model) |
|---|---|---|---|---|---|
| Worst-case bits a joint and cycle, and joints on 1 Mbit/s at 500 Hz | see studies/fleet | 518, 3 | 518, 3 | 352, 5 | 352, 5 |
