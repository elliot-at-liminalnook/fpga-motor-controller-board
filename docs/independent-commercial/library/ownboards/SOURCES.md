# Sources for making open drive boards ourselves

*Compiled 2026-12-23. All sources were read on 2026-12-23. Linked from [REPORT](REPORT.md).*

**How to read "Opened by".** C = the corrector after the citation audit. R = one of the three researchers. V = the reviewer. P = the repairer, who opened it again for the report. "Page reader" means that a tool condensed the web page, so exact wording may differ. "Direct" means that the file or its full text was read. R and V entries come from their own pages, not from a new check.

## Used in the report

| Source | Section | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [Moteus maker, cracked capacitors](https://blog-575.pages.dev/2020/05/15/more-mlcc-learning/) (copy of the maker's blog) | whole post | 20% of the first 40 failed, 24 V and 38 V, repair | R, V, P: page reader | Maker's report |
| [Cheap FOCer 2 thread, post 800](https://forum.esk8.news/raw/13631/800) | whole post | 25 of 60, chip swap, 20 chips ordered | R, V, P: page reader | User report |
| [FPGA motor board, bad batch](https://hackaday.io/project/167173-custom-bldc-motor-board-using-fpga/log/174196-the-bad-batch) | whole log | 6 of 100 worked. X-ray showed shorts. First blamed on misplaced chips, then on the builder's own solder-mask export. New bare boards cost about $600, with parts to be reused from the bad ones | R, V, P: page reader | User report |
| [NASA paper on cracked capacitors, 2013](https://nepp.nasa.gov/files/24723/2013_n241_Teverovsky_IMAPS_Paper.pdf), local `docs/datasheets/library/nasa_mlcc_cracks_2013.pdf` | abstract; section III.C, pp. 4–5; section IV | Usual voltage test misses most cracks. 475 V would find all in one case | R, V: direct. P: searched the text for the 475 V passage | Measured |
| [TI SLUA271C](https://www.ti.com/lit/pdf/slua271), local `docs/datasheets/library/slua271.pdf` | section 4.4, p. 11 | 50% void limit for high-power use, 25% point, 50 to 70% paste | R, V, P: direct | Maker's guidance |
| ST RM0440 Rev 9, local `independent/commercial/data/raw/schematics/rm0440.pdf` | table 5, p. 91; option bytes, p. 111; PB8, section 9.3.15, p. 354 | Factory value 0xFFEFF8AA, bit 26, boot modes | P: direct | Maker's specification |
| [Unofficial RM0440 copy](https://docs.dirba.io/rm0440-stm32g4/03-embedded-flash-memory-flash-for-category-3-devices/) | flash chapter | Same. Replaced by the ST file above | R, V: page reader | Copy, no longer needed |
| moteus source at `dfd74db`, in `independent/commercial/vendor/moteus/` | `fw/program_option_bytes.sh`, `fw/bldc_servo.cc:1019-1021` and `1087-1114`, `fw/board_debug.cc:362-368`, `moteus_tool.py:2054-2079` | Boot step, three currents, zero check, calibration at angle zero | R, V, P: direct | Code reading |
| same | `fw/flash.py` | It has no boot-option step | R: direct. P: text search | Code reading |
| same; and mjlib at `independent/commercial/vendor/mjlib/` | `fw/foc.h:104-111`, `fw/uuid.cc`, `fw/uuid.h`, `transport.py:779-828`; and `mjlib/mjlib/multiplex/micro_server.h:83`, `:126` | How currents combine, blank identity, two boards on one bus | R, V: direct. Not reopened by P | Code reading |
| moteus boards, same folder | `hw/c1/moteus_c1.kicad_pcb` net 59; `hw/x1/moteus_x1.kicad_pcb` net 47 | PB8 is alone on c1; two diodes on x1 | P: text search. R and V read the drawings | Layout reading, not checked in KiCad |
| same | `hw/*/bulk_capacitance.kicad_sch` (n1: `hw/n1/moteus_n1.brd`); `studies/buildopen/bom.csv` | GRJ31CC72A475KE01K on c1, x1, n1; TDK CGA5L1X7R1H106K160AE on r5 | R, V, P: direct | Drawing reading |
| [moteus change log](https://github.com/mjbots/moteus/blob/main/CHANGELOG.md) | firmware, "Unreleased" | Current step fix, most visible on n1, boards named, not in 1.2.1. Our pinned copy stops at 1.2.0; only the live page shows 1.2.1 | V: pinned copy. P: pinned copy direct, live copy by page reader | Maker's statement |
| [BMJ 1995](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668) | rule of three | 3 ÷ n, a 95% limit for n above 30 | R: page reader | Published method |
| [JLCPCB assembly terms](https://jlcpcb.com/help/article/61-Terms-and-Conditions-of-JLCPCB-Assembly-Service) | terms | No power-on test by default | R, V: page reader | Maker's terms |
| [REVEINJOINT](../../topics/REVEINJOINT.md) | opening; first table; bad runs by kind of fault | 91 and 82 of 630; 13 and 5 of 35; 96 of 98 | V, P: direct | Our simulation |
| [SHAKE](../../topics/SHAKE.md) | step 1 table | Noise limits by fingertip value. The c1 range is in [trigger](trigger.md), finding 3 | R, V, P: direct | Our estimate |
| [RESETSTOP](../../topics/RESETSTOP.md), [MEASURE](../../MEASURE.md) | bench test; test 3 | 100 µs and 1 ms limits, 20 pulls | R, V, P: direct | Our simulation, plan |
| [BUILDOPEN](../../topics/BUILDOPEN.md), `studies/buildopen/cost.py:12` | cost tables | Setup $15,500, prices, yields from 74 to 98% | R, V, P: direct | Our estimate |
| [EVIDENCE-DRIVES](../../EVIDENCE-DRIVES.md) | noise table | x1 noise 0.36 A | P: direct | Maker's value, no raw data |
| [Bought or copy](../debates/drive-bought-or-copy-VERDICT.md), [final](../debates/drive-bought-or-copy-FINAL.md), [bought or Revision E](../debates/drive-bought-or-reve-FINAL.md) | whole | What the judges decided | R, P: direct | Our judgement |

## Used only in the detail pages

| Source | Supports | Opened by | Evidence type |
|---|---|---|---|
| Cheap FOCer 2 thread, [text view](https://forum.esk8.news/raw/13631?page=9), pages 5 and 7–12; posts 717, 786, 812, 829, 831, 837, 862, 933, 966, 986, 1000, 1030 | Other bad boards, refunds, prices | R: page reader. V: 786, 831, 862, 966, 1000, 1030. P: 1000 | User reports |
| [Cheap FOCer 2](https://github.com/shamansystems/Cheap-FOCer-2/blob/master/README.md), [VESC6 open hardware](https://github.com/craigg96/VESC6_OPEN_HARDWARE), [ODRI driver](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/electronics/micro_driver_electronics/README.md), [Mini Cheetah issue 6](https://github.com/bgkatz/3phase_integrated/issues/6) | Prices, pad fault | R: page reader | User and designer reports |
| [2 oz driver board](https://oshwlab.com/andrewchen3128/bldc-driver-2-v4), [sale thread](https://forum.esk8.news/t/us-can-cheap-focer-2-s/42548) | Unfilled holes; tested boards at $45 | R: page reader | User reports |
| JLCPCB [prices](https://jlcpcb.com/help/article/pcb-assembly-price), [board limits](https://jlcpcb.com/capabilities/pcb-capabilities), [assembly limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), [X-ray guide](https://jlcpcb.com/help/article/x-ray-inspection-report-interpretation-guide) | Fees, copper, minimums, 25% voids | R, V: page reader | Maker's specification |
| JLCPCB [tests](https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities), [own parts](https://jlcpcb.com/help/article/consignment-part-terms-conditions) | Optional function test to the customer's procedure, price not stated; consignment | R: page reader | Maker's terms |
| PCBWay [limits](https://www.pcbway.com/pcb_prototype/PCB_assembly_Capabilities.html) | Minimum of 5 | R, V: page reader | Maker's specification |
| PCBWay [questions](https://www.pcbway.com/assembly-faq.html) | Spare parts needed | R: page reader | Maker's specification |
| Maker's fixtures: [2020](https://blog-575.pages.dev/2020/05/04/programming-and-testing-moteus-controllers), [2022](https://blog-575.pages.dev/2022/07/25/updated-moteus-test-fixture), [2023](https://blog-575.pages.dev/2023/07/15/5-side-pcb-test-fixture) | Test content and speed | R: page reader | Maker's report |
| Maker's posts: [2% noise failures](https://blog-575.pages.dev/2023/07/24/stm32g4-adc-performance-part-2/), [r4.11](https://blog-575.pages.dev/2022/05/11/moteus-r4-11/), [n1 gate fix](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) | Noise share, efficiency, n1 fault | R, V: page reader | Maker's report |
| Maker's posts: [r4.8](https://blog-575.pages.dev/tags/moteus_r48), [r4.5](https://blog-575.pages.dev/2020/11/06/moteus-r4-5/), [ratings](https://blog.mjbots.com/2025/09/11/updated-moteus-output-specifications/), [releases](https://github.com/mjbots/moteus/releases) | Shortages, ratings, versions | R: page reader | Maker's report |
| [Vishay-hosted paper](https://www.vishay.com/docs/49088/49088_technicalpaper.pdf), local `docs/datasheets/library/vishay_49088.pdf` | 5 mm from the edge; no screening on a board | R: direct, pages 1–3 | Authors' statement |
| [Analog Devices test](https://analogdevicesinc.github.io/system-level/solutions/reference-designs/adrd3161-01z/production-testing/) | 14-minute procedure | R, V: page reader | Maker's procedure |
| [TinyG test](https://github.com/synthetos/TinyG/wiki/TinyGv8-Production-Test-Instructions-for-Revision-2-Tester), [TinyG jigs](https://github.com/synthetos/TinyG/wiki/Test-Jigs) | Nearly open test with limits | R: first. V: both. Page reader | Maker's procedure |
| [Bitcraze](https://www.bitcraze.io/?p=8378), [Exclave](https://www.bunniestudios.com/blog/2018/exclave-hardware-testing-in-mass-production-made-easier/) | Test habits | R: page reader | Makers' advice |
| ODrive logs [52175](https://hackaday.io/project/11583/log/52175), [54680](https://hackaday.io/project/11583-odrive-high-performance-motor-control/log/54680-progress-update), [44133](https://hackaday.io/project/11583/log/44133) | Early rig, boards tested without it | R; V: 44133. Page reader | Maker's report |
| ODrive source, `independent/commercial/vendor/` | Test program, false one-time memory | R: direct | Code reading |
| [Stepper driver test](https://evertiq.com/design/25834) | Claims open test files; not found | V: page reader | Vendor claim |
| [Moteus-based board](https://hackaday.io/project/195374-m-u-l-e-t-motion-controller) | One first-time success | R, V: page reader | User report |
| DigiKey UK pages for [processor](https://www.digikey.co.uk/en/products/detail/stmicroelectronics/STM32G474CEU6/10326774), [x1 driver](https://www.digikey.co.uk/en/products/detail/texas-instruments/DRV8353SRTAR/10448389), [EPC2361](https://www.digikey.co.uk/en/products/detail/epc/EPC2361/26772295), [ICE40UP5K](https://www.digikey.co.uk/en/products/detail/lattice-semiconductor-corporation/ICE40UP5K-SG48I/9563352) | No stock on that day | R, V: page reader | Distributor listing |
| DigiKey UK pages for [STM32H743](https://www.digikey.co.uk/en/products/detail/stmicroelectronics/STM32H743ZIT6/7809238), [LMG1205](https://www.digikey.co.uk/en/products/detail/texas-instruments/LMG1205YFXR/7173738), [STM32F405](https://www.digikey.co.uk/en/products/detail/stmicroelectronics/STM32F405RGT6/2754208) | Stock on that day | R: page reader | Distributor listing |
| TI DRV8353 sheet, local `docs/datasheets/library/drv8353.pdf` | Logic inputs table: 100 kΩ typical, 70 µA maximum at 5 V | R, V: direct. P: text search | Maker's specification |
| same | Current shunt amplifier table: gain 19.4 to 20.6 at a setting of 20; offset drift 10 µV/°C typical | second look; C: text search | Maker's specification |
| moteus source, `fw/drv8323.cc` above `reg7`; `fw/test/simulation_fixture.h:195-201` | Step as current crosses zero, cure in the pinned copy; about 0.62 A RMS in the sum | second look; C: direct | Code reading, maker's measurement |

## Not opened, so not proof

| Item | State |
|---|---|
| Murata's sheet for the GRJ series | Not found. Search extracts of seller pages call it flexible-ended. A seller page did not answer |
| TDK's sheet for CGA5L1X7R1H106K160AE | A [copy at a distributor](https://www.farnell.com/datasheets/3669798.pdf) did not answer. Search extracts call it soft termination |
| ODrive Micro factory updates | Refused (403) |
| MacroFab's "no minimum" order | Search index only |
| Soldering standards (IPC) | Could not be opened. No limit quoted from them |
| Maker's shop pages for x1 and c1 | Refused. Live stock unverified |
| Forum reply that disputes the boot bit | Outweighed by ST's manual |

## Corrected after the citation audit

The corrector reopened these at the source on 2026-12-23: the FPGA board log, the JLCPCB test page, the change log and the BMJ page (page reader); the NASA paper, SLUA271C, RM0440 and the moteus and mjlib code (direct). All six audit corrections were right. No source here is marked confidential, as far as a word search of the local PDFs shows. The sheets under "Not opened" were not checked, and no figure is taken from them.
