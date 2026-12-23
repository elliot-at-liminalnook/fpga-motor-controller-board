# Every fault on one joint: it stopped itself in 16 of 16 runs

- **Nobody asked for a stop** (1 faults, 16 runs): 16 stopped, 10 of them within 25 mm of wrong motion; 0 went unnoticed; 0 were not stopped; 0 showed no effect.
- **A planned stop was ordered** and the broken part is one the stop needs or a sensor (0 faults, 0 runs): 0 stopped, 0 within 25 mm, 0 did not. In only 0 did anybody notice the broken part.
- **Nothing left to hold the arm** (0 faults, 0 runs): 0 stopped.

All 16 runs together: 16 stopped, 0 were not stopped, 0 went unnoticed while the hand left its path by 2 mm or more, 0 had no visible effect, in 0 the motor model gave up too early to say. 0 could not be tested on this drive and 0 were spoiled because the healthy run was stopped.

Drive `host`: vendor control code executed on the host; reset, stop wire, health wire and frozen-program guard: our model of the repaired image. Everything around it is **OUR SIMULATION**. Stream confirmation, 16 machines, one random moment each over the whole work, the same for every fault. Made 2026-12-22 21:03 with joint/ files `ca7fa167cac9`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report --drive host --stream confirmation --machines 16 --healthy 0 --only believes --out believed-confirmation

**Repaired 2026-12-23 20:11** with files `eac6b63c191c`: nothing in it changed. 0 rows were run anew (a new row of the table). The others are from the first run. 16 of them, drawn at random, were played again with the repaired files and came back digit for digit.

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. **Wrong motion**: the same, but where the hand was still on its plan until somebody noticed, counted from that moment: before it, the joint only did its work. All in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Wrong motion, mm | Off its path, nobody acting, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| **voltage** | | | | | | | | | | | | |
| wrong voltage that the program believes | 16 | 0 | 0 | 0 | 0 | watcher 10, drive error check 6 | 19 / 51 | 0.0 / 65 | 18 / 121 | 18 / 121 | - | fast, fast down |

With 16 machines, even a fault that was handled 16 times out of 16 may still go wrong on 17 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 6 | 6 |
| drive watchdog (the drive's own watchdog, or a switch-off whose error code nobody read any more) | 0 | 1 |
| permission (the permission to move ran out inside the drive) | 0 | 0 |
| health timer (timer chip on the health wire) | 0 | 6 |
| watcher (program of the stop board) | 10 | 16 |
| stop wire (the drive let go because its stop wire opened) | 0 | 0 |
| alive timer (timer chip that watches the board's own program) | 0 | 0 |
| branch board (supply switch) | 0 | 16 |
| fault itself (the fault took the power or the program away) | 0 | 0 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 5 | 5 | 5 | 0 | 0 | 0 | 65 | 36 / 65 |
| slow | 5 | 5 | 5 | 0 | 0 | 0 | 65 | 19 / 90 |
| fast | 6 | 6 | 6 | 0 | 0 | 0 | 0.0 | 8.3 / 121 |

## What this does not show

- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.
- Faults that are not on the list, and other moments: one moment a machine.
- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.
- Two faults that strike at different times. Pairs strike together.

