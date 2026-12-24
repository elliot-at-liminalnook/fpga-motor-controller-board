# Keeping 24 joints healthy: the stop board needs an update state, and screws, cables and brakes come before gears

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Details: [trends](trends.md), [service](service.md), [updates](updates.md), [review](REVIEW.md), [sources](SOURCES.md).*

## The answer

- **Updating:** a moteus cannot recover over its bus from a broken update. Our stop board would reset the drive soon after the update tool starts talking.
- **Knowing what is loaded:** neither version number nor git hash (the name of a source state) identifies our patched program.
- **Servicing:** look first at screws and cables. Push-test loaded brakes at each start and within 8 hours.
- **Watching for wear:** *play*, the free movement between gear teeth, is the best candidate. Nobody has shown it on a small steel planetary gear.
- **None of this favours a custom drive.**

## What it changes in our design

1. **Stop board: add an "update" state.** Brakes closed, reset released, tool traffic ignored, no motion until a full restart. Until then, the proposal is to update drives on the bench without the board (findings 1, 2). This approves no bench step.
2. **Add our own build number and program checksum** to drives and stop boards. The robot starts only if all match one list (3).
3. **Log the brake's release current, not only its voltage.** Add "rub in the lining, then push-test". Ask mayr for the interval (4, 5).
4. **Stop board: send the joint angle to the robot computer.** The play test needs it (6).

## Findings

**1. A broken moteus update needs the debug plug.**
- Value: from the first written block to the last, the drive holds no complete program. By hand, writing takes at least 5.7 s, or 11.3 s with read-back.
- Source: moteus `dfd74db`, `fw/bootloader.h`, `fw/can_bootloader.cc`, `moteus_tool.py` `do_flash`. Type: code reading; time estimated.
- Confidence: high. The time is a lower limit.
- Affects: `topics/PATCHREVIEW.md`, `topics/STOPBOARD.md`.

**2. Our stop board most likely blocks an update before anything is erased.**
- Value: in "ready" (drive awake, brake closed), about five separate milliseconds of tool traffic cause a reset, once the board has watched for 150 ms.
- Why: any message to a drive counts as a question. The tool's answers use another message type, so they count as silence.
- The tool reads all settings before it erases, so the drive should still be whole.
- After a pause the result is the same, if the bus was first quiet for over 100 ms.
- **The danger remains** if the board does not hear that bus. Then its 10 s limit can fall in the middle of writing.
- Source: `studies/boardfirmware/fw/stopboard.c` (`hear`, `watch`), `decide.h`, `board_g474.c:75`. Type: code reading.
- Confidence: high for each line, medium for the chain.
- Affects: `topics/STOPBOARD.md`, `topics/BOARDFIRMWARE.md`.

**3. A patched drive can look like an unpatched one.**
- Value: our `wire.elf` carries the maker's hash and the flag "unchanged".
- Also: without `--target`, the tool acts on every drive it finds. Refused settings raise no error.
- Source: search in built files; `faultwire/build.py`; `moteus_tool.py` `Runner`, `write_config_stream`. Type: code reading.
- Confidence: high for `wire.elf`, medium for `first.elf`, which was not there to check.
- Affects: `library/field/`, `library/open/REPORT.md`, `topics/PATCHREVIEW.md`.

**4. A release-voltage limit means nothing without a temperature.**
- Value: mayr allows at most 90% of 24 V, so 21.6 V, on a brake at the highest temperature of its use.
- By hand, taking the coil as 9.5 Ω at 20 °C:

| Hottest in use | Coil | Limit as current | Same limit at 20 °C |
|---:|---:|---:|---:|
| 60 °C | 11.0 Ω | 1.97 A | 18.7 V |
| 120 °C | 13.2 Ω | 1.63 A | 15.5 V |

- So a cool brake can pass at 21.6 V and still drag or stay shut when hot.
- Source: B.8981.EN, pp. 15, 26. Type: maker's specification; table estimated.
- Confidence: high for the rule, medium for the table.
- Affects: `library/brakes/detect.md`, `topics/STOPBOARD.md`.

**5. Push-test within 8 hours, and expect holding brakes to need rubbing in.**
- Value: 1.3 times the load. For us: 1.3 × 17.3 ÷ 15 = 1.5 N·m at the brake. ABB asks for a check every 8 to 48 hours on one arm.
- Two manuals for *other* brakes demand regular rubbing in when a brake only holds. Ours says it may be needed.
- Source: DGUV FBHM-005, item 2.2; ABB CRB 15000, p. 142; Kendrion BA 14.0168, p. 59; mayr B.8.1.EN, p. 19; B.8981.EN, p. 25. Type: guidance, makers' specifications.
- Confidence: high for the texts, medium for our brake.
- Affects: `topics/STOPBOARD.md`. Agrees with the [brake report](../brakes/REPORT.md).

**6. Play is the best candidate for an early sign, with limits.**
- Value: it grew 250 ± 30 µrad an hour for 57 h in a printed gear, while friction showed no lasting trend. In harmonic gears run to failure it grew unevenly, and **stiffness fell in every test**. Record both.
- The stop board's answer holds no angle (`stopboard.c`, `out->say`).
- The load must change side. A loaded joint needs a pose with almost no gravity load, or a stop to push on.
- One step of our 12-bit joint signal is 6.283 ÷ 4,096 = 1.5 mrad, against about 35 mrad of estimated play.
- Source: [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), 4.5; [Machines 13, 918](https://www.mdpi.com/2075-1702/13/10/918), 4.1, 5.1. Type: measured; code reading.
- Confidence: high for those gears, low for ours.
- Affects: `topics/TELEMETRY.md`, `topics/BOARDFIRMWARE.md`.

**7. Friction needs a temperature beside it.**
- Value: one arm joint had up to 70% more friction cold than warm.
- Source: [I-RIM 2022](https://zenodo.org/records/7531322/files/file.pdf), p. 2. Type: measured. Confidence: high for that arm.
- Affects: `topics/TELEMETRY.md`.

**8. Loose screws, broken cables and worn plugs deserve the first spares.**
- Value: one 45-joint humanoid has about 246 tickets in three years, 36 on the neck. A 2019 notice on failing elbow joints asks for yearly screw checks. Two plugs related to ours are rated for 100 matings; moteus says 1,000.
- Source: [tracker](https://github.com/robotology/icub-tech-support/issues?q=is%3Aissue); [notice](https://universal-robots.com/articles/ur-articles/product-alert-safety-notice-for-cb3-ur10); XT60W-M and XT30U sheets; moteus `electrical-setup.md:54`. Type: user reports, makers' statements.
- Confidence: high that it happens, low as a rate: tickets are not failures. The x1's own plug sheet was not read.
- Affects: `topics/FIRSTJOINT.md`, `topics/SUPPLY.md`, `topics/BENCHDAY.md`.

## Contradictions with our pages

Checked again on 2026-12-23, 17:59.

| File and line | It says | Correction |
|---|---|---|
| `library/field/issues.md:11`, `:36`; `library/field/REPORT.md:11`; `library/open/REPORT.md:16` | Identify a build by git hash | Fails for our quick builds (3) |
| `library/brakes/detect.md:86`, `:89`; `library/brakes/REVIEW.md:121` | The dip in brake current lasts 4 to 8 ms | That is the time *until* the dip. Its width is not given |
| `library/patches/whole.md:100` | Motor settings load, coming from the maker's firmware | From release 1.2.1, the `servo` group should start at defaults until the tool restores it (change log only) |
| `topics/STOPBOARD.md:246` | Brake test at every start | Add "and within 8 hours" |

**Gaps, not contradictions:** `topics/TELEMETRY.md:148` tested friction from −30% to +40%; line 216 admits that temperature was not varied. Line 160 should ask for a cold and a warm recording. We found nothing to correct in `FALSESTOP.md` or `USEIT.md`.

## What remains unknown

- How early any sign comes before a small steel planetary gear fails, and how often it is false.
- Failures per joint-hour for a robot like ours, and how often updates fail. Our searches found no figure.
- Our brake's release current new and worn, its hottest temperature, and its rubbing-in interval.
- How long an x1 update takes.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| **A. When does the board reset a drive in an update?** | Blocked or ruined? | Replay the tool's messages: ready, paused, bus unheard | During the settings read. Unheard: 10 s | Reset after the first erase, bus heard | Light once built, 1 |
| **B. Does a build say what it is?** | Start check | Read the `git` record, stock and patched | Same today | Different today | Heavy, 1 |
| **C. At what current does the brake open?** | Wear limit | Brake alone, cold and warm, 20,000 samples/s | Equal within 10% | More than 10% apart | Hardware, 1 |
| **D. Do play and stiffness repeat?** | Best candidate | Clamped joint, ±2 N·m, ten times | 35 mrad play, 2.5 mrad twist | Spread above 5 mrad | Light, then hardware, 1 |

## What changed after review

**Fixed:** the update is usually blocked early, not ruined at 10 s. Play is a "candidate" and needs a new message. Stiffness and rubbing-in were added. Opening time doubles at the largest gap the coil can pull, not at the 90% wear limit.

**Withdrawn:**
- "The angle chip knows its magnet is weak." The x1 carries an MA600, whose register list shows no such reading.
- The six-monthly check against 21.6 V at any temperature.
- "Wiring may matter more than the drive", argued from 400 titles against 206. Many mean steel tendons.

**Objections not taken as written:**
- "A cool brake opening at 20 V is already past its limit." True only if it gets hotter than about 40 °C in use. The review assumes 120 °C.
- "Reset within about 0.2 s of ready." The count needs tool traffic, so it can come later.
