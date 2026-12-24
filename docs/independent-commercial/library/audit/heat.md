# Citation audit: motor heat

*2026-12-23. Covers [REPORT](../heat/REPORT.md) and [SOURCES](../heat/SOURCES.md). Reading and hand arithmetic only.*

**The sources hold up, with six corrections. One changes a design number.** The report calls 1.42 times "the weakest measured cooling gain". The same paper also measured 1.20 times. Nothing in findings 1 to 9 needs a new number.

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 65 | 59 | 6 | 0 |

*One count is one place cited: a page, a tab, a table or a line range. "Wrong" includes a right number with the wrong place or label. Of the six, one is a wrong number, two are wrong claims, and three are wrong places or labels.*

## The six to fix, with replacement wording

**1. REPORT, "Objections rejected", last bullet (row 23). Wrong number.**
- *Problem:* [Sandia](https://www.osti.gov/servlets/purl/1369514) tested two motor housings with fans. The finned one went from 1.25 to 1.77 W/K, which is 1.42 times. The lighter one without fins went from 1.51 to 1.81 W/K ("Enhanced Design Performance"), which is 1.20 times.
- *By hand:* current rises with the square root of cooling. √1.42 = 1.19 and √1.20 = 1.10.
- *Replace with:* "*Motor airflow is worth 1.7 times the current.* The two fan tests in the Sandia paper improved cooling 1.42 and 1.20 times. That gives only about 1.2 and 1.1 times the current."
- *Also in SOURCES, Sandia row, "Supports":* "Fans improved cooling 1.42 times on a finned housing (1.25 to 1.77 W/K) and 1.20 times on one without fins (1.51 to 1.81 W/K)".
- *Knock-on:* `heat/similar.md:37` says the weakest gain is about 30% less resistance, the amount 13:1 needs (`topics/PACKAGE.md:110`). At 1.20 times it is only 17% less, which is not enough.

**2. SOURCES, e-magnets UK (row 39). Wrong claim.**
- *Problem:* the row says temperature limits differ by seller. The two pages agree on H (120 °C), SH (150 °C) and plain grades (80 °C). They differ only on N52: 65 °C against 60 °C.
- *Replace "Supports" with:* "Sellers' temperature limits: plain 80 °C, H 120 °C, SH 150 °C at both. N52 is 65 °C at one and 60 °C at the other".
- *Knock-on:* `heat/magnets.md:158` says the second seller lists 100 °C for H and 120 °C for SH. Those are its M and H rows. The table was read one row off.

**3. SOURCES, Hsieh, Yeon and Herr (row 34). Wrong claim.**
- *Problem:* we found no torque-loss figure in the paper's text, in two passes through a text extractor. The 21% is our own analysis of the authors' published data, in `EVIDENCE-MOTORS.md:29-38`.
- *Replace the row with:* "Hsieh, Yeon and Herr | Published test data, analysed in `EVIDENCE-MOTORS.md` | U8Lite lost 21% of its torque per amp at 49.7 A. This is our calculation, not the paper's statement | Research | Measured by them, calculated by us".

**4. SOURCES, Azocar and others (row 25). Wrong place.**
- *Problem:* "Benchtop testing" gives the winding temperatures, 83 and 92 °C. The 3.9 K/W is in the Discussion.
- *Replace "Part" with:* "Discussion (3.9 K/W); Benchtop testing and Fig. 3 (temperatures)".

**5. SOURCES, "Budapest thesis, 2023" (row 31). Wrong label.**
- *Problem:* the title page names a second-semester MSc student and a supervisor, but does not call it a thesis. Its code folder is named for a student research contest (TDK).
- *Replace the link text with:* "Budapest student research paper, 2023". Both numbers are right.

**6. SOURCES, `fdmt80080dc.pdf` (row 49). Wrong place.**
- *Problem:* the 150 °C limit is in the maximum ratings table. The thermal table holds only resistances.
- *Replace "Part" with:* "Page 1, maximum ratings table".

## Right, but worth a clearer line

- **Lee, Pan and Rouse (row 20).** The second pair, 1.1 and 3.5 K/W, is a version of the U8 modified by another company. *Suggested:* "U8 as sold: 0.5 / 4.2 K/W. U8 modified by Dephy: 1.1 / 3.5 K/W". The method is in II-C and the results are in III-C.
- **Forum topic 6219 (row 4).** The post says "a motor rated at 70A ~ish" melted. It names the D6374 a little earlier, for the same kind of test. *Suggested:* "a motor, apparently a D6374, failed without a fan".
- **Urs and others (row 27).** The paper prints 2.27 with fans. The 7.77 is our sum of 1.09 and 6.68, without fans.
- **RAIPAL arm (row 28).** The figures are for whole actuators in an arm, not bare motors or hottest windings.
- **Hip exoskeleton (row 26).** The motor was held still at 7.5 A for 15 minutes. The 17.5 N·m comes from a calibrated torque constant, not a torque sensor.
- **Esser and others (row 29).** 300 s is without fans and 520 s is with them. The row does not say which.

## Every citation

*"Direct" means we read the file or its extracted text. "Extract" means a tool summarised the web page, so exact wording is less certain.*

### Outside sources and vendor code

| # | Citation | What we found | Read | Result |
|---:|---|---|---|---|
| 1 | [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV | 0.083 N·m/A, 24 mΩ, 9.9 µH, 40 A free air, 60 A forced air, 80 A for 3 s, "NTC 10k 3435" | Extract | Right |
| 2 | [Motor guide](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y), first tab | M8325s at 60 A; ratings need extremely good forced air | Extract | Right |
| 3 | Same, "Torque derating" tab | Factors 1, 0.5 and 0.3, starting at 0.025 of the speed scale | Extract | Right |
| 4 | [Topic 6219](https://discourse.odriverobotics.com/t/tip-importance-of-motor-torque-current-derating-to-avoid-overheating/6219) | 70% and 50% cuts, January 2021, no staff mark | Extract | Right, see note |
| 5 | [Topic 12819](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819), posts 1, 3, 4, 8, 10 | 32.0 mΩ, 14.34 µH, 110 to 130 °C (post 8); 82 N·m at about 40 A (post 10) | Extract | Right |
| 6 | moteus `thermistor.h` | Constant 4050, 32 steps. Hand sums repeat: 110 °C reads 95, stop acts at 127 | Direct | Right |
| 7 | `bldc_servo.cc:299-300, 332-333` | Taper start; motor sensor resistance setting | Direct | Right |
| 8 | `bldc_servo_control.h:1007-1031` | Taper formula, shared by motor and drive | Direct | Right |
| 9 | Same, 1094-1104 | The two current parts are limited separately | Direct | Right |
| 10 | Same, 1464-1484 | Voltage braking uses negative d current | Direct | Right |
| 11 | Same, 1794-1802 | Fault above the motor limit | Direct | Right |
| 12 | `bldc_servo_structs.h:535-548` | Board fault limits and margins | Direct | Right |
| 13 | Same, 566-574 and 570 | Sensor 10,000 Ω and 20 °C margin as delivered | Direct | Right |
| 14 | Same, 668-690 | 100, 20 and 120 A; −20 and −3 A at the end of the taper | Direct | Right |
| 15 | `mpat.html:2566-2586` | c1 heat and cooling | Direct | Right |
| 16 | Same, 2764-2870 | Three motors with dated heat tests. A fourth is marked as assumed | Direct | Right |
| 17 | Same, 3019-3045 | n1: 11.7 K/W bare, 4.1 with 5 V fan. The 9.6, 7.4 and 1.7 A repeat by hand | Direct | Right |
| 18 | Same, 3108-3137 | x1: 8.1 bare, 2.1 with 12 V fan | Direct | Right |
| 19 | `CHANGELOG.md`, 1.2.0, 2026-11-09 | Adds the junction estimate | Direct | Right |
| 20 | [Lee, Pan and Rouse](https://par.nsf.gov/servlets/purl/10297861), Table I | 0.5 / 4.2 and 1.1 / 3.5 K/W | Direct | Right, see note |
| 21 | [maxon EC 90 flat](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/EC-90-BLDC-MOTOR-SPEC.pdf), lines 17-22, 31 | 1.91, 2.6 K/W, 46 s, 283 s, 125 °C, 600 g, May 2017 | Direct | Right |
| 22 | [Sandia](https://www.osti.gov/servlets/purl/1369514) in SOURCES | 1.25 to 1.77 W/K with fans | Direct | Right, incomplete |
| 23 | Sandia figure in REPORT, "weakest" | The same paper has 1.20 | Direct | **Wrong**, fix 1 |
| 24 | [Arnold N52](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N52-151021.pdf) | 1.45 T, 875 kA/m, −0.12 and −0.62% per °C, measured from 20 to 60 °C | Direct | Right |
| 25 | [Azocar and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510) ([DOI](https://doi.org/10.1038/s41551-020-00619-3), text from PubMed) | 3.9 K/W is in the Discussion | Direct | **Wrong** place, fix 4 |
| 26 | [Hip exoskeleton](https://arxiv.org/pdf/2004.00467), VI-A, Fig. 10 | 7.5 A held 15 minutes, 22 °C air | Direct, graph not re-read | Right, see note |
| 27 | [Urs and others](https://arxiv.org/pdf/2202.12395), Tables 2 and 3 | 1.09 + 6.68 without fans, 2.27 with | Direct | Right, see note |
| 28 | [RAIPAL arm](https://arxiv.org/pdf/2611.04334), III-B, Table IV | 1.09 to 2.96 K/W, 20 °C air | Direct | Right, see note |
| 29 | [Esser and others](https://arxiv.org/pdf/2504.17736) | 300 s and 520 s, 30 to 80 °C | Direct | Right, see note |
| 30 | [Chen thesis](https://dspace.mit.edu/entities/publication/16e7da72-f2ee-4ad5-823c-6c0a63b54c99), abstract | 142% for up to 56 s, U8 motor. The page prints a limit of 550 °C, probably a slip | Extract | Right |
| 31 | [Budapest paper](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf), Tables 4.1 and 4.3 | 44 mΩ and 0.102 N·m | Direct | **Wrong** label, fix 5 |
| 32 | [Topic 12039](https://discourse.odriverobotics.com/t/power-draw-specs-for-low-speed-torque-control/12039) | Staff account; 67.7 W at 43.37 A | Extract | Right |
| 33 | [Topic 13205](https://discourse.odriverobotics.com/t/position-hold-torque/13205) | Staff account; holding advice, with air through the motor | Extract | Right |
| 34 | [Hsieh, Yeon and Herr](https://www.mdpi.com/2076-0825/12/8/318) | No torque-loss figure found | Extract, twice | **Wrong**, fix 3 |
| 35 | [Arnold N42](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N42-151021.pdf) | 1.315 T, 955 kA/m | Direct | Right |
| 36 | [Arnold N48H](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N48H-151021.pdf) | 1.390 T, 1,273 kA/m | Direct | Right |
| 37 | [Arnold N42SH](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N42SH-151021.pdf) | 1.310 T, 1,592 kA/m | Direct | Right |
| 38 | [supermagnete](https://www.supermagnete.de/eng/physical-magnet-data) | N42 80, N52 65, 48H 120, SH 150 °C | Extract | Right |
| 39 | [e-magnets UK](https://e-magnetsuk.com/introduction-to-neodymium-magnets/temperature-ratings/) | Plain 80, N52 60, M 100, H 120, SH 150 °C | Extract, twice | **Wrong**, fix 2 |
| 40 | [Torino, ECCE 2023](https://iris.polito.it/bitstream/11583/2985704/1/ECCE2023_safeStateModes.pdf), II-D | True for neodymium magnets. Ferrite is the opposite | Direct | Right |
| 41 | [Chalmers 2016:1](https://publications.lib.chalmers.se/records/fulltext/248962/local_248962.pdf) | Says damage may amplify itself | Direct | Right |
| 42 | [Ratings post](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/) | c1 5 / 15, n1 9 / 26, x1 25 / 62 A at 24 V | Extract | Right |
| 43 | [x1 post](https://blog.mjbots.com/2025/05/01/moteus-x1/) | Board rated up to 100 °C | Extract | Right |
| 44 | [Gate drive post](https://blog.mjbots.com/2020/09/16/optimizing-moteus-fet-drive-strength/) | Driver 73 °C, switches 64 °C, at 24 V and 8 A | Extract | Right |
| 45 | [Fan post](https://blog.mjbots.com/2025/07/22/moteus-cooling-fans/) | Fan types and pins; about double the current | Extract | Right |
| 46 | [moteus issue 68](https://github.com/mjbots/moteus/issues/68) | Parts −40 to 85 °C, no board rating | Extract | Right |
| 47 | `drv8353.pdf`, PDF page 16 | Warns at 130 to 170 °C, stops at 150 to 190 °C | Direct | Right |
| 48 | `drv8323.pdf`, thermal lines | Warns at 130 to 165 °C, stops at 150 to 185 °C | Direct | Right |
| 49 | `fdmt80080dc.pdf` | 150 °C, in the maximum ratings table | Direct | **Wrong** place, fix 6 |

### Our own files

| # | Citation | What we found | Result |
|---:|---|---|---|
| 50 | `studies/legratio/points.csv:872-877` | 16.1, 20.3 and 15.5 A at 15:1, 20 kHz | Right |
| 51 | `studies/package/heat.py:18` | 120, 100 and 20 A | Right |
| 52 | `studies/package/passes.csv` | n1 with fan at 14:1: 4.5 A expected, 6.0 A bad day | Right |
| 53 | `studies/gearing/catalog.py:27` | The weight rule for cooling | Right |
| 54 | `studies/gearing/front.py` | Standstill factor of 2 | Right |
| 55 | `revb/profiles.json:6` | 39 mΩ and 30 A, so 53 W | Right |
| 56 | `topics/PACKAGE.md:23` | 13.8 A on the n1 | Right |
| 57 | `topics/PACKAGE.md:24` | Firmware 1.1 or newer | Right |
| 58 | `topics/PACKAGE.md:111` | Winding cooled 20% worse | Right |
| 59 | `topics/PACKAGE.md:136` | 60, 20 and 5 A | Right |
| 60 | `topics/PACKAGE.md:153` | 110 °C, cutting 20 °C earlier | Right |
| 61 | `topics/ROBOTPACK.md:181` | 13.8 A | Right |
| 62 | `topics/THERMAL.md:13` | 60 A cut from about 126 °C | Right |
| 63 | `topics/THERMAL.md:101` | 53 W at 30 A | Right |
| 64 | `topics/LEGRATIO.md:71` | The torque-loss row | Right |
| 65 | `EVIDENCE-MOTORS.md:44` | Asks for 57.83 A; torque loss still open | Right |

## Other checks

- **Confidential sources:** none found. We searched the text of the PDFs we opened directly for confidentiality markings.
- **Private details:** a search of the heat folder for home paths and the owner's name found none.
- **Quotes:** neither page quotes an outside source at length.
- **Links:** every web link in both files opened today. The mjbots blog and PubMed Central each failed once and worked by another try or route.

## What this audit does not cover

- The detailed pages, except where a wrong citation led back to them. One slip seen in passing: `heat/similar.md`, finding 9, cites RAIPAL section III-A. It is III-B.
- Whether the project's simulations are right. We checked only that the cited lines say what the report says.
- The scaling to 840 g. It is the project's estimate, and no source states it.
