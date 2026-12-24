# Sources for the stop-board report

*All read on 2026-12-23.* **Opened by:** R = the writer of [REPORT](REPORT.md), who opened the file again. V = the reviewer. F = a first researcher only. C = the corrector, after the [citation audit](../audit/stopboards.md). "Text" means a text copy of the PDF, so figures were not seen. Paths under `library/` are in `docs/datasheets/library/`, outside Git.

## Makers' documents

| Source | Where | Page or section | Supports | Opened by | Evidence |
|---|---|---|---|---|---|
| TI SN74LVC1G123, SCES586E, March 2024 | [link](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf), `docs/datasheets/sn74lvc1g123.pdf` | Pins p. 3; times p. 7; overview and table 7-1, pp. 12–13 | One edge direction per input; 100–110 µs at 10 kΩ and 10 nF (3) | R (text), V, F | maker's specification |
| TI TPS4811-Q1, SLUSEE5E, April 2026 | [link](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), `library/tps4811-q1.pdf` | p. 7; p. 23 note; pp. 37–39; p. 42 | 60 V/µs, ±0.3 V, precharge stays on, filters on sense pins (4, 6) | R (text), V, F | maker's specification |
| TI TPS4810-Q1, SLUSEW1C, June 2026 | [link](https://www.ti.com/lit/ds/symlink/tps4810-q1.pdf), `library/tps4810-q1.pdf` | Section 5.1; timing table | No speed limit printed; −1 to 100 V between sense pins; 4.3 µs; no current output (4) | R (text) | maker's specification |
| TI TPS4800-Q1, SLUSEZ1B, March 2026 | [link](https://www.ti.com/lit/ds/symlink/tps4800-q1.pdf), `library/tps4800-q1.pdf` | Limits; timing table | Same, 4 µs (4) | R (text search) | maker's specification |
| TI TPS4813-Q1, SLUSF07, December 2024 | [link](https://www.ti.com/lit/ds/symlink/tps4813-q1.pdf), `library/tps4813-q1.pdf` | pp. 5–8 | Same, 4 µs (4) | R (text search), V, F | maker's specification |
| TI TPS4816-Q1, SLUSFM0, May 2025 | [link](https://www.ti.com/lit/ds/symlink/tps4816-q1.pdf), `library/tps4816-q1.pdf` | p. 1; p. 7; p. 11 | Current output with direction; −0.3 to 0.4 V; 5 µs (4) | R (text search), V, F | maker's specification |
| TI LM5013, SNVSCB3 | [link](https://www.ti.com/lit/ds/symlink/lm5013.pdf), `library/lm5013.pdf` | p. 6; p. 7; p. 13 | 3.0 A nominal, 3.5 A maximum; peak limit 3.7 to 5 A. The text on p. 13 says 3.2 A, so the sheet disagrees with itself (10) | R (text), V, F | maker's specification |
| TI TPS1H200A-Q1, SLVSEE0E | [link](https://www.ti.com/lit/ds/symlink/tps1h200a-q1.pdf), `library/tps1h200a-q1.pdf` | p. 4 and note 4; p. 5 | 40 mJ at 13.5 V, 8 mH, 150 °C; clamp at 45 to 65 V (10) | R (text), V, F, C | maker's specification |
| MPS MA600 Rev 1.0 | [product page](https://www.monolithicpower.com/en/products/ma600.html) (did not load for us), [distributor's copy](https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf), `library/angle_ma600_r1.pdf` | Tables 10, 24, 29 | Factory setting without a pulse pin (8). The footer says "proprietary", not confidential | R (text), V, F, C | maker's specification |
| MPS MA600A | – | – | Pulse rate as delivered (8) | Not used: the only sheet we hold is marked confidential | **unverified** |
| mayr ROBA-switch 24 V, B.0181002.EN, September 2022 | [dealer copy](https://hvhindustrial.com/pdfs/Mayr-ROBA-switch-24.pdf), `library/mayr_roba-switch-24.pdf` | pp. 2–5 | 5 A up to 45 °C, 2.5 A at 70 °C, ±20 % holding voltage, warning, one cycle a minute (11) | R (text), V, F, C | maker's specification |
| mayr ROBA-servostop, B.8981.EN, 15/11/2022 | `docs/datasheets/rev-e/mayr8981.pdf`; no public link checked | pp. 15, 18, 20, 22 | 8 V hold, 4 N·m not guaranteed, times, contact gap | R (pp. 15, 20, text), V, F | maker's specification |
| ST STM32G474, DS12288 Rev 6 | [link](https://www.st.com/resource/en/datasheet/stm32g474ve.pdf) | Table 14 p. 82; table 53 p. 127 | 4.0 V on some pins (9); pins that take no injected current | F; V read table 53 only | maker's specification |
| Bourns CSS2H-3920 | [link](https://www.bourns.com/docs/Product-Datasheets/CSS2H-3920.pdf), `library/bourns_css2h-3920.pdf` | p. 1 | Inductance below 3 nH, material R (5). The smaller CSS2H-2512, below 2 nH, is not our part | C, citation auditor | maker's specification |
| TI SN74LVC1G17 | [link](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), `docs/datasheets/sn74lvc1g17.pdf` | p. 6 | Input thresholds (watching 29) | R (text), V, F | maker's specification |
| TI TPS48111 evaluation board, SLUUCK8A | [link](https://ti.com/lit/pdf/sluuck8), `library/ti-sluuck8.pdf` | p. 10, figure 5-9 | A hot short at about 53 A, read by eye | R (text only, no figure), V, F | measured by the maker |
| Sensata GV24 | [distributor's copy](https://assets.rs-online.com/v1678789118/Datasheets/f6335f709bf431fe7393bfa0ceba5ca2.pdf) | pp. 1–2 | Breaks 3,000 A at 400 V, one cycle; 12 ms release; 55 V coil kick ([cutting](cutting.md) 14) | V, F; C read our copy, not the link | maker's specification |
| Vishay V10P10, document 89006 | [link](https://www.vishay.com/docs/89006/v10p10.pdf) | p. 1 | 180 A, 10 ms half wave | V, F | maker's specification |
| Vishay 50013, RH resistors | [link](https://www.vishay.com/docs/50013/rh.pdf) | overload table | Clamp resistor; 12 times for 2 s, only for some values | V, F | maker's specification |
| Eaton 1025, December 2016 | No public link checked; copy in the project's raw data | p. 1 | JJN fuses, 15 to 600 A: 160 V, 20 kA of direct current | F, C (text) | maker's specification |
| Pilz PNOZ s4 (2012); Omron G7S-E; TE SR4; TI TPS3431, TPS3813 | [Pilz](https://www.farnell.com/datasheets/1679412.pdf), [Omron](https://www.farnell.com/datasheets/2015073.pdf), [TE](https://www.farnell.com/datasheets/3626585.pdf), [TPS3431](https://www.ti.com/lit/gpn/TPS3431), [TPS3813](https://www.ti.com/lit/gpn/TPS3813) | named in [relay](relay.md) | Relay and watchdog times | F; V read Omron and TE | maker's specification |

## Guidance, reports and vendor pages

| Source | Where | Supports | Opened by | Evidence |
|---|---|---|---|---|
| DGUV sheet FBHM-005 | [link](https://publikationen.dguv.de/widgets/pdf/download/article/4334), `library/brake_dguv_4334.pdf` (English, behind the link); `library/brake_dguv_fbhm005.pdf` (German original) | Brake test at 1.3 times the load, table 2 | V, F | guidance for industrial machines |
| mjbots power_dist | [link](https://github.com/mjbots/power_dist) | An open supply board, 45 A steady, 90 A peak claimed | V and F, through a page reader | vendor claim |
| TI forum thread 1541268 | [link](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1541268/tps4811-q1-short-circuit-protection-caused-device-failure) | A TPS4811 that failed in a short test | Refused to F and V. [Silicon](../switch/silicon.md) quotes a TI answer that V did not find | user report, **unverified here** |
| Gigavac note AN-003 | – | Coil diode slows a contactor | Nobody. The saved file is an error page | **unverified**, not used |

## Project files

| File | Supports | Opened by | Evidence |
|---|---|---|---|
| `independent/commercial/joint/cases/faults.py`, `level1.py`, `more.cpp`, `play.py`, `backups.py` | The deaf stage is planted with 0; the backup study uses 1 (1) | R | code reading |
| `joint/cases/results/layers-moving-selection.json` | Counted by text search: 32 relay runs without a motor-off time in the four faults, on eight machines. Without the spoiled machine 11: 28 (2). Off times of the deaf-stage rows (1) | R, V, F | our simulation |
| `joint/cases/results/level1-confirmation.md`, `backups.md` | Three deaf-stage faults in the 16-machine table (1) | R, F | our simulation |
| `joint/cases/layers.py`, `scoring.py`, `joint/outside/boards.py`, `joint/host.py` | What the "relay" was; the computer sends only position orders (2) | R, V, F | code reading |
| `studies/stopspec/walk.py`, `limits.json`, `hours.csv` | Reset rules, timer value, hours (2, 3, 11) | R, V (part), F | code reading, estimate |
| `studies/faultwire/patches/0002-health-wire.patch`, `topics/FAULTWIRE.md` 82 | One flip per healthy step; 103 µs longest gap between two flips (3) | R | code reading, vendor code executed |
| `studies/short/branch.py` | Shunt without inductance (5) | F, V | code reading |
| `architecture/supervisor_bom.csv` | Line 4: 0.5 mΩ shunt, CSS2H-3920 (5). Line 16: 24 V after the cut (7) | R, V, F | code reading |
| `topics/STOPBOARD.md`, `VIRTUALJOINT.md`, `SHORT.md`, `LATEST.md`; `ARCHITECTURE.md`, `RECOMMENDATION.md`, `STATUS.md` | The lines named under "Contradictions" | R, by line search | our pages |
| `studies/boardfirmware/fw/stopboard.c` 17, 217; `joint/outside/data.py` 34; `topics/HOLDARM.md` 6 | The program's own 230 µs limit (3); precharge on in normal running (6); 20 kHz (3); blind stop against handover (2) | C | code reading, our simulation |
| [switch/silicon](../switch/silicon.md), [guesses/REPORT](../guesses/REPORT.md) | Sister pages: driver chips, angle chip, brake test | R | secondary |

**Limits.** The writer of the report ran no web search. Page numbers come partly from the first pages, because text copies do not show them all. Every rating that only F opened rests on one reading.
