# Sources for "A supply switch for each joint"

All read on 2026-12-23. **Opened by:** R = a researcher, V = the reviewer, P = the author of the report, who opened it again. "Reader" means a page-to-text tool, which can miss things. Local paths are under `docs/datasheets/library/`, which is outside Git.

## Used in the report

| Source | Where | Supports | Opened | Evidence type |
|---|---|---|---|---|
| TI TPS4811-Q1, SLUSEE5E, [link](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), `tps4811-q1.pdf` | pp. 7, 9, 10, 23–25 | 60 V/µs limit, ±200 µV offset, 1.6 µs, retry and latch, fixed short-circuit delay | R, V, P | maker's specification |
| TI TPS4800-Q1, SLUSEZ1B, [link](https://www.ti.com/lit/ds/symlink/tps4800-q1.pdf), `tps4800-q1.pdf` | pp. 5, 7, 16–19 | 4 µs with timer pin open, retry (equations 6 and 7), latch circuit (equation 8), sense pin ratings | R, V, P | maker's specification |
| TI TPS1685, SLVSHA1D, [link](https://www.ti.com/lit/ds/symlink/tps1685.pdf), `tps1685.pdf` | pp. 6, 7, 11 | Slew limits, input + 0.3 V output limit, 20 A, 214 ns typical | R, V, P | maker's specification |
| TI TPS1689, SLVSHO1B, [link](https://www.ti.com/lit/ds/symlink/tps1689.pdf), `tps1689.pdf` | pp. 6, 7, 12 | 100 V/µs recommended limit, input + 0.3 V, 20 A, 214 ns typical | R, V, P | maker's specification |
| TI CSD19532Q5B, SLPS414B, [link](https://www.ti.com/lit/ds/symlink/csd19532q5b.pdf), `csd19532q5b.pdf` | pp. 1, 3 | 100 V, 400 A pulse for up to 100 µs, body diode voltage | R, V, P | maker's specification |
| Omron G9EN-1, [link](https://www.farnell.com/datasheets/2341341.pdf), `omron_g9en.pdf` | pp. 1–2 | 140 g, 5 W, 20 ms, shock and vibration limits | R, V, P | maker's specification |
| mjbots mjpower-ss launch post, [link](https://blog.mjbots.com/2024/09/19/mjpower-ss/) | whole page | 100 A trip, 4,000 µF, $84 | R, V, P (reader) | vendor claim |
| mjbots power_dist README and drawing, [link](https://github.com/mjbots/power_dist) | README; `hw/mjpower-ss` | 45 A steady, 10–54 V, parts, switch input wiring | R, V (reader) | vendor claim, design files |
| MAB power stage, [link](https://mabrobotics.github.io/MD80-x-CANdle-Documentation/PDS/power_stage.html) | whole page | 10–54 V, 50 A, 10 mF once fully on (about 60 ms after enabling), bus command. No opening time | V, P (reader) | vendor claim |
| "The Red Legs Robot", student report, WPI, 2020, [link](https://digital.wpi.edu/downloads/rf55zb339?locale=en) | pp. 11–12, 26, 28 | Biped with a 3 A fuse per connection and a 30 A master fuse; not all new parts were mounted | P, text searched | user report |
| Sensata GV24 sheet (project copy, not published) | pp. 1–2 | 3,000 A at 400 V for one cycle (p. 1); 12 ms release (p. 2). In [mechanical](mechanical.md), not in the report | R | maker's specification |
| `studies/robotstop/plant.cpp`, `__init__.py`, `hand.py` | lines 18–32; 39–47; 36, 44 | Own cut has no effect; wiring lists; 60 W formula | R, V, P | code reading |
| `studies/short/branch.py` | lines 10–29, 44–46 | Peak supply current, short-circuit formula | R, V, P | code reading, estimate |
| `studies/legratio/points.csv` | M8325s, 15.0, 9 cells, bad day | 56.7 A motor peak and 13.9 A holding, load only, at 15:1 | P | estimate |
| `joint/outside/data.py` | lines 17, 21 | 30 mΩ split 20 + 10; 1.2 mF at each heavy drive; 0.0271 Ω per phase with drive losses | R, V, P | estimate |
| `vendor/moteus/fw/bldc_servo_control.h` | lines 1786–1793 | Overvoltage trip, fault under 4 V | R, V, P | code reading |
| moteus `docs/reference/hardware.md` and fault 34 page | Electrical limits; line 58 | 10–54 V input; at most 4,000 µF on mjbots switches | R, P | maker's specification |
| ROBOTSTOP, STOPBOARD, WHOLELEG, SHORT, ARCHITECTURE, PACKAGE, FAULTTREE, RECOMMENDATION | lines named in the report; WHOLELEG as rewritten at 17:05 | Statements compared | R, V, P | our simulation, estimates |

Studies and joint files are under `independent/commercial/`.

## Used only in the detailed files

| Source | Supports | Opened | Evidence type |
|---|---|---|---|
| TI TPS4810 (SLUSEW1C), TPS4816 (SLUSFM0), TPS1211 (SLUSEQ9E), LM74930 (SNOSDF6), ST VNF1048F (DS13084) | Other driver chips, [silicon](silicon.md) | R, V in part | maker's specification |
| TI TPS4813, TPS1214 | Trip times | R; V did not check | maker's specification |
| TI LM5069 (SNVS452G), TPS2490 (SLVS503F) | Gate pull-down. The TPS2490 has a strong one for shorts and a weak one for commands | R, V; P TPS2490 pp. 6–7 | maker's specification |
| TI SFFS364, SFFS638 | Chip failure rates | R, V; P SFFS364 p. 5 | maker's estimate |
| TI LM5066I, section 8.3.9 | Flag for a shorted transistor | R, V | maker's specification |
| Roboteq HDC24xx sheet, note 3, and support pages | Diode around a fuse; transistors off | R, V in part | maker's specification |
| Control Techniques AN0127 | A fuse per drive on a shared supply | R, V | maker's advice |
| ODrive regen clamp, MAB brake resistor pages | Clamp on the drive side | R, V | maker's specification |
| mayr B.8981.EN, p. 16 | 200 J per stop | R, V | maker's specification |
| Vishay SMCJ and SMBJ sheets, onsemi FDMT80080DC | Surge diodes, 80 V transistor | R; V could not open the SMBJ sheet (document 87606), since stored and confirmed on p. 2 | maker's specification |
| Autoliv PSS-2, p. 1 | One-shot cutter | R, V | maker's specification |
| ABB 1SBC100226M0201, p. 17 | 73% dangerous failures, other contactor types | R, V | maker's specification |
| TI SLLA397; US 8,169,174 | Switches in the motor wires | R, V (patent by reader) | application note, patent |
| TE relay notes, Panasonic, TE HCR sheets | Arcs, coils, 42 V limits | R; V in part | maker's notes |
| Honda US 7,262,574, Sony US 7,023,164, Kawasaki US 12,113,469 | Delayed or softened cuts | R, V (reader, not to the end) | patents |
| TOLEBI, arXiv 2602.05596v1, Table II | Locked beats powerless | R, V | simulation by others |
| Switch quadruped, Barkour, [RB-Y1](https://rainbowrobotics.github.io/rby1-dev/hardware/electrical_part.html) pages | Power boards of other robots | R; V Switch only | project pages |
| Atkeson et al., "What Happened at the DRC" | Time between failures | R, V | user report |
| University of Maryland relay thesis | Contact welding | R, V, abstract only | measured, abstract |

## Not opened, or not to be relied on

- **TI forum threads 1541268, 1548307 and 1519242:** refused. Only search excerpts were seen. The report does not use them.
- **Infineon BTH50030, BTH50015; Analog Devices LTC4368, LTC7001:** refused or no answer. Unverified.
- **Distributor prices:** not confirmed.
- **Chart values read by eye** (hot resistance, relay release, contactor life): not checked again.
- **Web search:** the shared limit ran out for the researchers, the reviewer and the author of the report. "Not found" is therefore weak evidence.
