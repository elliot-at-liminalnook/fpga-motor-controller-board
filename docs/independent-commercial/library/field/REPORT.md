# moteus in the field: what to change

**Keep buying moteus, but fix the firmware by hash and check each board at start-up.** The defects are real, but fixed in the open; the newest fix is not in a release yet. Nothing here favours a custom drive.

We measured nothing. "Pin" is our copy of the maker's source, commit `dfd74db`. Details: [issues](issues.md), [reports](reports.md), [revisions](revisions.md), [review](REVIEW.md), [sources](SOURCES.md).

## What it changes in our design

Eight changes stand after the [second look](SECOND.md).

1. **Firmware.** Load nothing older than 1.2.1. Joints with our health and stop wires need the pin, for our patches. Record the git hash: 1.2.1 and the pin report the same version number (findings 1, 2, 9).
2. **n1 gate setting.** No n1 below 1.1.2. After a flash or restore, read back `idriven_hs_ma` 200 and `idriven_ls_ma` 100 (3).
3. **Regen limit.** Leave it off on the battery, but correct the reason (4).
4. **Bench.** Add a series diode. Keep the clamp, capacitor and discharge resistor (5).
5. **Light.** Cover every n1 without blocking its fan (6).
6. **n1 revision.** Ask for r1.3. Never put our wires on AUX1 D and E of an r1.2 (8).
7. **c1.** Solder AUX1, or use AUX2 A and D (10).
8. **Start check.** Look for magnet slip, a loose motor wire and unsaved settings. Set no limits yet (11).

**Fallen as changes:** findings 7, 12 and 13.

## Findings

**1. No release has the fix for a current step near zero.**
- Value: "multi-count", size unpublished, on some r4.8 and later, n1, x1 and r5 boards. One count is at most 0.0806 A × 2/3 × 0.083 N·m/A × 15 = 0.067 N·m at our heavy joint, before gear loss.
- An n1 at 1.0.0 does not have this fault. It has the gate fault of finding 3.
- Source: [commit 3881a71](https://github.com/mjbots/moteus/commit/3881a71); pin `fw/drv8323.cc:416-422`; `CHANGELOG.md`; [releases](https://github.com/mjbots/moteus/releases).
- Type: maker's statement, code reading. Confidence: high; low on size.
- Affects: EVIDENCE-DRIVES.md, topics/PACKAGE.md.

**2. Older crash handling left n1, c1 and x1 switched on.**
- Value: releases before 0.1-20260505 pulled only PA3 and PC3 low. PA3 is the r4's driver enable. The n1, c1 and x1 use PC14 and PC15. The r5 came later, in 1.2.0.
- Source: [release note](https://github.com/mjbots/moteus/releases/tag/0.1-20260505); [old handler](https://raw.githubusercontent.com/mjbots/moteus/0.1-20260430/fw/moteus_hardfault_handler.cc); [old pin table](https://raw.githubusercontent.com/mjbots/moteus/0.1-20260430/fw/moteus_hw.cc); pin `fw/moteus_hw.cc:299-300, 398-399, 752`.
- Type: maker's statement, code reading. Confidence: high.
- Affects: topics/WATCHDOG.md.

**3. The n1 was switched too hard until 1.1.2.**
- Value: the stored turn-off setting was 300 mA, but it was looked up in another chip's table. By that lookup the n1's chip gave about **800 mA**. It is now 200 mA high side, 100 mA low side. Turn-on fell from about 400 to 150 mA.
- The maker says this likely contributed to damage on "many deployed" boards, mostly at 36 V and up with poor solder.
- The update tool corrects only untouched settings. `--restore-config` skips that repair.
- Source: [blog](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/) (damage only); `CHANGELOG.md` 1.1.2; `moteus_tool.py:135-203, 1273-1294`; 1.0.0 [chip choice](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.cc) and [settings](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.h); TI DRV8353 sheet SLVSDY6A, PDF pages 60-61; `hw/n1/r1.3/moteus_n1.brd:3264-3266`.
- Type: maker's statement, code reading, maker's specification. Confidence: high.
- Affects: EVIDENCE-DRIVES.md, ARCHITECTURE.md, topics/PACKAGE.md.

**4. The regen limit adds winding current. It does not cut braking current.**
- `servo.max_regen_power_W` adds a second current that makes heat, not torque. The code limits each separately.
- Worst case at our 60 A setting: √(60² + 60²) = **85 A**, and 1.5 × 85² × 0.024 Ω = 260 W. ODrive rates this motor [80 A for 3 s](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html).
- Flux braking (burning energy as voltage rises) does the same from 44.8 V with our `servo.max_voltage` of 47.8 V, above a working clamp. As delivered, an x1 starts at 53 V.
- On a bench supply the limit may stay, at the price of winding heat.
- Source: pin `fw/bldc_servo_control.h:1431-1494`; `fw/bldc_servo_structs.h:518-526, 658-669`; `joint/outside/PARTS.md:10`.
- Type: code reading, estimate. Confidence: high on the code, medium on the numbers.
- Affects: topics/PACKAGE.md, MEASURE.md.

**5. Braking can shut off a bench supply before our clamp acts.**
- Value: one 24 V arm tripped its supply, which shuts off at 27.6 to 32.4 V. Our clamp starts at 40.8 V.
- With `servo.max_voltage` at 30 it did not trip. The bus then peaked at 24.41 V, below the 27 V start of flux braking, so how the setting helped is not shown.
- The diode is our design decision, not the user's cure. Its voltage rating is open.
- Source: [arm log](https://raw.githubusercontent.com/rioharper/CineWave/j3-commissioning-and-travel/docs/motor-commissioning.md), section 2; [supply data sheet](https://www.meanwell.com/Upload/PDF/RSP-1500/RSP-1500-SPEC.PDF).
- Type: user report, maker's specification. Confidence: high that it happened, low on the cure.
- Affects: topics/BENCHDAY.md, MEASURE.md.

**6. Sunlight makes the n1's regulator fail.**
- Value: no light level or revision is given. The maker clears the other boards.
- Source: pin `docs/guides/mechanical-setup.md:28-32`.
- Type: maker's specification. Confidence: high.
- Affects: topics/PACKAGE.md, topics/FIRSTJOINT.md.

**7. Debug pin 2 is reset; the n1 and r4 drawings are very likely wrong.** *Fell: our pages already ask for the meter check.*
- Source: r4.11, n1 r1.2 and r1.3 board files; drawings in `docs/reference/n1/` and `r4/`; [2024 pin list](https://raw.githubusercontent.com/mjbots/moteus/0.1-20240430/docs/reference.md).
- Type: code reading. Confidence: high for files, medium for sold boards.

**8. On n1 r1.2 the stop wire probably does not stop the motor.**
- Value: two 2 kΩ resistors join the stop and health pins. Our stop board stops by letting go of the wire, so a stop command looks like a broken wire. The pin then follows the health pulse, and our patch never sees two highs in a row. r1.3 adds diodes.
- Our start test should refuse such a board, and the reset lead still works. An r1.2 reports `hwrev` 0, an r1.3 reports 1.
- Source: `hw/n1/r1.2/moteus_n1.brd:7686-7773`; `fw/aux_port.h:840-845`; `fw/moteus_hw.cc:243-253`; topics/STOPBOARD.md, wire table; our stop-input patch.
- Type: code reading, estimate. Confidence: high on the path, medium on behaviour.
- Affects: topics/FAULTWIRE.md.

**9. Releases 1.0.0 to 1.2.0 drop the end of long replies, with no error.**
- Value: blocks starting at byte 42 or later vanish. Our 15-value request reaches 3 + 23 + 8 + 8 = 42 bytes, so 3 values are lost.
- The issue shows 1.1.2 failing. For 1.0.0 it is our reading of the [library it uses](https://raw.githubusercontent.com/mjbots/mjlib/0dacef3/mjlib/multiplex/micro_server.cc).
- Source: [issue 124](https://github.com/mjbots/moteus/issues/124); [fix](https://github.com/mjbots/moteus/compare/firmware/v1.2.0...firmware/v1.2.1).
- Type: user report, maker's fix, code reading. Confidence: high.
- Affects: topics/TELEMETRY.md.

**10. The c1's AUX1 connector is not fitted.**
- Value: four bare holes, 1.27 mm apart. AUX2 has a connector. But an SPI output sensor needs AUX2 A, so a c1 with both needs AUX1.
- Source: `hw/c1/r1.2/aux1.kicad_sch:544-556`, `aux2.kicad_sch:1289-1307`; `fw/moteus_controller.cc:469-479`.
- Type: code reading. Confidence: high.
- Affects: topics/FAULTWIRE.md, topics/STOPBOARD.md.

**11. One arm had set-up faults a start check should find.**
- An unglued magnet slipped, by an unknown amount. A misplaced one gave 11.7° of error. One gear ratio was never saved.
- A loose motor wire raised resistance 6 to 7%. Copper warming by 17 °C does the same, so correct for temperature.
- Source: same log. Type: user measurement. Confidence: medium, one arm.
- Affects: COMMISSIONING.md, topics/RECOVER.md.

**12. Three projects say they lost a moteus.** *Fell: no known cause.*
- Source: [arm](https://github.com/rioharper/armature/issues/83), [rover](https://github.com/TrickfireRobotics/viator/issues/52), [garden robot](https://digitalhabitat.github.io/gardenbot/systems/steering-system/steering-motor-controller).
- Type: user report. Confidence: low on cause. Affects: EVIDENCE-DRIVES.md, one line.

**13. The surge part on n1 and x1 lets the supply pass 54 V.** *Fell: "reset first, cut later" covers it.*
- Value: the SMBJ51D starts conducting at 57.6 to 61.8 V and reaches 81.2 V at 7.4 A.
- Source: [Vishay 87606](https://www.vishay.com/docs/87606/smbj5cdthrusmbj120cd.pdf), p. 2; `hw/x1/r1/power_input.kicad_sch:4738`; `hw/n1/r1.3/moteus_n1.brd:4051`.
- Type: maker's specification. Confidence: high.

## Contradictions with our pages

| Page and line | Problem |
|---|---|
| EVIDENCE-DRIVES.md:56 | Says older firmware may lack the amplifier fix. The newest release, 1.2.1, lacks it too. An n1 got the step only from 1.1.0, but before 1.1.2 it has the gate fault |
| EVIDENCE-DRIVES.md:57, ARCHITECTURE.md:212, topics/PACKAGE.md:24 | "1.1 or newer": the maker marks 1.1.0 and 1.1.1 erroneous |
| topics/PACKAGE.md:24, :139 | No light cover; a regen limit does not take braking current away |
| topics/BENCHDAY.md:47 | Names a clamp but no diode; MEASURE.md:68 names one |
| topics/FAULTWIRE.md:39 | "Same pins" holds for the processor, not the c1 connector. Cites n1 r1.3 without warning that r1.2 joins the two pins |
| topics/TELEMETRY.md:42 | 15 values need 1.2.1 or the pin |
| topics/WATCHDOG.md:48 | The 4 µs crash stop fails on older n1, c1 and x1 firmware |
| topics/PATCHREVIEW.md:111 | Should name 1.2.1 as the way back |
| topics/RECOVER.md:409 | One real slip is known, but not its size |

## What remains unknown

Any failure rate for current boards; what shops ship today; the current step's size; Discord and video reports.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Is there a current step? | 1.2.1 or pin on the first joint | Unloaded slow sweep through zero, 50 enables on each | 2 counts or more on 1.2.1, none on the pin | No step on several boards | Hardware, high |
| Does an n1 r1.2 ignore a stop? | Finding 8 | Bare board: release the stop wire, watch the health pin | Pulses go on | Pulses end | Hardware, high if one arrives |
| Does a crash turn the outputs off? | Finding 2 | Bare board, scope on a gate | Off in about 4 µs (our emulator) | A pulse after 100 µs | Hardware, high |
| Which start-check limits? | Finding 11 | Plant the four faults in the virtual joint; count false alarms | Torque misses slips near whole electrical turns | All caught today | Light, high |

## Corrected after the citation audit

- **Applied, all seven, each checked at its source:** r5 removed (2); 800 mA, not 300 (3); ODrive cited for 80 A, and 44.8 V tied to our setting (4); table lines for EVIDENCE-DRIVES, FAULTWIRE and BENCHDAY. Also the optional caution (5) and missing sources (7, 10, 13).
- **Rejected:** none.
- **From the second look:** one firmware floor; finding 8 covers the stop command; 7, 12 and 13 fell as changes; the 85 A simulation card was dropped as low priority.
- **Beyond both:** finding 13 uses the fitted part's own public table. "1.0.0" stays in finding 9, marked as code reading, because the issue alone does not show it.
- **Confidential sources:** none found in this folder.
- **Withdrawn earlier:** "no download is right for an n1"; 17.6° as the slip size; the 0.0125 gear ratio as wrong.
