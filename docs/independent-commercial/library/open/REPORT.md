# Open robots, drives and licences: moteus stays the best base, and no open robot has solved the stop for us

**Keep buying moteus.** Of the nine drive families compared, only its maker sells the board and publishes both board files and current firmware.

**The stop is still ours to design.** In 18 open or partly open robots, plus AR4, we found no stop that holds the load with no program running.

Reading only, 2026-12-23. We ran and measured nothing. Not legal advice. Details: [robots](robots.md), [drives](drives.md), [licences](licences.md), [review](REVIEW.md), [second review](SECOND.md), [sources](SOURCES.md). Where they differ, use this page.

**Limp:** no torque. **Locked:** held still. **Watchdog:** a timer that resets a frozen processor. **Torque-off input:** a wire that removes motor torque. **Pin:** our saved moteus source, commit `dfd74db`.

## What it changes in our design

These six survived the [second review](SECOND.md).

1. **Warn in [FORK.md](../../topics/FORK.md):** do not use a timer break as the stop. A short does not hold a load. FORK.md's circuit leaves the joint limp, so close the brake too (finding 2).
2. **Load no moteus firmware older than 1.2.1,** and record the git hash. Joints with our patches need the pin (finding 3).
3. **Test knee and hip-roll brakes first.** Every loaded joint keeps its brake (finding 5).
4. **Add the walking distance to today's rule.** Keep a body height plus an arm's length. For people who may approach, add (1.6 m/s + robot speed) × stop time and a sensor allowance (finding 6).
5. **Save the 1.2.1 program and bootloader with checksums,** and a second copy of the vendor folder. Keep both private. The download needs the owner's yes (finding 9).
6. **Fix our licence records.** Do not hand out `libvesc*.so`. Before a public board fork, replace the four SnapEDA drawings with KiCad's, checked against data sheets, or ask SnapEDA (findings 10, 11).

## Findings

**1. No open robot we read holds its load without a program.**
- *Value:* Reachy 2's button cuts motor power. OpenArm warns that a held load falls if a stop cuts power. PAROL6 holds, but needs its computer. AR4 needs its controller's program. No stop time is published.
- *Source:* [OpenArm guide](https://github.com/enactic/openarm/blob/main/website/docs/overview/safety-guide.mdx) section 5; [Reachy 2](https://raw.githubusercontent.com/pollen-robotics/reachy2-docs/main/content/getting-started/setup-reachy2/stop-reachy2.md); [PAROL6](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/emergency-stop/); [AR4 code](https://raw.githubusercontent.com/Annin-Robotics/ar4_ros_driver/main/annin_ar4_firmware/AR4_teensy/AR4_teensy.ino), `estopPressed`, `safeRun`.
- *Type:* makers' manuals, code reading. *Confidence:* medium. Our searches were short.
- *Affects:* topics/ROBOTS.md.

**2. Forcing moteus's timer outputs low brakes the motor. It does not free it.**
- *Value:* moteus uses the driver's "3x" mode. With the all-off line high and a signal low, the low transistor is **on**, which shorts the windings. The n1's driver has the same table.
- *Source:* [DRV8323](https://www.ti.com/lit/ds/symlink/drv8323.pdf) Table 8-3; [DRV8353](https://www.ti.com/lit/ds/symlink/drv8353.pdf) p. 30, Table 2; `fw/drv8323.h:233`; `fw/bldc_servo.cc`, `DoBrake` and `DoHiz`.
- *Type:* maker's specification, code reading. *Confidence:* high.
- *Affects:* topics/FORK.md.

**3. "Firmware 1.1 or newer" is wrong for an n1.**
- *Value:* 1.1.0 and 1.1.1 are marked erroneous. 1.1.2 fixes the gate drive. 1.2.1 fixes lost replies: 1.0.0 to 1.2.0 drop those that start in the last 22 of 64 bytes. The low-current fix is in no release.
- *Source:* [change log](https://raw.githubusercontent.com/mjbots/moteus/main/CHANGELOG.md); [field report](../field/REPORT.md) findings 1, 3 and 9.
- *Type:* maker's statement. *Confidence:* high; that 1.0.0 is affected rests on the field team's code reading.
- *Affects:* EVIDENCE-DRIVES.md, ARCHITECTURE.md, topics/PACKAGE.md, topics/FIRSTJOINT.md.

**4. moteus has no watchdog and no over-current fault code.**
- *Value:* 21 fault codes, 32 to 52. Its gate driver has a latched trip. VESC has a watchdog: 12 ms at the fastest clock, 4 × 141 / 32 kHz = 17.6 ms nominal, 33 ms at the slowest. ODrive v3 has a command watchdog, off by default, and we found none for a frozen program.
- *Source:* `fw/error.h`; `fw/drv8323.h:305`; `bldc/timeout.c:50-75`; ODrive `axis.cpp:165-182`.
- *Type:* code reading. *Confidence:* high for the lists.
- *Affects:* no change.

**5. A limp knee or hip roll was never survived, even by a walking program trained on failed joints.**
- *Value:* 20 s walks, 100 kg robot, simulation. With the authors' training: knee 81% locked, 0% limp; hip roll 80%, 0%; ankle pitch 64%, 62%; hip yaw 92%, 98%. Without it: locked knee 15%, locked hip roll 0%, locked or limp ankle pitch 0%.
- Without such training, do not count on a locked joint.
- *Source:* [TOLEBI](https://arxiv.org/html/2602.05596v1), Table II.
- *Type:* simulation by others. *Confidence:* medium: one robot.
- *Affects:* topics/ROBOTSTOP.md.

**6. A real humanoid took up to 1.3 s to stand still.**
- *Value:* 12 of 12 lost-link trials ended standing, in 0.5 to 1.3 s. The paper's 1.1 s seems to omit the link time-out. By hand: 11 + 10 + 40 + 192 + 20 + 1,000 ms = 1.27 s. A person walks 1.6 × 1.3 = 2.1 m in that time. That is not a safe distance.
- *Source:* [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), Table III and section VI (delays, 1.1 s), section VII (0.5 to 1.3 s), section V-F (1.6 m/s, from ISO 13855).
- *Type:* measured; our sum. *Confidence:* medium: one closed robot, slow task.
- *Affects:* topics/ROBOTSTOP.md:226.

**7. Cheap SOLO drives have a torque-off input. How it works inside is not shown.**
- *Value:* PICO (€89): an open wire means off; it needs over 200 µs low. MEGA: over 7 ms, but one sentence suggests 13 ms. All are minimums. Our arm limit is 6.9 ms, a study choice, not a requirement.
- *Source:* [PICO](https://shop.mev-elektronik.com/wp-content/uploads/SOLO_PICO_UserManual.pdf) p. 34-37; [MEGA](https://shop.mev-elektronik.com/wp-content/uploads/SOLO_MEGA_UserManual.pdf) p. 41-45; MARKET.md:89 (price) and :69 (limit).
- *Type:* maker's specification. *Confidence:* high that it exists, low that it works with a frozen program.
- *Affects:* MARKET.md, one table cell.

**8. In a fall, holding a pose loads joints more than powered damping.**
- *Value:* Unitree G1, highest torque in any joint, average over simulated falls: 402 ± 384 N·m holding an upright pose, 304 ± 241 damping. Our strongest brake slips at 4 × 1.75 × 15 = 105 N·m. Gear friction and rotor inertia add to that, so it is not a ceiling.
- *Source:* [SafeFall](https://arxiv.org/html/2511.18509v1), Table IV; `joint/outside/PARTS.md:11-20`.
- *Type:* others' simulation, estimate. *Confidence:* medium for the order, low for our robot.
- *Affects:* card C only.

**9. Open drives tend to close.**
- *Value:* Tinymovr's last open version is 3.0.0; from 3.1 it is closed. ODrive's open firmware covers v3 only. MESC moved to private work.
- *Source:* [Tinymovr](https://raw.githubusercontent.com/tinymovr/Tinymovr/master/README.md), [MESC](https://raw.githubusercontent.com/davidmolony/MESC_Firmware/master/README.md) and local ODrive READMEs.
- *Type:* makers' statements. *Confidence:* high.
- *Affects:* topics/SUPPLY.md, topics/PATCHREVIEW.md.

**10. ODrive and VESC firmware are not wholly MIT and GPL.**
- *Value:* 9 ODrive and 20 VESC files carry ST terms that forbid open-source licensing, and use on other makers' processors. Our PC build of VESC compiles eight. A moteus image also needs ST's BSD notice.
- *Source:* file headers; [SLA0044](https://www.st.com/resource/en/license/SLA0044_SE-MW.pdf) and [Liberty V2](https://scancode-licensedb.aboutcode.org/st-mcd-2.0.html), clauses 4 and 5; `adapters/vesc/build.sh:41`.
- *Type:* code reading. *Confidence:* high on the text, low on legal effect.
- *Affects:* NOTICE.md.

**11. SnapEDA's part drawings limit a public moteus fork.**
- *Value:* you may share a finished board under terms of your choice, without credit (4.2). Public files that hold its parts are limited to 10 per location without written permission (5.1(g)). Section 5.1(a) bars uploading part files to another website, unless the agreement allows it elsewhere. c1, r5 and x1 use the same four parts. Publish one board version only.
- *Source:* [terms](https://www.snapeda.com/about/terms) 4.2, 5.1(a), 5.1(g).
- *Type:* licence reading. *Confidence:* medium: how files are counted is not stated.
- *Affects:* OPEN-HARDWARE.md, topics/FORK.md.

**12. Published failures are mostly wires, screws, heat and falls.**
- *Value:* no rates. K-Scale calls its harness least reliable. OpenArm's wrist screws loosen. Berkeley Humanoid had two failures: loose screws and glue. A Unitree G1 fell after about 50 m of running, when over-temperature protection stopped its motors. The authors saw that cut-off at 130 °C, in a section about motor-driver transistor temperature.
- *Source:* [K-Bot](https://github.com/kscalelabs/docs/blob/master/docs/robots/k-bot/mechanical.md); [OpenArm FAQ](https://github.com/enactic/openarm/blob/main/website/docs/faq/index.md); [Berkeley Humanoid](https://arxiv.org/html/2407.21781) section 5.3; [arXiv 2611.22445](https://arxiv.org/pdf/2611.22445), sections VI-A and VI-B.
- *Type:* user reports, measured. *Confidence:* medium: few reports.
- *Affects:* no change.

## Contradictions with our pages

| File and line | It says | Source says |
|---|---|---|
| EVIDENCE-DRIVES.md:57, ARCHITECTURE.md:212, topics/PACKAGE.md:24 | Firmware 1.1 or newer | Finding 3 |
| MARKET.md:89 | SOLO Pico: no stop input | "Maker says hardware; not shown" |
| topics/ROBOTS.md:71 | Reachy 2 stops in software | Its button cuts motor power |
| topics/RESETSTOP.md:128 | A broken reset lead is silent | topics/STOPBOARD.md:204: the board reads it while running |
| OPEN-HARDWARE.md:109 | Only C-QDD publishes 17.28 N·m | [ROMOMO](https://github.com/Roboparty/ROMOMO) reports 44 N·m for 60 minutes, turning, protection off |
| OPEN-HARDWARE.md:59 | 10-file limit is for part files | Also for public board files |
| `NOTICE.md:14, 28`, OPEN-PATH.md:87, CONTROLLERS.md:281 | VESC builds may be handed out; ODrive is MIT | Finding 10 |
| README.md:150 (top folder) | Community VESC 6 project is MIT | Three firmware files are GPL |
| topics/SUPPLY.md:22 | Tinymovr firmware is GPL | README: MIT, frozen at 3.0.0 |

## What remains unknown

- Whether any open robot has holding brakes: many parts lists were not opened.
- How long our robot takes to stand still.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Card | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **D. Does one broken wire always end in a braked joint?** | Open each wire, unloaded, behind a shield. Shows timing, not holding | Lost messages: 20 ms permission time-out + 24 to 32 ms brake = 44 to 52 ms. Other wires may differ | Motor still pushes, or brake stays open | Hardware, high |
| **C. Brakes in a fall that is already certain?** Merge with the [fall area](../fall/SECOND.md) | Existing falling runs; compare brake, powered damping and limp separately | Brake slips at up to 105 N·m, plus gear friction and rotor inertia | Damping gives equal torque or faster hands | Heavy, medium |

## What fell

| Item | Why |
|---|---|
| Card A, clock overflow, high priority | The stop board already passed in emulation. Three other counters remain for a light test |
| Card B, fail-safe reset lead | Our stop-board design already reads a broken or shorted lead while running. No board has shown it |
| Harness and heat tests (finding 12) | One vote. No failure rates |
| Findings 1, 4, 7 and 8 as design changes | Nothing new to build |
| Timer break as a hardware torque-off | It shorts the windings |
| A closed brake may break our flange | The figure belonged to a rejected part |
| "Plan 2.1 m, not 1.76 m" | No main page used 1.76 m, and 2.1 m is only the person's walk |

## Corrected after the citation audit

Each item of the [audit](../audit/open.md) was checked at its source on 2026-12-23. None was rejected.

- **Finding 5:** training condition and untrained results added.
- **Finding 6:** section for 1.6 m/s added; the distance now adds to today's rule.
- **Finding 11:** "free of terms" removed; clause 5.1(a) worded as in the terms.
- **Finding 12:** 130 °C is tied to the driver transistors; sources for screws added.
- **Card B:** "silent today" was out of date. The card then fell in the second review.
- **Smaller repairs:** findings 2, 7 and 8, card D, and the issue 124 row in [SOURCES.md](SOURCES.md).
- **Finding 1:** OpenArm's guide warns about a power cut; it does not say that a stop button is supplied.
- **Confidential sources:** a search of this folder found no figure, statement or link from one.
