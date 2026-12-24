# Citation audit: openmech

**The numbers hold up. 55 of 67 checks are right, and no fault changes the main advice.** The faults are missing conditions, not wrong values. The one that matters most: the makers of the Twente gear blame a printing flaw for its growing play, and the report does not say so.

Audited 2026-12-23, 19:26 to 19:34, against `openmech/REPORT.md` (125 lines) and `openmech/SOURCES.md` (51 lines).

## Score

| Group | Checked | Right | Wrong or incomplete | Could not open |
|---|---:|---:|---:|---:|
| Outside sources | 42 | 31 | 9 | 2 |
| Line numbers and values in our own files | 17 | 17 | 0 | 0 |
| Hand sums and unsourced numbers | 8 | 7 | 1 | 0 |
| **Total** | **67** | **55** | **10** | **2** |

**How it was read.** Papers and most data sheets were read as PDF text, in the cited passages. The RMM8463 sheet and two RMM10062 circuit sheets were read as pictures. Web pages and file lists came through a tool that returns extracts, so it may have left something out. The Open-Source Leg v1 paper was read through PubMed ([DOI](https://doi.org/10.1038/s41551-020-00619-3)), because its web page refused the tool.

**Not covered.** `printed.md`, `actuators.md`, `brake.md` and the review pages were not audited. No CAD file was opened. Statements that nothing was found, such as "no open actuator with a brake", were not searched again.

- **Confidential marks:** none seen in the passages read, except Kendrion's "[Internal]" footer. The maker serves that sheet from its own site, and REPORT says so.
- **Quotes, private details, home paths:** no long quotes, no private details and no home paths in either file.
- **Links:** all outside links used in REPORT open. In SOURCES, the Twente journal page refused us and the thesis is too large for the tool.

## Replacements, most important first

**1. REPORT finding 2, cause of the wear.** Section V says that uneven outer surfaces of the printed discs wore away. The authors believe better printer calibration and a longer run-in may solve it. Replace "It may slow down." with:
> The authors blame uneven printed disc edges that wore away, and expect better calibration and a longer run-in to help. So this rate is a poor forecast.

**2. REPORT finding 9, Berkeley's load.** The paper gives 0.5 kg, 0.5 m, 0.5 Hz and −45° to +90°, but no torque. The weight alone gives 0.5 × 9.81 × 0.5 = 2.45 N·m. If the swing is a sine, the turn-round adds 0.125 kg·m² × 1.18 rad × (3.14 rad/s)² = 1.45 N·m. Replace "at about 2.5 N·m" with:
> with about 2.5 N·m from the weight alone (up to about 3.9 with the swing, by hand; the paper gives no torque)

Use the same wording in the contradiction table, row `OPEN-HARDWARE.md` 97.

**3. REPORT headline, printed gears.** The test covers PLA planetary gears only, with short 28 N·m spikes on about 11 N·m of weight. The same gears ran 12 hours at 8 N·m peaks with negligible wear. Replace "Printed gears failed within an hour near leg torque." with:
> PLA planetary gears failed within an hour at 28 N·m peaks; our leg peaks at 34.56.

**4. REPORT contradiction table, `HOLDARM.md` 145, and SOURCES, KHK row.** Page 475 gives a tooth-bending formula with an assumed safety factor of 2. We found no words about resting loads or shock there. Replace with:
> 229 N·m is KHK's calculated bending limit with a safety factor of 2; no shock factor is given. Our 165 is a blow.

In SOURCES, replace "229 N·m is a resting load" with "229 N·m is a calculated bending limit, safety factor 2".

**5. REPORT finding 8, "The motor unit is closed."** Neither cited page says so. The paper says only that the motor unit is a Dephy ActPack 4.1. Replace with:
> The motor unit is a bought Dephy part; we found no open files for it.

**6. REPORT contradiction table, `brakes/places.md` 274.** The sheet calls the 1,670 N a purely static force, with no application factors. Replace "a 1,670 N side load" with:
> a 1,670 N static side load, without application factors

**7. REPORT "What changed", disc brake.** The project page and the author's build thread say "machining centre". Replace "is for a milling machine" with:
> is for the rotary axis of a machining centre, mostly for indexing

**8. REPORT card A, 35 mrad.** No source or reason is given for this limit. `printed.md` 183 uses it, also without a reason. Replace "Play passes 35 mrad" with:
> Play passes 35 mrad (a limit we chose)

**9. SOURCES, Twente 2024 row.** Play is in IV-B and stiffness in IV-C. Replace "III-C, IV-D, IV-E, V; Tables II, III" with:
> III-C, IV-B, IV-C, IV-E, V; Tables II to IV

The note that the writer did not re-read Table IV can go: this audit read it, and it agrees.

**10. SOURCES, Open-Source Leg hardware page.** The page marks only the torques as calculated, not the speed. Replace "Maker's calculation" with "Maker's specification".

**Worth adding, not counted as faults**
- Finding 2: the largest play measured when new was 0.35° (pinwheel) and 0.30° (non-pinwheel).
- Finding 7: the wrap spring's locking point moved by about 4° after repeated peak loads (thesis p. 67).
- Table, `OPEN-HARDWARE.md` 104: 82.3% is a **peak** value.

## Every outside citation

| # | Claim | Source and place | Result |
|---:|---|---|---|
| 1 | 37 and 45 min, 14:1, PLA, 0.34 Hz, 28 N·m peaks | arXiv 2611.24142, VI-E, Table II | Right |
| 2 | "Printed gears failed within an hour" (headline) | same | **Too broad**, 3 |
| 3 | 1,271 and 1,468 N·m/rad | Twente 2024, Table III, IV-C | Right |
| 4 | New play 0.20 to 0.25° | same, IV-B, Table IV | Right (typical value) |
| 5 | 10 h, 1,390 cycles, over 15 N·m | same, IV-E | Right |
| 6 | Play about double in both | same, V | **Cause left out**, 1 |
| 7 | Loaded to a calculated 36.4 N·m | same, Table II (40 A); IV-C ramps to 40 A | Right |
| 8 | One rotor, one housing, one assembly; 49 files | Twente 2023 file list | Right |
| 9 | CAD asked for in 2024, no visible answer | Issue 1, 22 December 2024, open | Right |
| 10 | MIT licence | Twente 2023 README | Right |
| 11 | SolidWorks, STEP, parts list | Twente 2025 file list | Right |
| 12 | moteus r4.11 and CubeMars RO100 | same, part names | Right |
| 13 | CC BY-SA 4.0 | Twente 2025 repository page | Right |
| 14 | 13:1, 300 N·m/rad, 0.647°, 1,350 g | 2611.24142, Table II | Right; conic-disc variant at full preload |
| 15 | 156 N·m equals 12 × 13 | same | Right; listed as both tested and predicted peak |
| 16 | 20 N·m, 60 min, 60 rpm, 70.9 °C, 827 g | RMM8463 test report, pp. 1, 2, 4, 5 | Right; at 48 V and 24 °C. The data sheet says under 800 g |
| 17 | Two sensors, at most 15 arcmin, 7.3 V per 1,000 rpm, 1.6 N·m/A | RMM8463 data sheet | Right |
| 18 | Back-EMF read as line-to-line RMS | RMM10062 data sheet | Right; 48 V gives 143 rpm, the sheet says 141 |
| 19 | No gear drawings, control program, brake or price | ROMOMO file list | Right for the listing; the RMM8463 "hardware drawings" are circuit sheets |
| 20 | Circuit diagram without part values; a reset pin | RMM10062 drawings, sheets 3, 4 | Right |
| 21 | 26 ms, 190 N·m, 710 g as design specifications | Running-knee paper, Table I | Right |
| 22 | Locks when powered | same, II-A | Right |
| 23 | 90 N·m reported, no closing time | Disc brake project page | Right; test method not described |
| 24 | "for a milling machine" | same | **Source says machining centre**, 7 |
| 25 | 48 to 63 N·m held, no closing time | WPI thesis, pp. 66, 67 | Right |
| 26 | Hardware CERN-OHL-P v2.0 | Open-Source Leg licence page | Right |
| 27 | 6.13 rad/s | Open-Source Leg hardware page | Right |
| 28 | "Maker's calculation" for that speed | same | **Page does not say so**, 10 |
| 29 | 45 mm belt, 98.4 N·m average peaks | Open-Source Leg v2 paper, design and simulated walking | Right; ±0.8, at the ankle |
| 30 | "The motor unit is closed" | none of the cited pages | **Not supported**, 5 |
| 31 | 50 N·m belongs to 10 A; the test used 8 A | Open-Source Leg v1 paper, Table 1 note d, heat test | Right |
| 32 | 60 h, 108,000 cycles | arXiv 2504.17249, IV-C | Right; cycles by hand |
| 33 | "at about 2.5 N·m" | same | **Weight only**, 2 |
| 34 | 57 h, rated 4.4 N·m, 13 mrad growth | arXiv 2202.12395, Table 2, 4.5 | Right; average per actuator |
| 35 | 82% includes motor and drive | arXiv 2410.16591, V-A | Right; electrical to mechanical |
| 36 | 118 ms switching time | Kendrion sheet, p. 1 | Right |
| 37 | "1,670 N side load" | same, note 2 | **Static only**, 6 |
| 38 | 229 N·m | KHK catalogue, p. 474 | Right |
| 39 | "for a resting load" | same, p. 475 | **Not said there**, 4 |
| 40 | Sections listed for Twente 2024 | SOURCES row | **IV-B, IV-C and Table IV missing**, 9 |
| 41 | 2 to 3 times less play, under twice the friction | Twente 2025 journal page | **Could not open** (refused). A search extract agrees |
| 42 | Anti-backlash thesis | Twente essay file | **Could not open** (too large). Used for no number |

## Our own files

All 17 are right: `OPEN-HARDWARE.md` 91, 97, 100, 102, 104, 109; `topics/LEGRATIO.md` 9 (the loads), 208, 212; `topics/HOLDARM.md` 145; `studies/holdarm/parts.py` 15, 37; `joint/outside/PARTS.md` 12; `RECOMMENDATION.md` 34; `library/open/robots.md` 224; `library/gears/failure.md` 142; `library/brakes/places.md` 274.

## Hand sums, worked again

| Sum | Result |
|---|---|
| 37 and 45 min × 60 × 0.34 Hz = 755 and 918 cycles | Right |
| 3.5 to 4.4 mrad in 10 h = 0.35 to 0.44 mrad an hour | Right |
| 4 N·m × 11 = 44; × 1.75 = 77 N·m | Right |
| RMM8463: 1.71 N·m/A; 13.7 rad/s at 27 V; about 26 V at 17.28 N·m and 12 rad/s | Right |
| 45 mm belt: 2.2 × 25.4 ÷ 45 = 1.24 | Right |
| Card A: 9.6 ÷ 1,271 = 7.6 mrad; 70 to 90 h to reach 35 mrad | Right as sums; see 1 |
| Card B: 2, 12, 13, 69, 267 mm; one tooth 50 mm | Right, with 17.28 N·m, 0.18 kg·m² and 0.4 m from `parts.py` 6 |
| Card A: the 35 mrad limit itself | **No source**, 8 |
