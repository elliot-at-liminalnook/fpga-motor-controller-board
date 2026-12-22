# Every fault on one joint: 425 of 560 fault runs ended in a stop

45 were not stopped, 34 went unnoticed while the hand left its path by 2 mm or more, 48 had no visible effect, in 8 the motor model gave up too early to say. 7 could not be tested on this drive and 81 were spoiled because the healthy run was stopped.

Drive `image`: the maker's control source with our repaired additions executed on this computer, the same files as the chip image; 200 us guard, reset lead, motor, bridge and gear: our model. Everything around it is **OUR SIMULATION**. Stream development, 8 machines, one random moment each over the whole work, the same for every fault. Made 2026-12-22 20:14 with joint/ files `8d520fdf8a88 and then changed while it ran`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report --drive image

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. Both in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Off its path, nobody acting, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| **motor angle** | | | | | | | | | | | |
| motor angle sensor frozen | 6 | 0 | 0 | 1 | 0 | drive error check 3, watcher 3 | 39 / 69 | 12 / 39 | 35 / 48 | 0.1 | slow, person lifts |
| motor angle sensor slipped | 6 | 0 | 1 | 0 | 0 | drive error check 6 | 0.5 / 0.8 | 0.0 / 26 | 14 / 21 | 24 | slow, lower onto a table |
| motor angle sensor wrong by one magnet pair | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.5 / 0.5 | 0.0 / 26 | 14 / 21 | - | slow, lower onto a table |
| motor angle sensor noisy | 0 | 0 | 0 | 7 | 0 | nobody | - | 4.7 / 12 | - | 0.9 | - |
| **current** | | | | | | | | | | | |
| one current sensor dead | 1 | 0 | 6 | 0 | 0 | watcher 1 | 39 / 39 | 1.2 / 7.4 | 2.5 / 2.5 | 10 | slow, lower onto a table |
| one current sensor stuck | 2 | 0 | 3 | 2 | 0 | drive error check 2 | 3.5 / 4.8 | 0.1 / 22 | 8.5 / 17 | 14 | slow, lower onto a table |
| one current sensor stuck near its end | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.1 / 0.2 | 0.0 / 26 | 14 / 21 | - | slow, lower onto a table |
| current sensors read too little | 0 | 0 | 7 | 0 | 0 | nobody | - | 1.0 / 5.0 | - | 11 | - |
| one current sensor drifts | 0 | 0 | 5 | 2 | 0 | nobody | - | 2.7 / 12 | - | 13 | - |
| **voltage** | | | | | | | | | | | |
| weak wrong voltage | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.5 / 25 | 0.0 / 25 | 13 / 61 | - | fast, lower |
| strong wrong voltage | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.2 / 0.3 | 0.0 / 26 | 13 / 21 | - | slow, lower onto a table |
| wrong share of the voltage asked for | 6 | 0 | 0 | 1 | 0 | drive error check 6 | 3.8 / 40 | 10 / 17 | 13 / 27 | 0.2 | fast, lower |
| wrong voltage that the program believes | **not tested** | | | | | | | | | | |
| **program** | | | | | | | | | | | |
| drive program frozen | 7 | 0 | 0 | 0 | 0 | health timer 7 | 0.2 / 0.2 | 0.0 / 26 | 14 / 21 | - | slow, lower onto a table |
| program frozen at full voltage | 7 | 0 | 0 | 0 | 0 | health timer 6, branch board 1 | 0.2 / 0.2 | 0.0 / 29 | 12 / 24 | - | slow, lower onto a table |
| drive clock stopped | 7 | 0 | 0 | 0 | 0 | health timer 7 | 0.2 / 0.2 | 0.0 / 24 | 14 / 19 | - | slow, lower onto a table |
| drive crashes in motion | 7 | 0 | 0 | 0 | 0 | health timer 6, watcher 1 | 0.7 / 9.0 | 0.0 / 27 | 14 / 26 | - | fast, lower |
| drive dead at start | 7 | 0 | 0 | 0 | 0 | fault itself 7 | 0.0 / 0.0 | 0.0 / 13 | 0.0 / 5.3 | - | still, lower onto a table |
| drive main loop stuck | 7 | 0 | 0 | 0 | 0 | watcher 7 | 9.8 / 10 | 0.0 / 14 | 8.0 / 28 | - | fast, lower |
| current limit lost and wild orders | 6 | 0 | 0 | 0 | 1 | watcher 4, drive error check 3 | 20 / 25 | 54 / 85 | 63 / 94 | - | fast, there and back |
| **messages** | | | | | | | | | | | |
| robot computer silent | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 19 / 20 | 0.0 / 17 | 14 / 47 | - | fast, lower |
| orders lost | 0 | 0 | 1 | 6 | 0 | nobody | - | 4.1 / 12 | - | 2.1 | - |
| orders late | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 19 / 20 | 0.0 / 17 | 14 / 47 | - | fast, lower |
| one order repeated for ever | 2 | 0 | 2 | 3 | 0 | watcher 2 | 39 / 46 | 0.2 / 6.3 | 13 / 18 | 33 | fast, lower |
| wrong orders, heard by all | 7 | 0 | 0 | 0 | 0 | drive error check 4, watcher 3 | 1.2 / 3.5 | 14 / 34 | 19 / 39 | - | slow, creep down |
| drive is one motor turn off | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 1.2 / 2.0 | 0.0 / 26 | 14 / 21 | - | slow, lower onto a table |
| drive answers nothing | 7 | 0 | 0 | 0 | 0 | watcher 7 | 9.8 / 10 | 0.0 / 3.4 | 0.4 / 17 | - | fast, lower |
| drive repeats its last answer | 7 | 0 | 0 | 0 | 0 | watcher 7 | 9.8 / 10 | 0.0 / 3.4 | 0.4 / 17 | - | fast, lower |
| **supply** | | | | | | | | | | | |
| drive supply wire cut | 6 | 0 | 1 | 0 | 0 | health timer 4, watcher 2 | 152 / 284 | 14 / 30 | 20 / 46 | 3.7 | slow, creep down |
| battery lost | 7 | 0 | 0 | 0 | 0 | watcher 7 | 46 / 336 | 0.1 / 7.4 | 0.2 / 328 | - | fast, lower |
| battery sags | 5 | 0 | 0 | 2 | 0 | watcher 5 | 0.5 / 1.1 | 0.2 / 5.6 | 0.0 / 2.5 | 0.0 | fast, lower |
| branch pulled down by a neighbour | 4 | 0 | 0 | 0 | 3 | branch board 4 | 0.2 / 0.3 | 6.0 / 14 | 12 / 14 | - | slow, creep down |
| short circuit on the branch | 5 | 0 | 0 | 0 | 2 | watcher 5, branch board 1 | 11 / 20 | 5.8 / 14 | 9.5 / 16 | - | slow, creep down |
| battery refuses while neighbours brake | 0 | 0 | 0 | 7 | 0 | nobody | - | 4.1 / 12 | - | 0.1 | - |
| clamp dead while neighbours brake | 0 | 0 | 0 | 7 | 0 | nobody | - | 4.1 / 12 | - | 0.0 | - |
| clamp stuck on | 6 | 0 | 0 | 0 | 1 | watcher 7 | 0.3 / 0.5 | 0.0 / 25 | 10 / 20 | - | slow, lower onto a table |
| **machine** | | | | | | | | | | | |
| winding hot | 0 | 0 | 0 | 7 | 0 | nobody | - | 4.1 / 12 | - | 0.1 | - |
| gear slips | 0 | 7 | 0 | 0 | 0 | watcher 7 | 93 / 189 | 514 / 1390 | 673 / 1390 | - | still, hold |
| coupling broken | 0 | 7 | 0 | 0 | 0 | watcher 7 | 26 / 56 | 1277 / 1492 | 1397 / 1549 | - | fast, lower |
| **stop parts** | | | | | | | | | | | |
| brake does not grip | 0 | 7 | 0 | 0 | 0 | watcher 7 | 146 / 149 | 192 / 627 | 269 / 626 | - | slow, fast down |
| brake weak | 7 | 0 | 0 | 0 | 0 | watcher 1 | 162 / 162 | 0.0 / 4.7 | 0.1 / 68 | - | fast, lower |
| health wire broken | 7 | 0 | 0 | 0 | 0 | health timer 7 | 0.2 / 0.2 | 0.0 / 5.0 | 0.0 / 4.6 | - | slow, lower onto a table |
| health wire stuck healthy | 7 | 0 | 0 | 0 | 0 | watcher 7 | 96 / 97 | 0.0 / 4.7 | 0.0 / 0.0 | - | still, hold |
| stop wire broken | 7 | 0 | 0 | 0 | 0 | health timer 6, stop wire 1 | 0.2 / 0.3 | 0.0 / 26 | 9.3 / 22 | - | slow, lower onto a table |
| stop wire stuck at run | 7 | 0 | 0 | 0 | 0 | watcher 7 | 96 / 97 | 0.0 / 4.7 | 0.0 / 0.0 | - | slow, lower onto a table |
| reset lead broken | 7 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 4.7 | 0.0 / 0.0 | - | still, hold |
| watcher dead | 7 | 0 | 0 | 0 | 0 | stop wire 7 | 0.1 / 0.2 | 0.0 / 26 | 9.2 / 21 | - | slow, lower onto a table |
| watcher program frozen | 7 | 0 | 0 | 0 | 0 | alive timer 7 | 2.8 / 3.3 | 0.0 / 3.7 | 0.0 / 2.2 | - | slow, lower onto a table |
| watcher decides nothing | 5 | 2 | 0 | 0 | 0 | watcher 5 | 176 / 353 | 3.0 / 11 | 6.7 / 239 | - | fast, lower |
| watcher limits far too large | 7 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 4.7 | 0.0 / 0.0 | - | still, hold |
| stop board loses power | 7 | 0 | 0 | 0 | 0 | alive timer 7 | 0.0 / 0.0 | 0.0 / 26 | 9.2 / 21 | - | slow, lower onto a table |
| branch switch stuck closed | 7 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 4.7 | 0.0 / 0.0 | - | still, hold |
| stop board stuck at run | 0 | 7 | 0 | 0 | 0 | nobody | - | 4.1 / 12 | 6.9 / 239 | - | fast, lower |
| output stage ignores off | 7 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 4.7 | 0.0 / 0.0 | - | still, hold |
| **joint sensors** | | | | | | | | | | | |
| joint angle sensor frozen | 7 | 0 | 0 | 0 | 0 | watcher 2 | 5.3 / 6.6 | 0.0 / 4.7 | 0.0 / 0.0 | - | still, hold |
| joint angle sensor dead | 7 | 0 | 0 | 0 | 0 | watcher 7 | 3.0 / 3.5 | 0.0 / 3.7 | 0.0 / 2.2 | - | slow, lower onto a table |
| joint angle sensor slipped | 7 | 0 | 0 | 0 | 0 | watcher 7 | 3.3 / 3.8 | 0.0 / 25 | 9.4 / 20 | - | slow, lower onto a table |
| joint angle sensor noisy | 7 | 0 | 0 | 0 | 0 | watcher 7 | 3.3 / 27 | 0.0 / 14 | 0.0 / 14 | - | still, hold |
| joint force sensor frozen | 7 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 4.7 | 0.0 / 0.0 | - | still, hold |
| joint force sensor dead | 7 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 4.7 | 0.0 / 0.0 | - | still, hold |
| **pairs** | | | | | | | | | | | |
| frozen, health wire stuck healthy | 7 | 0 | 0 | 0 | 0 | drive watchdog 7 | 0.3 / 0.5 | 0.0 / 35 | 21 / 36 | - | fast, lower |
| frozen, own watchdog dead | 7 | 0 | 0 | 0 | 0 | health timer 7 | 0.2 / 0.2 | 0.0 / 23 | 9.1 / 18 | - | slow, lower onto a table |
| frozen, output stage ignores off | 7 | 0 | 0 | 0 | 0 | health timer 7 | 0.2 / 0.2 | 0.0 / 23 | 9.1 / 18 | - | slow, lower onto a table |
| frozen, watcher dead | 7 | 0 | 0 | 0 | 0 | drive watchdog 7 | 0.1 / 0.2 | 0.0 / 26 | 14 / 21 | - | slow, lower onto a table |
| strong wrong voltage, watcher decides nothing | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.2 / 0.3 | 0.0 / 25 | 13 / 20 | - | slow, lower onto a table |
| weak wrong voltage, watcher limits far too large | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.5 / 1.5 | 0.0 / 27 | 13 / 22 | - | slow, lower onto a table |
| frozen, stop board stuck at run | 0 | 7 | 0 | 0 | 0 | drive watchdog 7 | 0.3 / 0.5 | 1099 / 1295 | 1190 / 1420 | - | fast, lower |
| frozen, brake does not grip | 0 | 6 | 0 | 0 | 1 | health timer 7 | 0.2 / 0.2 | 204 / 713 | 210 / 712 | - | slow, fast down |
| frozen, joint angle sensor frozen | 7 | 0 | 0 | 0 | 0 | health timer 7 | 0.2 / 0.2 | 0.0 / 26 | 14 / 21 | - | slow, lower onto a table |
| frozen, own watchdog dead, reset lead broken | 7 | 0 | 0 | 0 | 0 | health timer 7 | 0.2 / 0.2 | 0.0 / 8.9 | 0.1 / 7.2 | - | fast, there and back |
| strong wrong voltage, output stage ignores off | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.2 / 0.3 | 0.0 / 27 | 13 / 22 | - | slow, lower onto a table |
| strong wrong voltage, reset lead broken | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.2 / 0.3 | 0.0 / 26 | 14 / 21 | - | slow, lower onto a table |
| program frozen at full voltage, own watchdog dead, reset lead broken | 7 | 0 | 0 | 0 | 0 | health timer 6, branch board 1 | 0.2 / 0.2 | 0.0 / 21 | 11 / 19 | - | still, hold |
| strong wrong voltage, joint angle sensor frozen | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.2 / 0.3 | 0.0 / 25 | 13 / 20 | - | slow, lower onto a table |
| weak wrong voltage, watcher dead | 7 | 0 | 0 | 0 | 0 | stop wire 7 | 0.1 / 0.2 | 0.0 / 26 | 14 / 21 | - | slow, lower onto a table |
| weak wrong voltage, joint angle sensor frozen | 7 | 0 | 0 | 0 | 0 | drive error check 7 | 0.5 / 1.5 | 0.0 / 25 | 13 / 20 | - | slow, lower onto a table |
| motor angle frozen, one current sensor dead | 5 | 0 | 1 | 1 | 0 | drive error check 3, watcher 2 | 22 / 75 | 0.0 / 39 | 26 / 49 | 4.7 | slow, person lifts |
| motor angle slipped, joint angle sensor frozen | 6 | 0 | 1 | 0 | 0 | drive error check 4, watcher 2 | 1.2 / 254 | 13 / 21 | 12 / 50 | 6.3 | slow, creep down |
| gear slips, joint angle sensor frozen | 0 | 2 | 5 | 0 | 0 | watcher 2 | 5.3 / 6.6 | 746 / 1193 | 1049 / 1353 | 1193 | fast, lower |
| drive supply wire cut, brake weak | 6 | 0 | 1 | 0 | 0 | health timer 4, watcher 2 | 152 / 284 | 18 / 42 | 27 / 48 | 3.7 | slow, creep down |
| neighbours brake, battery refuses, clamp dead | 5 | 0 | 0 | 2 | 0 | watcher 4, drive error check 1 | 3.0 / 5.8 | 0.0 / 5.6 | 0.2 / 21 | 0.4 | fast, lower |

With 8 machines, even a fault that was handled 8 times out of 8 may still go wrong on 31 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 123 | 140 |
| drive watchdog (the drive's own watchdog) | 21 | 68 |
| health timer (timer chip on the health wire) | 88 | 257 |
| watcher (program of the stop board) | 137 | 361 |
| stop wire (the drive let go because its stop wire opened) | 15 | 50 |
| alive timer (timer chip that watches the board's own program) | 14 | 35 |
| branch board (supply switch) | 7 | 310 |
| fault itself (the fault took the power or the program away) | 7 | 33 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 86 | 7 | 65 | 7 | 3 | 11 | 1492 | 14 / 1492 |
| slow | 316 | 4 | 241 | 24 | 21 | 28 | 1423 | 9.8 / 1433 |
| fast | 158 | 2 | 119 | 14 | 10 | 9 | 1277 | 0.3 / 1549 |

## Healthy work: 14 of 14 machines were stopped for nothing

196 runs, 0.061 simulated hours, 15 runs stopped. Exact limits by machine, each 95 %: between 81 and 100 % of machines are stopped at least once in 15 s of this work, which is 380 to no upper limit stops an hour. **So few hours cannot show a low rate.** Worst distance from the plan 41 mm. 0 runs did not do their work, though nobody stopped them.

| Job | Machines stopped | At most, exact 95 % limit |
|---|---:|---:|
| lower | 0 of 14 | 19 % |
| raise | 0 of 14 | 19 % |
| hold | 0 of 14 | 19 % |
| hold hanging | 0 of 14 | 19 % |
| creep down | 0 of 14 | 19 % |
| fast down | 0 of 14 | 19 % |
| fast up | 0 of 14 | 19 % |
| there and back | 0 of 14 | 19 % |
| start and stop | 0 of 14 | 19 % |
| full effort | 14 of 14 | 100 % |
| person pushes down | 1 of 14 | 30 % |
| person lifts | 0 of 14 | 19 % |
| lower onto a table | 0 of 14 | 19 % |
| knock while lifting | 0 of 14 | 19 % |

- Stopped: machine 1000, full effort, cold, battery full: watcher: joint moves faster than ordered
- Stopped: machine 1001, full effort, hot: watcher: joint moves faster than ordered
- Stopped: machine 1002, full effort, battery low: watcher: joint moves faster than ordered
- Stopped: machine 1002, person pushes down, hot, battery low: watcher: joint off its path
- Stopped: machine 1003, full effort, hot, battery low: watcher: joint moves faster than ordered
- Stopped: machine 1004, full effort, neighbours brake: watcher: joint off its path
- Stopped: machine 1005, full effort, neighbours work: watcher: joint moves faster than ordered
- Stopped: machine 1006, full effort, as built: watcher: joint moves faster than ordered
- Stopped: machine 1007, full effort, cold, battery full: watcher: joint moves faster than ordered
- Stopped: machine 1008, full effort, hot: watcher: joint moves faster than ordered
- Stopped: machine 1009, full effort, battery low: watcher: joint moves faster than ordered
- Stopped: machine 1010, full effort, hot, battery low: watcher: joint moves faster than ordered
- Stopped: machine 1011, full effort, neighbours brake: watcher: joint moves faster than ordered
- Stopped: machine 1012, full effort, neighbours work: watcher: joint moves faster than ordered
- Stopped: machine 1013, full effort, as built: watcher: joint moves faster than ordered

## Not tested, spoiled or broken down

- error, 8 runs, diode commutation did not settle. The hand had gone 12 to 93 mm by then, a lower limit: current limit lost and wild orders; branch pulled down by a neighbour; short circuit on the branch; clamp stuck on; frozen, brake does not grip
- not stopped, 11 runs, diode commutation did not settle. The hand had gone 132 to 407 mm by then, a lower limit: brake does not grip; frozen, brake does not grip
- not tested, 7 runs, 'level 1 cannot do volts_believed with this library': wrong voltage that the program believes
- spoiled, 81 runs, machine 2, full effort: the undisturbed run was stopped: ['joint moves faster than ordered']: all 81 faults

## What this does not show

- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.
- Faults that are not on the list, and other moments: one moment a machine.
- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.
- Two faults that strike at different times. Pairs strike together.

