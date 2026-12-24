# Sources of the guess register

All read 2026-12-23. **Opened** says who opened it: *R* a researcher, *V* the reviewer, *F* the writer of the final [report](REPORT.md). "Reader" means through a page-summarising tool, not by eye. "Text" means text taken from the PDF. Paths starting with `docs/` are local copies outside Git.

## Makers' documents

| Source | Section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| mayr B.8981.EN, 23/11/2023, `docs/datasheets/revc/mayr-8981.pdf` | p. 15 notes 1 to 3; p. 18 | Torque not guaranteed; hot reductions; mean times; typical ±20 % | R, V, F, text | maker's specification |
| mayr B.8981.EN, 15/11/2022, `docs/datasheets/rev-e/mayr8981.pdf` | whole text searched | Same times; the ±20 % sentence is absent | R, V, F, text | maker's specification |
| mayr static brake test note, `docs/datasheets/library/brake_mayr_statictest_en.pdf` | both pages | Factor 1 to 1.3; 1.25 margin; 5° of rotor turn; hold 1 to 5 s | R, V, F, text | maker's recommendation |
| Kendrion INTORQ BFK458, BA 14.0168, `docs/datasheets/library/brake_intorq_bfk458.pdf` | p. 19; p. 29 Tab. 10 | Another 4 N·m brake: 28 ms; holding brakes need reactivation | R; V for p. 29 | maker's specification |
| Kendrion BA 86 611..H00, `docs/datasheets/library/brake_kendrion_pm_ba.pdf` | pp. 10, 11 | Torque loss after storage, permanent-magnet type | R only | maker's specification |
| MPS MA600 Rev. 1.0, `docs/datasheets/library/angle_ma600_r1.pdf` | p. 7; Tables 10, 24, 29 | Factory pulse rate 1 kHz, but no pin carries the pulse signal as delivered; noise | R, V, F, text | maker's specification |
| TI SN74LVC1G123, `docs/datasheets/library/sn74lvc1g123.pdf` | 5.8, 5.9 | Timer limits at listed parts | R, V | maker's specification |
| TI DRV8353, SLVSDY6A | current amplifier table; pp. 13, 36, 37 | Gain 19.4 to 20.6 V/V; drift; gate timing | R; V for the amplifier | maker's specification |
| TI BQ76952, `docs/datasheets/library/bq76952.pdf` | V(OVP), V(OVP_DLY) | Overvoltage range and delay | R, V; F for the delay | maker's specification |
| [onsemi FDMT80080DC](https://www.onsemi.com/pdf/datasheet/fdmt80080dc-d.pdf) | pp. 1 to 3 | Diode 0.8 V typical at 36 A; gate charge | R, V | maker's specification |
| TI CSD19532Q5B, `docs/datasheets/library/csd19532q5b.pdf` | diode voltage | 0.8 V typical at 17 A | R only | maker's specification |
| [Vishay SMCJ](https://www.vishay.com/docs/88394/smcj.pdf) | p. 2 | Diode start voltage and warming | R only | maker's specification |
| Molicel P45B product sheet 1.2, `docs/datasheets/library/cells_molicel_p45b.pdf` | one page | 15 mΩ DC; 13.5 A charge; 0 to 60 °C charge; 70 g | V, F, text | maker's specification |
| Neugart PLE catalogue, `docs/datasheets/revc/ple.pdf` | p. 20 | Idle torque and stiffness of a steel gear | R, V, text | maker's specification |
| [LAPP SERVO FD 796 CP](https://asset.conrad.com/media10/add/160267/c1/-/en/000608082DS02/podatkovna-tablica-608082-lapp-oelflex-servo-fd-796-cp-vod-za-servo-4-g-150-mm-narancasta-27950-1-roba-na-metre.pdf) | mutual capacity | At most 150 pF/m for 1.5 to 6 mm², 300 pF/m for 10 to 50 mm², at 800 Hz | R only | maker's specification |
| [Beckhoff AX5000, motor cables](https://infosys.beckhoff.com/content/1033/ax5000_usermanual/13129602571.html) | capacitance table | 150 pF/m; column not named | R, V, reader | maker's specification |
| [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) | M8325s | 24 mΩ, 0.083 N·m/A, 40/60 A, 80 A for 3 s. No inertia, drag or winding limit | R, V, F, reader | maker's specification |
| [REV kit page](https://www.revrobotics.com/rev-25-2109/) | parts list | Shaft 3.000 in, 27 g. No material, play, stiffness or efficiency | F, reader | maker's specification |
| [REV shaft page](https://revrobotics.com/.5in-Rounded-Hex-Shafts) | specifications | Hex shafts are aluminium 7075 | corrector, reader | maker's specification |
| [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) | whole page | Standing loads only | R, V, reader | maker's specification |

## Published measurements and guidance

| Source | Section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| [Nesler and others, arXiv 2110.01562](https://arxiv.org/abs/2110.01562) | III-B, III-C | Friction of one AK80-9 with its motor | R; V by reader | measured |
| [Capler-Leg, arXiv 1806.10632](https://arxiv.org/abs/1806.10632) | III, IV | 1,614 N·m/rad was calculated, cable drive | R, V | published calculation |
| [COMPAct, arXiv 2510.07197](https://arxiv.org/abs/2510.07197) | Table II | Printed gears, 202 and 243 N·m/rad | R; V by reader | measured |
| [BiPathCPG, arXiv 2611.24142](https://arxiv.org/abs/2611.24142) | Table II | Printed gears, 822 and 1,394 N·m/rad | R, V, reader | measured |
| [Push study, Human Factors 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC6774193). According to PubMed: [DOI](https://doi.org/10.1518/001872008X250692) | method, Table 2 | 113 and 136 N for men; maximum effort for 5 s along a gripped handle. Grip set the limit, not strength | R, V, F, reader | measured |
| [Linux timing, arXiv 2604.19275](https://arxiv.org/html/2604.19275) | Table 4 | Raspberry Pi 5, 10,000 turns of 4 ms. Heavy load: worst 9.4 ms with the ordinary scheduler, 1.8 ms with real-time scheduling | R, V, reader | measured |
| [arXiv 2603.07442](https://arxiv.org/html/2603.07442v1) | III, IV | Small jitter with isolated cores | R only, reader | measured |
| [mjbots blog, 2020-06-26](https://blog.mjbots.com/2020/06/26/measuring-the-pi3hat-r4-2-performance/) | whole post | About 0.74 ms for 12 drives | R only, reader | vendor claim |
| [Jumping robot, arXiv 2602.22118](https://arxiv.org/html/2602.22118) | electronics, table jumps | 20 V sag at about 4.5 kW; protection limits raised. Last sixth not read | R, V, F, reader | measured |
| [Go2 heat and battery, arXiv 2611.22231](https://arxiv.org/pdf/2611.22231) | Table II | 1.90 W quiescent power an actuator | R, V, text | fitted by the authors to measured temperatures |
| DGUV FBHM-005, `docs/datasheets/library/brake_dguv_fbhm005.pdf`, 17.08.2021, German copy | pp. 9 and 10, points 2.2 and 2.3 (both on p. 9 of the English edition) | Test at 1.3 times the load, every 8 hours or shift | R, V, F, text | published guidance |
| [Forum thread, post 154](https://www.chiefdelphi.com/t/the-thrifty-bot-2025-2026-product-releases-updates/505971?page=8) | posts 151, 154 | 2.0° of play when new, 25:1; about 15° after hard use, cause doubted | F, reader | user report |

## Vendor code

Local copy of moteus, commit `dfd74db`, under `independent/commercial/vendor/moteus/`.

| File | Supports | Opened | Evidence type |
|---|---|---|---|
| `fw/test/simulation_fixture.h` 201, 238; `simulation_test.cc` 1352 | Optional noise of 0.36 A RMS a phase; off by default, on in one test | R, V, F | vendor claim |
| `fw/moteus_hw.cc` 598 to 604, `fw/fet_thermal_model.h` | Dead time figure raised as a margin | R, V; F for the comment | code reading |
| `docs/mpat.html` | Drag of three motors and one rotor inertia are used here | R, V | vendor claim |
| `docs/troubleshooting/overvoltage-fault-34.md` 58 | 4,000 µF limit with the maker's power boards | R, V, F | maker's specification |
| `hw/x1/bulk_capacitance.kicad_sch` | 36 capacitors of 4.7 µF | R, V | maker's schematic |
| `docs/reference/hardware.md` | Voltage and current limits | R, F | maker's specification |

## Our own files

Under `independent/commercial/` unless noted. Everything they contain is our simulation, estimate or choice.

- Opened again for the report: `joint/SPEC.md`, `joint/outside/PARTS.md`, `data.py`, `boards.py`, `brake.py`, `sensors.py`, `joint/host.py`, `joint/cases/work.py`, `studies/watcher/watcher.c`, `studies/benchday/marks.json`, `studies/reveinjoint/CONDITIONS.md`, `reve/lab/landing.py` (repository root).
- Pages, whole: VIRTUALJOINT. In part: STOPBOARD, BENCHDAY, WATCHMORE, CAPSTONE, PACKAGE, REVEINJOINT, ROBOTPACK, RECOMMENDATION.
- Neighbouring library files, in part: [kit](../gears/kit.md), [play](../gears/play.md), [friction](../gears/friction.md). Their own review was not finished when we read them.

## Not opened, so not relied on

- The spreadsheet with 1.0e-4 kg·m² for the M8325s rotor: seen only in search results.
- The forum post behind the 2 V gate threshold: search summary only.
- The product page of the kit's shaft alone: not found (404).
- [MIT thesis on legged-robot battery packs](https://dspace.mit.edu/handle/1721.1/159094): abstract only. Best lead for pack resistance.
- Vishay WSLF shunt and Murata capacitor data sheets.

**Set aside:** MPS MA600A. The only sheet found is marked confidential, so nothing from it is used. The factory settings of the MA600A are unverified.

Corrected after the citation audit, 2026-12-23. The corrector reopened the MA600, DGUV, LAPP and MOSFET sheets, the Linux and Go2 papers, the maker's blog, the shaft page and the vendor code named above.
