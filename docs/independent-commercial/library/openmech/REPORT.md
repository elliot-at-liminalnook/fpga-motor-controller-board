# Open gears, motors and brakes: keep the bought steel gear and bought brake for the first joint

**No open part we found should replace the gear, motor or main brake of the leg joint.** PLA planetary gears failed within an hour at 28 N·m peaks; our leg peaks at 34.56. We found no open actuator with a brake, and no home-made brake with a measured closing time.

**For an elbow, one open gear is worth an optional bench test: the 11:1 pinwheel gear from Twente.** Its play roughly doubled in a 10-hour test. We found finished CAD of only one of the two tested versions.

Written 2026-12-23 from reading and hand sums; nothing was built or measured. Project loads are simulation or estimates. This page follows the [second reviews](SECOND.md) and the [citation audit](../audit/openmech.md). Details: [printed](printed.md), [actuators](actuators.md), [brake](brake.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ, this page counts.

*Play*: how far the output turns before the gear touches. *Cycloidal gear*: a disc wobbling inside a ring, made of rollers (*pinwheel*) or one shaped part (*non-pinwheel*). *PLA*: the common printing plastic. *Slip torque*: where a closed brake starts to turn. *mrad*: a thousandth of a radian.

## What it changes in our design

1. **Leg: nothing.** Steel gears stay, now because of a failure test (finding 1).
2. **Elbow: an optional test of the Twente pinwheel gear beside the Berkeley gear.** Keep the ranking until then. Open the files first (findings 2, 3).
3. **Do not put our 4 N·m brake behind this gear.** At its upper tolerance it may slip only at 4 × 1.75 × 11 = 77 N·m. The gear has carried 36.4, calculated from current. That is a load carried, not a strength.
   - Size any smaller brake by its **upper** slip torque, then test repeated stops.
   - *Fallen:* "no motor brake behind a printed gear" as a general rule.
4. **Ratchet row: label it "10 to 25 ms, our guess".** The time has no source (finding 6).

## Findings

**1. Printed PLA planetary gears stripped at 28 N·m peaks.**
- Value: 37 and 45 minutes, 14:1, 0.34 Hz, one gear of each type. The weight alone gave about 11 N·m. By hand, 755 and 918 cycles.
- Both ran 12 hours at about 8 N·m peaks with negligible wear.
- Source: [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), VI-E. Type: measured.
- Confidence: high, for these gears only, not nylon or cycloidal ones.
- Affects: `topics/LEGRATIO.md`, `OPEN-HARDWARE.md`.

**2. The Twente gears are stiff, but they wore.**
- Value: pinwheel 1,271 N·m/rad, non-pinwheel 1,468. New play was typically 0.20 to 0.25° (3.5 to 4.4 mrad), at most 0.35 and 0.30°. After 10 h, 1,390 cycles and peaks over 15 N·m, play was about double in both.
- The authors blame uneven printed disc edges that wore away, and expect better calibration and a longer run-in to help. So the rate, 0.35 to 0.44 mrad an hour by hand, is a poor forecast.
- Source: [ICRA 2024 paper](https://files.energiazero.org/cartelle/meccanica/riduttori/2023_cycloidal_drive_nonpinwheel.pdf), tables II to IV, sections IV-B, IV-C, IV-E and V. Type: measured; torque calculated from current.
- Confidence: medium; one unit each, tested by the designers.
- Affects: `OPEN-HARDWARE.md`, `openstack/path/actuators.toml`.

**3. We found no finished CAD of the non-pinwheel version.**
- Value: the file list shows one rotor, one gearbox housing and one assembly. For the other type, a script draws rotor and housing outlines only. A user asked for its CAD in 2024, without a visible answer.
- Source: [file list](https://api.github.com/repos/geez0x1/2023-cycloidal-drive-nonpinwheel/git/trees/HEAD?recursive=1), [script](https://raw.githubusercontent.com/geez0x1/2023-cycloidal-drive-nonpinwheel/HEAD/design_tools/nonpinwheel/cycloidal_nonpinwheel_Fusion360.py), [issue 1](https://github.com/geez0x1/2023-cycloidal-drive-nonpinwheel/issues/1). Type: file listing, code reading and user report.
- Confidence: medium to high. CAD not opened.
- Affects: `OPEN-HARDWARE.md`. Plan with the pinwheel's values.

**4. Twente's later anti-backlash design has the most complete files, but second-hand numbers.**
- Value: SolidWorks source, STEP and parts list, for a moteus r4.11 and a CubeMars RO100. One variant: 13:1, 300 N·m/rad, 0.647° and 1,350 g.
- Source: [file list](https://api.github.com/repos/geez0x1/2025-cycloidal-drive-antibacklash/git/trees/HEAD?recursive=1), [README](https://github.com/geez0x1/2025-cycloidal-drive-antibacklash) (CC BY-SA 4.0); numbers from 2611.24142, Table II. Type: file listing; literature table.
- Confidence: high for the files, low for the numbers.
- Affects: `OPEN-HARDWARE.md` line 100.

**5. ROMOMO's RMM8463 is the closest published module, but not an open one.**
- Value: 20 N·m for 60 min at 60 rpm, motor at 70.9 °C, 827 g, two angle sensors, play at most 15 arcmin (4.4 mrad). No gear drawings, control program, brake or price found.
- Speed by hand: if the sheet's 7.3 V per 1,000 rpm is line-to-line RMS, it turns 13.7 rad/s unloaded at 27 V. At 12 rad/s, 17.28 N·m needs about 26 to 27 V. The sheet does not define that constant.
- Source: [data sheet](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/RMM8463-2E-Spec-V1.0.pdf); [test report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/test/en/RMM8463-2E-Test-Report-V1.0.en.pdf), pp. 1, 2, 4, 5. Type: maker's test; speed is our estimate.
- Confidence: medium. A standstill hold was not tested.
- Affects: `library/open/robots.md`.

**6. One strong home-made lock publishes a closing time, but not as a measurement.**
- Value: 26 ms, 190 N·m, 710 g, all "design specifications". It locks when powered, so it opens on power loss.
- Source: [running-knee paper](https://power.me.gatech.edu/wp-content/uploads/2021/01/elliotsawickiherr_ICORR_2013_kneerunexo-2.pdf), Table I and II-A. Type: authors' specification.
- Confidence: low as performance.
- Affects: `studies/holdarm/parts.py` line 37, `topics/HOLDARM.md`.

**7. Two strong fail-safe home-made brakes lack stopping tests.** *Fallen as a design change (1 vote): we buy brakes.*
- Value: disc brake, 90 N·m reported; wrap spring, 48 to 63 N·m held. No closing times. The spring's locking point moved about 4° after repeated peak loads.
- Source: [project page](https://hackaday.io/project/169807); [WPI thesis](https://digital.wpi.edu/downloads/g732dc43p?locale=en), pp. 65 to 69. Type: user report; measured on one unit.
- Confidence: low (disc), medium (spring).

**8. The Open-Source Leg is licensed and strong, but does not fit.**
- Value: hardware CERN-OHL-P v2.0. A 45 mm belt carried 98.4 N·m average peaks. Top speed is 6.13 rad/s against our 12. The motor unit is a bought Dephy part; we found no open files for it.
- Source: [licence](https://opensourceleg.org/about/), [hardware](https://opensourceleg.org/hardware), [paper](https://par.nsf.gov/servlets/purl/10562258). Type: maker's statement and specification; measured torque.
- Confidence: high for torque, medium for licence scope.
- Affects: `topics/LEGRATIO.md` lines 208, 212.

**9. The other long wear tests ran at light load.**
- Value: Berkeley, 60 h (108,000 cycles) with about 2.5 N·m from the weight alone. The paper gives no torque; the swing could raise the peak to at most about 3.9, by hand.
- Michigan, 57 h on a gear rated 4.4 N·m; play grew 13 mrad.
- Source: [2504.17249](https://arxiv.org/html/2504.17249v1), IV-C; [2202.12395](https://arxiv.org/abs/2202.12395), life-cycle results. Type: measured; cycles and Berkeley's load by hand.
- Confidence: high.
- Affects: `OPEN-HARDWARE.md` lines 97, 102.

## Contradictions with our pages

| File, line | Problem |
|---|---|
| `OPEN-HARDWARE.md` 97 | "60 h" needs its load: about 2.5 N·m from the weight alone |
| `OPEN-HARDWARE.md` 91–104 | The Twente 2023 gear is missing |
| `OPEN-HARDWARE.md` 104 | C-QDD's 82% is a peak value and includes motor and drive ([2410.16591](https://arxiv.org/abs/2410.16591), V-A) |
| `OPEN-HARDWARE.md` 109 | True only for open gearboxes: ROMOMO publishes 20 N·m, without gear files |
| `library/open/robots.md` 224 | A circuit diagram (no part values) and a play limit are published |
| `topics/LEGRATIO.md` 212 | True for the 25 mm belt. By hand, 45 mm still reaches 1.24 times working tension |
| `library/gears/failure.md` 142 | "Leg-like" fits a small robot only |
| `library/brakes/places.md` 274 | [Kendrion](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Electromagnets_Actuators/Datasheet-Pinbrake-EN_.pdf) publishes a 118 ms switching time and a 1,670 N static side load, without application factors |
| `topics/HOLDARM.md` 145 | 229 N·m is KHK's calculated bending limit with a safety factor of 2; no shock factor is given. Our 165 is a blow |

## What remains unknown

- The life of any open gear at 17 N·m steady.
- Whether the Twente wear slows, and what a brake stop does to a printed gear.
- Whether our elbow motor suits 11:1. One reviewer found a narrow miss; undecided.
- How fast a pawl or pin falls. Kendrion does not name the movement that takes 118 ms.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A.** Does the pinwheel gear survive elbow work? | One pinwheel and one Berkeley gear, guarded weight, 9.6 N·m peaks, plus a steady 3.2 N·m hold. Play at 0, 10, 30, 100 h | Twist 7.6 mrad (pinwheel). No wear forecast | Break before 30 h, or play over 35 mrad (a limit we chose): drop it. Play levels off: rank it first | Hardware, optional, after card C |
| **B.** Does the ratchet row survive slow pawls? | Rerun the holdarm study at 10, 25, 26, 60, 118 ms, plus 20 ms to notice the fall | Hand falls 17, 39, 41, 123, 366 mm (+50 for one tooth). Our limit is 100 | Most arms still held at 60 ms | Light, low |
| **C.** Are the Twente files buildable? | Open both STEP sets in a viewer | 2023: pinwheel only | A non-pinwheel ring inside | Light, high |

## Changes, in short

**After the first review.** Added: Twente wear; the 11:1 brake sum; 190 N·m as a specification. The first Open-Source Leg's 50 N·m belongs to 10 A, not the tested 8 A.

**Withdrawn after the first review:**
- "Play after the Twente test is not given."
- The non-pinwheel CAD as available.
- "The Open-Source Leg has no hardware licence."
- The RMM8463 falling to 9.1 rad/s at 27 V.
- "None of the three strong locks publishes a closing time."
- The 156 mm hand drop as a prediction.
- ROMOMO's untested reset pin as a contradiction of `RECOMMENDATION.md` line 34.

**Fallen in the second reviews:**
- The general rule against motor brakes behind printed gears.
- Finding 7 as a design change.
- High priority for the ratchet rerun. Card B's old sums left out the time to notice the fall.
- "Play passes 35 mrad after 70 to 90 h" as a forecast.

**Kendrion's "[Internal]" footer:** cited, because the maker serves the sheet publicly. No design advice here depends on it.

## Corrected after the citation audit

Checked at the sources on 2026-12-23. Nine of the ten corrections were applied as proposed, one in part.

1. **Twente wear:** the authors' cause added (section V).
2. **Berkeley's load:** applied in part. "Weight alone" is right. The audit adds the turn-round torque to the weight for 3.9 N·m. That holds only if the two act together, and the paper does not define its zero angle. We call 3.9 an upper limit.
3. **Headline:** now says PLA planetary gears and 28 N·m peaks.
4. **KHK 229 N·m:** a calculated bending limit, not "a resting load". Also in SOURCES.
5. **Dephy motor unit:** "closed" became "no open files found".
6. **Kendrion 1,670 N:** static, without application factors.
7. **Disc brake:** made for the rotary axis of a machining centre, mostly for indexing. It is not for a milling machine.
8. **35 mrad:** marked as a limit we chose.
9. **SOURCES, Twente row:** sections and tables corrected.
10. **SOURCES, Open-Source Leg speed:** maker's specification, not a calculation.

**Confidential sources:** a search of the whole folder for the known cases and the usual marks found nothing to delete. The text of the cited ROMOMO and Kendrion sheets was searched too; only the Kendrion footer above turned up. Text inside pictures was not searched, and the RMM8463 data sheet is mostly a picture.
