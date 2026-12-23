# Every fault on one joint: 36 of 39 fault runs ended in a stop

0 were not stopped, 0 went unnoticed while the hand left its path by 2 mm or more, 3 had no visible effect, in 0 the motor model gave up too early to say. 0 could not be tested on this drive and 0 were spoiled because the healthy run was stopped.

Drive `chip`: maker's compiled firmware with our repaired additions, executed on the maker's processor model; motor, gear, brake and reset lead: our model. Everything around it is **OUR SIMULATION**. Stream confirmation, 3 machines, one random moment each over the whole work, the same for every fault. Made 2026-12-22 22:03 with joint/ files `c458eb47eb52`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report --drive chip --stream confirmation --machines 3 --healthy 3 --out level0-confirmation

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. **Wrong motion**: the same, but where the hand was still on its plan until somebody noticed, counted from that moment: before it, the joint only did its work. All in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Wrong motion, mm | Off its path, nobody acting, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| **motor angle** | | | | | | | | | | | | |
| motor angle sensor frozen | 3 | 0 | 0 | 0 | 0 | watcher 2, drive error check 1 | 41 / 86 | 11 / 15 | 11 / 50 | 11 / 50 | - | still, creep down |
| motor angle sensor slipped | 3 | 0 | 0 | 0 | 0 | drive error check 2, watcher 1 | 0.7 / 72 | 0.0 / 39 | 13 / 39 | 13 / 39 | - | slow, start and stop |
| **current** | | | | | | | | | | | | |
| one current sensor stuck near its end | 3 | 0 | 0 | 0 | 0 | drive error check 3 | 0.3 / 0.3 | 0.0 / 0.0 | 0.0 / 13 | 0.0 / 13 | - | still, creep down |
| **voltage** | | | | | | | | | | | | |
| weak wrong voltage | 3 | 0 | 0 | 0 | 0 | drive error check 3 | 0.4 / 1.3 | 0.0 / 0.0 | 0.0 / 13 | 0.0 / 13 | - | still, creep down |
| strong wrong voltage | 3 | 0 | 0 | 0 | 0 | drive error check 3 | 0.3 / 0.3 | 0.0 / 0.0 | 0.0 / 13 | 0.0 / 13 | - | still, creep down |
| **program** | | | | | | | | | | | | |
| drive program frozen | 3 | 0 | 0 | 0 | 0 | drive watchdog 3 | 0.2 / 0.3 | 0.0 / 0.0 | 0.0 / 13 | 0.0 / 13 | - | still, creep down |
| drive main loop stuck | 3 | 0 | 0 | 0 | 0 | watcher 3 | 9.5 / 10 | 0.0 / 0.0 | 7.6 / 15 | 1.5 / 7.6 | - | still, creep down |
| current limit lost and wild orders | 3 | 0 | 0 | 0 | 0 | watcher 3 | 4.4 / 14 | 48 / 62 | 53 / 67 | 53 / 67 | - | slow, start and stop |
| **messages** | | | | | | | | | | | | |
| robot computer silent | 3 | 0 | 0 | 0 | 0 | drive watchdog 3 | 19 / 20 | 0.0 / 0.0 | 13 / 21 | 2.6 / 13 | - | still, creep down |
| **supply** | | | | | | | | | | | | |
| battery refuses while neighbours brake | 0 | 0 | 0 | 3 | 0 | nobody | - | 0.0 / 2.0 | - | - | 0.2 | - |
| **stop parts** | | | | | | | | | | | | |
| brake weak | 3 | 0 | 0 | 0 | 0 | watcher 1 | 133 / 133 | 0.0 / 0.0 | 0.2 / 7.3 | 0.2 / 7.3 | - | fast, raise |
| health wire stuck healthy | 3 | 0 | 0 | 0 | 0 | watcher 3 | 96 / 96 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | - | still, creep down |
| **during a stop** | | | | | | | | | | | | |
| drive program frozen, during a planned stop | 3 | 0 | 0 | 0 | 0 | watcher 3 | 3.5 / 3.5 | 0.0 / 2.4 | 0.1 / 4.4 | 0.1 / 4.4 | - | still, creep down |

With 3 machines, even a fault that was handled 3 times out of 3 may still go wrong on 63 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 12 | 14 |
| drive watchdog (the drive's own watchdog) | 6 | 9 |
| health timer (timer chip on the health wire) | 0 | 18 |
| watcher (program of the stop board) | 16 | 34 |
| stop wire (the drive let go because its stop wire opened) | 0 | 1 |
| alive timer (timer chip that watches the board's own program) | 0 | 0 |
| branch board (supply switch) | 0 | 34 |
| fault itself (the fault took the power or the program away) | 0 | 0 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 13 | 1 | 12 | 0 | 0 | 1 | 48 | 13 / 53 |
| slow | 13 | 1 | 12 | 0 | 0 | 1 | 62 | 0.0 / 67 |
| fast | 13 | 1 | 12 | 0 | 0 | 1 | 0.0 | 0.0 / 21 |

## Healthy work: 0 of 3 machines were stopped for nothing

14 runs, 0.004 simulated hours, 0 runs stopped. Exact limits by machine, each 95 %: between 0 and 63 % of machines are stopped at least once in 5 s of this work, which is 0 to 689 stops an hour. **So few hours cannot show a low rate.** Worst distance from the plan 36 mm. 0 runs did not do their work, though nobody stopped them.

| Job | Machines stopped | At most, exact 95 % limit |
|---|---:|---:|
| lower | 0 of 1 | 95 % |
| raise | 0 of 1 | 95 % |
| hold | 0 of 1 | 95 % |
| hold hanging | 0 of 1 | 95 % |
| creep down | 0 of 1 | 95 % |
| fast down | 0 of 1 | 95 % |
| fast up | 0 of 1 | 95 % |
| there and back | 0 of 1 | 95 % |
| start and stop | 0 of 1 | 95 % |
| hard work | 0 of 1 | 95 % |
| person pushes down | 0 of 1 | 95 % |
| person lifts | 0 of 1 | 95 % |
| lower onto a table | 0 of 1 | 95 % |
| knock while lifting | 0 of 1 | 95 % |


## What this does not show

- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.
- Faults that are not on the list, and other moments: one moment a machine.
- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.
- Two faults that strike at different times. Pairs strike together.

