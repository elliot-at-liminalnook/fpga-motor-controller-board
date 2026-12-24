# Sources for the moteus field report

This lists what supports [REPORT.md](REPORT.md). Everything was read on 2026-12-23.

**How to read "Opened".**
- **Writer:** opened again by the author of the report.
- **Corrector:** opened after the citation audit of 2026-12-23.
- **Earlier:** opened by a researcher or the reviewer, not again by the author.
- **No:** nobody read the page itself.

Web pages and GitHub pages were read through a tool that summarises them, so check exact wording before quoting. "Pin" is the local moteus copy at commit `dfd74db`, under `independent/commercial/vendor/moteus/`.

## Maker's source and documents

| Source | Section or lines | Supports finding | Opened | Type |
|---|---|---|---|---|
| Pin, `fw/drv8323.cc` | 270-292, 416-422 | 1 | Writer | Code reading |
| Pin, `fw/moteus_hw.cc` | 26-53, 243-262, 299-300, 398-399, 576-580, 743-765 | 2, 4, 8 | Writer | Code reading |
| Pin, `fw/moteus_hw.h` | 107-110, 214 | Version number `0x010100` | Writer | Code reading |
| Pin, `fw/bldc_servo_control.h` | 1431-1494, 1565-1575, `ISR_DoCurrent` | 4 | Writer | Code reading |
| Pin, `fw/bldc_servo_structs.h` | 518-526, 655-695 | 4, 5 | Writer | Code reading |
| Pin, `fw/bldc_servo.cc` | 330, 1031-1047 | 4, power limit | Writer | Code reading |
| Pin, `fw/foc.h` | 78-88 | 1, the 2/3 factor | Writer | Code reading |
| Pin, `lib/python/moteus/moteus_tool.py` | 135-203, 1273-1294 | 3 | Writer | Code reading |
| Pin, `CHANGELOG.md` | Unreleased, 1.0.0 to 1.2.0 | 1, 3 | Writer | Maker's statement |
| Pin, `docs/guides/mechanical-setup.md` | 28-32 | 6 | Writer | Maker's specification |
| Pin, `docs/guides/electrical-setup.md` | 82-108 | 5 | Writer | Maker's specification |
| Pin, `docs/reference/configuration.md` | 278-293 | 4 | Writer | Maker's specification |
| Pin, `docs/reference/hardware.md` | Electrical and power limits | 4, 13 | Writer | Maker's specification |
| Pin, `docs/reference/n1/` and `r4/`, pinout drawings | Debug connector labels. On n1 the text "NRST" appears only inside embedded picture data, not as a label | 7 | Writer | Code reading |
| Pin, `hw/controller/r4.11/controller.brd` | Reset net, 3923-3925 | 7 | Writer | Code reading |
| Pin, `hw/n1/r1.2/moteus_n1.brd` | 5150-5153, 7686-7773 | 7, 8 | Writer | Code reading |
| Pin, `hw/n1/r1.3/moteus_n1.brd` | 3264-3266, 4051, 5352-5354, 7921-8195 | 3, 7, 8, 13 | Writer | Code reading |
| Pin, `hw/c1/r1.2/aux1.kicad_sch` | 544-558 | 10 | Writer | Code reading |
| Pin, `hw/c1/r1.2/aux2.kicad_sch` | 1289-1307 | 10 | Corrector | Code reading |
| Pin, `fw/moteus_controller.cc` | 469-479 | 10 | Corrector | Code reading |
| Pin, `fw/aux_port.h` | 840-845 | 8 | Corrector | Code reading |
| Pin, `hw/x1/r1/power_input.kicad_sch` | 4738, 4774 | 13 | Writer | Code reading |
| Pin, other `hw/` board files | Reset net on r4.3 to r4.8, n1 r1 and r1.1, c1, x1, r5 | 7 | Earlier | Code reading |
| mjlib, pinned copy, `mjlib/multiplex/micro_server.cc` | 413-418 | A low-priority fix the pin lacks, see [issues](issues.md) 9 | Writer | Code reading |
| [Release 1.2.1, `drv8323.cc`](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.2.1/fw/drv8323.cc) | Calibration bit | 1 | Corrector | Code reading |
| [Release 1.0.0, `drv8323.cc`](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.cc) | Chip choice, table lookup, calibration bit | 1, 3 | Corrector | Code reading |
| [Release 1.0.0, `drv8323.h`](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.h) | n1 settings: 150 mA on, 300 mA off | 3 | Corrector | Code reading |
| [Release 1.0.0, mjlib version](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/tools/workspace/mjlib/repository.bzl) and [its read code](https://raw.githubusercontent.com/mjbots/mjlib/0dacef3/mjlib/multiplex/micro_server.cc) | Commit `0dacef3`; space kept back in a reply. The two constants, 5 and 2, are from our local copy | 9 | Corrector | Code reading |
| [Release 1.0.0, `bldc_servo_structs.h`](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/bldc_servo_structs.h) | Default switching rate | The 6.4 ms figure | Earlier | Code reading |
| [Commit 3881a71](https://github.com/mjbots/moteus/commit/3881a71) | Message and change list | 1 | Writer | Maker's statement |
| [Release list](https://github.com/mjbots/moteus/releases) | 1.1.2 to 1.2.1 | 1 | Writer | Maker's statement |
| [Release 0.1-20260505](https://github.com/mjbots/moteus/releases/tag/0.1-20260505) | Hard-fault item | 2 | Writer | Maker's statement |
| [Crash handler at 0.1-20260430](https://raw.githubusercontent.com/mjbots/moteus/0.1-20260430/fw/moteus_hardfault_handler.cc) | Whole file | 2 | Corrector | Code reading |
| [Pin table at 0.1-20260430](https://raw.githubusercontent.com/mjbots/moteus/0.1-20260430/fw/moteus_hw.cc) | Board families 0 to 3; no r5 | 2 | Corrector | Code reading |
| [Comparison 1.2.0 to 1.2.1](https://github.com/mjbots/moteus/compare/firmware/v1.2.0...firmware/v1.2.1) | Fix message, offset 42 | 9 | Earlier | Maker's statement |
| [Pin list of 2024-04-30](https://raw.githubusercontent.com/mjbots/moteus/0.1-20240430/docs/reference.md) | Pinout, JST ZH-6 SWD | 7 | Earlier | Maker's specification |
| [Blog, 2026-08-20](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) | Whole post | 3 | Writer | Maker's statement |

## User reports

| Source | Section | Supports finding | Opened | Type |
|---|---|---|---|---|
| [Arm set-up log](https://raw.githubusercontent.com/rioharper/CineWave/j3-commissioning-and-travel/docs/motor-commissioning.md) | Section 2, joints 1 to 6. The corrector reopened section 2 only | 5, 11 | Writer | User measurement |
| [Issue 124](https://github.com/mjbots/moteus/issues/124) | Thread | 9. It gives no byte offset, and the reporter blamed versions after 1.0.0. The code shows 1.0.0 is affected too | Writer | User report |
| [Issue 114](https://github.com/mjbots/moteus/issues/114) | Thread | Nothing in the report. Withdrawn as a source for finding 3 | Earlier | User report |
| [Arm issue 83](https://github.com/rioharper/armature/issues/83) | One sentence | 12 | Earlier | User report |
| [Rover issue 52](https://github.com/TrickfireRobotics/viator/issues/52) | One sentence | 12 | Earlier | User report |
| [Garden robot page](https://digitalhabitat.github.io/gardenbot/systems/steering-system/steering-motor-controller) | One sentence | 12 | Earlier | User report |
| [Forum post on the ADP5301](https://ez.analog.com/power/f/q-a/559687/photosensitivity-of-csp-packages) | Search extract only. The page timed out twice | Nothing in the report now. Still unverified | **No** | User report |

## Data sheets

| Source | Page | Supports finding | Opened | Type |
|---|---|---|---|---|
| Vishay document 87606, 2024-01-09 ([public link](https://www.vishay.com/docs/87606/smbj5cdthrusmbj120cd.pdf)) | p. 2, SMBJ51D row, read in our saved copy; the text behind the link was not compared | 13, the part fitted | Corrector | Maker's specification |
| Vishay document 88392, 2024-01-09 ([public link](https://www.vishay.com/docs/88392/smbj.pdf)) | p. 2, SMBJ51A row | 13 in earlier versions only | Writer | Maker's specification |
| TI DRV8353, SLVSDY6A, June 2019 | PDF pages 60-61, gate current codes | 3 | Corrector | Maker's specification |
| [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) | M8325s: 80 A for 3 s, 24 mΩ, 0.083 N·m/A | 4 | Corrector | Maker's specification |
| [Supply data sheet, RSP-1500](https://www.meanwell.com/Upload/PDF/RSP-1500/RSP-1500-SPEC.PDF) | Protection table | 5 | Earlier | Maker's specification |

## Our own files

| Source | Supports finding | Opened |
|---|---|---|
| `independent/commercial/joint/outside/PARTS.md:10` | 1, 4, 5: motor resistance, torque constant and still-air current. The 80 A rating is on ODrive's page and in `data.py:10` beside it | Writer |
| `independent/commercial/studies/faultwire/patches/0002` and `0003` | 8: the pulse and the two-readings rule | Writer |
| `independent/commercial/studies/telemetry/probe/src/main.rs` | 9: the 15-value request | Writer |
| The project pages in the report's contradiction table, plus SUPPLY.md and RESETSTOP.md | Lines checked at about 17:00 | Writer |

## What we could not read

- The forum page above, and the ADP5301 data sheet.
- The shop pages for x1, n1, c1 and r4.11 (too many requests).
- Discord and video. Web searches stopped when the shared budget ran out.

The three detailed pages list further sources for claims the report does not repeat: [issues](issues.md), [reports](reports.md), [revisions](revisions.md).
