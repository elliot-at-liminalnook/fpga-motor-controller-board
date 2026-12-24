# True angle at start: sources

*All read on 2026-12-23. Corrected after a citation audit.* "Report" means that the writer of [REPORT](REPORT.md) opened it. "Research" and "review" mean that the authors of the earlier files say they opened it. "Correction" means that the page was opened again for the corrected report. Web pages came through a text extractor, so check exact wording before a design uses it. Local PDFs lie in `docs/datasheets/library/`, outside Git.

## Used in the report

| Source | Where | Supports | Opened by | Type |
|---|---|---|---|---|
| [Yaskawa MH24 manual](https://www.manualslib.com/manual/2308564/Yaskawa-Mh24.html?page=70) | p. 70. p. 71: position check after the alarm | Turn count compared at power-on, alarm 4107 | Report, research, review; p. 70 correction | Maker's specification |
| Siemens 840D sl Safety Integrated, 12/2017 | [p. 91](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=91): stored stop position and window. [p. 92](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=92): a person confirms, for example at a mark. [p. 366](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=366): what the tolerance must cover, and its default | Comparison at power-on | Research, review, correction; p. 91 report | Maker's specification |
| [Siemens, 09/2011 edition](https://cache.industry.siemens.com/dl/files/559/57024559/att_103854/v1/FBSIsl_0911_en.pdf) | p. 8-391 | Machine data 36944: default 0.01, unit mm or degrees | Correction | Maker's specification |
| [Forum thread 18694](https://forum.universal-robots.com/t/axis-3-absolute-position-offset-by-360deg-after-power-loss/18694) | Whole thread | Warning accepted, axis 360° out, file held −1 turn | Report, research, review | User report |
| [Spot `spot_check.proto`](https://github.com/boston-dynamics/spot-sdk/blob/master/protos/bosdyn/api/spot/spot_check.proto) | `JointKinematicCheckResult` | Error for shifted end stops | Report, research, review | Maker's interface file |
| [mayr static brake test sheet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf) | p. 1, table of permitted angle | 5° of rotor turn, plus play and twist. General sheet, not size 80 | Report, correction (local copy) | Maker's specification |
| [MPS MA600 Rev. 1.0](https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf), distributor's copy. Footer says "proprietary", not confidential | p. 7, 24, 25, 34, 36 (13, 26: review, research) | Error, drift, pulse rate, delivered settings | Report, research, review, correction | Maker's specification |
| [ams AS5047P](https://www.infineon.com/row/public/documents/24/49/infineon-as5047p-datasheet-en.pdf) | p. 3, 9 | ±1.2°, field range | Report, research, review, correction | Maker's specification |
| [Vishay RAIK060](https://www.vishay.com/docs/32602/raik060.pdf) | p. 9, 14 | Rotor screws; ±90° allowed while off | Report, research, review; p. 9 correction | Maker's specification |
| [ADI ADMT4000 Rev. A](https://farnell.com/datasheets/4426417.pdf), distributor's copy | p. 3, 16, 18 | 0 to 46 turns; counts while powered down; no fault flag past its range; 16 to 31 mT; reset | Report, research, review, correction (local copy) | Maker's specification |
| [Renesas IPS2550](https://www.renesas.com/en/document/dst/ips2550-datasheet) | p. 11 | ±0.1%, ±0.2% near supply limits | Report, research, review, correction | Maker's specification |

The audit compared these links with our local copies. It got no answer from the ADMT4000 link.

## Our own files and moteus code

| File | Where | Supports | Opened by | Type |
|---|---|---|---|---|
| moteus `fw/motor_position.h`, commit `dfd74db` | 1501-1583 | Nearest turn, no limit, no warning of a poor match | Report, research, review, correction | Code reading |
| moteus `fw/bldc_servo_control.h` | 336-344, 1330-1341 | "Not a number" position; checks before motion | Report, research, review | Code reading |
| moteus `docs/protocol/registers.md` | 0x020, 0x058, 0x130 | Order default, sensor validity, nearest turn | Report in part; 0x020 correction | Maker's specification |
| `independent/commercial/joint/outside/boards.py` | 26, 109, 112, 116 | 65 mrad limit, 3.5 ms age limit, rounding, late judgement | Report, research, review, correction | Code reading |
| `joint/host.py`, `joint/cases/faults.py`, `joint/cases/play.py` | 38; 94; 215 | Rounding, slip sizes, test trap | Report, review | Code reading |
| `joint/outside/PARTS.md`, `data.py` | Line 26 and tables | Play, stiffness, load, largest healthy reading | Report, correction | Our simulation inputs |
| `joint/cases/results/level1-confirmation.md` | "slipped while off" | 16 of 16 unnoticed | Report | Our simulation |
| VIRTUALJOINT, COMMISSIONING, STOPBOARD, WATCHMORE, PACKAGE | Lines named in the report; PACKAGE by search only, silent on this | Contradictions | Report | Project pages |

RESETSTOP is used in [practice](practice.md) only.

## Background, in the detailed files only

| Source | Supports | Opened by | Type |
|---|---|---|---|
| Universal Robots [C161](https://www.universal-robots.com/manuals/EN/HTML/SW10_8/Content/prod-err-codes/topics/CODE_161.html) | Movement-while-off fault, no size given | Report, research, review | Maker's specification |
| Universal Robots [C75](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_75.html), [C160](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-err-codes/topics/CODE_160.html), [C263](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_263.html), [C265](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_265.html) | Sensor fault names | Research, review | Maker's specification |
| [Forum thread 14410](https://forum.universal-robots.com/t/power-loss-safe-shutdown/14410) | Two arms 360° out. No start message is reported | Report, research, review | User report |
| [Solo homing page](https://open-dynamic-robot-initiative.github.io/robot_interfaces_solo/doc/homing.html) | Exact 40° error from a wrong index | Report, research, review | Maker's documentation |
| [Lenze note 202400433](https://www.lenze.com/fr-ch/go/akb/202400433/1) | Another maker stores the last position, and uses it to rebuild the count | Report | Maker's specification |
| [Finger robot homing](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/homing.html) | End-stop homing | Research, review | Maker's documentation |
| [ABB IRB 6640, p. 396](https://www.manualslib.com/manual/2072466/Abb-Irb-6640.html?page=396) | Warning on wrong turn counters | Research, review | Maker's warning |
| [Toshiba TH180, p. 35](https://www.manualslib.com/manual/2369805/Toshiba-Th180.html?page=35), [Yaskawa HC article](https://knowledge.motoman.com/hc/en-us/articles/29186923868946-HC-Series-Encoder-Battery-Failure), [Brooks encoder guide](https://www2.brooksautomation.com/Controller_Software/Software_Setup/Selected_Setup_Procedures/Abs_Encoders/ae_pan_a4_ref.htm) | Battery counters fail | Research, review | Maker's documentation |
| [Ma, Hollerbach, Xu 1994](https://users.cs.utah.edu/~jmh/Papers/Ma_ICRA94.pdf) | Joint offsets from gravity | Research, review | Measured |
| [US 11,161,242 B2](https://patents.google.com/patent/US11161242B2/en), [US 8,760,100 B2](https://patents.google.com/patent/US8760100B2/en) | Friction averaging; one sensor across the joint | Research, review | Patent claims |
| RLS AksIM-2, Same Sky AMT22, ams AS5600, ST LSM6DSO (links in [sensors](sensors.md)) | Sensor comparison | Research, review | Maker's specification |
| [ODrive forum 11666](https://discourse.odriverobotics.com/t/spinout-mechanical-power-issue/11666) | A guess that a magnet slipped | Research, review | User report |

## Not opened, so not used as evidence

- MA600A: no public data sheet found. Unverified.
- FANUC, KUKA, Franka and Kollmorgen documents.
- The IncOder page on movement while off. It now redirects elsewhere. Its figure is unverified.
- iC-Haus iC-PZ sheet, the RAIK060 price listing and the MA600 board seller's page.
- Searches for a published magnet slip rate gave none: two by the researchers, one for the report. This was not a full literature search.
