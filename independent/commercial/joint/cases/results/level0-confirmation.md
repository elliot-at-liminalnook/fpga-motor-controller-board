# Every fault on one joint: it stopped itself in 36 of 40 runs

- **Nobody asked for a stop** (10 faults, 40 runs): 36 stopped, 23 of them within 25 mm of wrong motion; 0 went unnoticed; 0 were not stopped; 4 showed no effect.
- **A planned stop was ordered** and the broken part is one the stop needs or a sensor (3 faults, 12 runs): 12 stopped, 11 within 25 mm, 0 did not. In only 10 did anybody notice the broken part.
- **Nothing left to hold the arm** (0 faults, 0 runs): 0 stopped.

All 52 runs together: 48 stopped, 0 were not stopped, 0 went unnoticed while the hand left its path by 2 mm or more, 4 had no visible effect, in 0 the motor model gave up too early to say. 0 could not be tested on this drive and 0 were spoiled because the healthy run was stopped.

Drive `chip`: maker's compiled firmware with our repaired additions, executed on the maker's processor model; motor, gear, brake and reset lead: our model. Everything around it is **OUR SIMULATION**. Stream confirmation, 4 machines, one random moment each over the whole work, the last machine at top speed downwards, the same for every fault. Made 2026-12-22 22:03 with joint/ files `c458eb47eb52`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report --drive chip --stream confirmation --machines 3 --healthy 3 --out level0-confirmation

**Repaired 2026-12-23 20:12** with files `eac6b63c191c`: the board no longer takes the code of a drive at its limit for a fault, and one machine at top speed downwards was added. 16 rows were run anew (current limit lost and wild orders). The others are from the first run. 3 of them, drawn at random, were played again with the repaired files and came back digit for digit.

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. **Wrong motion**: the same, but where the hand was still on its plan until somebody noticed, counted from that moment: before it, the joint only did its work. All in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Wrong motion, mm | Off its path, nobody acting, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| **motor angle** | | | | | | | | | | | | |
| motor angle sensor frozen | 4 | 0 | 0 | 0 | 0 | watcher 2, drive error check 2 | 21 / 86 | 5.4 / 15 | 30 / 50 | 30 / 50 | - | still, creep down |
| motor angle sensor slipped | 4 | 0 | 0 | 0 | 0 | drive error check 3, watcher 1 | 0.6 / 72 | 0.0 / 39 | 26 / 48 | 26 / 48 | - | fast, fast down |
| **current** | | | | | | | | | | | | |
| one current sensor stuck near its end | 4 | 0 | 0 | 0 | 0 | drive error check 4 | 0.3 / 0.3 | 0.0 / 0.0 | 6.7 / 47 | 6.7 / 47 | - | fast, fast down |
| **voltage** | | | | | | | | | | | | |
| weak wrong voltage | 4 | 0 | 0 | 0 | 0 | drive error check 4 | 0.3 / 1.3 | 0.0 / 0.0 | 6.6 / 47 | 6.6 / 47 | - | fast, fast down |
| strong wrong voltage | 4 | 0 | 0 | 0 | 0 | drive error check 4 | 0.3 / 0.3 | 0.0 / 0.0 | 6.7 / 48 | 6.7 / 48 | - | fast, fast down |
| **program** | | | | | | | | | | | | |
| drive program frozen | 4 | 0 | 0 | 0 | 0 | drive watchdog 4 | 0.2 / 0.3 | 0.0 / 0.0 | 6.7 / 47 | 6.7 / 47 | - | fast, fast down |
| drive main loop stuck | 4 | 0 | 0 | 0 | 0 | watcher 4 | 9.3 / 10 | 0.0 / 0.0 | 11 / 55 | 4.5 / 37 | - | fast, fast down |
| current limit lost and wild orders | 4 | 0 | 0 | 0 | 0 | watcher 2, drive error check 2 | 19 / 23 | 63 / 87 | 68 / 188 | 68 / 188 | - | fast, fast down |
| **messages** | | | | | | | | | | | | |
| robot computer silent | 4 | 0 | 0 | 0 | 0 | drive watchdog 4 | 19 / 20 | 0.0 / 0.0 | 17 / 91 | 7.9 / 53 | - | fast, fast down |
| **supply** | | | | | | | | | | | | |
| battery refuses while neighbours brake | 0 | 0 | 0 | 4 | 0 | nobody | - | 1.0 / 2.7 | - | - | 0.3 | - |
| **stop parts** | | | | | | | | | | | | |
| brake weak | 4 | 0 | 0 | 0 | 0 | watcher 2 | 137 / 141 | 0.0 / 61 | 3.8 / 77 | 3.8 / 77 | - | fast, fast down |
| health wire stuck healthy | 4 | 0 | 0 | 0 | 0 | watcher 4 | 96 / 96 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | - | still, creep down |
| **during a stop** | | | | | | | | | | | | |
| drive program frozen, during a planned stop | 4 | 0 | 0 | 0 | 0 | watcher 4 | 3.5 / 3.5 | 0.0 / 2.4 | 2.2 / 23 | 2.2 / 23 | - | fast, fast down |

With 4 machines, even a fault that was handled 4 times out of 4 may still go wrong on 53 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 19 | 19 |
| drive watchdog (the drive's own watchdog, or a switch-off whose error code nobody read any more) | 8 | 12 |
| permission (the permission to move ran out inside the drive) | 0 | 0 |
| health timer (timer chip on the health wire) | 0 | 27 |
| watcher (program of the stop board) | 19 | 46 |
| stop wire (the drive let go because its stop wire opened) | 0 | 1 |
| alive timer (timer chip that watches the board's own program) | 0 | 0 |
| branch board (supply switch) | 0 | 46 |
| fault itself (the fault took the power or the program away) | 0 | 0 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 13 | 1 | 12 | 0 | 0 | 1 | 48 | 13 / 53 |
| slow | 13 | 1 | 12 | 0 | 0 | 1 | 78 | 0.0 / 82 |
| fast | 26 | 2 | 24 | 0 | 0 | 2 | 87 | 18 / 188 |

## Healthy work: 0 of 3 machines were stopped for nothing

14 runs, 0.004 simulated hours, 0 runs stopped. Exact limits by machine, each 95 %: between 0 and 63 % of machines are stopped at least once in 5 s of this work, which is 0 to 689 stops an hour. **So few hours cannot show a low rate.** Waiting before the first move or push left out: 7 s of real work, the holding jobs not counted. Contact jobs: 0 of 3 machines stopped, 3 s. Free jobs: 0 of 3 machines stopped, 4 s. Worst distance from the plan 36 mm. 0 runs did not do their work, though nobody stopped them.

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

