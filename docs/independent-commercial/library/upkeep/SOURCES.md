# Sources of the upkeep report

All read on 2026-12-23. Page used: [REPORT](REPORT.md). Corrected the same day after the [citation audit](../audit/upkeep.md).

**How to read "Opened":**

- **Text, checked** = the file was read again for the final report or its correction.
- **Text** = a researcher or a reviewer read the text. The final report relies on that.
- **Extract** = read only through a web tool that answers questions about a page. Check the wording before quoting it.
- **Extract, checked** = the same, asked again for the final report or its correction.
- **Not opened** = nothing rests on it.

Local data sheets lie in `docs/datasheets/library/`, outside Git. "Local" below means that folder.

## Used in the report

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| moteus source, pin `dfd74db`, `independent/commercial/vendor/moteus/` | `lib/python/moteus/moteus_tool.py` `do_flash`, `Runner` | Findings 1, 2, 3 | Text, checked (`do_flash`, target loop) | Code reading |
| Same | `fw/bootloader.h`, `fw/can_bootloader.cc` (erase and `Wait` checked), `fw/stm32g474.ld` | Finding 1 | Text | Code reading |
| Same | `lib/python/moteus/multiplex.py:39-41` | Finding 2: the tool's message types | Text, checked | Code reading |
| Same | `fw/moteus_hw.h`, `RELEASING.md`, `CHANGELOG.md` | Finding 3 | Text | Maker's statement |
| Same, `fw/bldc_servo_structs.h` at the pin and at [tag `firmware/v1.2.1`](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.2.1/fw/bldc_servo_structs.h) | `:626`, `:750` at the pin | `servo` group: `default_jerk_limit` is in the pin, not in 1.2.1 | Pin: text, checked. Tag: extract, checked | Code reading |
| Same | `docs/protocol/registers.md`, 0x052 and 0x054 | Reading a second sensor through the drive | Text, checked | Maker's statement |
| Our program size, `independent/commercial/studies/patchreview/results/build.json` | `program`: 290,480 bytes | Finding 1 | Text, checked | Build record |
| Maker's message rate, quoted in `topics/TELEMETRY.md:46` | 1,600 a second, one drive | Finding 1 | Our page checked, not the maker's | Vendor claim |
| ST STM32G474 data sheet, DS12288 Rev 6. Copy in `independent/commercial/data/raw/schematics/` | table 47: 81.7 µs per 64 bits, 22.02 ms per page, typical | Finding 1 | Text, checked | Maker's specification |
| mjlib, `independent/commercial/vendor/` | `persistent_config.cc`, `micro_server.cc` | Settings groups, unknown registers | Text | Code reading |
| Our stop board program, `independent/commercial/studies/boardfirmware/fw/` | `stopboard.c` (`hear`, `regs`, `watch`, `out->say`), `decide.h`, `board_g474.c:75` | Findings 2, 6 | Text, checked | Code reading of our design |
| Our built programs, `independent/commercial/build/` and `studies/faultwire/build.py` | `wire.elf`, `all.elf` | Finding 3 | Search by a researcher, repeated by the reviewers and the audit | Check of built files |
| mayr B.8981.EN, 23/11/2023. Local `mayr-b.8981.en_23-11-2023.pdf`. [Link](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) | p. 15 power; p. 18 opening time; p. 25 run-in, brake test; p. 26 release voltage | Findings 4, 5 | Text, checked. The audit found the link identical to our copy | Maker's specification |
| mayr, static brake test, 04/26/2022. Local `brake_mayr_statictest_en.pdf` | pp. 1, 2 | Finding 5: load times 1.0 to 1.3, 5° of rotor movement, rub in only after a failed test | Text, checked | Maker's specification |
| mayr B.8.1.EN, ROBA-stop-M. Local `mayr_B.8.1_instructions.pdf` | p. 19 | Finding 5: regular rubbing in, on another brake | Text, checked | Maker's specification |
| Kendrion INTORQ BFK458, BA 14.0168. Local `intorq_bfk458_ba.pdf` | p. 59 | Finding 5: the same | Text, checked | Maker's specification |
| DGUV FBHM-005. Local `brake_dguv_4334.pdf` (English), `brake_dguv_fbhm005.pdf` (German). [Link](https://publikationen.dguv.de/widgets/pdf/download/article/4334) | items 2.2 and 2.3 | Finding 5: 2.2 gives 8 hours or a shift, 2.3 gives 1.3 times the load | Text, checked | Safety guidance |
| ABB CRB 15000 manual, on a [third-party site](https://www.manualslib.com/manual/2610804/Abb-Crb-15000.html?page=142) | p. 142 | Finding 5: 8 to 48 hours | Extract, checked | Maker's specification |
| [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), printed planetary actuators | section 4.5 | Finding 6 | Text | Measured |
| [Machines 13, 918](https://www.mdpi.com/2075-1702/13/10/918), harmonic gears | sections 4.1, 5.1 | Finding 6: play uneven, stiffness falling | Extract, checked. It gives no rates in text | Measured |
| [Gear report](../gears/REPORT.md), a forum post on new kit gears | finding 3 | Finding 6: about 35 mrad of play | Our page checked, not the post | User report |
| Our model inputs, `independent/commercial/joint/outside/data.py` | `play`, `stiffness` | Finding 6, card D: 10 mrad (2 to 30), 1,614 N·m/rad | Text, checked | Estimate |
| [I-RIM 2022](https://zenodo.org/records/7531322/files/file.pdf) | p. 2 | Finding 7: joint 3 of a factory arm, after 8 h of rest at about 20 °C | Text | Measured |
| [iCub support tracker, this robot](https://github.com/robotology/icub-tech-support/issues?q=is%3Aissue+%22ergoCub+1.1+S%2FN%3A001%22) | search "ergoCub 1.1 S/N:001": 245 to 246 tickets, 36 with "neck" in the title. Joint count from the [robot's quick-start guide](https://mesh-iit.github.io/ergocub-software/quickstart_guide/) | Finding 8 | Extract, checked (245 tickets, 45 joints) | User reports |
| [Universal Robots notice, UR10 CB3](https://universal-robots.com/articles/ur-articles/product-alert-safety-notice-for-cb3-ur10) | whole page | Finding 8: yearly check of all joints | Extract, checked | Maker's notice |
| Amass XT30PW-M, sheet V1.2, [seller's copy](https://store.comet.bg/download-file.php?id=30571) | "USE TIMES" | Finding 8: 1,000 uses, 15 A rated | Text, checked | Maker's specification |
| XT30U importer's manual. Local `amass_xt30u.pdf` | "Service life" | Finding 8: 100 matings | Text, checked by the audit | Importer's statement |
| Kawasaki patent [US10994412B2](https://patents.google.com/patent/US10994412B2/en) | description, figure 6 | Contradiction: 4 to 8 ms is the time until the dip | Extract, checked | Vendor claim |
| MPS MA600 Rev. 1.0. Local `angle_ma600_r1.pdf` | p. 24, register map | Withdrawn magnet claim: error bits only | Text, checked | Maker's specification |
| moteus, as above | `hw/x1/r1/aux1.kicad_sch:4551`; `fw/moteus_controller.cc:512-517` | Withdrawn magnet claim: the x1 has an MA600 | Text, checked | Drawing, code reading |

## Used in the detailed files only

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| moteus, as above | `docs/guides/electrical-setup.md:54` | 1,000 insertions, for genuine plugs | Text, checked | Vendor claim |
| Amass XT60W-M, 2025V0. Local `amass-xt60w-m.pdf` | "Plug Life" | 100 times, for a sister plug | Text, checked | Maker's specification |
| [ODrive update page](https://docs.odriverobotics.com/v/latest/guides/firmware-update.html) | whole page | Restarts in update mode, erases settings. Over CAN it needs 0.6.11 | Extract, checked | Maker's statement |
| [ODrive change log](https://docs.odriverobotics.com/v/latest/changelog.html) | 0.6.8, 0.6.9 | Defaults that changed | Extract | Maker's statement |
| [SEC release 34-70694](https://www.sec.gov/files/litigation/admin/2013/34-70694.pdf) | paragraphs 15 to 17, 26, 27 | One server of eight left on old software | Text | Official finding |
| [Robotics 10, 83](https://www.mdpi.com/2218-6581/10/3/83) | table 4 | Friction after warm-up | Extract | Measured |
| [IFAC 2014, 1574](https://skoge.folk.ntnu.no/prost/proceedings/ifac2014/media/files/1574.pdf) | abstract, section 6 | Temperature disturbs wear detection | Text | Simulated comparison |
| [Sheffield AMRC](https://eprints.whiterose.ac.uk/213611/1/Equipment%20Health%20Monitoring%20for%20Industrial%20Robotic%20Arms.pdf) | table III | 28 weeks, 8 of 9 signs from vibration | Text | Measured, one robot |
| [Applied Sciences 10, 7883](https://www.mdpi.com/2076-3417/10/21/7883) | table 2 | A dragging brake doubles joint torque | Extract | Measured |
| [Hyundai check sheet](https://hyundai-robotics.gitbook.io/cobot-maintenance/mt-english/4-maintenance/4-1-check-sheet/1-check-sheet) | table | Screws, cables and play at 3 months | Extract | Maker's specification |
| ams AS5047P. Local `angle_as5047p.pdf` | "Automatic Gain Control" | Field reading exists there, not on the x1's chip | Text | Maker's specification |
| Harmonic Drive 1019651; Neugart PLE 2026-05; Loctite 243 (all local). Harmonic Drive [1019644](https://harmonicdrive.de/fileadmin/Downloads/Produkte/Projektierungsanleitungen/ED_HFUC-2UH_1019644_2014_12.pdf) (maker's site) | see [service](service.md) | Grease, threadlocker | Text. In 1019651 only "lifetime lubricated" was found again; its section 4.8 was not | Maker's specification |

All other sources are listed at the end of [trends](trends.md), [service](service.md) and [updates](updates.md). The [review](REVIEW.md) names those that it did not check.

## Not opened, so nothing rests on them

- A 2025 edition of the XT30PW-M sheet. We found none.
- UR forum thread on brake screws, UR service manuals as PDF, Franka manuals, KUKA's brake test interval.
- The full Bittencourt and Axelsson paper, and the TU Munich thesis on robot gears.
- Dynamixel's recovery page.

No source used here carries a confidentiality mark that we found. We searched the text of the local sheets named above again on 2026-12-23. The MA600 Rev. 1.0 footer says "Proprietary Information", but the maker posts that sheet publicly. The MA600A preliminary sheet was not used.
