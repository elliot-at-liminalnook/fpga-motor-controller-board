# Sources of the upkeep report

All read on 2026-12-23. Page used: [REPORT](REPORT.md).

**How to read "Opened":**

- **Text, checked** = the file was read again for the final report.
- **Text** = a researcher or the reviewer read the text. The final report relies on that.
- **Extract** = read only through a web tool that answers questions about a page. Check the wording before quoting it.
- **Extract, checked** = the same, asked again for the final report.
- **Not opened** = nothing rests on it.

Local data sheets lie in `docs/datasheets/library/`, outside Git. "Local" below means that folder.

## Used in the report

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| moteus source, pin `dfd74db`, `independent/commercial/vendor/moteus/` | `lib/python/moteus/moteus_tool.py` `do_flash`, `Runner` | Findings 1, 2, 3 | Text, checked (`do_flash`, target loop) | Code reading |
| Same | `fw/bootloader.h`, `fw/can_bootloader.cc`, `fw/stm32g474.ld` | Finding 1 | Text | Code reading |
| Same | `lib/python/moteus/multiplex.py:39-41` | Finding 2: the tool's message types | Text, checked | Code reading |
| Same | `fw/moteus_hw.h`, `RELEASING.md`, `CHANGELOG.md` | Finding 3, `servo` group | Text. The 1.2.1 source was not opened | Maker's statement |
| Same | `docs/guides/electrical-setup.md:54` | Finding 8: 1,000 insertions | Text, checked | Vendor claim |
| Same | `hw/x1/r1/aux1.kicad_sch:4551`; `fw/moteus_controller.cc:512-517` | Withdrawn magnet claim: the x1 has an MA600 | Text, checked | Drawing, code reading |
| mjlib, `independent/commercial/vendor/` | `persistent_config.cc`, `micro_server.cc` | Settings groups, unknown registers | Text | Code reading |
| Our stop board program, `independent/commercial/studies/boardfirmware/fw/` | `stopboard.c` (`hear`, `regs`, `watch`, `out->say`), `decide.h`, `board_g474.c:75` | Findings 2, 6 | Text, checked | Code reading of our design |
| Our built programs, `independent/commercial/build/` and `studies/faultwire/build.py` | `wire.elf`, `all.elf` | Finding 3 | Search by a researcher, repeated by the reviewer. Not repeated here | Check of built files |
| mayr B.8981.EN, 23/11/2023. Local `mayr-b.8981.en_23-11-2023.pdf`. [Link](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) | p. 15 power; p. 18 opening time; p. 25 run-in, brake test; p. 26 release voltage | Findings 4, 5 | Text, checked. Link not opened by us | Maker's specification |
| mayr, static brake test, 04/26/2022. Local `brake_mayr_statictest_en.pdf` | pp. 1, 2 | Finding 5: load times 1.0 to 1.3, rub in after a failed test | Text, checked | Maker's specification |
| mayr B.8.1.EN, ROBA-stop-M. Local `mayr_B.8.1_instructions.pdf` | p. 19 | Finding 5: regular rubbing in, on another brake | Text, checked | Maker's specification |
| Kendrion INTORQ BFK458, BA 14.0168. Local `intorq_bfk458_ba.pdf` | p. 59 | Finding 5: the same | Text, checked | Maker's specification |
| DGUV FBHM-005. Local `brake_dguv_4334.pdf` (English), `brake_dguv_fbhm005.pdf` (German). [Link](https://publikationen.dguv.de/widgets/pdf/download/article/4334) | item 2.2 | Finding 5: 8 hours or a shift, 1.3 times the load | Text, checked | Safety guidance |
| ABB CRB 15000 manual, on a [third-party site](https://www.manualslib.com/manual/2610804/Abb-Crb-15000.html?page=142) | p. 142 | Finding 5: 8 to 48 hours | Extract, checked | Maker's specification |
| [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), printed planetary actuators | section 4.5 | Finding 6 | Text | Measured |
| [Machines 13, 918](https://www.mdpi.com/2075-1702/13/10/918), harmonic gears | sections 4.1, 5.1 | Finding 6: play uneven, stiffness falling | Extract, checked. It gives no rates in text | Measured |
| [I-RIM 2022](https://zenodo.org/records/7531322/files/file.pdf) | p. 2 | Finding 7 | Text | Measured |
| [iCub support tracker](https://github.com/robotology/icub-tech-support/issues?q=is%3Aissue) | search counts | Finding 8. The reviewer's searches gave 245 and 36 | Extract | User reports |
| [Universal Robots notice, UR10 CB3](https://universal-robots.com/articles/ur-articles/product-alert-safety-notice-for-cb3-ur10) | whole page | Finding 8 | Extract | Maker's notice |
| Amass XT60W-M, 2025V0. Local `amass-xt60w-m.pdf` | "Plug Life" | Finding 8: 100 times | Text, checked | Maker's specification |
| XT30U importer's manual. Local `amass_xt30u.pdf` | "Service life" | Finding 8: 100 matings | Text, checked | Importer's statement |
| Kawasaki patent [US10994412B2](https://patents.google.com/patent/US10994412B2/en) | description, figure 6 | Contradiction: 4 to 8 ms is the time until the dip | Extract, checked | Vendor claim |
| MPS MA600 Rev. 1.0. Local `angle_ma600_r1.pdf` | p. 24, register map | Withdrawn magnet claim: error bits only | Text, checked | Maker's specification |

## Used in the detailed files only

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| [ODrive update page](https://docs.odriverobotics.com/v/latest/guides/firmware-update.html) | whole page | Restarts in update mode, erases settings. Over CAN it needs 0.6.11 | Extract, checked | Maker's statement |
| [ODrive change log](https://docs.odriverobotics.com/v/latest/changelog.html) | 0.6.8, 0.6.9 | Defaults that changed | Extract | Maker's statement |
| [SEC release 34-70694](https://www.sec.gov/files/litigation/admin/2013/34-70694.pdf) | paragraphs 15 to 17, 26, 27 | One server of eight left on old software | Text | Official finding |
| [Robotics 10, 83](https://www.mdpi.com/2218-6581/10/3/83) | table 4 | Friction after warm-up | Extract | Measured |
| [IFAC 2014, 1574](https://skoge.folk.ntnu.no/prost/proceedings/ifac2014/media/files/1574.pdf) | abstract, section 6 | Temperature disturbs wear detection | Text | Simulated comparison |
| [Sheffield AMRC](https://eprints.whiterose.ac.uk/213611/1/Equipment%20Health%20Monitoring%20for%20Industrial%20Robotic%20Arms.pdf) | table III | 28 weeks, 8 of 9 signs from vibration | Text | Measured, one robot |
| [Applied Sciences 10, 7883](https://www.mdpi.com/2076-3417/10/21/7883) | table 2 | A dragging brake doubles joint torque | Extract | Measured |
| [Hyundai check sheet](https://hyundai-robotics.gitbook.io/cobot-maintenance/mt-english/4-maintenance/4-1-check-sheet/1-check-sheet) | table | Screws, cables and play at 3 months | Extract | Maker's specification |
| ams AS5047P. Local `angle_as5047p.pdf` | "Automatic Gain Control" | Field reading exists there, not on the x1's chip | Text | Maker's specification |
| Harmonic Drive 1019644 and 1019651; Neugart PLE 2026-05; Loctite 243 (local) | see [service](service.md) | Grease, threadlocker | Text | Maker's specification |

All other sources are listed at the end of [trends](trends.md), [service](service.md) and [updates](updates.md). The [review](REVIEW.md) names those that it did not check.

## Not opened, so nothing rests on them

- The data sheet of the XT30PW-M, the x1's own plug.
- The source of moteus release 1.2.1.
- UR forum thread on brake screws, UR service manuals as PDF, Franka manuals, KUKA's brake test interval.
- The full Bittencourt and Axelsson paper, and the TU Munich thesis on robot gears.
- Dynamixel's recovery page.

No source used here carries a confidentiality mark that we found. The MA600A preliminary sheet was not used.
