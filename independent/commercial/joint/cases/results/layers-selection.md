# What gets worse when one protection is taken away

22 faults, 3 machines of the selection stream, two of them standing still when the fault struck, the same for every row. Drive: level 1, the maker's control source with our additions, **executed**. Everything around it is **OUR SIMULATION**. Made 2026-12-23 18:36 with joint/ files `0c5d0fc3bc20`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report layers --stream selection --machines 3 --healthy 1 --jobs 3

**Repaired 2026-12-23 20:31** with files `eac6b63c191c`: the supply no longer feeds on the capacitor of a drive whose wire is cut. 105 rows were run anew (drive supply wire cut). The others are from the first run. 9 of them, drawn at random, were played again with the repaired files and came back digit for digit.

**Bad**: not stopped, not noticed while the hand left its path, or over 25 mm of wrong motion. **Turned bad**: fine with everything in place, bad without this layer.

| Taken away | Bad runs | Turned bad | On how many machines | Got better | Faults that turned bad | More wrong motion, mean, mm | Most, mm | Highest branch voltage, V | Healthy runs stopped |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| nothing | 5 of 66 | 0 | 0 | 0 | - | 0.0 | 0.0 | 41 | 0 of 14 |
| drive's current and voltage checks | 13 of 66 | 8 | 3 | 0 | motor angle sensor frozen 2, motor angle sensor slipped 2, weak wrong voltage 2, strong wrong voltage, output stage ignores off 1, strong wrong voltage, reset lead broken 1 | 5.7 | 79 | 43 | 0 of 5 |
| drive's own watchdog | 5 of 66 | 0 | 0 | 0 | - | -0.1 | 2.9 | 41 | 0 of 5 |
| permission that runs out | 8 of 66 | 3 | 2 | 0 | orders late 2, robot computer silent 1 | 0.3 | 24 | 41 | 0 of 5 |
| health wire | 12 of 66 | 7 | 3 | 0 | robot computer silent 3, orders late 2, drive program frozen 1, program frozen at full voltage 1 | 4.4 | 107 | 41 | 0 of 5 |
| motion rules of the board | 6 of 66 | 1 | 1 | 0 | wrong orders, heard by all 1 | 3.9 | 80 | 41 | 0 of 5 |
| reset lead | 5 of 66 | 0 | 0 | 0 | - | -0.2 | 1.0 | 41 | 0 of 5 |
| stop wire | 5 of 66 | 0 | 0 | 0 | - | -0.0 | 0.0 | 41 | 0 of 5 |
| supply cut | 5 of 66 | 0 | 0 | 0 | - | 0.0 | 0.0 | 41 | 0 of 5 |
| clamp | 5 of 66 | 0 | 0 | 0 | - | 0.2 | 11 | 48 | 0 of 5 |
| both boards | 49 of 66 | 44 | 3 | 0 | one current sensor stuck near its end 3, weak wrong voltage 3, strong wrong voltage 3, drive program frozen 3, program frozen at full voltage 3, drive main loop stuck 3, robot computer silent 3, orders late 3, drive is one motor turn off 3, drive supply wire cut 3, strong wrong voltage, output stage ignores off 3, strong wrong voltage, reset lead broken 3, motor angle sensor frozen 2, motor angle sensor slipped 2, wrong orders, heard by all 2, frozen, own watchdog dead 2 | 658 | 1277 | 41 | 0 of 5 |
| both boards, but a plain relay on the health wire feeds the brake | 6 of 66 | 1 | 1 | 0 | wrong orders, heard by all 1 | 3.3 | 80 | 41 | not run |
| everything we added to the drive | 16 of 66 | 11 | 3 | 0 | motor angle sensor frozen 2, motor angle sensor slipped 2, weak wrong voltage 2, orders late 2, robot computer silent 1, strong wrong voltage, output stage ignores off 1, strong wrong voltage, reset lead broken 1 | 5.5 | 80 | 43 | 0 of 5 |
| both boards and everything we added to the drive | 47 of 66 | 42 | 3 | 0 | one current sensor stuck near its end 3, weak wrong voltage 3, strong wrong voltage 3, program frozen at full voltage 3, drive main loop stuck 3, robot computer silent 3, drive is one motor turn off 3, drive supply wire cut 3, strong wrong voltage, output stage ignores off 3, strong wrong voltage, reset lead broken 3, motor angle sensor frozen 2, motor angle sensor slipped 2, drive program frozen 2, orders late 2, wrong orders, heard by all 2, frozen, own watchdog dead 2 | 474 | 1436 | 41 | 0 of 5 |

Got better without the layer: nothing.

A layer that changes nothing here is not useless: these are 22 faults, one moment a machine, and one or two faults at a time. Distances after a joint was not stopped have no upper end, so means with such runs only say 'much worse'.

