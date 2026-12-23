# Level 0 against level 1: same outcome in 52 of 52 fault runs

The maker's compiled firmware on the maker's processor model (level 0) and the same patched source compiled for this computer (level 1), both **executed**, on the same machines, moments and fault values. The joint around them is **OUR SIMULATION**, the same for both, so agreement says nothing about friction or motor data. Stream confirmation, made 2026-12-23 20:13.

The same part acted first in 41 of 52. Where both stopped, the hand's movement differs by 0.6 mm in the middle and 17 mm at most.

| Fault | Machine | Outcome 0 / 1 | First to act 0 / 1 | Noticed, ms | Moved, mm |
|---|---:|---|---|---:|---:|
| motor angle sensor frozen | 0, still | stopped / stopped | watcher / watcher | 86 / 52 | 50 / 49 |
| motor angle sensor frozen | 1, fast | stopped / stopped | drive error check / drive error check | 1.8 / 1.8 | 49 / 49 |
| motor angle sensor frozen | 2, slow | stopped / stopped | watcher / watcher | 41 / 45 | 11 / 15 |
| motor angle sensor frozen | 3, fast | stopped / stopped | drive error check / drive error check | 1.0 / 1.0 | 146 / 147 |
| motor angle sensor slipped | 0, still | stopped / stopped | drive error check / drive error check | 0.7 / 0.6 | 13 / 14 |
| motor angle sensor slipped | 1, fast | stopped / stopped | drive error check / drive error check | 0.3 / 0.5 | 48 / 47 |
| motor angle sensor slipped | 2, slow | stopped / stopped | watcher / drive error check | 72 / 67 | 39 / 37 |
| motor angle sensor slipped | 3, fast | stopped / stopped | drive error check / drive error check | 0.5 / 0.5 | 145 / 146 |
| one current sensor stuck near its end | 0, still | stopped / stopped | drive error check / drive error check | 0.2 / 0.2 | 13 / 14 |
| one current sensor stuck near its end | 1, fast | stopped / stopped | drive error check / drive error check | 0.3 / 0.2 | 47 / 47 |
| one current sensor stuck near its end | 2, slow | stopped / stopped | drive error check / drive error check | 0.3 / 0.2 | 6.6 / 6.5 |
| one current sensor stuck near its end | 3, fast | stopped / stopped | drive error check / drive error check | 0.2 / 0.5 | 145 / 147 |
| weak wrong voltage | 0, still | stopped / stopped | drive error check / drive error check | 0.4 / 0.7 | 13 / 13 |
| weak wrong voltage | 1, fast | stopped / stopped | drive error check / drive error check | 1.3 / 0.5 | 49 / 47 |
| weak wrong voltage | 2, slow | stopped / stopped | drive error check / drive error check | 0.3 / 0.5 | 6.8 / 7.0 |
| weak wrong voltage | 3, fast | stopped / stopped | drive error check / drive error check | 0.2 / 0.4 | 144 / 144 |
| strong wrong voltage | 0, still | stopped / stopped | drive error check / drive error check | 0.2 / 0.2 | 14 / 14 |
| strong wrong voltage | 1, fast | stopped / stopped | drive error check / drive error check | 0.3 / 0.3 | 47 / 46 |
| strong wrong voltage | 2, slow | stopped / stopped | drive error check / drive error check | 0.3 / 0.3 | 6.7 / 6.9 |
| strong wrong voltage | 3, fast | stopped / stopped | drive error check / drive error check | 0.2 / 0.2 | 145 / 146 |
| drive program frozen | 0, still | stopped / stopped | drive watchdog / health timer | 0.2 / 0.2 | 13 / 14 |
| drive program frozen | 1, fast | stopped / stopped | drive watchdog / health timer | 0.0 / 0.2 | 47 / 47 |
| drive program frozen | 2, slow | stopped / stopped | drive watchdog / health timer | 0.3 / 0.2 | 6.6 / 6.5 |
| drive program frozen | 3, fast | stopped / stopped | drive watchdog / health timer | 0.2 / 0.2 | 145 / 145 |
| drive main loop stuck | 0, still | stopped / stopped | watcher / watcher | 10 / 10 | 7.6 / 8.8 |
| drive main loop stuck | 1, fast | stopped / stopped | watcher / watcher | 9.5 / 9.5 | 76 / 76 |
| drive main loop stuck | 2, slow | stopped / stopped | watcher / watcher | 9.0 / 9.0 | 9.5 / 9.5 |
| drive main loop stuck | 3, fast | stopped / stopped | watcher / watcher | 9.0 / 9.0 | 152 / 152 |
| current limit lost and wild orders | 0, still | stopped / stopped | watcher / watcher | 21 / 21 | 53 / 46 |
| current limit lost and wild orders | 1, fast | stopped / stopped | drive error check / drive error check | 17 / 17 | 33 / 33 |
| current limit lost and wild orders | 2, slow | stopped / stopped | watcher / drive error check | 23 / 23 | 91 / 96 |
| current limit lost and wild orders | 3, fast | stopped / stopped | drive error check / drive error check | 16 / 17 | 286 / 296 |
| robot computer silent | 0, still | stopped / stopped | drive watchdog / permission | 20 / 20 | 13 / 15 |
| robot computer silent | 1, fast | stopped / stopped | drive watchdog / permission | 19 / 19 | 82 / 82 |
| robot computer silent | 2, slow | stopped / stopped | drive watchdog / permission | 19 / 18 | 9.5 / 9.5 |
| robot computer silent | 3, fast | stopped / stopped | drive watchdog / permission | 18 / 18 | 188 / 188 |
| battery refuses while neighbours brake | 0, still | no effect / no effect | nobody / nobody | - / - | 36 / 39 |
| battery refuses while neighbours brake | 1, fast | no effect / no effect | nobody / nobody | - / - | 319 / 319 |
| battery refuses while neighbours brake | 2, slow | no effect / no effect | nobody / nobody | - / - | 7.5 / 7.5 |
| battery refuses while neighbours brake | 3, fast | no effect / no effect | nobody / nobody | - / - | 202 / 200 |
| brake weak | 0, still | stopped / stopped | nobody / nobody | - / - | 1.1 / 3.0 |
| brake weak | 1, fast | stopped / stopped | watcher / nobody | 133 / - | 171 / 165 |
| brake weak | 2, slow | stopped / stopped | nobody / nobody | - / - | 7.5 / 7.4 |
| brake weak | 3, fast | stopped / stopped | watcher / watcher | 141 / 154 | 260 / 243 |
| health wire stuck healthy | 0, still | stopped / stopped | watcher / watcher | 96 / 96 | 0.9 / 2.9 |
| health wire stuck healthy | 1, fast | stopped / stopped | watcher / watcher | 96 / 96 | 164 / 160 |
| health wire stuck healthy | 2, slow | stopped / stopped | watcher / watcher | 96 / 96 | 7.5 / 7.4 |
| health wire stuck healthy | 3, fast | stopped / stopped | watcher / watcher | 96 / 96 | 184 / 179 |
| drive program frozen, during a planned stop | 0, still | stopped / stopped | watcher / watcher | 3.4 / 3.4 | 4.4 / 4.2 |
| drive program frozen, during a planned stop | 1, fast | stopped / stopped | watcher / watcher | 3.5 / 3.5 | 33 / 31 |
| drive program frozen, during a planned stop | 2, slow | stopped / stopped | watcher / watcher | 3.5 / 3.5 | 7.2 / 6.7 |
| drive program frozen, during a planned stop | 3, fast | stopped / stopped | watcher / watcher | 3.5 / 3.5 | 82 / 78 |

Healthy work: stopped at level 0 in 0 and at level 1 in 0 of 14 runs. Furthest from the plan: 36 and 36 mm.

