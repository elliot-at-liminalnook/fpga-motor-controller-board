# Sources: open robots, drives and licences

**Every number in [REPORT.md](REPORT.md) traces to a row here.** All reading was done on 2026-12-23. Nothing was run or measured. Corrected after the [citation audit](../audit/open.md).

**Opened by:** R = a researcher, V = the reviewer, F = the final check for the report. "Tool" means a page reader that summarises, so wording may differ. "Direct" means the text or file itself was read.

## Used in the report

| Source | Section | What it supports | Opened by | Evidence type |
|---|---|---|---|---|
| [OpenArm safety guide](https://github.com/enactic/openarm/blob/main/website/docs/overview/safety-guide.mdx) | Section 5 | A held load falls at a stop | R, V, tool | Maker's manual |
| [PAROL6 emergency stop](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/emergency-stop/), [hazards](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/hazards/) | Whole pages. The manual says it is for an older firmware release | Holds with power on, needs the computer, no brakes | R, V, tool | Maker's manual |
| [Reachy 2 stop page](https://raw.githubusercontent.com/pollen-robotics/reachy2-docs/main/content/getting-started/setup-reachy2/stop-reachy2.md) | Whole page | The button cuts motor power | R, F, tool | Maker's manual |
| [AR4 controller program](https://raw.githubusercontent.com/Annin-Robotics/ar4_ros_driver/main/annin_ar4_firmware/AR4_teensy/AR4_teensy.ino) | `estopPressed`, `safeRun`, set-up | Stop flag blocks new steps. No enable or brake output. The wiring was not seen | V, F, tool | Code reading |
| moteus source at `dfd74db`, local `independent/commercial/vendor/moteus/` | `fw/drv8323.h:233, 305`; `fw/bldc_servo.cc` `DoBrake`, `DoHiz`, `FindUpdateIrq`; `fw/error.h` | Driver mode, trip, brake against free, fault list, no watchdog or break set-up | R, V, F, direct | Code reading |
| DRV8323 data sheet, `docs/datasheets/library/drv8323.pdf` ([link](https://www.ti.com/lit/ds/symlink/drv8323.pdf)) | Table 8-3 | Low signal with the all-off line high turns the low transistor on | V, F, direct | Maker's specification |
| DRV8353 data sheet SLVSDY6A, `docs/datasheets/drv8353.pdf` ([link](https://www.ti.com/lit/ds/symlink/drv8353.pdf)) | p. 30, Table 2 | The n1's driver has the same three states | Second reviewers and audit, direct | Maker's specification |
| [moteus change log](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md), [releases](https://github.com/mjbots/moteus/releases) | Unreleased, 1.2.1, 1.1.2, 1.1.1, 1.1.0 | Which release fixes what | R, V, F, tool | Maker's statement |
| [moteus issue 124](https://github.com/mjbots/moteus/issues/124) | Whole issue | Lost replies. The reporter saw them after 1.0.0. The 22 of 64 bytes come from the maker's 1.2.1 release note, and "1.0.0 too" from our field team only | R, V, tool | User report, fixed by the maker |
| [Field report](../field/REPORT.md), [issues](../field/issues.md) | Findings 1, 3, 9 | Release 1.0.0 also loses replies; patches need the pin | F, direct | Our code reading |
| [moteus pull request 112](https://github.com/mjbots/moteus/pull/112) | Whole page | Timer 1 merged 2026-04-14. No break input named | R, V, F, tool | Code reading |
| VESC source at `87253a9`, local `vendor/bldc/` | `timeout.c:50-75` | Watchdog count 140, prescaler 4, clock 17 to 47 kHz | R, V, F, direct | Code reading |
| ODrive source at `3a2e4dd`, local `vendor/ODrive/` | `axis.cpp:165-182`; README | Command watchdog, off unless enabled; v3 no longer developed | R, V, F, direct | Code reading |
| [TOLEBI](https://arxiv.org/html/2602.05596v1) | Table II | Locked and limp success by joint, untrained baseline and with training on failed joints. 100 kg robot, at least 20 s | R, V, F, tool | Simulation by others |
| [Humanoid stop study](https://arxiv.org/pdf/2608.02809) | Table III, sections V-F, VI-D, VII, VIII-A | Delays and 1.1 s (VI-D); 0.5 to 1.3 s (VII); 1.6 m/s, the walking speed of ISO 13855 (V-F) | R, V, F, direct text | Measured by the authors |
| SOLO PICO manual V1.0.1, `docs/datasheets/library/SOLO_PICO_UserManual.pdf` ([link](https://shop.mev-elektronik.com/wp-content/uploads/SOLO_PICO_UserManual.pdf)) | p. 34-37 | Torque-off input and times | R, V, F, direct | Maker's specification |
| SOLO MEGA manual V1.0.1, `docs/datasheets/library/SOLO_MEGA_UserManual.pdf` ([link](https://shop.mev-elektronik.com/wp-content/uploads/SOLO_MEGA_UserManual.pdf)) | p. 41-45 | Two inputs, 7 and 13 ms, contradictory sentence on p. 44 | R, V, F, direct | Maker's specification |
| [SafeFall](https://arxiv.org/html/2511.18509v1) | Table IV, IV-B | 402 ± 384, 304 ± 241 N·m. Unitree G1, highest torque in any joint, per simulated fall. "Default pose" is an upright pose held by the drives | R, V, F, tool | Simulation by others |
| mayr B.8981.EN, `docs/datasheets/rev-e/mayr8981.pdf` | p. 15 | 4 N·m, +75%, 0.52 kg, 6.7 W | R, V, F, direct | Maker's specification |
| `independent/commercial/joint/outside/PARTS.md` | Lines 10-22 | Gear and flange limits; 75 N·m belongs to the rejected part | V, F, direct | Project record of makers' values |
| [Tinymovr README](https://raw.githubusercontent.com/tinymovr/Tinymovr/master/README.md) | Notice, licence part | 3.0.0 last open; MIT; closed from 3.1 | R, V, F, tool | Maker's statement |
| [MESC README](https://raw.githubusercontent.com/davidmolony/MESC_Firmware/master/README.md) | Notice | Work moved to private repositories | R, V, tool | Maker's statement |
| ODrive's ST USB folder; VESC's `stdperiph_stm32f4` folder, both local | File headers | 9 files; 40 matches, so 20 files stored twice | R, V, F, direct count | Code reading |
| [SLA0044 revision 7](https://www.st.com/resource/en/license/SLA0044_SE-MW.pdf) | Clauses 4, 5 | ST limits | R, V | Licence text |
| [Liberty V2 text](https://scancode-licensedb.aboutcode.org/st-mcd-2.0.html) | Clauses 4, 5 | The same for VESC's files. A third-party copy | R, V, tool | Licence text |
| `independent/commercial/adapters/vesc/build.sh` | Line 41 | Eight ST files compiled for a PC | R, V, F, direct | Code reading |
| mbed-os 5.13.4 driver folder; `fw/stm32g4xx_fdcan_typedefs.h` | Headers | BSD notice in a moteus image | R; V one file | Code reading |
| [SnapEDA terms](https://www.snapeda.com/about/terms) | 4.1, 4.2, 5.1(a), 5.1(g) | Finished boards under your own terms, no credit; 10 files per location; no uploading of part files elsewhere | R, V, F, tool | Licence text |
| `docs/reference/vesc6_open_hardware/Software/hwconf/` | Three headers | GPL inside the community folder | R, V, direct | Code reading |
| [K-Bot mechanical page](https://github.com/kscalelabs/docs/blob/master/docs/robots/k-bot/mechanical.md) | Harness | Least reliable part | R, tool | Maker's report |
| [OpenArm FAQ](https://github.com/enactic/openarm/blob/main/website/docs/faq/index.md) | Screws, wiring | Vibration loosens the wrist screws | R, V, audit, tool | Maker's report |
| [Berkeley Humanoid](https://arxiv.org/html/2407.21781) | 5.3 | Two failures, from loose screws and glue | R, V, audit, tool | Measured by the authors |
| `docs/independent-commercial/MARKET.md` | Lines 69, 89 | 6.9 ms arm limit, a study choice; €89 | Audit, direct | Our simulation; vendor price |
| `topics/STOPBOARD.md:204`; `studies/boardfirmware/fw/decide.h:82` | One line each | The stop board closes the brake on an odd lead reading. Not tested on a board | Audit, direct | Code reading |
| [Humanoid racing paper](https://arxiv.org/pdf/2611.22445) | Sections VI-A, VI-B | Fall after about 50 m (VI-A); 130 °C firmware cut-off, in the text on driver transistor temperature (VI-B) | R, V, direct text | Measured by the authors |
| [ROMOMO](https://github.com/Roboparty/ROMOMO), [test report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/test/en/RMM10062-2E-Test-Report-V1.0.en.pdf) | Pages 1, 2, 4, 5 | 44 N·m for 60 minutes at 80 rpm | R, direct text; V the repository only | Maker's test |
| [ODRI issue 13](https://github.com/open-dynamic-robot-initiative/udriver_firmware/issues/13) | Whole issue | Counter wraps after 17.9 minutes at 4,000 Hz | R, V, tool | User report |

## Opened for the final check, nothing usable found

| Source | Result |
|---|---|
| Three web searches and three GitHub searches for open arms or legged robots with holding brakes | No match. One GitHub answer covered only part of its list |
| [Thor](https://github.com/AngelLM/Thor), [Dummy-Robot](https://github.com/peng-zhihui/Dummy-Robot), [jrobot](https://github.com/jarney/jrobot), [obot](https://github.com/unhuman-io/obot/wiki) | Front pages do not mention joint brakes. Parts lists not opened |
| [dARM](https://raw.githubusercontent.com/JesseDarr/dARM/main/README.md) | Its "brake" is a resistor, not a holding brake |
| [Braker One](https://hackaday.io/project/171924) | Brakes used to drive joints. No holding with power off shown |
| [Guide to humanoid joint brakes](https://humanoid.guide/humanoid-robot-joint-brakes/) | Second-hand. Names no open robot. Says makers rarely publish which joints have brakes |

## Not readable, so not used

- A Chalmers thesis on a robot elbow with a brake: one file too large for the reader, one refused. **It is a lead worth reading by hand.**
- The search allowance ran out during the final check, as it had for the researchers.
- Other pages that failed are listed at the end of [robots](robots.md), [drives](drives.md) and [licences](licences.md), with the wider reading lists.
