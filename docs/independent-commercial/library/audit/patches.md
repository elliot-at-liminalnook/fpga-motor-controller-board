# Citation audit: the moteus patches report holds, but 13 citations need repair

**2026-12-23. Every cited line or page below was opened, except where the table says otherwise. Nothing was run.**
Audited: [REPORT](../patches/REPORT.md) and [SOURCES](../patches/SOURCES.md).

## Score

| | REPORT | SOURCES | Sum |
|---|---:|---:|---:|
| Checked | 34 | 44 | **78** |
| Right | 26 | 38 | **64** |
| Wrong or incomplete | 8 | 5 | **13** |
| Could not check | 0 | 1 | **1** |

- **No error reverses a finding.** Two change what a reader would believe: R6 (numbers from runs with a planted fault) and R9 (one register does answer in the type asked for).
- "Incomplete" means that the claim is true, but the cited lines do not show all of it.
- **Confidential:** none of the five data sheets is marked confidential (searched as text).
- **Private details, home paths:** a search of the patches folder found none.
- **Quotes:** neither page quotes a source at length.
- **Links:** the GitHub, TI and ST links for moteus, VESC, ODrive, DS12288, ES0430, DRV8353 and DRV8323 open. The four PDFs online have the same revision as the local copies. The RM0440 link was too large for the page reader, so only the local Rev 9 copy was checked.
- **What this does not cover:** the detail pages (wires, current, service, whole) were opened only where REPORT or SOURCES leans on them.

## Replacement wording

**R6, finding 4, step length.** The file has 4,554, but in runs with a planted fault. Healthy runs give 4,561 to 4,566. The 3,686 comes from one run with a planted full-voltage fault and the rules off.
> A healthy step takes 4,561 to 4,566 cycles (median); the deadline is 4,250. The write is in time only if it comes over 311 to 316 cycles before the step ends. Without the rules one run, which had a planted fault, shows 3,686 cycles.

By hand: 4,561 − 4,250 = 311 and 4,566 − 4,250 = 316. The conclusion stays.

**R7, finding 4, gaps.** Both gaps were taken at another switching rate and in one mode. The report does not say so.
> Two other images show 139 cycles (maker's program: 3,327 − 3,188) and 210 cycles (our full image: 4,285 − 4,075). Both are medians for x1 holding position at 15 kHz, not 20 kHz.

**R9, finding 5, "whatever was asked".** Register 0x1e0, the step counter, does follow the type (J:1263-1264). It is the only one of our registers in `first.patch`.
> All our registers except 0x1e0 answer with 4 bytes whatever was asked. `first.patch` has only 0x1e0, so it is not affected.

Source line: `micro_server.cc:751-782` (size check) and `:798-806` (write); `mjlib/multiplex/stream.h`, `WriteScalar`; J:1255-1264; `motor.patch:1694-1695` (recorder words).

**R10, finding 6, order of saving.** The cited lines show that there is no checksum over the values. They do not show the order.
> Source: `mjlib/micro/persistent_config.cc:338-436` (load and save, layout checksum only); `mjlib/micro/pool_map.h:72-86` (keeps the order of registration); `moteus.cc:354-356` (`id` and `can` are registered last); `mjlib/multiplex/micro_server.h:126` (default address 1); [service](../patches/service.md) finding 3.

**R13, finding 7, numbers.** The cited patch lines give the logic, not the inputs.
> Source: J:173-190, J:484-539; `studies/weakout/results/limits.json` (1.7 V; 50 A for 12 steps); `joint/image/settings.py` (room 0.5); `joint/outside/data.py:21-27` (0.024 Ω winding, 0.0031 Ω path, copper 0.00393 per °C, which rests on a search summary).

Repeated by hand: 0.0271 / 0.0351 = 0.772. Then 1.7 / 0.772 = 2.2 V, and 1.7 / (0.772 − 0.386) = 4.4 V. Both are right.

**R14, finding 8, braking energy.** Lines 1093-1099 show only that the two currents are limited one by one.
> Source: `bldc_servo_control.h:1093-1099` (separate limits) and `:1437-1484` (braking energy asks for the second current); [WEAKOUT](../../topics/WEAKOUT.md) line 111.

**R18, finding 10, driver chip off.** The cited lines show the race, not why no fault follows.
> Source: J:1122-1134; `bldc_servo.cc:340-366` (race) and `:1307-1314` (a fault disables the chip); `drv8323.cc:483-488` (no fault is reported while the chip is disabled).

**R32, "A restart may take 1 to 7 ms".** This is only the time for the reset pin to rise. No source is given, and WATCHDOG line 144 says that the drive answers the bus after 15 to 18 ms.
> The reset pin may need 1 to 7 ms to rise before the program starts (estimate: 25 to 55 kΩ, DS12288 Rev 6 Table 58, p. 133, with 0.1 µF, RESETSTOP line 21). The board resets at 3.5 to 4 ms.

By hand: 25 kΩ × 0.1 µF × ln(1/0.7) = 0.9 ms; 55 kΩ × 0.1 µF × ln(1/0.3) = 6.6 ms. Use the same words in the last experiment card.

**S8, list of moteus files.** `moteus_tool.py` is not in `fw/`, and no lines are named.
> moteus `fw/aux_port.h:928`, `fw/moteus.cc:354-356`, `fw/moteus_controller.cc:509-553`, `fw/moteus_assert.cc:33-58`, `fw/stm32g4_flash.h:28-87`, `fw/motor_position.h:1359`, `lib/python/moteus/moteus_tool.py:1300-1325, 1388-1391, 1443-1457`

**S11, mjlib.** No version is given, and the local copy is not the one that moteus `dfd74db` uses.
> [mjlib](https://github.com/mjbots/mjlib), local copy `b6f70e6`. moteus `dfd74db` pins `9c3837b`; the size check in [its `micro_server.cc`](https://raw.githubusercontent.com/mjbots/mjlib/9c3837b37cf4e17c42fddae0c026568fb6e5498a/mjlib/multiplex/micro_server.cc) also uses the type asked for.

The pinned file was read through a page reader. So finding 5 holds for the version that is built, which [SECOND-1](../patches/SECOND-1.md) left open.

**S14, VESC.** The path is short of a folder and there is no version. This audit opened `timeout.c` and `conf_general.c`, not `mcpwm_foc.c`.
> VESC `87253a9`: `timeout.c:181-185, 244-252`, `motor/mcpwm_foc.c`, `conf_general.c:358-362, 460-475`

**S33, pull-up.** The reset pin's own row can be read directly, so the caveat can go.
> DS12288 Rev 6, Table 58, p. 133: reset pin pull-up 25 / 40 / 55 kΩ; low is below 0.3 of the supply, high above 0.7.

**S43, STOPBOARD.** Line 284 is about a silent bus, which the "Supports" cell does not mention.
> Lines 65, 163-169, 326: reset at 4.0 ms, brake grip at 32.5 ms, reset pull-up. Line 284: pause after 8 ms without an answer on the bus.

## Every citation in REPORT

J is `joint/image/combined/joint.patch`. "Control" is `bldc_servo_control.h` at moteus `dfd74db`.

| # | Finding, citation | Verdict | What the source shows |
|---|---|---|---|
| R1 | 1, J:879 | Right | Tests the two watchdog flags only |
| R2 | 1, RM0440 7.4.28 | Right | Seven reset flags. Page 327 |
| R3 | 2, whole finding 1; `ISR_MaybeChangeMode` | Right | Defaults are 0, false or NaN; control 1667-1761 tests no guard |
| R4 | 3, control 1805-1808 | Right | Only position and stay-within modes time out |
| R5 | 3, J:1132 | Right | Current mode is in the "healthy" list |
| R6 | 4, `levels.json` | **Wrong** | 4,554 is from runs with a planted fault |
| R7 | 4, `studies/image/results/timing.json` | **Incomplete** | 139 and 210 are there, at 15 kHz |
| R8 | 5, `micro_server.cc:731-821` | Right | Checks the size asked for, writes the real value |
| R9 | 5, J:1255-1262 | **Wrong** | 0x180 to 0x182 as claimed, but 0x1e0 follows the type |
| R10 | 6, `persistent_config.cc:338-436` | **Incomplete** | No checksum of values; order not shown there |
| R11 | 6, service finding 3 | Right | Order and address 1 |
| R12 | 7, J:173-190 | Right | Stay-within is not in the list; timeout mode is |
| R13 | 7, J:484-539 | **Incomplete** | Logic right; inputs of the sums not cited |
| R14 | 8, control 1093-1099 | **Incomplete** | Separate limits; braking is at 1437-1484 |
| R15 | 8, WEAKOUT 111 | Right | 90 of 240 with field weakening |
| R16 | 9, J:733-740, 804, 127 | Right | Direction from the sensor's sign; a negative scale is refused; the pulse ends at a trip |
| R17 | 10, J:1122-1134 | Right | Pulse depends on the mode |
| R18 | 10, `bldc_servo.cc:340-366` | **Incomplete** | Shows the race only |
| R19 | 11, `prepare.py:262-266` | Right | Any other cause sets the window watchdog flag |
| R20 | WATCHDOG 145 | Right | Off until a stop; the section says "after a reset" |
| R21 | PATCHREVIEW 87 | Right | Go for an unloaded motor |
| R22 | PATCHREVIEW 91 | Right | No hazard found |
| R23 | PATCHREVIEW 47 | Right | Fixed by 0102; a limit out of reach is not covered |
| R24 | PATCHREVIEW 35 | Right | Fixed by 0101 |
| R25 | FAULTWIRE 45 | Right | Says commanded torque |
| R26 | FAULTWIRE 65 | Right | 100 ms, no mode named |
| R27 | PACKAGE 140 | Right | 0.05 s, no mode named |
| R28 | PROTECTION 156 | Right | 0.02 s, no mode named |
| R29 | IMAGE 128 | Right | None missed. 0005-sync 52-78 cancels a waiting command |
| R30 | FIRMWARE 63 | Right | Nothing lost |
| R31 | WEAKOUT 145 | Right | "Did not run"; `levels.json` shows later runs |
| R32 | Unknowns, 1 to 7 ms | **Incomplete** | No source; it is the pin's rise time only |
| R33 | Rejected objection, 3.5 + 0.9 + 32 | Right | `levels.json` log 3.5 ms; STOPBOARD 167 grip 32.5 ms; sum 36.4 ms |
| R34 | Cooldown 64, 12.8 ms | Right | `data.py`; control 1565-1573; 256 / 20,000 Hz = 12.8 ms |

## Every citation in SOURCES

| # | Source | Verdict | Note |
|---|---|---|---|
| S1 | Control, main ranges | Right | |
| S2 | Control 1437-1484 | Right | |
| S3 | `bldc_servo.cc` | Right | |
| S4 | `bldc_servo_structs.h` | Right | |
| S5 | `simple_pi.h` | Right | A NaN stays in the integral |
| S6 | `drv8323.cc` | Right | |
| S7 | `program_option_bytes.sh` | Right | Mask 0x04000000 is bit 26 |
| S8 | List of other moteus files | **Wrong** | Folder of `moteus_tool.py`; no lines |
| S9 | moteus main, control | Right | Page reader: same condition |
| S10 | moteus main, `moteus.cc` | Right | Page reader: no reset flag or watchdog |
| S11 | mjlib `micro_server.cc` | **Incomplete** | No version |
| S12 | mjlib `persistent_config.cc` | Right | |
| S13 | mjlib `pool_map.h`, `micro_server.h`, `stream.h` | Right | Add lines 72-86 and 126 |
| S14 | VESC | **Wrong** | Path and version; `mcpwm_foc.c` not opened here |
| S15 | ODrive | Right | `axis.hpp:86-87`, `nvm_config.hpp:92-105`; copy is `3a2e4dd`; `stm32_nvm.c` exists, not opened here |
| S16 | `joint.patch` | Right | |
| S17 | `first.patch` | Right | Lock at 318; no lease; one register |
| S18 | `motor.patch` | Right | |
| S19 | `motor-and-check.patch` | Right | Defaults, lock and health list opened |
| S20 | `0005-sync.patch` | Right | |
| S21 | Other files in `studies/*/patches/` | **Could not check** | No files or lines named |
| S22 | `studies/watchdog/prepare.py` | Right | |
| S23 | `stopboard.c` | Right | Lines 141-146 |
| S24 | `data.py`, `settings.py` | Right | |
| S25 | `levels.json` | Right | All three numbers exist; see R6 for the condition |
| S26 | `studies/image/results/timing.json` | Right | See R7 |
| S27 | `joint/image/results/timing.json` | Right | Fault 75, x1, 15 kHz |
| S28 | `limits.json` | Right | 50 A, 12 steps, 1.7 V |
| S29 | RM0440 7.1.2, p. 270 | Right | |
| S30 | RM0440 7.4.28 | Right | p. 327 |
| S31 | RM0440, option register | Right | Add p. 111, the chapter for category 3 devices |
| S32 | RM0440 p. 88-90, 102; 9.3.1, 9.3.12 | Right | 9.3.1 is p. 348, 9.3.12 is p. 353 |
| S33 | DS12288, pull-up row | **Wrong** | General pin row; use Table 58 |
| S34 | DS12288, Tables 18, 19, 47 | Right | p. 85 and 124 |
| S35 | ES0430 2.2.2, 2.2.3, 2.2.5, 2.2.6 | Right | Rev 10 |
| S36 | DRV8353 | Right | SLVSDY6A. Lockout is on p. 15, amplifier on p. 14 |
| S37 | DRV8323 | Right | Lockout is on p. 17 |
| S38 | PATCHREVIEW | Right | |
| S39 | WEAKOUT | Right | |
| S40 | CURRENTCHECK | Right | 1.8 to 3.7 times is for field weakening |
| S41 | WATCHDOG, FAULTWIRE, IMAGE, FIRMWARE, PACKAGE, PROTECTION | Right | See R20 to R31 |
| S42 | RESETSTOP 21 | Right | |
| S43 | STOPBOARD | **Incomplete** | Purpose of line 284 not stated |
| S44 | `emulator/README.md` | Right | |

SOURCES itself lists four things as not read or weak: Arm's manual, the copper fact sheet, two papers and the user-report search. They are not in the score.
