# Second look 1 of 3: open gears, motors and brakes, checked at the source

**The main advice stands: keep the bought steel gear and the bought brake.** Every number I opened was in its source. Two things need correcting before anyone acts on the report:

1. **The Twente wear has a cause that the report leaves out.** The authors blame a printing fault that wore away. So the forecast "play passes 35 mrad after 70 to 90 hours" is weak.
2. **The Twente gear's 36.4 N·m is motor current times gear ratio, not a measured output torque.** It is not a strength limit.

Written 2026-12-23. Lens: is each value in the cited source, for this part, with these units and conditions? I read the report and its source list. From REVIEW.md, printed.md and actuators.md I saw only a few lines found by search. I did not read the other second looks. Nothing was built, run or measured.

*Play*: how far the output moves before the gear touches. *Pinwheel*: the ring of rollers around a cycloidal (wobbling-disc) gear. *RMS*: the effective value of an alternating current or voltage; its peak is 1.41 times higher.

## Verdicts

| Finding | Change to our design | Verdict | Own evidence |
|---|---|---|---|
| 1 | Leg: keep steel gears, now because of a failure test | **Uphold with correction** | Paper VI-E: 37 and 45 min, 0.34 Hz, peak "approximately 28 N·m". It covers PLA plastic only |
| 2 | Elbow: test the Twente pinwheel gear beside the Berkeley gear | **Uphold with correction** | Tables II to IV and section V agree. Add the cause of the wear and the largest play |
| 3 | Plan with the pinwheel's values; no non-pinwheel CAD found | **Uphold** | 49 files, one rotor. Its name gives the tested pinwheel's sizes. Issue 1 is open, no reply |
| 4 | Point to the 2025 files, do not rely on its numbers | **Uphold** | File list, `parameters.txt` and Table II opened. Original paper not readable |
| 5 | Do not count ROMOMO as open; no speed margin on an empty battery | **Uphold** | Sheet, test report, drawings and licence page opened. A second check supports the voltage reading |
| 6 | Ratchet row: mark "assumes 10 to 25 ms" | **Uphold** | `parts.py` line 37 has `fall_s=(.010, .025)` with no source and no `[est]` mark |
| 7 | Do not use the two home-made fail-safe brakes as stopping brakes | **Uphold with correction** | The disc brake's maker says it is for locking, not braking |
| 8 | The Open-Source Leg does not fit; belt line in LEGRATIO | **Uphold**, no design change | 98.4 ± 0.8 N·m, 45 mm belt, 6.13 rad/s all found |
| 9 | "60 h" needs its load, about 2.5 N·m | **Uphold** | 0.5 kg, 0.5 m, 0.5 Hz, 60 h. Load is a hand sum |
| Design 3 | No motor brake behind a printed gear | **Uphold with correction** | Right advice, but 36.4 N·m is calculated without losses |
| Table | HOLDARM 145: 229 N·m is "for a resting load" | **Uphold with correction** | The catalogue gives a bending formula with safety factor 2. I did not find the word "static" |

## Details

### Finding 1: the stripped printed gears

- **Source opened:** [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), PDF text, section VI-E.
- **Confirmed:** 1 kg on a 75 cm arm, 0.34 Hz, first-stage sun gear stripped after 45 min (new design) and 37 min (ordinary design).
- **Cycles by hand:** 45 × 60 × 0.34 = 918 and 37 × 60 × 0.34 = 755. Both match.
- **Missing condition:** the steady weight was only about 11 N·m. The 28 N·m came as spikes at each turn-round.
- **Missing contrast:** the same gears ran 12 hours at about 8 N·m peaks with negligible wear.
- **Correction:** say "PLA planetary gears", not "printed gears", in the headline. The test says nothing about carbon-filled nylon or about cycloidal gears.
- **Effect:** none on the leg. Its 34.56 N·m peak is above the load that stripped them.

### Finding 2: the Twente gears

- **Source opened:** [ICRA 2024 paper](https://files.energiazero.org/cartelle/meccanica/riduttori/2023_cycloidal_drive_nonpinwheel.pdf), PDF text.
- **Confirmed:** 1,271 and 1,468 N·m/rad (Table III); typical play 0.20 to 0.25°; 10 h, 1,390 cycles, over 15 N·m and 3 rad/s (IV-E); play about doubled (V).
- **Left out, largest play when new:** 0.35° for the pinwheel gear, which is 6.1 mrad. The report gives only the typical value.
- **Left out, cause:** the disc faces were not flat. The first printed layer bulged, a fault called "elephant's foot". The authors say this wore away and opened the play. They expect better print settings and a longer run-in to help. That is their belief, not a test.
- **What this means:** the wear may be mostly a one-time loss. It may also continue: the Michigan gears wore at a steady 0.25 mrad an hour over 57 hours. One before-and-after pair cannot tell the two apart.
- **Change to card A:** remove the bulge and run the gears in first. Take the zero reading after that. Measure play at 0, 2, 5, 10, 30 and 100 h, so the shape of the curve shows. Treat "70 to 90 h" as the straight-line case only.
- **Torque is inferred:** the authors' [analysis code](https://github.com/geez0x1/2023-cycloidal-drive-nonpinwheel/blob/HEAD/validation_and_testing/analysis_code/analyse_endurance_test_all.py) multiplies current by 0.0827 N·m/A and by 11. (Read through a page tool.)

### Finding 3: which Twente files exist

- **Opened:** [file list](https://api.github.com/repos/geez0x1/2023-cycloidal-drive-nonpinwheel/git/trees/HEAD?recursive=1) and [issue 1](https://github.com/geez0x1/2023-cycloidal-drive-nonpinwheel/issues/1).
- **New support:** the only rotor file is named "R = 4.15 - N = 12 - Rr = 0.45". The paper's Table I gives R 41.5 mm, 12 rollers and roller radius 4.5 mm. So the main sizes match the tested gear.
- **Limit:** Table I is shared by both designs, so the name alone does not prove "pinwheel". The issue's author, who had looked, says it is the pinwheel version.
- **Limit:** the assembly is version 187. Nobody has shown that it is exactly the tested version.
- **Conflict in the source:** the paper and README say CAD of the prototypes is provided. The file list does not show it for the non-pinwheel type.
- I did not open the CAD either. Card C stays useful and cheap.

### Finding 4: the 2025 anti-backlash gear

- **Opened:** [file list](https://api.github.com/repos/geez0x1/2025-cycloidal-drive-antibacklash/git/trees/HEAD?recursive=1) (78 files), with SolidWorks parts, three STEP assemblies, a parts list and a moteus r4.11 model.
- **Confirmed second-hand:** 13:1, 300 N·m/rad, 0.647°, 1,350 g and 156 N·m in Table II of 2611.24142. A footnote says the stiffness and play belong to the conic-disc type at 100% preload.
- **The report's doubt is right:** 12 N·m × 13 = 156 N·m, the same as that table's calculated column.
- **Not checked:** the original paper. The university page refused access (error 403).

### Finding 5: the ROMOMO module

- **Opened:** [data sheet](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/RMM8463-2E-Spec-V1.0.pdf) (as a picture), [test report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/test/en/RMM8463-2E-Test-Report-V1.0.en.pdf), [drawings](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/RMM8463-2E-Hardware-Drawings.pdf), file list and licence page.
- **Confirmed:** 20.07 N·m at 59.88 rpm for 60 min, motor 70.9 °C, 827.2 g, play ≤ 15 arcmin, 7.3 V per 1,000 rpm, 1.6 N·m/A.
- **The report's proof of the voltage reading is weak.** "7.3 V is line-to-line RMS" gives 1.71 N·m per *peak* amp. "7.3 V is line-to-line peak" gives 1.71 N·m per *RMS* amp. The match with 1.6 cannot choose between them.
- **A better check, from the stall test:** 68.667 N·m took 7.59 A from about 48 V, so 364 W in all.
  - If 1.6 N·m/A is per RMS amp: 68.667 / 1.6 = 42.9 A RMS. Heat = 3 × 0.0815 Ω × 42.9² = 450 W. That is more than went in.
  - If it is per peak amp: 30.3 A RMS. Heat = 3 × 0.0815 × 30.3² = 225 W. That fits.
  - So the peak-amp reading is likelier, and with it line-to-line RMS. This assumes that the 0.163 Ω is between two leads and that the bus stayed near 48 V.
- **Speed by hand:** 27 V / 1.414 / 7.3 × 1,000 / 20 = 131 rpm = 13.7 rad/s unloaded. Matches.
- **Voltage at 12 rad/s and 17.28 N·m:** 10.8 A peak. Per phase: back-voltage 13.7 V, resistance 0.9 V, inductance 4.4 V. Together √(14.5² + 4.4²) = 15.2 V, times 1.73 = 26.3 V. Matches "26 to 27 V".
- **Unexplained:** the test report gives 5.2 for torque per amp, the sheet 1.6. The report should say so on its main page.
- **Circuit diagram:** five sheets and two placement drawings, without part values. The contradiction with `library/open/robots.md` 224 is real.

### Finding 6: the ratchet's closing time

- **Opened:** `independent/commercial/studies/holdarm/parts.py` line 37, and [the running-knee paper](https://power.me.gatech.edu/wp-content/uploads/2021/01/elliotsawickiherr_ICORR_2013_kneerunexo-2.pdf), Table I.
- **Confirmed:** other guesses in `parts.py` carry `[est]`; this one does not. Table I lists 26 ms and 190 N·m under "design specifications".
- **The 26 ms is no stand-in for a pawl.** It is a toothed clutch behind a planetary gear, pulled in by a solenoid. A pawl that falls by spring or weight is a different part.
- **Card B checks out:** 17.28 / 0.18 = 96 rad/s². After 60 ms the angle is 0.173 rad, so a hand at 0.4 m falls 69 mm. After 118 ms it falls 267 mm. These sums start from rest and leave out the time to notice the fault.
- [Kendrion's pin brake sheet](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Electromagnets_Actuators/Datasheet-Pinbrake-EN_.pdf) does say 118 ms and 1,670 N. The force is "purely static". Which movement takes 118 ms is not stated.

### Finding 7: the two home-made fail-safe brakes

- **Disc brake:** the [project page](https://hackaday.io/project/169807) reports about 90 N·m, method not given. Its maker says it is meant for locking, not braking. That is a stronger reason to refuse it than a missing test.
- **Wrap spring:** the [WPI thesis](https://digital.wpi.edu/downloads/g732dc43p?locale=en), section 7.1, held 48, 50, 50 and 63 N·m over four days, and moved 0.75°.
- **Left out:** in repeated peak-load tests its braking position shifted by about 4°. At a hand 0.4 m out that is 28 mm.
- I searched the thesis text for a closing time and found none.

### Finding 8: the Open-Source Leg

- **Opened:** [paper](https://par.nsf.gov/servlets/purl/10562258) as text; [licence](https://opensourceleg.org/about/) and [hardware](https://opensourceleg.org/hardware) pages through a page tool.
- **Confirmed:** 98.4 ± 0.8 N·m average peak in simulated walking, 45 mm belt, 6.13 rad/s at 33.3 V, CERN-OHL-P v2.0 for hardware.
- **Belt sum:** 2.2 / (45 / 25.4) = 1.24. This assumes that strength grows with width. It is still over 1, so the LEGRATIO conclusion does not change.

### Finding 9: the long wear tests

- **Berkeley:** [2504.17249](https://arxiv.org/html/2504.17249v1), IV-C, through a page tool. 0.5 × 9.81 × 0.5 = 2.45 N·m from weight. 60 × 3,600 × 0.5 = 108,000 cycles.
- **Michigan:** [2202.12395](https://arxiv.org/abs/2202.12395), PDF text. 57 h, two gears, 13 mrad average growth each, close to a straight line.
- **C-QDD:** [2410.16591](https://arxiv.org/abs/2410.16591), V-A. The 82.3% is electrical input to mechanical output, and it is a peak value. The correction to `OPEN-HARDWARE.md` 104 is right.

### Design change 3: brake torque through a printed gear

- **Sum:** 4 × 11 = 44 N·m, and 4 × 1.75 × 11 = 77 N·m. Both are right. The 4 N·m and +75% come from our `PARTS.md`; I did not open the mayr sheet.
- **The 36.4 is not a limit:** 40 A × 0.0827 N·m/A × 11 = 36.4 N·m, with no gear loss taken off. The gear carried about that in a slow stiffness test. Its breaking load was not published in the paper.
- **So say:** "above any load the gear has been shown to carry". Do not say that it would break.

### The ratchet wheel's 229 N·m

- **Opened:** [KHK catalogue](https://khkgears.us/media/mbuiflxn/catalog-2025-other-products.pdf), printed page 475 and the SRT3-50 row.
- The value is a bending sum with 225.55 MPa and a safety factor of 2. It has no term for a blow. "Resting load" is a fair reading, but it is ours.

## What I could not check

- The original 2025 Twente paper and thesis.
- Any CAD file: I read names only.
- The mayr brake sheet.
- The first Open-Source Leg paper (the 10 A correction).
