# Every fault on one joint: it stopped itself in 755 of 976 runs

- **Nobody asked for a stop** (61 faults, 976 runs): 755 stopped, 689 of them within 25 mm of wrong motion; 103 went unnoticed, by up to 187 mm; 2 were not stopped; 116 showed no effect.
- **A planned stop was ordered** and the broken part is one the stop needs or a sensor (29 faults, 464 runs): 444 stopped, 434 within 25 mm, 20 did not. In only 285 did anybody notice the broken part.
- **Nothing left to hold the arm** (6 faults, 96 runs): 2 stopped.
- **This drive's class refused 16 runs.** Counted against it: 755 of 992 stopped by itself.

All 1536 runs together: 1201 stopped, 108 were not stopped, 111 went unnoticed while the hand left its path by 2 mm or more, 116 had no visible effect, in 0 the motor model gave up too early to say. 16 could not be tested on this drive and 0 were spoiled because the healthy run was stopped.

Drive `image`: the maker's control source with our repaired additions executed on this computer, the same files as the chip image; 200 us guard, reset lead, motor, bridge and gear: our model. Everything around it is **OUR SIMULATION**. Stream confirmation, 16 machines, one random moment each over the whole work, the same for every fault. Made 2026-12-22 21:02 with joint/ files `ca7fa167cac9`.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report --drive image --stream confirmation --machines 16 --healthy 28 --out level1-confirmation

**Repaired 2026-12-23 20:04** with files `eac6b63c191c`: the supply no longer feeds on the capacitor of a drive whose wire is cut, and faults that reviewers missed were added. 176 rows were run anew (orders drift away; drive supply wire cut; brake minus switch stuck on; brake plus switch stuck on; brake closes by itself; brake never opened; joint angle sensor slipped by one motor turn while off; joint angle sensor slipped otherwise while off; frozen, brake minus switch stuck on; frozen, brake plus switch stuck on; drive supply wire cut, brake weak). The others are from the first run. 48 of them, drawn at random, were played again with the repaired files and came back digit for digit.

Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. **Wrong motion**: the same, but where the hand was still on its plan until somebody noticed, counted from that moment: before it, the joint only did its work. All in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.

Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.

| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Wrong motion, mm | Off its path, nobody acting, mm | Worst while |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| **motor angle** | | | | | | | | | | | | |
| motor angle sensor frozen | 14 | 0 | 0 | 2 | 0 | watcher 7, drive error check 7 | 28 / 308 | 5.0 / 57 | 20 / 53 | 19 / 53 | 0.1 | still, person pushes down |
| motor angle sensor slipped | 13 | 0 | 2 | 1 | 0 | drive error check 13 | 7.6 / 67 | 0.0 / 37 | 14 / 93 | 14 / 67 | 11 | fast, there and back |
| motor angle sensor wrong by one magnet pair | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.4 / 0.5 | 0.0 / 14 | 9.4 / 18 | 9.4 / 18 | - | fast, lower |
| motor angle sensor noisy | 0 | 0 | 0 | 16 | 0 | nobody | - | 2.5 / 21 | - | - | 0.8 | - |
| **current** | | | | | | | | | | | | |
| one current sensor dead | 1 | 0 | 13 | 2 | 0 | drive error check 1 | 92 / 92 | 0.0 / 19 | 62 / 62 | 62 / 62 | 16 | still, start and stop |
| one current sensor stuck | 7 | 0 | 7 | 2 | 0 | drive error check 7 | 4.3 / 233 | 0.0 / 19 | 0.0 / 58 | 0.0 / 58 | 14 | still, start and stop |
| one current sensor stuck near its end | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.1 / 0.2 | 0.0 / 14 | 9.3 / 18 | 9.3 / 18 | - | fast, lower |
| current sensors read too little | 1 | 0 | 14 | 1 | 0 | drive error check 1 | 2.8 / 2.8 | 0.0 / 19 | 0.0 / 0.0 | 0.0 / 0.0 | 15 | fast, there and back |
| one current sensor drifts | 0 | 0 | 13 | 3 | 0 | nobody | - | 2.0 / 20 | - | - | 20 | - |
| **voltage** | | | | | | | | | | | | |
| weak wrong voltage | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.5 / 6.2 | 0.0 / 14 | 9.6 / 17 | 9.6 / 17 | - | fast, lower |
| strong wrong voltage | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.2 / 0.3 | 0.0 / 14 | 9.5 / 18 | 9.5 / 18 | - | fast, lower |
| wrong share of the voltage asked for | 14 | 0 | 0 | 2 | 0 | drive error check 14 | 1.0 / 361 | 0.0 / 24 | 7.5 / 49 | 6.3 / 20 | 0.3 | fast, lower |
| wrong voltage that the program believes | **not tested** | | | | | | | | | | | |
| **program** | | | | | | | | | | | | |
| drive program frozen | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 14 | 9.2 / 17 | 9.2 / 17 | - | fast, lower |
| program frozen at full voltage | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 16 | 8.4 / 18 | 8.4 / 18 | - | still, start and stop |
| drive clock stopped | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 14 | 8.6 / 17 | 8.6 / 17 | - | slow, creep down |
| drive crashes in motion | 16 | 0 | 0 | 0 | 0 | health timer 15, watcher 1 | 0.7 / 8.9 | 0.0 / 15 | 9.7 / 25 | 9.7 / 25 | - | fast, lower |
| drive dead at start | 16 | 0 | 0 | 0 | 0 | watcher 16 | 40 / 40 | 0.0 / 13 | 0.0 / 2.5 | 0.0 / 2.5 | - | still, knock while lifting |
| drive main loop stuck | 16 | 0 | 0 | 0 | 0 | watcher 16 | 9.5 / 11 | 0.0 / 7.9 | 7.7 / 38 | 4.3 / 13 | - | fast, lower |
| current limit lost and wild orders | 16 | 0 | 0 | 0 | 0 | watcher 8, drive error check 8 | 20 / 25 | 46 / 83 | 61 / 144 | 61 / 125 | - | fast, fast up |
| **messages** | | | | | | | | | | | | |
| robot computer silent | 16 | 0 | 0 | 0 | 0 | permission 16 | 19 / 20 | 0.0 / 14 | 14 / 62 | 8.9 / 17 | - | slow, creep down |
| orders lost | 0 | 0 | 0 | 16 | 0 | nobody | - | 2.3 / 21 | - | - | 1.4 | - |
| orders late | 11 | 0 | 2 | 3 | 0 | permission 11 | 19 / 20 | 0.0 / 21 | 14 / 62 | 11 / 17 | 27 | slow, creep down |
| one order repeated for ever | 5 | 0 | 5 | 6 | 0 | watcher 5 | 39 / 49 | 0.0 / 21 | 20 / 23 | 16 / 23 | 182 | fast, fast up |
| wrong orders, heard by all | 11 | 0 | 5 | 0 | 0 | watcher 9, drive error check 2 | 2.8 / 68 | 8.4 / 37 | 25 / 79 | 25 / 79 | 39 | still, start and stop |
| orders drift away | 0 | 0 | 16 | 0 | 0 | nobody | - | 88 / 176 | - | - | 169 | - |
| drive is one motor turn off | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 1.3 / 2.3 | 0.0 / 14 | 9.3 / 20 | 9.3 / 20 | - | fast, lower |
| drive answers nothing | 16 | 0 | 0 | 0 | 0 | watcher 16 | 9.5 / 11 | 0.0 / 8.1 | 1.1 / 31 | 0.0 / 6.6 | - | fast, fast down |
| drive repeats its last answer | 16 | 0 | 0 | 0 | 0 | watcher 16 | 9.5 / 11 | 0.0 / 8.1 | 1.1 / 31 | 0.0 / 6.6 | - | fast, fast down |
| **supply** | | | | | | | | | | | | |
| drive supply wire cut | 14 | 0 | 1 | 1 | 0 | health timer 14 | 106 / 364 | 8.6 / 45 | 14 / 244 | 12 / 244 | 4.4 | fast, fast down |
| battery lost | 16 | 0 | 0 | 0 | 0 | watcher 16 | 27 / 331 | 0.0 / 12 | 2.9 / 312 | 0.0 / 12 | - | still, start and stop |
| battery sags | 8 | 0 | 0 | 8 | 0 | watcher 8 | 0.4 / 0.5 | 0.2 / 19 | 0.0 / 2.1 | 0.0 / 2.1 | 0.3 | fast, there and back |
| branch pulled down by a neighbour | 16 | 0 | 0 | 0 | 0 | branch board 14, watcher 2 | 0.3 / 2.9 | 0.0 / 14 | 2.0 / 17 | 2.0 / 17 | - | slow, creep down |
| short circuit on the branch | 16 | 0 | 0 | 0 | 0 | watcher 9, branch board 7 | 2.3 / 20 | 0.0 / 14 | 5.6 / 19 | 5.6 / 17 | - | slow, creep down |
| battery refuses while neighbours brake | 0 | 0 | 0 | 16 | 0 | nobody | - | 2.2 / 21 | - | - | 0.3 | - |
| clamp dead while neighbours brake | 0 | 0 | 0 | 16 | 0 | nobody | - | 2.2 / 21 | - | - | 0.0 | - |
| clamp stuck on | 16 | 0 | 0 | 0 | 0 | watcher 16 | 0.3 / 0.5 | 0.0 / 14 | 9.3 / 17 | 9.3 / 17 | - | slow, creep down |
| **machine** | | | | | | | | | | | | |
| winding hot | 0 | 0 | 0 | 16 | 0 | nobody | - | 2.2 / 21 | - | - | 0.1 | - |
| gear slips | 1 | 15 | 0 | 0 | 0 | watcher 16 | 47 / 255 | 806 / 2433 | 871 / 2428 | 871 / 2428 | - | still, person pushes down |
| coupling broken | 0 | 16 | 0 | 0 | 0 | watcher 16 | 22 / 55 | 1331 / 3731 | 1421 / 3727 | 1421 / 3727 | - | still, person pushes down |
| **stop parts** | | | | | | | | | | | | |
| brake does not grip | 0 | 16 | 0 | 0 | 0 | watcher 16 | 146 / 209 | 838 / 1433 | 924 / 1429 | 924 / 1429 | - | still, person pushes down |
| brake minus switch stuck on | 16 | 0 | 0 | 0 | 0 | watcher 6 | 145 / 154 | 0.1 / 29 | 16 / 102 | 16 / 102 | - | fast, fast down |
| brake plus switch stuck on | 16 | 0 | 0 | 0 | 0 | watcher 16 | 34 / 34 | 0.0 / 16 | 0.0 / 0.0 | 0.0 / 0.0 | - | still, person pushes down |
| brake weak | 15 | 1 | 0 | 0 | 0 | watcher 3 | 140 / 379 | 0.0 / 17 | 0.7 / 11 | 0.7 / 11 | - | slow, person lifts |
| health wire broken | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 6.7 | 0.0 / 1.2 | 0.0 / 1.2 | - | slow, start and stop |
| health wire stuck healthy | 16 | 0 | 0 | 0 | 0 | watcher 16 | 96 / 97 | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, there and back |
| stop wire broken | 16 | 0 | 0 | 0 | 0 | health timer 11, stop wire 5 | 0.3 / 0.3 | 0.0 / 14 | 0.0 / 14 | 0.0 / 14 | - | still, hold |
| stop wire stuck at run | 16 | 0 | 0 | 0 | 0 | watcher 16 | 96 / 97 | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, fast up |
| reset lead broken | 16 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, there and back |
| watcher dead | 16 | 0 | 0 | 0 | 0 | stop wire 16 | 0.1 / 0.3 | 0.0 / 14 | 0.0 / 14 | 0.0 / 14 | - | still, hold |
| watcher program frozen | 16 | 0 | 0 | 0 | 0 | alive timer 16 | 2.9 / 3.6 | 0.0 / 7.0 | 0.0 / 1.2 | 0.0 / 1.2 | - | slow, start and stop |
| watcher decides nothing | 13 | 3 | 0 | 0 | 0 | watcher 13 | 341 / 411 | 1.1 / 21 | 19 / 219 | 19 / 219 | - | fast, lower |
| watcher limits far too large | 16 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, there and back |
| stop board loses power | 16 | 0 | 0 | 0 | 0 | alive timer 16 | 0.0 / 0.0 | 0.0 / 14 | 0.0 / 14 | 0.0 / 14 | - | still, hold |
| branch switch stuck closed | 16 | 0 | 0 | 0 | 0 | branch board 1 | 137 / 137 | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, there and back |
| stop board stuck at run | 0 | 16 | 0 | 0 | 0 | nobody | - | 2.2 / 21 | 28 / 219 | 28 / 219 | - | fast, lower |
| output stage ignores off | 16 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, there and back |
| **brake in the way** | | | | | | | | | | | | |
| brake closes by itself | 16 | 0 | 0 | 0 | 0 | watcher 16 | 0.3 / 0.5 | 0.0 / 6.7 | 0.0 / 0.1 | 0.0 / 0.1 | - | slow, person lifts |
| brake never opened | 9 | 0 | 6 | 1 | 0 | watcher 9 | 611 / 688 | 0.0 / 13 | 0.0 / 2.6 | 0.0 / 2.6 | 47 | still, knock while lifting |
| **slipped while off** | | | | | | | | | | | | |
| joint angle sensor slipped by one motor turn while off | 0 | 0 | 16 | 0 | 0 | nobody | - | 12 / 170 | - | - | 187 | - |
| joint angle sensor slipped otherwise while off | 16 | 0 | 0 | 0 | 0 | watcher 16 | 151 / 151 | 6.8 / 90 | 35 / 90 | 35 / 90 | - | still, knock while lifting |
| **joint sensors** | | | | | | | | | | | | |
| joint angle sensor frozen | 16 | 0 | 0 | 0 | 0 | watcher 6 | 4.1 / 4.8 | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | still, creep down |
| joint angle sensor dead | 16 | 0 | 0 | 0 | 0 | watcher 16 | 3.1 / 3.9 | 0.0 / 7.0 | 0.0 / 1.2 | 0.0 / 1.2 | - | slow, start and stop |
| joint angle sensor slipped | 16 | 0 | 0 | 0 | 0 | watcher 16 | 3.5 / 3.9 | 0.0 / 14 | 0.0 / 14 | 0.0 / 14 | - | still, hold |
| joint angle sensor noisy | 16 | 0 | 0 | 0 | 0 | watcher 15 | 7.3 / 19 | 0.0 / 14 | 0.0 / 14 | 0.0 / 14 | - | still, hold |
| joint force sensor frozen | 16 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, there and back |
| joint force sensor dead | 16 | 0 | 0 | 0 | 0 | nobody | - | 0.0 / 17 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, there and back |
| **pairs** | | | | | | | | | | | | |
| frozen, health wire stuck healthy | 16 | 0 | 0 | 0 | 0 | drive watchdog 16 | 0.3 / 0.5 | 0.0 / 21 | 15 / 38 | 15 / 38 | - | fast, lower |
| frozen, own watchdog dead | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 12 | 4.6 / 14 | 4.6 / 14 | - | slow, creep down |
| frozen, output stage ignores off | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 12 | 4.6 / 14 | 4.6 / 14 | - | slow, creep down |
| frozen, watcher dead | 16 | 0 | 0 | 0 | 0 | drive watchdog 11, health timer 5 | 0.1 / 0.2 | 0.0 / 14 | 9.2 / 17 | 9.2 / 17 | - | slow, creep down |
| strong wrong voltage, watcher decides nothing | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.2 / 0.3 | 0.0 / 14 | 9.4 / 18 | 9.4 / 18 | - | fast, lower |
| weak wrong voltage, watcher limits far too large | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.5 / 13 | 0.0 / 14 | 9.3 / 41 | 9.3 / 20 | - | fast, lower |
| frozen, stop board stuck at run | 0 | 16 | 0 | 0 | 0 | drive watchdog 16 | 0.3 / 0.5 | 1141 / 1747 | 1208 / 1743 | 1208 / 1743 | - | still, person pushes down |
| frozen, brake does not grip | 0 | 16 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 1030 / 1684 | 1091 / 1679 | 1091 / 1679 | - | still, person pushes down |
| frozen, brake minus switch stuck on | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 16 / 79 | 62 / 165 | 62 / 165 | - | fast, fast down |
| frozen, brake plus switch stuck on | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 16 | 11 / 22 | 11 / 22 | - | fast, lower |
| frozen, joint angle sensor frozen | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 14 | 9.2 / 17 | 9.2 / 17 | - | fast, lower |
| frozen, own watchdog dead, reset lead broken | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.5 / 7.1 | 0.2 / 6.7 | 0.2 / 6.7 | - | slow, lower onto a table |
| strong wrong voltage, output stage ignores off | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.3 / 0.3 | 0.0 / 14 | 9.2 / 18 | 9.2 / 18 | - | slow, creep down |
| strong wrong voltage, reset lead broken | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.2 / 0.3 | 0.0 / 14 | 9.5 / 18 | 9.5 / 18 | - | fast, lower |
| program frozen at full voltage, own watchdog dead, reset lead broken | 16 | 0 | 0 | 0 | 0 | health timer 16 | 0.2 / 0.2 | 0.0 / 18 | 10 / 23 | 10 / 23 | - | slow, creep down |
| strong wrong voltage, joint angle sensor frozen | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.3 / 0.3 | 0.0 / 15 | 9.0 / 18 | 9.0 / 18 | - | fast, lower |
| weak wrong voltage, watcher dead | 16 | 0 | 0 | 0 | 0 | stop wire 16 | 0.1 / 0.3 | 0.0 / 14 | 9.2 / 17 | 9.2 / 17 | - | slow, creep down |
| weak wrong voltage, joint angle sensor frozen | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.3 / 1.4 | 0.0 / 14 | 9.5 / 17 | 9.5 / 17 | - | fast, lower |
| motor angle frozen, one current sensor dead | 14 | 0 | 2 | 0 | 0 | drive error check 9, watcher 5 | 14 / 146 | 1.0 / 56 | 14 / 52 | 13 / 52 | 3.1 | slow, creep down |
| motor angle slipped, joint angle sensor frozen | 16 | 0 | 0 | 0 | 0 | drive error check 12, watcher 4 | 3.0 / 143 | 2.2 / 54 | 15 / 55 | 15 / 55 | - | slow, creep down |
| gear slips, joint angle sensor frozen | 1 | 7 | 8 | 0 | 0 | watcher 8 | 4.4 / 121 | 894 / 1824 | 900 / 1380 | 900 / 1380 | 1814 | fast, fast down |
| drive supply wire cut, brake weak | 12 | 2 | 1 | 1 | 0 | health timer 14 | 106 / 364 | 13 / 152 | 17 / 310 | 15 / 310 | 4.4 | fast, fast down |
| neighbours brake, battery refuses, clamp dead | 13 | 0 | 0 | 3 | 0 | drive error check 7, watcher 6 | 3.5 / 358 | 0.0 / 14 | 8.1 / 82 | 2.0 / 24 | 1.8 | fast, lower |
| **during a stop** | | | | | | | | | | | | |
| drive program frozen, during a planned stop | 16 | 0 | 0 | 0 | 0 | watcher 16 | 3.4 / 3.8 | 0.9 / 5.7 | 1.8 / 5.3 | 1.8 / 5.3 | - | fast, lower |
| program frozen at full voltage, during a planned stop | 16 | 0 | 0 | 0 | 0 | branch board 15, watcher 1 | 0.3 / 3.3 | 1.1 / 7.2 | 3.0 / 7.1 | 3.0 / 7.1 | - | fast, lower |
| strong wrong voltage, during a planned stop | 16 | 0 | 0 | 0 | 0 | drive error check 16 | 0.3 / 0.4 | 0.7 / 6.0 | 1.6 / 5.8 | 1.6 / 5.8 | - | fast, lower |
| motor angle sensor frozen, during a planned stop | 16 | 0 | 0 | 0 | 0 | drive error check 1 | 8.3 / 8.3 | 0.1 / 7.3 | 0.2 / 3.0 | 0.2 / 3.0 | - | fast, lower |
| battery lost, during a planned stop | 16 | 0 | 0 | 0 | 0 | watcher 16 | 35 / 93 | 0.3 / 10 | 0.0 / 0.1 | 0.0 / 0.1 | - | fast, raise |
| stop board loses power, during a planned stop | 16 | 0 | 0 | 0 | 0 | alive timer 16 | 2.9 / 3.6 | 1.0 / 5.7 | 1.9 / 5.6 | 1.9 / 5.6 | - | fast, lower |
| clamp dead while neighbours brake, during a planned stop | 16 | 0 | 0 | 0 | 0 | nobody | - | 0.3 / 10 | 0.0 / 0.0 | 0.0 / 0.0 | - | fast, knock while lifting |

With 16 machines, even a fault that was handled 16 times out of 16 may still go wrong on 17 % of machines (exact limit, 95 %).

## Which part acted

| Part | First | Acted at all |
|---|---:|---:|
| drive error check (the drive's own error checks, its current check among them) | 274 | 311 |
| drive watchdog (the drive's own watchdog, or a switch-off whose error code nobody read any more) | 43 | 197 |
| permission (the permission to move ran out inside the drive) | 27 | 43 |
| health timer (timer chip on the health wire) | 251 | 638 |
| watcher (program of the stop board) | 413 | 1015 |
| stop wire (the drive let go because its stop wire opened) | 37 | 161 |
| alive timer (timer chip that watches the board's own program) | 48 | 96 |
| branch board (supply switch) | 37 | 836 |
| fault itself (the fault took the power or the program away) | 0 | 92 |

## Moving fast, slowly or not at all when it struck

| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| still | 524 | 16 | 394 | 34 | 51 | 45 | 3731 | 9.3 / 3727 |
| slow | 460 | 5 | 359 | 34 | 31 | 36 | 1473 | 2.3 / 1473 |
| fast | 552 | 6 | 448 | 40 | 29 | 35 | 1298 | 0.0 / 1542 |

## Healthy work: 1 of 28 machines were stopped for nothing

392 runs, 0.122 simulated hours, 1 runs stopped. Exact limits by machine, each 95 %: between 0 and 16 % of machines are stopped at least once in 15 s of this work, which is 0 to 40 stops an hour. **So few hours cannot show a low rate.** Waiting before the first move or push left out: 200 s of real work, the holding jobs not counted. Contact jobs: 1 of 28 machines stopped, 78 s. Free jobs: 0 of 28 machines stopped, 122 s. Worst distance from the plan 38 mm. 0 runs did not do their work, though nobody stopped them.

| Job | Machines stopped | At most, exact 95 % limit |
|---|---:|---:|
| lower | 0 of 28 | 10 % |
| raise | 0 of 28 | 10 % |
| hold | 0 of 28 | 10 % |
| hold hanging | 0 of 28 | 10 % |
| creep down | 0 of 28 | 10 % |
| fast down | 0 of 28 | 10 % |
| fast up | 0 of 28 | 10 % |
| there and back | 0 of 28 | 10 % |
| start and stop | 0 of 28 | 10 % |
| hard work | 0 of 28 | 10 % |
| person pushes down | 0 of 28 | 10 % |
| person lifts | 1 of 28 | 16 % |
| lower onto a table | 0 of 28 | 10 % |
| knock while lifting | 0 of 28 | 10 % |

- Stopped: machine 1022, person lifts, hot, battery low: watcher: joint moves faster than ordered

**Asked for more than the drive can do** (job 'overload', not counted above): 14 of 14 machines were stopped, as they should be. [('watcher: joint moves faster than ordered', 12), ('watcher: joint off its path', 2)]

## Not tested, spoiled or broken down

- not tested, 16 runs, 'level 1 cannot do volts_believed with this library': wrong voltage that the program believes

## What this does not show

- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.
- Faults that are not on the list, and other moments: one moment a machine.
- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.
- Two faults that strike at different times. Pairs strike together.

