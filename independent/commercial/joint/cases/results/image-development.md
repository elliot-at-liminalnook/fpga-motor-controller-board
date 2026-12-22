# Every fault on one joint: 422 of 624 fault runs ended in a stop

109 were not stopped, 36 went unnoticed while the hand left its path by 2 mm or more, 49 had no visible effect, in 8 the motor model gave up too early to say. 8 could not be tested on this drive and 0 were spoiled because the healthy run was stopped.

Drive `image`: the maker's control source with our repaired additions executed on this computer, the same files as the chip image; 200 us guard, reset lead, motor, bridge and gear: our model. Everything around it is **OUR SIMULATION**. Stream development, 8 machines, one random moment each over the whole work, the same for every fault. Made 2026-12-22 20:00 with joint/ files `a8f4cfaedb88 and then changed while it ran`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report 

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. Both in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|
| **motor angle** | | | | | | | | | | |
| motor angle sensor frozen | 6 | 0 | 0 | 1 | 1 | drive error check 5, watcher 2 | 108 / 408 | 5.5 / 40 | 41 / 59 | still, start and stop |
| motor angle sensor slipped | 7 | 1 | 0 | 0 | 0 | drive error check 7, watcher 1 | 0.8 / 274 | 8.7 / 25 | 16 / 65 | still, lower |
| motor angle sensor wrong by one magnet pair | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.4 / 0.5 | 8.5 / 15 | 13 / 27 | fast, lower onto a table |
| motor angle sensor noisy | 0 | 0 | 0 | 8 | 0 | nobody | - | 5.5 / 13 | - | - |
| **current** | | | | | | | | | | |
| one current sensor dead | 2 | 0 | 6 | 0 | 0 | drive error check 2 | 344 / 431 | 1.1 / 4.4 | 35 / 64 | still, start and stop |
| one current sensor stuck | 4 | 0 | 3 | 1 | 0 | drive error check 4 | 299 / 395 | 2.8 / 13 | 30 / 403 | still, lower |
| current sensors read too little | 0 | 0 | 8 | 0 | 0 | nobody | - | 0.0 / 5.3 | - | - |
| one current sensor drifts | 1 | 0 | 6 | 1 | 0 | drive error check 1 | 409 / 409 | 4.3 / 9.0 | 29 / 29 | still, start and stop |
| **voltage** | | | | | | | | | | |
| weak wrong voltage | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.4 / 0.6 | 8.3 / 15 | 13 / 26 | fast, lower onto a table |
| strong wrong voltage | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.2 / 0.3 | 8.1 / 14 | 13 / 27 | fast, lower onto a table |
| wrong share of the voltage asked for | 6 | 1 | 0 | 1 | 0 | drive error check 7 | 1.3 / 69 | 8.3 / 15 | 13 / 30 | fast, lower onto a table |
| wrong voltage that the program believes | **not tested** | | | | | | | | | |
| **program** | | | | | | | | | | |
| drive program frozen | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 8.2 / 15 | 13 / 27 | fast, lower onto a table |
| program frozen at full voltage | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 6.4 / 17 | 14 / 29 | fast, lower onto a table |
| drive clock stopped | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 6.9 / 15 | 13 / 24 | fast, lower onto a table |
| drive crashes in motion | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.7 / 3.4 | 8.8 / 15 | 14 / 27 | fast, lower onto a table |
| drive dead at start | 7 | 1 | 0 | 0 | 0 | fault itself 8 | 0.0 / 0.0 | 0.0 / 13 | 0.0 / 5.3 | still, lower onto a table |
| drive main loop stuck | 7 | 1 | 0 | 0 | 0 | watcher 8 | 10 / 11 | 2.2 / 8.7 | 6.2 / 23 | fast, lower onto a table |
| current limit lost and wild orders | 6 | 0 | 0 | 0 | 2 | watcher 5, drive error check 3 | 21 / 25 | 59 / 82 | 67 / 82 | still, fast up |
| **messages** | | | | | | | | | | |
| robot computer silent | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 20 / 20 | 9.6 / 22 | 13 / 38 | fast, lower onto a table |
| orders lost | 0 | 0 | 1 | 7 | 0 | nobody | - | 4.8 / 13 | - | - |
| orders late | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 20 / 20 | 9.6 / 22 | 13 / 38 | fast, lower onto a table |
| one order repeated for ever | 0 | 0 | 5 | 3 | 0 | nobody | - | 0.1 / 13 | - | - |
| wrong orders, heard by all | 7 | 1 | 0 | 0 | 0 | drive error check 5, watcher 3 | 1.8 / 3.7 | 6.0 / 32 | 16 / 38 | slow, creep down |
| drive is one motor turn off | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 1.6 / 2.2 | 8.4 / 15 | 13 / 28 | fast, lower onto a table |
| drive answers nothing | 7 | 1 | 0 | 0 | 0 | watcher 8 | 10 / 11 | 0.0 / 5.2 | 0.0 / 6.6 | fast, lower onto a table |
| drive repeats its last answer | 7 | 1 | 0 | 0 | 0 | watcher 8 | 10 / 11 | 0.0 / 5.2 | 0.0 / 6.6 | fast, lower onto a table |
| **supply** | | | | | | | | | | |
| drive supply wire cut | 6 | 1 | 1 | 0 | 0 | health timer 5, watcher 2 | 103 / 312 | 15 / 30 | 16 / 45 | fast, lower onto a table |
| battery lost | 7 | 1 | 0 | 0 | 0 | watcher 8 | 41 / 97 | 0.1 / 15 | 0.2 / 20 | fast, lower onto a table |
| battery sags | 6 | 1 | 0 | 1 | 0 | watcher 6, branch board 1 | 0.3 / 0.5 | 0.0 / 15 | 0.1 / 9.6 | still, person pushes down |
| branch pulled down by a neighbour | 6 | 0 | 0 | 0 | 2 | branch board 6 | 0.2 / 0.3 | 2.6 / 14 | 13 / 16 | still, start and stop |
| battery refuses while neighbours brake | 1 | 0 | 0 | 7 | 0 | watcher 1 | 140 / 140 | 2.1 / 13 | 96 / 96 | still, lower |
| clamp dead while neighbours brake | 0 | 0 | 0 | 8 | 0 | nobody | - | 4.8 / 13 | - | - |
| clamp stuck on | 7 | 1 | 0 | 0 | 0 | watcher 8 | 0.2 / 0.5 | 7.3 / 15 | 13 / 24 | fast, lower onto a table |
| **machine** | | | | | | | | | | |
| winding hot | 0 | 0 | 0 | 8 | 0 | nobody | - | 4.9 / 13 | - | - |
| gear slips | 0 | 8 | 0 | 0 | 0 | watcher 8 | 56 / 129 | 594 / 1389 | 701 / 1389 | still, hold |
| coupling broken | 0 | 8 | 0 | 0 | 0 | watcher 8 | 19 / 101 | 1378 / 1492 | 1417 / 1641 | still, lower |
| **stop parts** | | | | | | | | | | |
| brake does not grip | 0 | 7 | 0 | 0 | 1 | watcher 8 | 145 / 190 | 191 / 628 | 238 / 627 | still, fast up |
| brake weak | 7 | 1 | 0 | 0 | 0 | nobody | - | 0.1 / 20 | 0.1 / 14 | still, person pushes down |
| health wire broken | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 0.0 / 5.2 | 0.0 / 11 | fast, lower onto a table |
| health wire stuck healthy | 7 | 1 | 0 | 0 | 0 | watcher 8 | 96 / 97 | 0.0 / 5.2 | 0.0 / 0.0 | still, hold |
| stop wire broken | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.2 / 0.3 | 8.3 / 15 | 10 / 16 | still, start and stop |
| stop wire stuck at run | 7 | 1 | 0 | 0 | 0 | watcher 8 | 96 / 97 | 0.0 / 5.2 | 0.0 / 0.0 | still, start and stop |
| reset lead broken | 7 | 1 | 0 | 0 | 0 | nobody | - | 0.0 / 5.2 | 0.0 / 0.0 | still, hold |
| watcher dead | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.2 / 0.3 | 8.2 / 15 | 9.9 / 16 | still, start and stop |
| watcher program frozen | 7 | 1 | 0 | 0 | 0 | alive timer 8 | 2.8 / 3.4 | 0.0 / 5.2 | 0.0 / 9.9 | fast, lower onto a table |
| watcher decides nothing | 3 | 5 | 0 | 0 | 0 | watcher 3 | 203 / 212 | 3.5 / 13 | 10 / 399 | still, lower |
| watcher limits far too large | 7 | 1 | 0 | 0 | 0 | nobody | - | 0.0 / 5.2 | 0.0 / 0.0 | still, hold |
| stop board loses power | 7 | 1 | 0 | 0 | 0 | alive timer 8 | 0.0 / 0.0 | 8.2 / 15 | 9.9 / 16 | still, start and stop |
| branch switch stuck closed | 7 | 1 | 0 | 0 | 0 | nobody | - | 0.0 / 5.2 | 0.0 / 0.0 | still, hold |
| stop board stuck at run | 0 | 8 | 0 | 0 | 0 | nobody | - | 4.8 / 13 | 11 / 399 | still, lower |
| output stage ignores off | 7 | 1 | 0 | 0 | 0 | nobody | - | 0.0 / 5.2 | 0.0 / 0.0 | still, hold |
| **joint sensors** | | | | | | | | | | |
| joint angle sensor frozen | 7 | 1 | 0 | 0 | 0 | watcher 1 | 19 / 19 | 0.0 / 20 | 0.0 / 16 | fast, lower onto a table |
| joint angle sensor dead | 7 | 1 | 0 | 0 | 0 | watcher 8 | 3.1 / 3.4 | 0.0 / 5.2 | 0.0 / 9.9 | fast, lower onto a table |
| joint angle sensor slipped | 7 | 1 | 0 | 0 | 0 | watcher 8 | 3.5 / 3.7 | 8.4 / 15 | 10 / 16 | still, start and stop |
| joint angle sensor noisy | 7 | 1 | 0 | 0 | 0 | watcher 8 | 4.8 / 12 | 3.2 / 16 | 9.2 / 15 | still, start and stop |
| joint force sensor frozen | 7 | 1 | 0 | 0 | 0 | nobody | - | 0.0 / 5.2 | 0.0 / 0.0 | still, hold |
| joint force sensor dead | 7 | 1 | 0 | 0 | 0 | nobody | - | 0.0 / 5.2 | 0.0 / 0.0 | still, hold |
| **pairs** | | | | | | | | | | |
| frozen, health wire stuck healthy | 7 | 1 | 0 | 0 | 0 | drive watchdog 8 | 0.4 / 0.5 | 16 / 27 | 20 / 43 | fast, lower onto a table |
| frozen, own watchdog dead | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 5.4 / 12 | 11 / 23 | fast, lower onto a table |
| frozen, output stage ignores off | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 5.4 / 12 | 11 / 23 | fast, lower onto a table |
| frozen, watcher dead | 7 | 1 | 0 | 0 | 0 | health timer 4, drive watchdog 4 | 0.1 / 0.2 | 8.2 / 15 | 13 / 26 | fast, lower onto a table |
| strong wrong voltage, watcher decides nothing | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.2 / 0.3 | 7.8 / 14 | 13 / 26 | fast, lower onto a table |
| weak wrong voltage, watcher limits far too large | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.7 / 4.2 | 7.9 / 15 | 13 / 28 | fast, lower onto a table |
| frozen, stop board stuck at run | 0 | 8 | 0 | 0 | 0 | drive watchdog 8 | 0.4 / 0.5 | 1128 / 1295 | 1214 / 1380 | still, lower |
| frozen, brake does not grip | 0 | 7 | 0 | 0 | 1 | health timer 8 | 0.2 / 0.2 | 205 / 713 | 209 / 712 | still, fast up |
| frozen, joint angle sensor frozen | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 8.2 / 15 | 13 / 27 | fast, lower onto a table |
| frozen, own watchdog dead, reset lead broken | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 0.0 / 5.2 | 0.1 / 7.8 | slow, creep down |
| strong wrong voltage, output stage ignores off | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.2 / 0.4 | 7.7 / 15 | 13 / 27 | fast, lower onto a table |
| strong wrong voltage, reset lead broken | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.2 / 0.3 | 8.1 / 14 | 13 / 26 | fast, lower onto a table |
| program frozen at full voltage, own watchdog dead, reset lead broken | 7 | 1 | 0 | 0 | 0 | health timer 8 | 0.2 / 0.2 | 3.2 / 19 | 13 / 20 | fast, lower onto a table |
| strong wrong voltage, joint angle sensor frozen | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.2 / 0.2 | 7.7 / 15 | 13 / 26 | fast, lower onto a table |
| weak wrong voltage, watcher dead | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.2 / 0.3 | 8.2 / 15 | 13 / 26 | fast, lower onto a table |
| weak wrong voltage, joint angle sensor frozen | 7 | 1 | 0 | 0 | 0 | drive error check 8 | 0.5 / 1.0 | 7.6 / 15 | 13 / 25 | fast, lower onto a table |
| motor angle frozen, one current sensor dead | 6 | 0 | 0 | 1 | 1 | drive error check 5, watcher 2 | 112 / 408 | 9.4 / 42 | 35 / 54 | still, lower |
| motor angle slipped, joint angle sensor frozen | 6 | 1 | 1 | 0 | 0 | drive error check 5, watcher 2 | 1.4 / 110 | 11 / 23 | 17 / 75 | still, start and stop |
| gear slips, joint angle sensor frozen | 2 | 2 | 4 | 0 | 0 | watcher 4 | 192 / 403 | 779 / 1208 | 666 / 1434 | still, lower |
| drive supply wire cut, brake weak | 6 | 1 | 1 | 0 | 0 | health timer 5, watcher 2 | 103 / 312 | 19 / 41 | 25 / 57 | fast, lower onto a table |
| neighbours brake, battery refuses, clamp dead | 5 | 1 | 0 | 2 | 0 | watcher 5, drive error check 1 | 3.2 / 5.4 | 0.0 / 5.6 | 0.2 / 12 | still, lower |

With 8 machines, even a fault that was handled 8 times out of 8 may still go wrong on 31 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 165 | 219 |
| drive watchdog (the drive's own watchdog) | 20 | 79 |
| health timer (timer chip on the health wire) | 102 | 293 |
| watcher (program of the stop board) | 143 | 400 |
| alive timer (timer chip that watches the board's own program) | 16 | 40 |
| branch board (supply switch) | 7 | 346 |
| fault itself (the fault took the power or the program away) | 8 | 38 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 470 | 8 | 306 | 96 | 25 | 36 | 1492 | 9.9 / 1641 |
| slow | 77 | 1 | 56 | 6 | 7 | 8 | 1349 | 14 / 1358 |
| fast | 77 | 1 | 60 | 7 | 4 | 5 | 1073 | 25 / 1089 |

## Healthy work: 14 of 14 machines were stopped for nothing

196 runs, 0.061 simulated hours, 15 runs stopped. Exact limits by machine, each 95 %: between 81 and 100 % of machines are stopped at least once in 15 s of this work, which is 380 to no upper limit stops an hour. **So few hours cannot show a low rate.** Worst distance from the plan 41 mm. 0 runs did not do their work, though nobody stopped them.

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

- brake does not grip: diode commutation did not settle (after 164 ms, hand 41 mm away: a lower limit)
- brake does not grip: diode commutation did not settle (after 231 ms, hand 215 mm away: a lower limit)
- brake does not grip: diode commutation did not settle (after 251 ms, hand 216 mm away: a lower limit)
- brake does not grip: diode commutation did not settle (after 255 ms, hand 261 mm away: a lower limit)
- brake does not grip: diode commutation did not settle (after 279 ms, hand 282 mm away: a lower limit)
- brake does not grip: diode commutation did not settle (after 285 ms, hand 336 mm away: a lower limit)
- brake does not grip: diode commutation did not settle (after 289 ms, hand 219 mm away: a lower limit)
- branch pulled down by a neighbour: diode commutation did not settle
- current limit lost and wild orders: diode commutation did not settle (after 33 ms, hand 24 mm away: a lower limit)
- current limit lost and wild orders: diode commutation did not settle (after 47 ms, hand 81 mm away: a lower limit)
- frozen, brake does not grip: diode commutation did not settle (after 124 ms, hand 157 mm away: a lower limit)
- frozen, brake does not grip: diode commutation did not settle (after 143 ms, hand 178 mm away: a lower limit)
- frozen, brake does not grip: diode commutation did not settle (after 149 ms, hand 205 mm away: a lower limit)
- frozen, brake does not grip: diode commutation did not settle (after 154 ms, hand 217 mm away: a lower limit)
- frozen, brake does not grip: diode commutation did not settle (after 177 ms, hand 307 mm away: a lower limit)
- frozen, brake does not grip: diode commutation did not settle (after 231 ms, hand 256 mm away: a lower limit)
- frozen, brake does not grip: diode commutation did not settle (after 97 ms, hand 78 mm away: a lower limit)
- motor angle frozen, one current sensor dead: diode commutation did not settle (after 422 ms, hand 11 mm away: a lower limit)
- motor angle sensor frozen: diode commutation did not settle (after 422 ms, hand 11 mm away: a lower limit)
- wrong voltage that the program believes: 'level 1 cannot do volts_believed with this library'

## What this does not show

- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.
- Faults that are not on the list, and other moments: one moment a machine.
- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.
- Two faults that strike at different times. Pairs strike together.

