# Every fault on one joint: 9 of 9 fault runs ended in a stop

0 were not stopped, 0 went unnoticed while the hand left its path by 2 mm or more, 0 had no visible effect, in 0 the motor model gave up too early to say. 1 could not be tested on this drive and 0 were spoiled because the healthy run was stopped.

Drive `image`: the maker's control source with our repaired additions executed on this computer, the same files as the chip image; 200 us guard, reset lead, motor, bridge and gear: our model. Everything around it is **OUR SIMULATION**. Stream development, 1 machines, one random moment each over the whole work, the same for every fault. Made 2026-12-22 20:18 with joint/ files `de0acc9ba738`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report --drive image --machines 1 --healthy 0 --only program --jobs 3 --out image-development-program

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. Both in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Off its path, nobody acting, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| **voltage** | | | | | | | | | | | |
| wrong voltage that the program believes | **not tested** | | | | | | | | | | |
| **program** | | | | | | | | | | | |
| drive program frozen | 1 | 0 | 0 | 0 | 0 | health timer 1 | 0.1 / 0.1 | 17 / 17 | 9.6 / 9.6 | - | still, knock while lifting |
| program frozen at full voltage | 1 | 0 | 0 | 0 | 0 | health timer 1 | 0.1 / 0.1 | 17 / 17 | 10 / 10 | - | still, knock while lifting |
| drive clock stopped | 1 | 0 | 0 | 0 | 0 | health timer 1 | 0.1 / 0.1 | 17 / 17 | 9.6 / 9.6 | - | still, knock while lifting |
| drive crashes in motion | 1 | 0 | 0 | 0 | 0 | health timer 1 | 0.6 / 0.6 | 17 / 17 | 9.7 / 9.7 | - | still, knock while lifting |
| drive dead at start | 1 | 0 | 0 | 0 | 0 | fault itself 1 | 0.0 / 0.0 | 7.0 / 7.0 | 1.8 / 1.8 | - | still, knock while lifting |
| drive main loop stuck | 1 | 0 | 0 | 0 | 0 | watcher 1 | 9.9 / 9.9 | 11 / 11 | 3.6 / 3.6 | - | still, knock while lifting |
| current limit lost and wild orders | 1 | 0 | 0 | 0 | 0 | watcher 1 | 21 / 21 | 0.0 / 0.0 | 57 / 57 | - | still, knock while lifting |
| **stop parts** | | | | | | | | | | | |
| watcher program frozen | 1 | 0 | 0 | 0 | 0 | alive timer 1 | 2.2 / 2.2 | 7.1 / 7.1 | 0.0 / 0.0 | - | still, knock while lifting |
| **pairs** | | | | | | | | | | | |
| program frozen at full voltage, own watchdog dead, reset lead broken | 1 | 0 | 0 | 0 | 0 | health timer 1 | 0.1 / 0.1 | 19 / 19 | 12 / 12 | - | still, knock while lifting |

With 1 machines, even a fault that was handled 1 times out of 1 may still go wrong on 95 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 0 | 2 |
| drive watchdog (the drive's own watchdog) | 0 | 4 |
| health timer (timer chip on the health wire) | 5 | 6 |
| watcher (program of the stop board) | 2 | 7 |
| stop wire (the drive let go because its stop wire opened) | 0 | 0 |
| alive timer (timer chip that watches the board's own program) | 1 | 1 |
| branch board (supply switch) | 0 | 7 |
| fault itself (the fault took the power or the program away) | 1 | 2 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 9 | 1 | 9 | 0 | 0 | 0 | 19 | 9.6 / 57 |
| slow | 0 | 0 | 0 | 0 | 0 | 0 | - | - |
| fast | 0 | 0 | 0 | 0 | 0 | 0 | - | - |

## Not tested, spoiled or broken down

- not tested, 1 runs, 'level 1 cannot do volts_believed with this library': wrong voltage that the program believes

## What this does not show

- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.
- Faults that are not on the list, and other moments: one moment a machine.
- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.
- Two faults that strike at different times. Pairs strike together.

