# What gets worse when one protection is taken away

22 faults, 8 machines of the selection stream, all in motion when the fault struck, the same for every row. Drive: level 1, the maker's control source with our additions, **executed**. Everything around it is **OUR SIMULATION**. Made 2026-12-23 20:36 with joint/ files `eac6b63c191c`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report layers --stream selection --machines 8 --healthy 0 --jobs 4 --only both boards;both boards, but a plain relay on the health wire feeds the brake;drive's current and voltage checks;health wire;permission that runs out;motion rules of the board --out layers-moving-selection

**Bad**: not stopped, not noticed while the hand left its path, or over 25 mm of wrong motion. **Turned bad**: fine with everything in place, bad without this layer.

| Taken away | Bad runs | Turned bad | On how many machines | Got better | Faults that turned bad | More wrong motion, mean, mm | Most, mm | Highest branch voltage, V | Healthy runs stopped |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| nothing | 13 of 154 | 0 | 0 | 0 | - | 0.0 | 0.0 | 41 | not run |
| drive's current and voltage checks | 34 of 154 | 21 | 7 | 0 | strong wrong voltage 5, motor angle sensor slipped 4, weak wrong voltage 4, motor angle sensor frozen 3, one current sensor stuck near its end 2, strong wrong voltage, reset lead broken 2, strong wrong voltage, output stage ignores off 1 | 9.5 | 351 | 43 | not run |
| permission that runs out | 22 of 154 | 9 | 5 | 0 | robot computer silent 5, orders late 4 | -7.6 | 94 | 41 | not run |
| health wire | 25 of 154 | 12 | 5 | 0 | robot computer silent 5, orders late 3, drive program frozen 2, program frozen at full voltage 2 | -5.3 | 84 | 41 | not run |
| motion rules of the board | 14 of 154 | 1 | 1 | 0 | wrong orders, heard by all 1 | -2.3 | 104 | 41 | not run |
| both boards | 119 of 154 | 106 | 7 | 0 | motor angle sensor slipped 7, one current sensor stuck near its end 7, weak wrong voltage 7, strong wrong voltage 7, drive program frozen 7, program frozen at full voltage 7, drive main loop stuck 7, robot computer silent 7, orders late 7, drive is one motor turn off 7, strong wrong voltage, output stage ignores off 7, frozen, own watchdog dead 7, strong wrong voltage, reset lead broken 7, motor angle sensor frozen 6, wrong orders, heard by all 4, drive supply wire cut 4, current limit lost and wild orders 1 | 706 | 1859 | 41 | not run |
| both boards, but a plain relay on the health wire feeds the brake | 14 of 154 | 1 | 1 | 0 | wrong orders, heard by all 1 | -8.7 | 104 | 41 | not run |

Got better without the layer: nothing.

A layer that changes nothing here is not useless: these are 22 faults, one moment a machine, and one or two faults at a time. Distances after a joint was not stopped have no upper end, so means with such runs only say 'much worse'.

