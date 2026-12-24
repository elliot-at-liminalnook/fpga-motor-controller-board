# Citation audit: field report

**The advice holds, but seven statements need new wording.** The one with the largest error is finding 3: the old n1 turn-off current was about 800 mA, not 300 mA.

Checked 2026-12-23, 17:15 to 17:20, against [REPORT.md](../field/REPORT.md) (saved 17:02) and [SOURCES.md](../field/SOURCES.md). Nothing was run or measured.

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 52 | 44 | 7 | 1 |

- "Wrong" includes a claim that is only partly supported, a missing condition, and a line number that has moved.
- "Pin" is the local moteus source, commit `dfd74db`. I read those lines directly.
- Web pages were read through a tool that summarises them. Check exact wording before quoting.

## Replace these

**W1. Finding 2, title and value.** The r5 does not belong. The release note says only "boards that aren't moteus-r4". The hardware file at 0.1-20260430 knows families 0 to 3 and stops on any other. The changelog adds the r5 at 1.2.0.

> **2. Older crash handling left n1, c1 and x1 switched on.**
> - Value: releases before 0.1-20260505 pulled only PA3 and PC3 low. PA3 is the r4's driver enable. The n1, c1 and x1 use PC14 and PC15. The r5 came later, in 1.2.0.
> - Source: release note; [old handler](https://raw.githubusercontent.com/mjbots/moteus/0.1-20260430/fw/moteus_hardfault_handler.cc); [old pin table](https://raw.githubusercontent.com/mjbots/moteus/0.1-20260430/fw/moteus_hw.cc); pin `fw/moteus_hw.cc:299-300, 398-399, 752`.

**W2. Finding 3, value.** 300 mA is the stored setting, not the current. At 1.0.0 the code looked it up in the DRV8323 table, where the first entry of at least 300 is 340 mA, code 6. The n1 carries a DRV8353, where code 6 means 800 mA. The blog gives no currents at all.

> - Value: the stored turn-off setting was 300 mA, but it was looked up in another chip's table. By that lookup the n1's chip gave about **800 mA**. It is now 200 mA high side and 100 mA low side. Turn-on fell from about 400 mA to 150 mA. The maker says this likely contributed to damage on "many deployed" boards, mostly at 36 V and up with poor solder.
> - Source: blog (damage only); `CHANGELOG.md` 1.1.2; `moteus_tool.py:135-150, 172-187`; [chip choice at 1.0.0](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.cc); [settings at 1.0.0](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.h); TI DRV8353 data sheet SLVSDY6A, PDF pages 60 and 61; `hw/n1/r1.3/moteus_n1.brd:3264-3266` (the chip fitted).
> - Type: maker's statement, code reading, maker's specification, hand lookup.

**W3. Finding 4, source of "80 A for 3 s".** `PARTS.md:10` gives 24 mΩ, 0.083 N·m/A and 40 A in still air. It does not give 80 A. ODrive's page does.

> ODrive rates this motor 80 A for 3 s ([motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html); copied in `joint/outside/data.py:10`).

**W4. Finding 4, "from 44.8 V".** This is true only at our own setting. The start voltage is `servo.max_voltage` minus 3 V on an x1. As delivered that is 56 − 3 = 53 V.

> - Flux braking (burning energy as voltage rises) does the same from 44.8 V with our `servo.max_voltage` of 47.8 V, above a working clamp. As delivered, an x1 starts at 53 V (`fw/bldc_servo_structs.h:518-526, 658-660`; topics/PACKAGE.md:138).

**W5. Contradiction table, EVIDENCE-DRIVES.md:56.** "Every release does" is too broad. At 1.0.0 the n1 took the DRV8323 path, which already writes 0 to the calibration bit. The changelog dates the n1's step from 1.1.0. At 1.2.1 the c1 and the r4.5 and older are on that path.

> | EVIDENCE-DRIVES.md:56 | Says older firmware may lack the amplifier fix. The newest release, 1.2.1, lacks it too. An n1 got the step only from 1.1.0, but before 1.1.2 it has the gate fault |

Finding 1 should also say: "An n1 at 1.0.0 does not have this fault. It has the gate fault of finding 3."

**W6. Contradiction table, FAULTWIRE.md:39.** The line does name an n1 revision: it says the traces were followed in `hw/n1/r1.3`. The page was last changed at 13:32, before the report.

> | topics/FAULTWIRE.md:39 | "Same pins" holds for the processor, not the c1 connector. It cites n1 r1.3 but does not warn that r1.2 joins the two pins |

**W7. Contradiction table, BENCHDAY.md:39.** The clamp is now on line 47. The page changed at 17:13, after the report. The point still holds: the page has no diode.

> | topics/BENCHDAY.md:47 | Names a clamp but no diode; MEASURE.md:68 names one |

**Optional, finding 5.** The citation is right: the log reports trips at a 46 V limit and none at 30 V. But the bus then stayed at 24.08 to 24.41 V, below the 27 V where flux braking starts. The log does not explain that. Suggested addition:

> In the repeat run the bus peaked at 24.41 V, below the 27 V start of flux braking, so how the setting helped is not shown.

## Could not open

| Citation | What happened | What to do |
|---|---|---|
| Forum post on the ADP5301 (finding 6) | Timed out. A fresh search extract agrees: one user says the part shuts down in direct sun | Keep "unverified" |

## Every citation

| # | Finding | Citation | Result | What the source says |
|---:|---|---|---|---|
| 1 | 1 | Commit 3881a71 | Right | The bit is now always 0; gives no step size |
| 2 | 1 | `fw/drv8323.cc:416-422` | Right | "multi-count step" is in the comment |
| 3 | 1 | `CHANGELOG.md`, Unreleased | Right | r4.8 and later, n1, x1, r5, "some units" |
| 4 | 1 | Release list | Right | 1.2.1 is the newest; its `drv8323.cc` still sets the bit to 1 |
| 5 | 1 | 0.0806 A and 0.067 N·m | Right | 3.3 ÷ (4096 × 0.0005 × 20) = 0.0806 A. × 2/3 × 0.083 × 15 = 0.067 |
| 6 | 2 | Release 0.1-20260505 | **Wrong, W1** | Says non-r4 boards; no r5 support existed |
| 7 | 2 | `fw/moteus_hw.cc:752` | Right | The new function uses each board's own pins |
| 8 | 3 | Blog, damage and quote | Right | 36 V or higher, poor solder. Its version floor is "1.1.x" |
| 9 | 3 | `CHANGELOG.md` 1.1.2 | Right | 1.1.0 and 1.1.1 are called erroneous |
| 10 | 3 | `moteus_tool.py:172-187`, currents | **Wrong, W2** | 300 is a setting in the wrong table |
| 11 | 3 | `moteus_tool.py:190-203`, untouched settings | Right | Compares register codes with the old defaults |
| 12 | 4 | `fw/bldc_servo_control.h:1431-1494` | Right | Adds d-axis current; braking current is not reduced |
| 13 | 4 | `ISR_DoCurrent` | Right | Each current limited alone (1093-1099); power is a signed sum (1108-1110) |
| 14 | 4 | `fw/moteus_hw.cc:576-580` | Right | 1,775 W × 20/30 = 1,183 W. The 20 kHz is our setting; delivered is 15 kHz |
| 15 | 4 | `PARTS.md:10`, 80 A | **Wrong, W3** | Not on that line. The other motor values are |
| 16 | 4 | 44.8 V | **Wrong, W4** | Condition missing |
| 17 | 4 | 85 A and 260 W | Right | √(60² + 60²) = 84.9 A; 1.5 × 85² × 0.024 = 260 W |
| 18 | 5 | Arm log, section 2 | Right, add a caution | Compares 46 V with 30 V: trip, then no trip. See the optional wording |
| 19 | 5 | RSP-1500 sheet, protection table | Right | 27.6 to 32.4 V on the 24 V model; shuts down, needs re-power. File dated 2026-06-15 |
| 20 | 5 | 27 V, 24 A, 21 W | Right | Margin 3 V, 0.025 Ω: `fw/bldc_servo_structs.h:658-661` |
| 21 | 5 | Clamp at 40.8 V | Right | `joint/outside/data.py:18` |
| 22 | 6 | `mechanical-setup.md:28-32` | Right | Fails in sunlight; c1, r4, r5 and x1 cleared |
| 23 | 6 | `hw/n1/r1.3/moteus_n1.brd:4511` | Right | ADP5301 in a nine-ball package |
| 24 | 6 | Forum post | Could not open | See above |
| 25 | 7 | r4.11 board file, 3923-3925 | Right | Pin 2, processor pin 7, one capacitor |
| 26 | 7 | n1 r1.2 and r1.3 board files | Right | Same three pads. Also true of n1 r1 and r1.1 and r4.3, r4.5 and r4.8 |
| 27 | 7 | Pin list of 2024-04-30 | Right | Pin 2 is NRST. It names no board |
| 28 | 7 | n1 and r4 drawings | Right | No NRST text label in either. The report should cite the files: `docs/reference/n1/` and `r4/` |
| 29 | 8 | n1 r1.2 board file, 7686-7773 | Right | R33 and R34, 2 kΩ each (lines 4242 and 4253), meet on one net |
| 30 | 8 | n1 r1.3, diodes | Right | D13 and D14 sit between the resistors and that net |
| 31 | 8 | Stop-input patch | Right | Needs two high readings in a row |
| 32 | 9 | Issue 124 | Right | Fixed in 1.2.1, confirmed by the reporter |
| 33 | 9 | Comparison 1.2.0 to 1.2.1 | Right | Blocks starting at "offset 42 or later" were left out |
| 34 | 9 | 1.0.0 as the first bad release | Right | [1.0.0 pins mjlib](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/tools/workspace/mjlib/repository.bzl) `0dacef3`, whose [read code](https://raw.githubusercontent.com/mjbots/mjlib/0dacef3/mjlib/multiplex/micro_server.cc) returns without a reply when a reserve of varuint size + CRC + 16 bytes is not left. I did not read the two constants |
| 35 | 9 | 15 values, 3 lost | Right | Recounted from `probe/src/main.rs`: 3 + 23 + 8 + 8 = 42, then 10 and 4 |
| 36 | 10 | `aux1.kicad_sch:544-556` | Right | 1 × 4, 1.27 mm, populate 0 |
| 37 | 10 | AUX2 has a connector | Right, no source given | Add `hw/c1/r1.2/aux2.kicad_sch:1289-1307` and `fw/moteus_controller.cc:469-479` |
| 38 | 11 | Arm log, magnets | Right | 11.71° three times. The slip is logged as 17.6°, but only known to steps of 51.4° |
| 39 | 11 | Arm log, wire, ratio, board, resistance | Right | 6 to 7 % for the loose wire; 47.46 to 62.63 mΩ is 32 % |
| 40 | 12 | Arm issue 83 | Right | Braking into a supply that cannot sink. Same author as the arm log |
| 41 | 12 | Rover issue 52 | Right | "Most likely", no current limit. Opened 2024-07-26 |
| 42 | 12 | Garden robot page | Right | A development-kit board; no cause |
| 43 | 13 | Vishay 88392, p. 2 | Right | 56.7 to 62.7 V; 82.4 V at 7.3 A. Add the [public link](https://www.vishay.com/docs/88392/smbj.pdf) |
| 44 | 13 | Boards use the "D" part | Right | x1 `power_input.kicad_sch:4738`; n1 `.brd:4032` (r1.2) and `4051` (r1.3). The n1 source is a board file, not a schematic |
| 45 | Table | EVIDENCE-DRIVES.md:56 | **Wrong, W5** | Too broad |
| 46 | Table | EVIDENCE-DRIVES.md:57, ARCHITECTURE.md:212, PACKAGE.md:24 | Right | All say 1.1 or newer |
| 47 | Table | PACKAGE.md:139 and :24 | Right | Says a limit takes braking torque away; no light cover |
| 48 | Table | BENCHDAY.md:39, MEASURE.md:68 | **Wrong, W7** | BENCHDAY line moved; MEASURE is right |
| 49 | Table | FAULTWIRE.md:39 | **Wrong, W6** | Names n1 r1.3 |
| 50 | Table | TELEMETRY:42, WATCHDOG:48, PATCHREVIEW:111, RECOVER:409, EVIDENCE-DRIVES:116-129 | Right | All five lines say what the report says |
| 51 | Top | Same version number | Right | `0x010100` in both the pin (`fw/moteus_hw.h`) and [1.2.1](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.2.1/fw/moteus_hw.h) |
| 52 | Review | 6.4 ms wait at 1.0.0 | Right | (256 − 64) ÷ 30,000 Hz = 6.4 ms. The 64 is from the pin |

## Other checks

- **Quotes:** all under 15 words.
- **Confidential marks:** none found in the Vishay, TI or Mean Well text I searched.
- **Private details and home paths:** none in the field folder. The links do contain public GitHub account names.
- **Links:** every web link in the report opened except the forum page.
- **SOURCES.md:** add ODrive's motor page, the DRV8353 sheet, and the 1.0.0 `drv8323.cc` and `drv8323.h`.

**Not covered:** the claim that SUPPLY.md does not conflict, and sources used only by the detail pages. I did not recheck the c1, x1 and r5 reset nets.
