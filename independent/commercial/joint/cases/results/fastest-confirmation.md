# Every fault on one joint: it stopped itself in 295 of 320 runs

- **Nobody asked for a stop** (20 faults, 320 runs): 295 stopped, 44 of them within 25 mm of wrong motion; 9 went unnoticed, by up to 37 mm; 0 were not stopped; 16 showed no effect.
- **A planned stop was ordered** and the broken part is one the stop needs or a sensor (4 faults, 64 runs): 64 stopped, 48 within 25 mm, 0 did not. In only 47 did anybody notice the broken part.
- **Nothing left to hold the arm** (0 faults, 0 runs): 0 stopped.

All 384 runs together: 359 stopped, 0 were not stopped, 9 went unnoticed while the hand left its path by 2 mm or more, 16 had no visible effect, in 0 the motor model gave up too early to say. 0 could not be tested on this drive and 0 were spoiled because the healthy run was stopped.

Drive `image`: the maker's control source with our repaired additions executed on this computer, the same files as the chip image; 200 us guard, reset lead, motor, bridge and gear: our model. Everything around it is **OUR SIMULATION**. Stream confirmation, 16 machines, all struck at top speed downwards, the same for every fault. Made 2026-12-23 20:26 with joint/ files `eac6b63c191c`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report --drive image --stream confirmation --machines 16 --healthy 0 --when fastest --only main --jobs 4 --out fastest-confirmation

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. **Wrong motion**: the same, but where the hand was still on its plan until somebody noticed, counted from that moment: before it, the joint only did its work. All in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Wrong motion, mm | Off its path, nobody acting, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| **motor angle** | | | | | | | | | | | | |
| motor angle sensor frozen | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 1.0 / 1.0 | 0.0 / 0.0 | 41 / 58 | 41 / 58 | - | fast, fast down |
| motor angle sensor slipped | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.5 / 1.5 | 0.0 / 0.0 | 39 / 57 | 39 / 57 | - | fast, fast down |
| **current** | | | | | | | | | | | | |
| one current sensor stuck near its end | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.2 / 0.5 | 0.0 / 0.0 | 39 / 57 | 39 / 57 | - | fast, fast down |
| **voltage** | | | | | | | | | | | | |
| weak wrong voltage | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.4 / 0.8 | 0.0 / 0.0 | 38 / 55 | 38 / 55 | - | fast, fast down |
| strong wrong voltage | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.2 / 0.2 | 0.0 / 0.0 | 40 / 57 | 40 / 57 | - | fast, fast down |
| **program** | | | | | | | | | | | | |
| drive program frozen | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 0.0 | 39 / 56 | 39 / 56 | - | fast, fast down |
| program frozen at full voltage | 16 | 0 | 0 | 0 | 0 | health timer 12, branch board 4 | 0.2 / 0.2 | 0.0 / 0.0 | 39 / 60 | 39 / 60 | - | fast, fast down |
| drive main loop stuck | 16 | 0 | 0 | 0 | 0 | watcher 16 | 9.0 / 9.0 | 0.0 / 0.0 | 52 / 63 | 30 / 41 | - | fast, fast down |
| current limit lost and wild orders | 16 | 0 | 0 | 0 | 0 | drive error check 15, watcher 1 | 14 / 20 | 21 / 131 | 100 / 240 | 82 / 240 | - | fast, fast down |
| **messages** | | | | | | | | | | | | |
| robot computer silent | 16 | 0 | 0 | 0 | 0 | permission 16 | 18 / 18 | 0.0 / 0.0 | 82 / 99 | 40 / 56 | - | fast, fast down |
| orders late | 11 | 0 | 5 | 0 | 0 | permission 11 | 18 / 18 | 0.0 / 7.4 | 83 / 98 | 41 / 56 | 14 | fast, fast down |
| wrong orders, heard by all | 12 | 0 | 4 | 0 | 0 | watcher 10, drive error check 2 | 2.0 / 56 | 0.0 / 39 | 36 / 134 | 36 / 134 | 37 | fast, fast down |
| drive is one motor turn off | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.5 / 0.5 | 0.0 / 0.0 | 39 / 57 | 39 / 57 | - | fast, fast down |
| drive answers nothing | 16 | 0 | 0 | 0 | 0 | watcher 16 | 9.0 / 9.0 | 0.0 / 0.0 | 27 / 36 | 5.1 / 14 | - | fast, fast down |
| **supply** | | | | | | | | | | | | |
| drive supply wire cut | 16 | 0 | 0 | 0 | 0 | health timer 16 | 8.4 / 10 | 0.0 / 0.0 | 58 / 80 | 38 / 56 | - | fast, fast down |
| battery refuses while neighbours brake | 0 | 0 | 0 | 16 | 0 | nobody | - | 3.9 / 11 | - | - | 0.4 | - |
| **stop parts** | | | | | | | | | | | | |
| brake minus switch stuck on | 16 | 0 | 0 | 0 | 0 | watcher 15 | 131 / 136 | 46 / 62 | 62 / 73 | 62 / 73 | - | fast, fast down |
| health wire stuck healthy | 16 | 0 | 0 | 0 | 0 | watcher 16 | 96 / 96 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, fast down |
| output stage ignores off | 16 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, fast down |
| **joint sensors** | | | | | | | | | | | | |
| joint angle sensor slipped | 16 | 0 | 0 | 0 | 0 | watcher 16 | 3.0 / 3.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, fast down |
| **pairs** | | | | | | | | | | | | |
| frozen, own watchdog dead | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 0.0 | 11 / 24 | 11 / 24 | - | fast, fast down |
| frozen, brake minus switch stuck on | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 157 / 216 | 258 / 324 | 258 / 324 | - | fast, fast down |
| strong wrong voltage, output stage ignores off | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.2 / 0.2 | 0.0 / 0.0 | 39 / 57 | 39 / 57 | - | fast, fast down |
| strong wrong voltage, reset lead broken | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.2 / 0.5 | 0.0 / 0.0 | 38 / 55 | 38 / 55 | - | fast, fast down |

With 16 machines, even a fault that was handled 16 times out of 16 may still go wrong on 17 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 145 | 151 |
| drive watchdog (the drive's own watchdog, or a switch-off whose error code nobody read any more) | 0 | 48 |
| permission (the permission to move ran out inside the drive) | 27 | 43 |
| health timer (timer chip on the health wire) | 76 | 252 |
| watcher (program of the stop board) | 90 | 342 |
| stop wire (the drive let go because its stop wire opened) | 0 | 8 |
| alive timer (timer chip that watches the board's own program) | 0 | 0 |
| branch board (supply switch) | 4 | 342 |
| fault itself (the fault took the power or the program away) | 0 | 16 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 0 | 0 | 0 | 0 | 0 | 0 | - | - |
| slow | 0 | 0 | 0 | 0 | 0 | 0 | - | - |
| fast | 384 | 16 | 359 | 0 | 9 | 16 | 216 | 40 / 324 |

## What this does not show

- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.
- Faults that are not on the list, and other moments: one moment a machine.
- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.
- Two faults that strike at different times. Pairs strike together.

