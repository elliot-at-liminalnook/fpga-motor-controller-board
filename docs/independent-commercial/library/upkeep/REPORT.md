# Keeping 24 joints healthy: update on the bench, identify programs by checksum, test brakes before rubbing them in

*2026-12-23. Reading and hand sums only; nothing was built, run or measured. Corrected after three [second reviews](SECOND.md) and a [citation audit](../audit/upkeep.md). Where a detail file ([trends](trends.md), [service](service.md), [updates](updates.md)) disagrees, this page counts. [Sources](SOURCES.md).*

## The answer

- **Updating:** a moteus cannot recover over its bus from a broken update. Update on the bench, without the stop board.
- **Knowing what is loaded:** neither version number nor git hash (the name of a source state) identifies our patched program. A checksum does.
- **Servicing:** look first at screws and cables. Push-test loaded brakes at each start and within 8 hours.
- **Watching for wear:** *play*, the free movement between gear teeth, is the best candidate. Nobody has shown it on a small steel planetary gear.
- **None of this favours a custom drive.**

## Changes that stand

*Proposals only. No bench step here is approved for use. Each needs the owner's written yes first.*

1. **Update drives on the bench without the stop board,** debug plug in reach. Always name the drive with `--target` (findings 1 to 3).
2. **Add an "update" state to the stop board later,** not for the first joint. Enter it before tool traffic, hold neighbours in reset, let an emergency stop win (2).
3. **Give drives and stop boards our own build number and program checksum.** Start only if all match (3).
4. **Record the brake's release current as a trend for that brake,** first on the bench, cold and warm. Not a pass limit. Low priority (4).
5. **Push-test at 1.3 times the load,** at each start and within 8 hours. Allow 5° at the rotor, 0.33° at the joint (5).
6. **State how the robot computer gets the joint angle.** Try the drive's second sensor input first (6).
7. **Measure play and stiffness together,** as a bench experiment only (6).
8. **Save one cold and one warm recording,** with temperature (7).
9. **Stock screws and cables first:** a priority, not a failure rate (8).

## Changes that fell

- **"Rub in the lining, then push-test."** Rubbing first hides the fault. mayr's test sheet, p. 2, lists it only after a failed test. Still ask mayr.
- **"The stop board sends the joint angle", as the only way.** The drive can report a second sensor (moteus registers 0x052, 0x054).
- **"Plugs last 100 matings", as a reason for drive spares.** Wrong half of the connector (8).

## Findings

**1. A broken moteus update needs the debug plug.**
- Value: from the first written block to the last, the drive holds no complete program. By hand, writing takes at least 11.8 s, or 17.5 s with read-back.
- Bus: 290,480 bytes in blocks of 32 make 9,078 writes. At 1,600 exchanges a second that is 5.7 s.
- Chip: 36,310 writes × 81.7 µs = 3.0 s, plus 142 page erases × 22.02 ms = 3.1 s.
- Source: moteus `dfd74db`, `fw/bootloader.h`, `fw/can_bootloader.cc` (`Wait`), `moteus_tool.py` `do_flash`. Size: `studies/patchreview/results/build.json`. Rate: maker's figure for one drive, `topics/TELEMETRY.md:46`. Chip: ST DS12288 Rev 6, table 47, typical. Type: code reading; time estimated.
- Confidence: high. The time is a lower limit.
- Affects: `topics/PATCHREVIEW.md`, `topics/STOPBOARD.md`.

**2. Our stop board most likely blocks an update before anything is erased.**
- Value: in "ready" (drive awake, brake closed), about five separate milliseconds of tool traffic cause a reset, once the board has watched for 150 ms.
- Why: any message to a drive counts as a question. The tool's answers use another message type, so they count as silence.
- The tool reads all settings before it erases, so the drive should still be whole.
- **The danger remains** if the board does not hear that bus. Its 10 s limit is shorter than the writing.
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
- By hand: 24² ÷ 60.6 W = 9.505 Ω. We take that as 20 °C; the sheet does not say. Copper gains 0.0039 per °C.

| Hottest in use | Coil | Limit as current | Same limit at 20 °C |
|---:|---:|---:|---:|
| 60 °C | 11.0 Ω | 1.97 A | 18.7 V |
| 120 °C | 13.2 Ω | 1.63 A | 15.5 V |

- So a brake can pass cool and still drag when hot.
- Source: B.8981.EN, pp. 15, 26. Type: maker's specification; table estimated, for slow switching.
- Confidence: high for the rule, medium for the table.
- Affects: `library/brakes/detect.md`.

**5. Push-test within 8 hours, at 1.3 times the load.**
- Value: 1.3 × 17.3 ÷ 15 = 1.5 N·m at the brake, gravity included, gear losses ignored. ABB asks for a check every 8 to 48 hours on one arm.
- Two manuals for *other* holding brakes demand regular rubbing in. Ours says it may be needed.
- Source: DGUV FBHM-005, item 2.2 (8 hours or a shift) and item 2.3 (1.3 times the load); mayr static test sheet, p. 1 (5°); ABB CRB 15000, p. 142; Kendrion BA 14.0168, p. 59; mayr B.8.1.EN, p. 19; B.8981.EN, p. 25. Type: guidance, makers' specifications.
- Confidence: high for the texts, medium for our brake.
- Affects: `topics/STOPBOARD.md`. The [brake report](../brakes/REPORT.md) already asks for this.

**6. Play is the best candidate for an early sign, with limits.**
- Value: it grew 250 ± 30 µrad an hour for 57 h in a printed gear, while friction showed no lasting trend. In harmonic gears run to failure it grew unevenly, and **stiffness fell in every test**.
- The stop board's answer holds no angle (`stopboard.c`, `out->say`).
- One step of our 12-bit joint signal (`topics/STOPBOARD.md:328`) is 6.283 ÷ 4,096 = 1.5 mrad. One user reports about 35 mrad of play for a similar new kit gear ([gear report](../gears/REPORT.md), finding 3; low to medium confidence). Our model uses 10 mrad.
- Source: [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), 4.5; [Machines 13, 918](https://www.mdpi.com/2075-1702/13/10/918), 4.1, 5.1. Type: measured; code reading; user report.
- Confidence: high for those gears, low for ours.
- Affects: `topics/TELEMETRY.md`, `topics/STOPBOARD.md`.

**7. Friction needs a temperature beside it.**
- Value: one factory-arm joint could have up to 70% more friction cold than warm.
- Source: [I-RIM 2022](https://zenodo.org/records/7531322/files/file.pdf), p. 2. Type: measured. Confidence: high for that arm.
- Affects: `topics/TELEMETRY.md`.

**8. Loose screws and broken cables deserve the first spares.**
- Value: one 45-joint humanoid has about 245 tickets in three years, 36 on the neck. A 2019 notice on failing elbow joints asks for a yearly check of all joints.
- **Plugs:** the x1's own XT30PW-M is given 1,000 uses. Our XT30U sheet, for the cable half, gives 100. Count the cable end's matings and use a short sacrificial lead.
- Source: [tracker, search "ergoCub 1.1 S/N:001"](https://github.com/robotology/icub-tech-support/issues?q=is%3Aissue+%22ergoCub+1.1+S%2FN%3A001%22); [joint count](https://mesh-iit.github.io/ergocub-software/quickstart_guide/); [notice](https://universal-robots.com/articles/ur-articles/product-alert-safety-notice-for-cb3-ur10); [Amass XT30PW-M V1.2, seller's copy](https://store.comet.bg/download-file.php?id=30571); XT30U sheet. Type: user reports, makers' statements.
- Confidence: high that it happens, low as a rate: tickets are not failures.
- Affects: `topics/SUPPLY.md`, `topics/BENCHDAY.md`.

## Contradictions with our pages

| File and line | It says | Correction |
|---|---|---|
| `library/field/issues.md:11`, `:36`; `library/field/REPORT.md:11`; `library/open/REPORT.md:16` | Identify a build by git hash | Fails for our quick builds (3) |
| `library/brakes/detect.md:86`, `:89`; `library/brakes/REVIEW.md:121` | The dip in brake current lasts 4 to 8 ms | That is the time *until* the dip ([patent](https://patents.google.com/patent/US10994412B2/en)). No width is given |
| `library/patches/whole.md:100` | Motor settings load, coming from the maker's firmware | From release 1.2.1, the `servo` group should start at defaults until the tool restores it (both settings lists compared) |
| `topics/STOPBOARD.md:246` | Brake test at every start | Add "and within 8 hours" |
| `topics/TELEMETRY.md:160` | Save one healthy recording | Save a cold and a warm one (7) |

## What remains unknown

- How early any sign comes before a small steel planetary gear fails, and how often it is false.
- Failures per joint-hour, update time and update failures. We found no figure.
- Our brake's release current, hottest temperature, dip width and rubbing-in interval.
- Points with one reviewer's vote only: see [SECOND](SECOND.md).

## Experiment cards

| Question | Why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| **A. When does the board reset a drive in an update?** | Blocked or ruined? | Replay the tool's messages: ready, paused for 40 s, bus unheard | During the settings read. Unheard: 10 s | Reset after the first erase, bus heard | Light once built, 1 |
| **B. Does a build say what it is?** | Start check | Read the `git` record, stock and patched | Same today | Different today | Heavy, 1 |
| **C. At what current does the brake open?** | Baseline, dip width | Brake alone, cold and warm, 20,000 samples/s | Equal within 10% | More than 10% apart | Hardware, 1 |
| **D. Do play and stiffness repeat?** | Best candidate | Clamped joint, ±2 N·m, ten times | 10 to 35 mrad play, 2.5 mrad twist (4 N·m ÷ 1,614 N·m/rad, our estimate) | Spread above 5 mrad | Light, then hardware, 1 |

## Corrected after the citation audit

- **W1:** the factor 1.3 is now cited to item 2.3.
- **W2:** size and message rate now have sources. The second review's 11.8 s replaces 5.7 s.
- **W3:** the ticket link names the robot; the joint count has a source.
- **W4:** 35 mrad is marked as one user's report, beside our model's 10 mrad.
- **U1, U2, U4, U5:** wording taken over.
- **U3, half rejected:** the copper factor is stated, but the table was right. Unrounded, 21.6 ÷ (9.505 × 1.39) = 1.635 A, not 1.64 A.
- **Second reviews:** three changes marked as fallen, the others reworded.
- **Withdrawn earlier:** the magnet warning (the x1's MA600 lists no such reading), the six-monthly 21.6 V check at any temperature, and "wiring may matter more than the drive".
- **Confidential sources:** a search of this folder found no figure from one, so none had to be deleted.
