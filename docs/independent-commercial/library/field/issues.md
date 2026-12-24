# moteus public defects, and whether our pinned firmware has the fixes

**Our pinned source has every firmware fix we found except one small one. No released moteus firmware does.** The newest release, 1.2.1 (2026-12-04), still has a current-sensing defect on n1 and x1. The fix sits in the maker's "Unreleased" list. Our pin has it.

**So "update to firmware 1.1 or newer" is not enough.** It cures the n1's gate-drive fault and, on the same board, brings in the current-sensing one.

**Three rules follow:**

1. **Never run a loaded n1, c1 or x1 on firmware older than 0.1-20260505.** Before that, a crashed program did not switch these boards' transistors off.
2. **Until the maker's next release, no download has every fix for an n1.** Build from our pin, or use 1.2.1 and accept a possible current step near zero.
3. **Check the build by its git hash, not its version number.** The number sent over CAN is the same for 1.1.2, 1.2.1 and our pin.

**Superseded in part.** [REPORT.md](REPORT.md) is the corrected version. Rule 2 above was softened after review. Rule 1 is now simply "nothing older than 1.2.1".

Nothing here was measured by us. It is code reading, plus the maker's own notes. Read on 2026-12-23.

## What the pin is

`independent/commercial/vendor.lock` names moteus `dfd74db` and mjlib `b6f70e6`. mjlib is the maker's shared library, which handles the CAN messages.

| Point | Date | Has the amplifier fix (finding 1)? | Has the lost-reply fix (finding 4)? |
|---|---|---|---|
| Release 1.0.0 | 2026-05-28 | No on x1. The n1 avoids it by accident, but has the gate fault | No |
| Release 1.1.2 | 2026-08-04 | **No** | No |
| Release 1.2.0 | 2026-11-09 | **No** | No |
| Release 1.2.1 | 2026-12-04 | **No** | Yes |
| **Our pin `dfd74db`** | 2026-12-04 | **Yes** | **Yes** |
| Maker's newest code `5d9c669` | 2026-12-23 | Yes | Yes, plus finding 9 |

Release 1.2.1 is a side branch from 1.2.0. It changes two files, the change log and the mjlib version ([comparison][cmp]). The pin is on the main line. It therefore also holds new features no release has carried, such as jerk limiting.

## What it would change in our design

- **Pages that say "1.1 or newer" for the n1** should say "our pin, or a release that lists the DRV8353 calibration change". See contradictions below.
- **The way back after a bad update** ([PATCHREVIEW](../../topics/PATCHREVIEW.md)) should name release 1.2.1. An older file could bring back findings 2, 3 or 4.
- **Commissioning** should record the git hash of each drive and refuse unknown ones. `moteus_tool --info` reports it as `git_hash`.
- **The stop boards stay.** No fix here covers a frozen processor or a shorted transistor. Finding 3 is evidence for them: until May 2026 the maker's own crash handler did not turn off n1, c1 or x1.
- **This is not a reason to build Revision E.** The defects were found, published and fixed in the open. A new board would start with no such history. It is a reason to budget time for tracking releases.

## Findings: defects that matter most

**1. The current reading can jump near zero on n1 and x1.**
- Claim: re-running the amplifier's automatic calibration at each enable can leave one phase with a step as current crosses zero. The maker says it hurts low-current control, most visibly on the n1 since 1.1.0.
- Value: "multi-count", with no number given. One count is 80.6 mA. On our heavy joint that is at most 0.0806 A × 2/3 × 0.083 N·m/A × 15 = 0.067 N·m per count, ignoring gear loss.
- Boards: r4.8 and later, n1, x1, r5, "on some units". Not c1.
- Fixed in: commit [3881a71][amp] (written 2026-11-19, merged 2026-11-23). **No release.** We read `drv8323.cc` at tag 1.2.1 and it still turns the calibration on. **Pin: yes** (`fw/drv8323.cc`, `reg7 = 0`).
- Evidence: maker's statement and code reading. Confidence: high that the release lacks it, low on size.
- Affects: EVIDENCE-DRIVES.md, topics/PACKAGE.md, ARCHITECTURE.md.

**2. The n1 was given the wrong gate-drive settings.**
- Claim: when c1 support was added, the code swapped the two boards' driver-chip types. The n1 then switched its transistors harder than the maker had qualified. A second bug used the wrong current table.
- Value: the n1's stored turn-off setting was 300 mA, but the wrong table turned it into about 800 mA. It is now 100 mA low side and 200 mA high side. Risk rises with poor motor-wire solder or a supply above 36 V. Ours is 37.8 V.
- Fixed in: [73a4739][gate] (2026-05-27). [Issue 114][i114] reports only the wrong low-side table and names no board. First shipped with a change log in 1.1.2. **Pin: yes.**
- The update tool gives the new defaults only to n1 boards with untouched settings. An n1 whose drive settings someone changed keeps the old hard switching.
- The maker's [blog][blog] says fixed in "1.1.x and newer", and tells owners of n1 boards run at 36 V or more with poor solder to check for damage.
- **Side effect:** the swap had also kept the n1 away from finding 1. Correcting it exposed the n1 to it. That is our reading of the two commits, and it fits the maker's "since firmware 1.1.0".
- Evidence: maker's statement and code. Confidence: high.
- Affects: EVIDENCE-DRIVES.md, topics/PACKAGE.md, ARCHITECTURE.md.

**3. A crashed program left the transistors on, except on r4.**
- Claim: the crash ("hard fault") handler pulled down two fixed pins, PA3 and PC3. PA3 is the driver enable on r4 only. On n1, c1 and x1 the enable is PC14 and all-off is PC15. The r5 was not supported until 1.2.0.
- Fixed in: [b733ace][hf], release [0.1-20260505][r0505]. **Pin: yes** (`fw/moteus_hw.cc:752`, pins at `:398`).
- We read the old handler at tag 0.1-20260430.
- Evidence: maker's statement and code reading. Confidence: high. How often a real drive hard-faults: unknown.
- Affects: topics/WATCHDOG.md.

**4. Long status replies lost their last values.**
- Claim: a reply block that would start at byte 42 or later of a 64-byte frame was dropped, along with every block after it. No error was sent.
- Why 42: the code stopped when fewer than 5 + 2 + 16 = 23 bytes were left. 64 − 42 = 22.
- Versions: 1.0.0 to 1.2.0. We checked that 1.0.0 uses the mjlib version that caused it. A January 2026 build was fine.
- Fixed in: 1.2.1, [issue 124][i124], confirmed by the reporter. **Pin: yes.**
- **Our own 15-value request would be hit.** The `rich` request in `studies/telemetry/probe/src/main.rs` gets blocks of 3 + 23 + 8 + 8 = 42 bytes, so the next starts exactly at 42. The two motor-voltage values and the millisecond counter would vanish. Mode, position, torque and fault code would still arrive.
- The maker's default request needs 3 + 14 + 5 = 22 bytes and is safe.
- Evidence: user report, maker's fix, our hand count. Confidence: high.
- Affects: topics/TELEMETRY.md.

**5. One bad CAN message could write outside memory.**
- Claim: before May 2026 the message code did not check its 256-byte reply buffer. The maker says a single crafted frame could cause a stray write in the default setup.
- Fixed in: mjlib [f894be3][oob] and [0dacef3][cap]. Release 1.0.0 uses the second. Release 0.1-20260505 uses mjlib `bb74cc8`, and we could not tell whether that includes the fix. **Pin: yes.**
- This fix caused finding 4.
- Evidence: maker's statement. Confidence: high on the defect, low on whether it ever happened by accident.
- Affects: FIRMWARE.md.

**6. A limit code could hide the real fault code.**
- Claim: when a drive faulted while also limiting voltage, torque or flux braking, the limit code replaced the fault code. The drive still stopped, but the reported reason was wrong.
- Fixed in: [d877f14][stomp], release [0.1-20260505][r0505]. **Pin: yes.**
- A watcher should read the mode as well as the fault code.
- Evidence: code patch. Confidence: high.
- Affects: topics/TELEMETRY.md, topics/WATCHER.md.

**7. An angle sensor could start one turn wrong.**
- Claim: the RLS AksIM-2 sensor reports zero, with no error, for a time after power-on. The drive could accept that and be off by one turn of that sensor. The maker's comments give a 100 ms typical and 200 ms worst start-up time.
- Fixed in: [375a986][aksim] and 3c62580, release 1.1.2. The drive now waits up to 250 ms. The same check now covers BiSS-C sensors. **Pin: yes.**
- This matters because an output sensor is our proposed cure for the turn count lost at reset. We use no AksIM-2 today.
- Evidence: maker's statement in code. Confidence: high.
- Affects: topics/RESETSTOP.md, rule 1.

**8. A fault no longer lets go at once.**
- Claim: since 0.1-20260424 a drive that faults itself first controls current to zero for 192 cycles, then turns off. Before that it turned off immediately. This is a design change, not a bug.
- Value, by hand: 192 / 30,000 = 6.4 ms on c1, 192 / 20,000 = 9.6 ms on n1 from 1.1.2 (6.4 ms at 1.0.0, which ran at 30 kHz), and 192 / 15,000 = 12.8 ms on x1 at its shipped rate.
- During that time the drive still trusts its angle and current sensors, which may be what failed. If the angle is marked invalid, no new voltage is computed.
- From 0.1-20260424 until [0.1-20260430][hiz], a further 64 cycles shorted the motor. They now release it.
- **Pin: has the change.** `servo.cooldown_cycles = 64`, as PACKAGE sets, removes the wait.
- Evidence: commits [5e4d33a][cool], 2cc12eb and 5fb562f, and `fw/bldc_servo_control.h:1565-1580`. Confidence: high.
- Affects: topics/PACKAGE.md, topics/ROBOTPACK.md.

**9. The one fix our pin lacks.**
- Claim: a huge length in a "tunnel" message (the drive's text channel) could pass a size check and move the read position backwards.
- Fixed in: mjlib [fa2bf16][huge], taken up by moteus `fa1d259`, both 2026-12-23. **Pin: no. No release has it.** The old line is at `mjlib/multiplex/micro_server.cc:416`.
- CAN checks each frame for wire errors, so this needs faulty or hostile sending software.
- Evidence: maker's commit and code reading. Confidence: high. Priority: low.
- Affects: vendor.lock, at its next update.

**10. `velocity_limit` does not limit measured speed. Still open.**
- Claim: in position mode the per-command limit only shapes the planned path. After a stall, the motor can catch up faster than the limit at full torque.
- Proposed fix: [pull request 121][p121], open, tested only in unit tests, no reply yet. **Pin: no.**
- `servo.max_velocity` does act on measured speed (`fw/bldc_servo_structs.h:688-692`). Our settings already use it, so our design is covered.
- Evidence: user report and code reading. Confidence: medium.
- Affects: PROTECTION.md, no change needed.

## Findings: the rest, in brief

All are fixed in our pin. The pin is later on the main line than each fix. Source is the [release notes][rel] or [change log][log] unless linked. Evidence is the maker's statement, and confidence is medium, because we did not check each line of code.

| # | Defect | Kind | Fixed in |
|---:|---|---|---|
| 11 | Extra current noise at high duty, because the reading was taken before the amplifier settled ([cfc363d][csa]) | Current | 1.0.0 |
| 12 | Hunting back and forth when asked for near-zero speed with limits set ([e50abd9][osc]) | Motion | 1.0.0 |
| 13 | Speed reads low with Hall sensors on low-pole motors, so speed control diverges ([09068d1][hall]) | Reference | **No release.** Missing from the change log too. We use no Hall sensors |
| 14 | Hall set-up could start with no sensor reported | Reference | 1.0.0 |
| 15 | AMT21 sensor and drive both talked on one wire pair | Reference | 1.1.2 |
| 16 | I2C sensor bus could hang. On aux2 it ran at half speed | Reference | 1.1.2 and 1.0.0 |
| 17 | Fault 41 when commanded soon after power-on. The maker could not reproduce it and fixed a likely cause | Fault | 0.1-20260424 |
| 18 | An invalid CAN address could be saved | CAN | 0.1-20260424 |
| 19 | Worse current readings from sampling twice a cycle, in one release only (0.1-20260116) | Current | 0.1-20260121 |
| 20 | Chip-level converter fault of the STM32G4, now avoided by a different trigger | Current | [0.1-20250920][r0920] |
| 21 | Missing replies on a bus with many drives. Hardware filters reduce it | CAN | [0.1-20250920][r0920] |
| 22 | Drives excluded by a UUID mask still acted on some messages | CAN | [0.1-20250920][r0920] |
| 23 | An unusual frame length from the C++ Linux CAN code gave stale replies ([issue 92][i92]) | CAN, computer side | Merged June 2025 |
| 24 | No fault when an angle sensor stopped working | Reference | 0.1-20240617 |
| 25 | Many errors with the output direction set to −1 | Reference | 0.1-20240520 |
| 26 | False fault 33 on r4.5 and older. False fault 37 when an I2C part dropped out | Fault | 0.1-20231215, 0.1-20231214 |
| 27 | After a command timeout, a non-zero speed in the old command could still make torque | **Watchdog** | 0.1-20231204 |
| 28 | Asking for speed "not a number" left the drive unusable | Fault | 0.1-20230926 |
| 29 | Stop, position, stop sent with no gap crashed the program ([issue 31][i31]) | Fault | August 2023 or later |
| 30 | Transistor stage could stay on when entering the update program | Fault | 0.1-20230725 |
| 31 | Position drifted with a gear ratio set | Reference | 0.1-20230531 |
| 32 | No recovery after the CAN controller shut itself off | CAN | 0.1-20220509. Update program: 0.1-20230622 |
| 33 | Power limit applied at half its value | Current | 0.1-20220730 |

**34. The update program keeps its own bugs.** The bootloader had a small memory overrun when reporting a failed write ([11adef3][boot], 2026-05-05). The maker says the bootloader is preinstalled and not normally updated (`docs/reference/firmware.md`). So a drive built earlier probably still has it, whatever firmware it runs. The second half is our inference. Confidence: medium. Affects: topics/PATCHREVIEW.md.

**35. Nobody has published a fix for a frozen program.** We found no issue, pull request, release note or firmware commit in the parts we read that adds a hardware watchdog, the chip timer that resets a stuck program. The pinned `fw/` source never names either of the chip's watchdog timers (searched for IWDG and WWDG). Confidence: high for the pin, medium for the public history, which was read in parts. Affects: topics/WATCHDOG.md, which it supports.

## How to read the public tracker

The search counted 80 issues and 41 pull requests. **The maker shows no open issues.** That does not mean no open problems:

- Many issues are set-up questions. Few describe firmware defects.
- Most defects above came from the maker's own commits, not from users.
- Finding 1 never had an issue. Finding 13 is not in the change log either.
- Some faults were settled by email or chat, with no public answer. [Issue 83][i83] (a driver-chip fault on a 24 V supply) ended that way, and a second user with the same fault got no answer in the thread.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| EVIDENCE-DRIVES.md:56 | The maker fixed skipped readings on 2026-11-19. Boards with older firmware may lack it | **No release has it**, including 1.2.1 of 2026-12-04 |
| EVIDENCE-DRIVES.md:57, ARCHITECTURE.md:212, topics/PACKAGE.md:24 | Update the n1 to firmware 1.1 or newer | Cures the gate fault but exposes the n1 to finding 1. Also, 1.1.0 and 1.1.1 are marked "erroneous" by the maker. 1.1.2 is the first usable one |
| EVIDENCE-DRIVES.md:57 | "The tool also corrects the saved setting" | Only if the n1's drive settings were never changed |
| topics/WATCHDOG.md:48 | Stock moteus turns off 4 µs after a hard fault | True for our pin. On n1, c1 and x1 it was not true before 0.1-20260505 |
| topics/TELEMETRY.md:42 | A drive answers with 64 bytes, 15 values | True for our pin and 1.2.1. Releases 1.0.0 to 1.2.0 would return 12 of the 15 |
| topics/PATCHREVIEW.md:111 | Keep the maker's release as the way back | Does not say which. It should be 1.2.1 |
| topics/ROBOTPACK.md, "How high the supply then goes" | A tripped drive keeps driving for 9.6 ms as delivered | Right at 20 kHz. An x1 ships at 15 kHz, which gives 12.8 ms |

## What remains unknown

- The size of the step in finding 1, and what share of n1 and x1 boards have it.
- Whether the x1 noise figure we use (4.5 counts) was taken on a board with that step.
- Which firmware a newly bought n1 or x1 carries.
- When the next release will come. We found no date.
- Whether the pin's newer features have faults of their own. They are weeks old.
- Which release first held f894be3 (finding 5).
- Defects discussed only on the maker's chat server or by email.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Is the current step there?**
- Question: does a bought n1 or x1 show a step near zero current, and does the pin remove it?
- Why: it sets the smallest usable current, and decides whether 1.2.1 is good enough for first tests.
- Method: bare board and unloaded, uncoupled motor on a current-limited supply. Log raw phase counts while sweeping current slowly through zero. Enable and disable 50 times. Repeat with 1.2.1 and with the pin.
- Expected by hand: with 1.2.1, some enables show a step of 2 or more counts (0.16 A or more) in phase 2. With the pin, none.
- Would change our minds: no step in 50 enables on several boards (1.2.1 is fine), or a step with the pin (the fix is incomplete).
- Load: hardware. Priority: high.

**B. Does a crash turn the outputs off on the real board?**
- Question: do the gates go low after a forced hard fault on n1 and x1?
- Why: finding 3 went unnoticed on sold boards until May 2026, and we have only emulator evidence for the cure.
- Method: bare board, no motor. A test build with a deliberate crash. Watch enable, all-off and one gate on a scope.
- Expected: all-off and enable low within microseconds. Our emulator gave 4 µs.
- Would change our minds: any gate pulse later than 100 µs after the crash.
- Load: hardware. Priority: high, before any loaded joint.

**C. Which values go missing on release firmware?**
- Question: does the 15-value request return 12 values on 1.2.0 and 15 on 1.2.1?
- Why: confirms the hand count, and gives a start-up check for wrong firmware.
- Method: run both releases in the existing emulator and send the `rich` request.
- Expected: reply blocks end at byte 42 on 1.2.0, and at 42 + 10 + 4 = 56 on 1.2.1.
- Would change our minds: all 15 values on 1.2.0.
- Load: light once built, heavy to build. Priority: medium.

**D. Do our stop times hold with the fault wait?**
- Question: with a wrong angle, how much torque does the zero-current wait make?
- Why: finding 8 trusts sensors that may have failed.
- Method: emulator with the simulated heavy joint. Shift the angle by 90 electrical degrees, trip fault 49, and compare `cooldown_cycles` 256 and 64.
- Expected: 256 gives up to 12.8 ms more of driven output at 15 kHz. 64 gives none.
- Would change our minds: more than a few N·m at the output during the wait, or a harmful voltage rise with 64.
- Load: heavy. Priority: medium.

## Sources opened

GitHub pages were read through a tool that summarises them. Hashes, dates and key lines were checked against the local pinned source where it holds them.

| Source | What we read |
|---|---|
| Local moteus at the pin | `CHANGELOG.md` and `RELEASING.md` (in part), and parts of `fw/drv8323.cc`, `moteus_hw.cc`, `moteus_hw.h`, `moteus_hardfault_handler.cc`, `bldc_servo_control.h`, `bldc_servo_structs.h`, `error.h`, `docs/reference/` |
| Local mjlib at the pin | Parts of `mjlib/multiplex/micro_server.cc` |
| [Change log, newest][log] | Firmware section |
| [Release notes][rel] | All firmware releases from 1.2.1 back to 0.1-20210305. Not the oldest few |
| [Comparison 1.2.0 to 1.2.1][cmp] | Commits and files changed |
| Tagged source files | `drv8323.cc` at 1.0.0 and 1.2.1, crash handler at 0.1-20260430, mjlib version at 1.0.0 and 0.1-20260121 |
| Issue list | Titles of nearly all. Threads of 21, 31, 37, 40, 47, 74, 83, 88, 92, 114 and 124 |
| Pull request list | Titles of all. 41, 109 and 121 in full |
| moteus commit list | December 2025 to December 2026, in parts. Gaps remain where pages were cut off |
| Commits linked on this page | Message and patch summary |
| [Maker's blog, 2026-08-20][blog] | n1 gate-drive fault, boards affected, advice to owners |
| mjlib commit list | May to December 2026 |

**Not read:** no source refused us in the end. The maker's blog timed out once and opened on a second try. Chat and email were not searched. Issue 62's thread and most set-up questions were not read beyond the title.

[cmp]: https://github.com/mjbots/moteus/compare/firmware/v1.2.0...firmware/v1.2.1
[log]: https://github.com/mjbots/moteus/blob/main/CHANGELOG.md
[rel]: https://github.com/mjbots/moteus/releases
[amp]: https://github.com/mjbots/moteus/commit/3881a71
[gate]: https://github.com/mjbots/moteus/commit/73a47394
[hf]: https://github.com/mjbots/moteus/commit/b733ace9
[stomp]: https://github.com/mjbots/moteus/commit/d877f148
[r0505]: https://github.com/mjbots/moteus/releases/tag/0.1-20260505
[r0920]: https://github.com/mjbots/moteus/releases/tag/0.1-20250920
[aksim]: https://github.com/mjbots/moteus/commit/375a9867
[cool]: https://github.com/mjbots/moteus/commit/5e4d33a
[hiz]: https://github.com/mjbots/moteus/commit/5fb562f
[csa]: https://github.com/mjbots/moteus/commit/cfc363da
[osc]: https://github.com/mjbots/moteus/commit/e50abd9b
[hall]: https://github.com/mjbots/moteus/commit/09068d1
[boot]: https://github.com/mjbots/moteus/commit/11adef3
[oob]: https://github.com/mjbots/mjlib/commit/f894be3
[cap]: https://github.com/mjbots/mjlib/commit/0dacef3
[huge]: https://github.com/mjbots/mjlib/commit/fa2bf16b10e6ee64c8a5f795c5977b53024104e0
[p121]: https://github.com/mjbots/moteus/pull/121
[blog]: https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/
[i31]: https://github.com/mjbots/moteus/issues/31
[i83]: https://github.com/mjbots/moteus/issues/83
[i92]: https://github.com/mjbots/moteus/issues/92
[i114]: https://github.com/mjbots/moteus/issues/114
[i124]: https://github.com/mjbots/moteus/issues/124
