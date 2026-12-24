# Open gears, motors and brakes: keep the bought steel gear and bought brake for the first joint

**No open part we found should replace the gear, motor or main brake of the leg joint.** Printed gears failed within an hour near leg torque. We found no open actuator with a brake, and no home-made brake with a measured closing time.

**For an elbow, one open gear family deserves a bench test: the 11:1 cycloidal gears from Twente.** But play roughly doubled in 10 hours, and the public CAD appears to hold only one of the two tested versions.

Written 2026-12-23 from reading and hand sums; nothing was built or measured. Project loads are simulation or estimates. Details: [printed](printed.md), [actuators](actuators.md), [brake](brake.md), [review](REVIEW.md), [sources](SOURCES.md). Where they differ, this page counts.

*Play*: how far the output turns before the gear touches. *Cycloidal gear*: a disc wobbling inside a ring, made of rollers (*pinwheel*) or one shaped part (*non-pinwheel*). *mrad*: a thousandth of a radian.

## What it changes in our design

1. **Leg: nothing.** Keep steel gears, now because of a failure test (finding 1).
2. **Elbow: test the Twente pinwheel gear beside the Berkeley gear.** Keep the ranking until then (findings 2, 3).
3. **Motor brake: nothing.** Do not put it behind a printed gear. At 11:1 our 4 N·m brake gives 44 N·m, or 77 at its upper tolerance. The gear was loaded to a calculated 36.4.
4. **Ratchet row: mark it "assumes 10 to 25 ms".** It has no source (finding 6).

## Findings

**1. Printed planetary gears stripped at 28 N·m peaks.**
- Value: 37 and 45 minutes, 14:1, PLA plastic, 0.34 Hz, one gear of each type. By hand, 755 and 918 cycles. Our leg peaks at 34.56 N·m.
- Source: [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), VI-E. Type: measured.
- Confidence: high, for these gears only.
- Affects: `topics/LEGRATIO.md`, `OPEN-HARDWARE.md`.

**2. The Twente gears are stiff, but they wore.**
- Value: pinwheel 1,271 N·m/rad, non-pinwheel 1,468. New play 0.20 to 0.25° (3.5 to 4.4 mrad). After 10 h, 1,390 cycles and peaks over 15 N·m, play was about double in both.
- By hand: 0.35 to 0.44 mrad an hour. It may slow down.
- Source: [ICRA 2024 paper](https://files.energiazero.org/cartelle/meccanica/riduttori/2023_cycloidal_drive_nonpinwheel.pdf), tables II to IV, sections IV-E and V. Type: measured; torque calculated from current.
- Confidence: medium; one unit each, designers' own test.
- Affects: `OPEN-HARDWARE.md`, `openstack/path/actuators.toml`.

**3. The better non-pinwheel version may not be downloadable.** *New in this pass.*
- Value: the file list shows one rotor, one gearbox housing and one assembly. The non-pinwheel type has only profile scripts. A user asked for its CAD in 2024, without a visible answer.
- Source: [file list](https://api.github.com/repos/geez0x1/2023-cycloidal-drive-nonpinwheel/git/trees/HEAD?recursive=1), [issue 1](https://github.com/geez0x1/2023-cycloidal-drive-nonpinwheel/issues/1). Type: file listing and user report.
- Confidence: medium to high. CAD not opened.
- Affects: `OPEN-HARDWARE.md`. Plan with the pinwheel's values.

**4. Twente's later anti-backlash design has the most complete files, but weaker numbers.** *New in this pass.*
- Value: SolidWorks source, STEP and parts list, drawn around a moteus r4.11 and a CubeMars RO100 motor. One variant: 13:1, 300 N·m/rad, 0.647° and 1,350 g.
- Source: [file list](https://api.github.com/repos/geez0x1/2025-cycloidal-drive-antibacklash/git/trees/HEAD?recursive=1), [README](https://github.com/geez0x1/2025-cycloidal-drive-antibacklash) (CC BY-SA 4.0); numbers second-hand from 2611.24142, Table II. Type: file listing; literature table.
- Confidence: high for the files, low for the numbers. Its 156 N·m peak equals 12 × 13, so it may be only a sum.
- Affects: `OPEN-HARDWARE.md` line 100.

**5. ROMOMO's RMM8463 is the closest published module, but not an open one.**
- Value: 20 N·m for 60 min at 60 rpm, motor at 70.9 °C, 827 g, two angle sensors, play at most 15 arcmin (4.4 mrad). No gear drawings, control program, brake or price found.
- Speed by hand: we read the sheet's 7.3 V per 1,000 rpm as line-to-line RMS. That predicts 1.71 N·m/A, near the sheet's 1.6. It gives 13.7 rad/s unloaded at 27 V. With 17.28 N·m at 12 rad/s it needs about 26 to 27 V, so an empty battery leaves no margin.
- Source: [data sheet](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/RMM8463-2E-Spec-V1.0.pdf); [test report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/test/en/RMM8463-2E-Test-Report-V1.0.en.pdf), pp. 1, 2, 4, 5. Type: maker's test; speed is our estimate.
- Confidence: medium. A long hold at standstill was not tested.
- Affects: `library/open/robots.md`, `RECOMMENDATION.md`.

**6. Closing time is published for one strong home-made lock, but not shown as measured.**
- Value: 26 ms, 190 N·m, 710 g, all "design specifications". It locks when powered, so it opens on power loss.
- Source: [running-knee paper](https://power.me.gatech.edu/wp-content/uploads/2021/01/elliotsawickiherr_ICORR_2013_kneerunexo-2.pdf), Table I and II-A. Type: authors' specification.
- Confidence: low as performance.
- Affects: `studies/holdarm/parts.py` line 37, `topics/HOLDARM.md`.

**7. The two strong fail-safe home-made brakes lack stopping tests.**
- Value: disc brake, 90 N·m reported; wrap spring, 48 to 63 N·m held. No closing times.
- Source: [project page](https://hackaday.io/project/169807); [WPI thesis](https://digital.wpi.edu/downloads/g732dc43p?locale=en), pp. 65 to 69. Type: user report; measured on one unit.
- Confidence: low for 90 N·m, medium for the spring.
- Affects: `topics/HOLDARM.md`.

**8. The Open-Source Leg is licensed and strong, but does not fit.**
- Value: hardware CERN-OHL-P v2.0. A 45 mm belt carried 98.4 N·m average peaks. Top speed is 6.13 rad/s against our 12. The motor unit is closed.
- Source: [licence](https://opensourceleg.org/about/), [hardware](https://opensourceleg.org/hardware), [paper](https://par.nsf.gov/servlets/purl/10562258). Type: maker's statement; measured torque.
- Confidence: high for torque, medium for licence scope. No belt life is given.
- Affects: `topics/LEGRATIO.md` lines 208, 212.

**9. The other long wear tests ran at light load.**
- Value: Berkeley, 60 h (108,000 cycles) at about 2.5 N·m. Michigan, 57 h on a gear rated 4.4 N·m; play grew 13 mrad.
- Source: [2504.17249](https://arxiv.org/html/2504.17249v1), IV-C; [2202.12395](https://arxiv.org/abs/2202.12395), life-cycle results. Type: measured; cycles and 2.5 N·m by hand.
- Confidence: high.
- Affects: `OPEN-HARDWARE.md` lines 97, 102.

## Contradictions with our pages

| File, line | Problem |
|---|---|
| `OPEN-HARDWARE.md` 97 | "60 h" needs its load: about 2.5 N·m |
| `OPEN-HARDWARE.md` 91–104 | The Twente 2023 gear is missing |
| `OPEN-HARDWARE.md` 104 | C-QDD's 82% includes motor and drive ([2410.16591](https://arxiv.org/abs/2410.16591), V-A) |
| `OPEN-HARDWARE.md` 109 | True only for open gearboxes: ROMOMO publishes 20 N·m, without gear files |
| `library/open/robots.md` 224 | A circuit diagram (no part values) and a play limit are published |
| `topics/LEGRATIO.md` 212 | True for the 25 mm belt. By hand, 45 mm reaches 1.24 times working tension |
| `library/gears/failure.md` 142 | "Leg-like" fits a small robot only |
| `library/brakes/places.md` 274 | Kendrion publishes a 118 ms switching time and a 1,670 N side load |
| `topics/HOLDARM.md` 145 | 229 N·m is for a resting load; the 165 is a blow |

None found in the parts we read of `topics/GEARING.md` and `library/gears/SECOND.md`.

## What remains unknown

- The life of any open gear at 17 N·m steady or 35 N·m peak.
- Whether the Twente wear slows, and what a brake stop does to a printed gear.
- How fast a pawl or pin really falls. Kendrion does not say which movement takes 118 ms.
- ROMOMO's price, and whether it holds 17.3 N·m for an hour at standstill.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **A.** Does the pinwheel gear survive elbow work? | Two units, guarded weight, 9.6 N·m peaks; play at 0, 10, 30, 100 h | Twist 7.6 mrad. Play passes 35 mrad after 70 to 90 h at the published rate | Break before 30 h: drop it. Play levels off: rank it first | Hardware, high if an arm is built |
| **B.** Does the ratchet row survive slow pawls? | Rerun the holdarm study at 10, 25, 26, 60, 118 ms | Hand falls 2, 12, 13, 69, 267 mm (+50 for one tooth) | Over 270 of 300 held at 60 ms | Light, high |
| **C.** Are the Twente files buildable? | Open both STEP sets in a viewer | 2023: pinwheel only | A non-pinwheel ring inside | Light, high |

## What changed after review

**Fixed:** Twente wear added; brake torque through a gear recalculated for 11:1; the first Open-Source Leg's 50 N·m belongs to 10 A, not the tested 8 A; 190 N·m is a specification; the 90 N·m brake is for a milling machine.

**Withdrawn (7):**
1. "Play after the Twente test is not given."
2. "The non-pinwheel CAD is available under MIT." (our own check)
3. "The Open-Source Leg has no hardware licence."
4. "The RMM8463 falls to 9.1 rad/s at 27 V."
5. "None of the three strong locks publishes a closing time."
6. The 156 mm hand drop as a prediction.
7. ROMOMO's untested reset pin as a contradiction of `RECOMMENDATION.md` line 34.

**Objections rejected or limited:**
- *Wear per cycle, Twente against Michigan:* not used. A 26 s swing and a stride differ too much.
- *The Twente CAD supports adding it to our list:* only the pinwheel (finding 3).
- *Kendrion's "[Internal]" footer:* cited, because the maker serves it publicly. No design advice here depends on it.
