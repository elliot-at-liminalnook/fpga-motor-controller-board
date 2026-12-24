# Sources for the patch review

All were read on 2026-12-23. **"Corrector"** means the line was opened again after the [citation audit](../audit/patches.md). **"Repairer"** means the writer of [REPORT](REPORT.md) opened the source again to settle a dispute. **"Researcher"** or **"reviewer"** means that agent's page says it opened it, and the repairer did not repeat that. "Summary" means a page reader returned a summary, not the full text.

Local vendor copies are in `independent/commercial/vendor/`. Study files are in `independent/commercial/`.

## Maker's source code

| Source | Part | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [moteus](https://github.com/mjbots/moteus/tree/dfd74db) `fw/bldc_servo_control.h` | 60-100, 501-554, 742-802, 941-1130, 1565-1625, 1667-1850 | Findings 2, 3, 7, 8; torn-save result; cooldown | Repairer, researchers, reviewer | Code reading |
| Same file, flux braking | 1437-1484 | Finding 8, 1.41 times | Researcher (current), reviewer | Code reading |
| moteus `fw/bldc_servo.cc` | 340-390, 1287-1344 | Finding 10, start-up race; output write | Repairer, researchers | Code reading |
| moteus `fw/bldc_servo_structs.h` | 42-60, 658-695, 720-771 | Defaults; order of saved values | Repairer, researchers | Code reading |
| moteus `fw/simple_pi.h` | Whole class | NaN path in finding 7 | Repairer, reviewer | Code reading |
| moteus `fw/drv8323.cc` | 117-131, 476-491 | Finding 10: no driver fault reported while the chip is disabled | Repairer, researchers | Code reading |
| moteus `fw/program_option_bytes.sh` | Whole | It changes option bit 26 only | Repairer, reviewer | Code reading |
| moteus `fw/aux_port.h:928`, `fw/moteus.cc:354-356`, `fw/moteus_controller.cc:509-553`, `fw/moteus_assert.cc:33-58`, `fw/stm32g4_flash.h:28-87`, `lib/python/moteus/moteus_tool.py:1300-1325, 1388-1391, 1443-1457` | Lines named | Findings 1, 5, 6; update steps | Researchers; corrector | Code reading |
| moteus `fw/motor_position.h:1359` | Angle moved forward one step | A rejected suspicion in [current](current.md) | Researcher; corrector | Code reading |
| moteus main branch, [`bldc_servo_control.h`](https://raw.githubusercontent.com/mjbots/moteus/main/fw/bldc_servo_control.h) | Timeout condition | Finding 3 still holds in the newest source | Researcher (whole), reviewer; page reader | Code reading |
| moteus main branch, [`moteus.cc`](https://raw.githubusercontent.com/mjbots/moteus/main/fw/moteus.cc) | Start-up | No reset flags read, no watchdog | Researcher (wires); summary | Code reading |
| [mjlib](https://github.com/mjbots/mjlib), local copy `b6f70e6`, `multiplex/micro_server.cc`. moteus `dfd74db` pins `9c3837b`; the size check in [its `micro_server.cc`](https://raw.githubusercontent.com/mjbots/mjlib/9c3837b37cf4e17c42fddae0c026568fb6e5498a/mjlib/multiplex/micro_server.cc) also uses the type asked for (page reader) | 212-247, 731-821 | Finding 5 | Repairer, researcher, reviewer | Code reading |
| mjlib `micro/persistent_config.cc` | 338-398 read in full; 409-445 searched | Finding 6 | Repairer, researchers, reviewer | Code reading |
| mjlib `micro/pool_map.h`, `multiplex/micro_server.h`, `multiplex/stream.h` | 72-86; 126; `WriteScalar` | Order of groups; default address 1; copy before check | Researchers | Code reading |
| [VESC](https://github.com/vedderb/bldc) `87253a9`: `timeout.c`, `motor/mcpwm_foc.c`, `conf_general.c` | 181-185, 244-252; 583-585; 358-362, 460-475 | Comparison: watchdog restarts, timeout in any mode, settings checksum | Researchers, reviewer, corrector | Code reading |
| [ODrive](https://github.com/odriverobotics/ODrive) `3a2e4dd`: `axis.hpp`, `axis.cpp`, `nvm_config.hpp`, `stm32_nvm.c` | `axis.hpp:86-87`; `nvm_config.hpp:92-105`; other parts | Comparison: axis watchdog, settings checksum | Researchers | Code reading |

## Our patches and programs

| Source | Part | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| `joint/image/combined/joint.patch` | 60-70, 120-190, 270-285, 438-545, 728-742, 800-806, 870-895, 1066-1140, 1235-1270 | Findings 1, 3, 5, 7, 9, 10 | Repairer, researchers, reviewer | Code reading |
| `studies/patchreview/combined/first.patch` | Searched | Lock present, lease absent, one register | Repairer, researcher | Code reading |
| `studies/patchreview/combined/motor.patch` | Register list, 1676-1713 | Finding 5 | Repairer | Code reading |
| `studies/patchreview/combined/motor-and-check.patch` | Most of it | Finding 2, seven walks | Researcher (whole) | Code reading |
| `studies/image/patches/0005-sync.patch` | 52-78 | Timed commands cancel each other | Repairer, researcher | Code reading |
| Other files in `studies/*/patches/` | See the four pages | Findings 1, 5, 9 | Researchers | Code reading |
| `studies/watchdog/prepare.py` | 250-275 | Finding 11 | Repairer, researcher, reviewer | Code reading |
| `studies/boardfirmware/fw/stopboard.c` | 125-150 | Stop wire closes as the reset is released | Repairer, reviewer | Code reading |
| `joint/outside/data.py`, `joint/image/settings.py` | 26-44; whole | Limit 60 A, 20 kHz, mode 10, cooldown 64, room 0.5 | Repairer | Our settings |

## Stored results

| Source | Part | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| `joint/image/results/levels.json` | `cycles`, `log`, job `short` | Healthy steps of 4,561 to 4,566 cycles (joint image) and 3,363 to 3,366 (maker). 4,554 and 3,686 come from runs with a planted fault. Reset at 3.5 ms | Repairer | Our simulation |
| `studies/image/results/timing.json` | `isr_cycles`, `duty_write_after_sample`, x1 | Gaps of 139 and 210 cycles, medians, holding position at 15 kHz | Repairer | Our simulation |
| `joint/image/results/timing.json` | `faults`, x1, 15 kHz | Rule 75 stopped a healthy motor there | Repairer | Our simulation |
| `studies/weakout/results/limits.json` | `chosen` | 50 A for 12 steps; 1.7 V | Repairer | Our choice from simulation |

## Data sheets and manuals

| Source | Page or section | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| ST [RM0440](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) Rev 9, `docs/datasheets/revc/rm0440.pdf` | 7.1.2 p. 270 | A chip restart also pulls the reset pin low; the reset holder | Repairer, reviewer | Maker's specification |
| Same | 7.4.28, p. 327 | Seven reset flags | Repairer (names), researchers | Maker's specification |
| Same | p. 111, option register (category 3 devices), production value 0xFFEF F8AA | Lowest brown-out level as delivered by ST. A moteus board was not read | Repairer, reviewer | Maker's specification |
| Same | p. 88-90, 102; 9.3.1, 9.3.12 | Memory at reset; cut flash writes; pins at reset | Researchers | Maker's specification |
| ST [DS12288](https://www.st.com/resource/en/datasheet/stm32g474ce.pdf) Rev 6, `docs/datasheets/revc/stm32g474re.pdf` | Table 58, p. 133: reset pin pull-up 25 / 40 / 55 kΩ; low is below 0.3 of the supply, high above 0.7 | Rise time of the reset pin, 1 to 7 ms | Corrector | Maker's specification |
| Same | Tables 18, 19, 47 | Brown-out levels; flash times | Researchers | Maker's specification |
| ST [ES0430](https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf) Rev 10, `independent/commercial/data/raw/watchdog/es0430.pdf` | 2.2.2, 2.2.3, 2.2.5, 2.2.6 | Chip errors around reset and flash | Researchers | Maker's specification |
| TI [DRV8353](https://www.ti.com/lit/ds/symlink/drv8353.pdf), `docs/datasheets/drv8353.pdf` | SLVSDY6A. Supply lockout, p. 15; amplifier, p. 14 | 8.0 to 8.8 V falling; amplifier range | Repairer (lockout), researchers | Maker's specification |
| TI [DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf) SLVSDJ3D, `docs/datasheets/library/drv8323.pdf` | Lockout, p. 17; p. 51-52 | 5.4 to 5.8 V; enable and sleep | Researchers, reviewer | Maker's specification |

## Our pages

| Page | Lines | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| PATCHREVIEW | Whole | Contradictions | Repairer | Project page |
| WEAKOUT | 13-20, 100-116, 143-147 | Finding 8: 90 of 240 stopped | Repairer | Our simulation |
| CURRENTCHECK | 9, 18-33, 196-217 | Field weakening off; peaks of 1.8 to 3.7 times | Repairer | Our simulation |
| WATCHDOG, FAULTWIRE, IMAGE, FIRMWARE, PACKAGE, PROTECTION | Quoted lines | Contradictions | Repairer | Project pages |
| RESETSTOP | 21 | 0.1 µF on the reset pin | Repairer | Our trace of the maker's board files |
| STOPBOARD | 65, 163-169, 326; 284 | Reset at 4.0 ms, brake grip at 32.5 ms, reset pull-up; pause after 8 ms without an answer on the bus | Repairer | Our simulation; quoted data sheet |
| `independent/commercial/emulator/README.md` | 126-134, 146-149 | Half periods; which modes have a timeout | Repairer | Our simulation |

## Could not be read, or weak

- Arm's manual on turning NaN into a whole number: not found. The effect of a NaN duty is **unverified**.
- Copper Development Association fact sheet: refused. The copper figure 0.00393 per °C rests on a search summary.
- Two papers on inverter faults: not opened. Nothing is claimed from them.
- Searches for user reports of these faults: a few, none found. One was refused because the search budget was used up.
- The compiled programs were not inspected. NaN results rest on the C++ rules for `min` and `max`.
