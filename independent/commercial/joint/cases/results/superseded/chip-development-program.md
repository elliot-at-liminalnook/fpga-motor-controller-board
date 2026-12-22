# Every fault on one joint: 4 of 4 fault runs ended in a stop

0 were not stopped, 0 went unnoticed while the hand left its path by 2 mm or more, 0 had no visible effect, in 0 the motor model gave up too early to say. 6 could not be tested on this drive and 0 were spoiled because the healthy run was stopped.

Drive `chip`: maker's compiled firmware with our repaired additions, executed on the maker's processor model; motor, gear, brake and reset lead: our model. Everything around it is **OUR SIMULATION**. Stream development, 1 machines, one random moment each over the whole work, the same for every fault. Made 2026-12-22 20:17 with joint/ files `de0acc9ba738`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report --drive chip --machines 1 --healthy 0 --only program --jobs 3 --out chip-development-program

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. Both in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Off its path, nobody acting, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| **voltage** | | | | | | | | | | | |
| wrong voltage that the program believes | **not tested** | | | | | | | | | | |
| **program** | | | | | | | | | | | |
| drive program frozen | 1 | 0 | 0 | 0 | 0 | drive watchdog 1 | 0.2 / 0.2 | 17 / 17 | 9.6 / 9.6 | - | still, knock while lifting |
| program frozen at full voltage | **not tested** | | | | | | | | | | |
| drive clock stopped | **not tested** | | | | | | | | | | |
| drive crashes in motion | **not tested** | | | | | | | | | | |
| drive dead at start | **not tested** | | | | | | | | | | |
| drive main loop stuck | 1 | 0 | 0 | 0 | 0 | watcher 1 | 9.9 / 9.9 | 11 / 11 | 3.6 / 3.6 | - | still, knock while lifting |
| current limit lost and wild orders | 1 | 0 | 0 | 0 | 0 | drive watchdog 1 | 14 / 14 | 1.7 / 1.7 | 22 / 22 | - | still, knock while lifting |
| **stop parts** | | | | | | | | | | | |
| watcher program frozen | 1 | 0 | 0 | 0 | 0 | alive timer 1 | 2.2 / 2.2 | 7.1 / 7.1 | 0.0 / 0.0 | - | still, knock while lifting |
| **pairs** | | | | | | | | | | | |
| program frozen at full voltage, own watchdog dead, reset lead broken | **not tested** | | | | | | | | | | |

With 1 machines, even a fault that was handled 1 times out of 1 may still go wrong on 95 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 0 | 0 |
| drive watchdog (the drive's own watchdog) | 2 | 3 |
| health timer (timer chip on the health wire) | 0 | 3 |
| watcher (program of the stop board) | 1 | 3 |
| stop wire (the drive let go because its stop wire opened) | 0 | 0 |
| alive timer (timer chip that watches the board's own program) | 1 | 1 |
| branch board (supply switch) | 0 | 3 |
| fault itself (the fault took the power or the program away) | 0 | 0 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 4 | 1 | 4 | 0 | 0 | 0 | 17 | 6.6 / 22 |
| slow | 0 | 0 | 0 | 0 | 0 | 0 | - | - |
| fast | 0 | 0 | 0 | 0 | 0 | 0 | - | - |

## Not tested, spoiled or broken down

- not tested, 1 runs, "ChipDrive cannot do the fault 'clock_stop'": drive clock stopped
- not tested, 2 runs, "ChipDrive cannot do the fault 'crash'": drive crashes in motion; drive dead at start
- not tested, 2 runs, "ChipDrive cannot do the fault 'hang_full'": program frozen at full voltage; program frozen at full voltage, own watchdog dead, reset lead broken
- not tested, 1 runs, "ChipDrive cannot do the fault 'volts_believed'": wrong voltage that the program believes

## What this does not show

- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.
- Faults that are not on the list, and other moments: one moment a machine.
- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.
- Two faults that strike at different times. Pairs strike together.

