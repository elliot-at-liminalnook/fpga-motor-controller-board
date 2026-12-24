# Review of the moteus field pages

**Verdict: the three pages can be used, after five corrections.** We tried to disprove the claims that would change what is built. None of those we checked was refuted outright. One headline is too strong, one consequence is wrong for our own design, and one hazard is missing.

**What stands:**

- No released firmware has the current-amplifier fix. Our pinned source has it.
- Before May 2026 the maker's crash handler did not turn off n1, c1 or x1.
- Three firmware releases (1.0.0, 1.1.2 and 1.2.0) drop the end of a long status reply.
- Debug pin 2 is the reset net in the board files we opened.
- The setting `servo.max_regen_power_W` does not reduce the braking command.
- The n1 needs an opaque cover.

**What must change first:**

1. **"No download is right for an n1" is too strong** (issues, rule 2). The amplifier defect is as old as the maker's first board with that driver chip, and its size is unpublished. Release 1.2.1 is a reasonable first choice for an unloaded test.
2. **The hidden broken wire on n1 r1.2 is not hidden from our start test** (revisions 5). The test opens the stop wire and expects the pulses to end. By the page's own arithmetic they would not end, so the board would be refused at its first start.
3. **The regen limit can push the winding past the current limit we set** (missing from reports 9). By hand, up to 85 A instead of 60 A.
4. **The magnet slip of 17.6° is not a known size** (reports 2). It is only known up to whole steps of 51.4°.
5. **A gear ratio of 0.0125 was correct, not wrong** (reports 5).

We measured nothing. This is source reading and hand arithmetic, done on 2026-12-23.

## Claims checked

"Local" means the pinned moteus copy, commit `dfd74db`. Web pages were read through a tool that summarises them.

### issues.md

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| 1 | No release has the amplifier fix; the pin does | **Upheld** | Tag 1.2.1, [`fw/drv8323.cc`](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.2.1/fw/drv8323.cc) still sets the calibration bit for the DRV8353. Local `fw/drv8323.cc:416-422` sets it to 0. The [release list](https://github.com/mjbots/moteus/releases) shows 1.2.1 as newest |
| 1 | The n1 avoided it at 1.0.0 by accident | **Upheld** | At [1.0.0](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/drv8323.cc) the code treats family 1 (n1) as a DRV8323, which writes 0 |
| 1 | One count is 0.10 N·m at our heavy joint | **Corrected** | That treats one phase as if it were the whole torque current. The code scales each phase by 2/3 (`fw/foc.h:79-87`). At most 0.0806 × 2/3 × 0.083 × 15 = **0.067 N·m per count**, and it varies with angle |
| Rule 2 | No download is right for an n1 | **Corrected, too strong** | See objection 1 |
| 2 | The n1 had the wrong gate settings; old 300/300 mA, new 200 high side and 100 low side | **Upheld** | Local `lib/python/moteus/moteus_tool.py:172-186`, `CHANGELOG.md` 1.1.2, and the note above the version number in [`moteus_hw.h`](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.2.1/fw/moteus_hw.h) at 1.2.1 |
| 2 | "Issue 114" as a source for the n1 swap | **Corrected** | [Issue 114](https://github.com/mjbots/moteus/issues/114) reports only the wrong low-side table, and names no board. The swap comes from the change log |
| 3 | The old crash handler pulled only PA3 and PC3 | **Upheld** | [Handler at 0.1-20260430](https://raw.githubusercontent.com/mjbots/moteus/0.1-20260430/fw/moteus_hardfault_handler.cc). Local `fw/moteus_hw.cc` puts enable on PC14 and all-off on PC15 for n1, c1, x1 and r5. The [release note](https://github.com/mjbots/moteus/releases/tag/0.1-20260505) says the same |
| 4 | Replies that start at byte 42 or later are dropped | **Upheld** | The fix's commit message gives offset 42 ([comparison](https://github.com/mjbots/moteus/compare/firmware/v1.2.0...firmware/v1.2.1)). mjlib `0dacef3`, which 1.0.0 uses, keeps back 5 + 2 + 16 = 23 bytes and returns without an error |
| 4 | Our 15-value request loses 3 values | **Upheld by hand** | `studies/telemetry/probe/src/main.rs:27`: blocks of 3 + 23 + 8 + 8 = 42 bytes, then 10 and 4. Not run |
| 4 | 1.0.0 is affected | **Upheld against the reporter** | The reporter wrote "above 1.0.0" ([issue 124](https://github.com/mjbots/moteus/issues/124)). The mjlib version pinned at 1.0.0 has the reserve, so the page is right |
| 8 | A fault holds current at zero for 192 cycles first | **Upheld** | Local `fw/bldc_servo_control.h:1565-1575`, `bldc_servo_structs.h:694-695` |
| 8 | 9.6 ms on an n1 | **Corrected** | True from 1.1.2. At [1.0.0](https://raw.githubusercontent.com/mjbots/moteus/firmware/v1.0.0/fw/bldc_servo_structs.h) the n1 default was 30 kHz: 192 / 30,000 = **6.4 ms** |
| 9 | The pin lacks one small length check | **Upheld** | Local `mjlib/multiplex/micro_server.cc:416` still has the old line; [fix](https://github.com/mjbots/mjlib/commit/fa2bf16b10e6ee64c8a5f795c5977b53024104e0) |
| 10 | Pull request 121 is open, with only unit tests | **Upheld** | [PR 121](https://github.com/mjbots/moteus/pull/121): no maintainer reply, no hardware test |
| 35 | The firmware never names the chip's watchdog timers | **Upheld** | Our search of local `fw/` for IWDG and WWDG found nothing |
| Rule 3 | The version number is the same for 1.2.1 and our pin | **Upheld** | Both define `0x010100`. We did not open 1.1.2 |

### reports.md

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| 1 | Braking tripped a 24 V supply; 43 V delivered flux-brake start, 27 V after the change | **Upheld** | [Log](https://raw.githubusercontent.com/rioharper/CineWave/j3-commissioning-and-travel/docs/motor-commissioning.md), section 2. The MEAN WELL sheet (file dated 2026-06-15), protection table: 27.6 to 32.4 V, power cycle to recover |
| 2 | A magnet slipped by 17.6° | **Corrected** | See objection 4 |
| 3 | A badly glued magnet: 11.7°, 135 then 3.88 arc-minutes | **Upheld** | Same log, joint 4. The page leaves out a second cause, see "missing" below |
| 4 | A loose lead raised resistance by only 6% | **Upheld** | Same log: 54.32 and 54.70 mΩ against 51.27 ± 0.43. The log calls that seven to eight standard deviations. It is small in percent, but easy to see against that motor's own history |
| 5 | "Wrong settings" included a ratio of 0.0125 | **Refuted for that value** | The log says joint 2 arrived with 0.0125 and that this was right for its 80:1 gear. The 0.02 on joint 3 and the gain of 15 on joint 5 were wrong |
| 5 | Joint 4 lost its unsaved ratio at power-off, and a check refused motion | **Upheld** | Same log: the power cycle "already took it" |
| 5 | Upkie drives reported zero speed after an update | **Upheld** | [Discussion 513](https://github.com/orgs/upkie/discussions/513): six drives, filter setting at 0 |
| 7 | The n1 fails in sunlight | **Upheld** | Local `docs/guides/mechanical-setup.md:28-32` |
| 7 | The part number is not stated | **Corrected** | The maker's text does not name it, but the board files narrow it down. See "contradictions" below |
| 8 | Regen can destroy boards; 8 cells and 75 to 80% charge advice | **Upheld** | Local `docs/guides/electrical-setup.md:82-108`. The 2019 cause is the maker's theory, as the page says |
| 9 | The regen limit does not reduce braking current | **Upheld, but incomplete** | Local `fw/bldc_servo_control.h:1431-1494`. See objection 3 |
| 10 | The maker gives no count of damaged n1 boards | **Upheld** | [Blog](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/). It does say the fault likely damaged "many deployed" boards. EVIDENCE-DRIVES.md already says so; reports.md should too |
| 12 | 20% of 40 boards failed in 2020 | **Upheld** | [Blog](https://blog.mjbots.com/2020/05/15/more-mlcc-learning/) |
| 13 | One hot servo felled a 10 kg robot | **Upheld** | [Blog](https://blog.mjbots.com/2019/10/11/failing-more-gracefully/) |
| Table | Three projects lost a moteus | **Upheld as reports only** | [Armature 83](https://github.com/rioharper/armature/issues/83), [Viator 52](https://github.com/TrickfireRobotics/viator/issues/52), [GardenBot](https://digitalhabitat.github.io/gardenbot/systems/steering-system/steering-motor-controller). One sentence each. None shows a failed part |
| "Other side" | 57-hour life test on moteus r4.5 | **Upheld, weak evidence** | [Paper](https://arxiv.org/pdf/2202.12395), sections 3.5 and 4.5. It tested plastic gears. It is not a test of drive life |

### revisions.md

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| 1 | Pin 2 is reset | **Upheld where we looked** | Local board files of r4.11, n1 r1.3 and x1 r1 put the reset net on connector pad 2, processor pin 7 and one capacitor. We did not repeat the other revisions |
| 2 | The 2024 text says NRST; the n1 and r4 drawings do not | **Upheld** | [Text of 2024-04-30](https://raw.githubusercontent.com/mjbots/moteus/0.1-20240430/docs/reference.md). The c1, x1 and r5 drawings contain the label NRST. The n1 and r4 drawings do not |
| 4 | AUX1 on c1 is not fitted | **Upheld** | Local `hw/c1/r1.2/aux1.kicad_sch:544-556`, `POPULATE` 0 |
| 5 | 4 kΩ joins the stop and health pins on n1 r1.2; r1.3 has diodes | **Upheld** | Local `hw/n1/r1.2/moteus_n1.brd:7686-7773`: R33 and R34, 2 kΩ each, meet at one net. r1.3 puts D13 and D14 between |
| 5 | So a broken stop wire "can go unnoticed" | **Corrected** | See objection 2 |
| Advice | AUX2 pins A and D avoid that path | **Upheld for n1 r1.2** | The AUX2 pull-ups R6 and R7 sit on pins B and C, not on A and D |
| 6 | r4.8 has a gate-current cap in firmware | **Upheld** | Local `fw/drv8323.cc:274-290` |
| 8 | Software cannot tell c1 or x1 revisions apart | **Upheld** | Local `fw/moteus_hw.cc:243-262` |
| 11 | r4.11's CAN chip is rated ±14 V | **Upheld** | TI TCAN337G, section 5.1 |
| 11 | r5 is limited to 34 V | **Upheld** | Local `docs/reference/hardware.md:19` |
| 11 | r4.11 has no supply clamp; n1 and x1 have an SMBJ51D, c1 an SMBJ48D | **Upheld** | Part numbers in the local schematics. None in the r4.11 files |
| 11 | "We could not fetch" the clamp's limits | **Gap filled** | See "missing" below |

## The five objections in detail

**1. The amplifier defect is not a reason to refuse release 1.2.1.**
- The fix's [commit message](https://github.com/mjbots/moteus/commit/3881a71) says the setting dates from the first board with the DRV8353 chip. By the page's own revision table that is r4.8, in 2021.
- So r4.8 to r4.11 boards ran with it for years, and x1 since it appeared. It is an old defect found late, not a new one. Only the n1 gained it at 1.1.
- The maker says "some units", and the size is unpublished. It is a control-quality fault, not a known safety fault.
- The other choice has a cost. The pin is an unreleased development version with new motion features that are weeks old.
- Better rule: use 1.2.1 for bare-board and unloaded tests, and look for the step (experiment A in issues.md). Choose the pin, or the next release, if the step is there.
- The statement that "1.1 or newer" is incomplete advice still stands.

**2. Our start test would catch the n1 r1.2 path.**
- [FAULTWIRE](../../topics/FAULTWIRE.md) and [STOPBOARD](../../topics/STOPBOARD.md) both open the stop wire at every start and require the pulses to end.
- With the wire open, pin D follows the pulse through 4 kΩ. It reads high, low, high, low. The firmware needs two highs, so the pulses go on and the test fails.
- The likely result is an n1 r1.2 that never passes its start test. That is a nuisance, not a hidden fault.
- One real loss remains: a wire that breaks while running is not noticed until the next start.
- "Buy r1.3" is still the right advice. The word "unnoticed" should become "unnoticed until the next start test".

**3. The regen limit adds current on a second axis.**
- A motor drive splits current into a part that makes torque (q) and a part that only heats the winding (d). The regen limit adds d current.
- The code limits d and q **separately**, each to the same value (`fw/bldc_servo_control.h`, `limit_either_current`).
- By hand at our 60 A limit: √(60² + 60²) = **85 A** in the winding, and 1.5 × 85² × 0.024 = **260 W** of heat instead of 130 W.
- Flux braking uses the same path, so this can happen with the regen limit off too.
- The board's power limit and the temperature limits may act first. We did not work that out.
- Affects: topics/PACKAGE.md (the reason given for this setting, and the 60 A row) and the motor heat pages.

**4. The slip is known only up to a multiple.**
- The calibration table compares the sensor with the motor's electrical angle. That angle repeats 7 times per turn on this motor.
- 2.1514 rad ÷ 7 = 17.6°. A slip of 17.6 + 51.4 = 69.0°, or 17.6 − 51.4 = −33.8°, would give the same table.
- The hand-turn test showed the magnet hardly followed the shaft at all, so a larger slip is quite possible.
- The torque sum is still right: it depends on the electrical angle, and cos 123° = −0.55.
- Do not enter 17.6° as "one real slip" in RECOVER.md. Enter "at least one real slip, size unknown".
- Experiment C in reports.md uses 17.6° × 20 = 352° on our motor. That near-perfect hiding is a coincidence of this number. The test should sweep the slip.

**5. The ratio of 0.0125 was right.** It is 1/80, the true gear ratio of that joint. The lesson stands without it: the log says four controllers arrived with four different wrong preconditions.

## Contradictions, between the pages and with ours

- **The advice to buy n1 r1.3 needs the sunlight warning next to it.** r1.3 changed the 3.3 V regulator to an ADP5301 in a ball-grid package (`BGA9C50P3X3`). r1.2 has an XC9265 in a five-lead package. A bare ball-grid chip is the likelier one to react to light. This is our inference. The maker blames no part and no revision, so cover every n1.
- **Three pages give the n1 gate fix as "1.1", "1.1.x" and "1.1.2".** The change log marks 1.1.0 and 1.1.1 as erroneous releases. Use 1.1.2 everywhere.
- **"ROBOTPACK says 9.6 ms, but an x1 gives 12.8 ms"** is a real but small slip. Our settings run the x1 at 20 kHz and set `cooldown_cycles` to 64, which removes the wait. No result changes.
- **"BENCHDAY's supply may trip before the clamp"** is real. BENCHDAY's step names no diode, while MEASURE's step 4 does. BENCHDAY should name it.
- **"PACKAGE says a regen limit takes braking torque away"** is a real contradiction with the code. Leaving the limit off may still be right, for the reason in objection 3.

## Missing evidence

- **The supply clamp on n1 and x1 does not protect the drive's 54 V limit.** The Vishay sheet (document 88392, 2024-01-09, already in our datasheet folder) lists the SMBJ51A: it starts to conduct at 56.7 to 62.7 V and reaches 82.4 V at 7.3 A. The boards use the "D" version: 57.6 to 61.8 V, and 81.2 V at 7.4 A ([Vishay 87606](https://www.vishay.com/docs/87606/smbj5cdthrusmbj120cd.pdf), p. 2, read later). The correction to RESETSTOP ("the real peak should be lower") is right, but the peak is still above 54 V.
- **A second cause of angle error in the same log.** On joint 5, re-seating the controller board alone cut the table error by about 1.6 times. The log now says to check the board's seat before blaming the magnet. Our start-up check should do the same.
- **An unexplained case weakens the resistance check.** Joint 6 rose from 47.46 to 62.63 mΩ over four runs, and repairing a lead did not reverse it. A resistance rise does not prove a loose wire.
- **No x1 failure report.** We searched GitHub issues for the x1 inside and outside the maker's repository. We found none, in result lists that we read in part. This agrees with reports.md, and silence proves little.

## What we did not check

- Findings 5, 6, 7, 11 to 34 of issues.md, except where listed above.
- Reports 6, 11 and 14, the CineWave README and thesis, and the Hacker News comments.
- Board files other than r4.11, n1 r1.2, n1 r1.3, c1 r1.2 and x1 r1. For n1 r1.2 and c1 r1.2 we read only the AUX pins and power part numbers, not the reset pin.
- The processor's reset-pin limits (revisions 3 and 12), the regulator chain (revisions 7), and the TCAN1057A rating.
- The date and full text of commit 3881a71: we read a summary.
- The ADP5301 datasheet: the maker's site did not answer.
- Video, Discord and forums. The shared web-search budget was used up, so our search for contrary evidence covered GitHub only.
- Nothing was run. Every "by hand" figure on this page still needs a test.
