# Motor heat: every source used

*All read on 2026-12-23. Corrected after the [citation audit](../audit/heat.md). The findings are in [REPORT](REPORT.md).*

**How far to trust "opened".** "Final check" means the agent who wrote the report opened it again. "Review" means the reviewer did. "Research" means only the first researcher did. "Extract" means a tool turned the page into text or a summary, so wording may differ.

## Used for the report's findings

| Source | Part | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) | M8325s 100KV table | 0.083 N·m/A, 24 mΩ, 9.9 µH, 40 / 60 / 80 A, sensor 10k 3435 | Research, review, final check (extract) | Maker's specification |
| [ODrive motor guide](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y) | First tab: M8325s row and cooling note. Tab "Torque derating" | 60 A needs extreme forced air; factors 1, 0.5 and 0.3. The table starts at 0.025 of the speed scale, not at zero | Review, final check (extract) | Maker's specification |
| [Forum topic 6219](https://discourse.odriverobotics.com/t/tip-importance-of-motor-torque-current-derating-to-avoid-overheating/6219) | First post, January 2021 | 70% and 50% cuts; a motor, apparently a D6374, failed without a fan. The poster is not marked as staff | Research, review, final check (extract) | User report |
| [Forum topic 12819](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819) | Posts 1, 3, 4, 8, 10 | 32.0 mΩ, 14.3 µH, cut from 110 to 130 °C, 82 N·m at about 40 A | Research, review (extract) | User report |
| moteus `fw/thermistor.h` at `dfd74db6` | Whole file | Fixed constant 4050; 32-step table | Research, review, final check | Code reading |
| moteus `fw/bldc_servo.cc` | Lines 299-300, 332-333 | Where the motor taper starts; which sensor resistance is used | Final check; 333 also by research and review | Code reading |
| moteus `fw/bldc_servo_control.h` | Lines 1007-1031, 1094-1104, 1464-1484, 1794-1802 | Both tapers share one formula; d and q limits are separate; braking uses negative d; stop above the limit | Research, review, final check (1794-1802 final check only) | Code reading |
| moteus `fw/bldc_servo_structs.h` | Lines 535-548, 566-574, 668-690 | Delivered limits and settings | Research, review, final check | Code reading |
| moteus `docs/mpat.html` | Lines 2566-2586, 2764-2870, 3019-3045, 3108-3137 | Drive heat and cooling tables; three measured motors | Research, review | Maker's measurement |
| moteus `CHANGELOG.md` | Firmware 1.2.0, 2026-11-09 | First version with the junction guard | Research, review | Maker's documentation |
| [moteus change log, current](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md) | Firmware 1.1.2 and 1.2.1 | n1 gate-drive fix; fix for dropped register replies | Second check, corrector (extract) | Maker's documentation |
| [Lee, Pan and Rouse](https://par.nsf.gov/servlets/purl/10297861) | Method in II-C; results in III-C and Table I | U8 as sold: 0.5 / 4.2 K/W. U8 modified by Dephy: 1.1 / 3.5 K/W. Windings averaged, not the hottest one | Research, review | Measured, then fitted |
| [maxon EC 90 flat](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/EC-90-BLDC-MOTOR-SPEC.pdf) | Lines 17-22 and 31, May 2017 | 1.91 and 2.6 K/W, 46 s, 283 s, 125 °C, 600 g | Research, review, final check | Maker's specification |
| [Sandia, 2016](https://www.osti.gov/servlets/purl/1369514) | "Forced Air Convection"; "Enhanced Design Performance" | Fans improved cooling 1.42 times on a finned housing (1.25 to 1.77 W/K) and 1.20 times on a lighter one without the large fins (1.51 to 1.81 W/K) | Research, review | Measured |
| [Arnold N52 sheet](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N52-151021.pdf) | Tables | Strength and heat figures for a plain magnet | Research, review | Maker's specification |

The moteus copy is `independent/commercial/vendor/moteus/`.

## Used in the detailed pages

| Source | Part | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [Azocar and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510) | Discussion (3.9 K/W); Benchtop testing and Fig. 3 (temperatures) | U8 in a knee: 3.9 K/W; winding at 83 and 92 °C | Research, review (extract) | Measured |
| [Hip exoskeleton](https://arxiv.org/pdf/2004.00467) | Section VI-A, Fig. 10 | Motor held still at 7.5 A for 15 minutes. The 17.5 N·m comes from a calibrated torque constant, not a torque sensor | Research, review | Measured; graph read by eye |
| [Urs and others, printed actuators](https://arxiv.org/pdf/2202.12395) | Tables 2 and 3 | 2.27 K/W with fans, as printed. 7.77 without fans is our sum of 1.09 and 6.68 | Research, review | Measured, then fitted |
| [RAIPAL arm](https://arxiv.org/pdf/2611.04334) | Section III-B, Table IV | 1.09 to 2.96 K/W for whole actuators in an arm, not bare motors or hottest windings | Research, review | Measured, then fitted |
| [Esser and others](https://arxiv.org/pdf/2504.17736) | "Thermal Cooling" | 30 to 80 °C in 300 s without fans, 520 s with them | Research | Measured |
| [Chen thesis](https://dspace.mit.edu/entities/publication/16e7da72-f2ee-4ad5-823c-6c0a63b54c99) | Abstract only | 142% of rated current for 56 s | Research, review | Measured |
| [Budapest student research paper, 2023](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf) | Tables 4.1 and 4.3 | Friction 0.102 N·m; old 44 mΩ figure | Research, review | Measured through current |
| Forum topics [12039](https://discourse.odriverobotics.com/t/power-draw-specs-for-low-speed-torque-control/12039), [13205](https://discourse.odriverobotics.com/t/position-hold-torque/13205) | Staff replies | Heat arithmetic; holding advice | Research; 13205 also by review (extract) | Maker's estimate |
| [Hsieh, Yeon and Herr](https://www.mdpi.com/2076-0825/12/8/318) | Published test data, analysed in `EVIDENCE-MOTORS.md` | U8Lite lost 21% of its torque per amp at 49.7 A. This is our calculation, not the paper's statement | Research | Measured by them, calculated by us |
| Arnold [N42](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N42-151021.pdf), [N48H](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N48H-151021.pdf), [N42SH](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N42SH-151021.pdf) sheets | Tables | Other magnet grades | Research; N48H also by review | Maker's specification |
| [supermagnete](https://www.supermagnete.de/eng/physical-magnet-data), [e-magnets UK](https://e-magnetsuk.com/introduction-to-neodymium-magnets/temperature-ratings/) | Grade tables | Sellers' temperature limits: plain 80 °C, H 120 °C, SH 150 °C at both. N52 is 65 °C at the first and 60 °C at the second | Research; the first also by review (extract) | Sellers' specification |
| [Torino, ECCE 2023](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf) | Section II-D | Hot magnets are easier to damage | Research, review | Simulation |
| [Chalmers 2016:1](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf) | Introduction | Damage may feed itself | Research, review | Published reasoning |
| Maker's posts: [ratings](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/), [x1](https://blog.mjbots.com/2025/05/01/moteus-x1/), [gate drive](https://blog.mjbots.com/2020/09/16/optimizing-moteus-fet-drive-strength/) | Whole posts | Drive ratings; 100 °C board; hot gate driver | Research, review (extract) | Maker's specification and measurement |
| [Fan post](https://blog.mjbots.com/2025/07/22/moteus-cooling-fans/) | Whole post | Fan types and pins | Research (extract) | Vendor claim |
| [moteus issue 68](https://github.com/mjbots/moteus/issues/68) | Maintainer's reply | No rating for the whole board | Research, review (extract) | Maker's statement |
| `docs/datasheets/drv8353.pdf` | PDF page 16 | Gate driver limits | Research, review | Maker's specification |
| `docs/datasheets/library/drv8323.pdf` | Thermal lines | Gate driver on the c1 | Research | Maker's specification |
| `docs/datasheets/library/fdmt80080dc.pdf` | Page 1, maximum ratings table | 150 °C junction limit | Research | Maker's specification |

Sources opened but not used, and files that refused us, are listed at the end of each detailed page.

## Our own files read

These are our estimates or simulations, not evidence about a real motor.

- `studies/legratio/points.csv:872-877`: holding currents at 15:1.
- `studies/package/heat.py:18` and `passes.csv`: drive limits used, and arm margins.
- `studies/gearing/catalog.py` and `front.py`: the weight rule, and the standstill factor of 2.
- `revb/profiles.json:6`: the older example motor, 39 mΩ and 30 A. 1.5 × 0.039 × 30² = 53 W.
- `topics/PACKAGE.md`, `LEGRATIO.md`, `THERMAL.md`, `ROBOTPACK.md`, `GEARING.md` and `EVIDENCE-MOTORS.md`.

## Limits of the search

- One extra search for standstill tests of outrunners ran in the final check. It gave no new figure in its results. We did not open the new papers it listed.
- A second search, for tests of the M8325s, was refused because the shared budget was used up.
- The maker's US shop pages refused us.
