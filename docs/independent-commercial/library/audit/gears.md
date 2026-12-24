# Citation audit: gears

**The sources hold up. 83 of 96 citations are right, and no error overturns a main finding.** The error that matters most: the upper strength of the kit's shaft (503 MPa, 117 N·m) is not on the page cited for it.

Audited 2026-12-23, 17:15 to 17:21, against `gears/REPORT.md` and `gears/SOURCES.md`.

## Score

| Group | Checked | Right | Wrong | Could not open |
|---|---:|---:|---:|---:|
| Outside sources | 71 | 63 | 7 | 1 |
| Line numbers in our own files | 22 | 20 | 2 | 0 |
| Numbers in the report with no source given | 3 | 0 | 3 | 0 |
| **Total** | **96** | **83** | **12** | **1** |

"Wrong" includes small faults: a stale line number, a dead link, a wrong label. Each has a replacement below.

**How it was read.** Local PDFs and downloaded papers were read as text, page by page. Two pages of curves were read by eye. Web pages came through a tool that returns extracts, so a sentence it left out could have been missed.

**Not covered.** The sub-pages (`failure.md`, `friction.md`, `kit.md`, `play.md`) were not audited. The list "Not opened, so not evidence" in SOURCES.md was not retried.

- **Confidential marks:** none seen. A text search of the gear catalogue, the two Harmonic Drive documents and the AK10-9 sheet found none.
- **Private details and home paths:** none in either file.

## Replacements, most important first

**1. REPORT finding 2, shaft strength.** The encyclopedia gives 430–480 MPa for temper T6. It gives 500 MPa for temper T651, without a reference. It does not give 503. By hand: 0.577 × 480 MPa × 402 mm³ = 111 N·m.
> Value: permanent twist from about 100 N·m (yield strength 430 MPa) to 111 (480 MPa). Our stops are 84 N·m simulated and 105 by hand (`joint/outside/PARTS.md` 20).

In SOURCES, "Not opened", replace "The 117 N·m and the shaft stiffness in the report rest on these" with:
> The shaft stiffness in the report rests on the shear modulus.

**2. REPORT finding 1, no source for the stiffness of aluminium.** The two REV pages give material, size and mass only. Add to the Source line:
> The shear modulus, 26.9 GPa, was seen only in a search extract: unverified. The upper figure treats the hexagon as a 13.75 mm round bar, which is too stiff; `SECOND.md` corrects it.

**3. REPORT finding 1, "Our simulated crouch needed 1,270".** No source is given, and the wording is too strong. `topics/ROBOTPACK.md` 127 describes twelve simulated robots.
> The six simulated robots that finished a deep crouch had both knees above 1,270; the six that failed had one below 1,140 (`topics/ROBOTPACK.md` 127).

**4. REPORT finding 2, 84 and 105 N·m.** The numbers are right, but the line is not named. It is `joint/outside/PARTS.md` 20. The wording in replacement 1 includes it.

**5. REPORT, "The answer" and finding 3, the 2.0° report.** The post says "a couple MPs", so two is a reading, not a count. The writer does not claim to be an engineer in the posts read.
> One forum user reports about 2° of play when new, more than our model draws.

> Conditions: "a couple" of units, two 5:1 stages, no method given.

**6. REPORT, "What it changes" 5.** `topics/BENCHDAY.md` was edited after the report. Line 65 now concerns two software functions.
> The reported gear would fail our 32 mrad play limit (`topics/BENCHDAY.md` 81).

**7. REPORT finding 7, "Affects".** `topics/HOLDARM.md` 38 introduces the handover and does not mention friction. That file was also edited after the report.
> Affects: `joint/outside/data.py` 22, `topics/HOLDARM.md` 48.

**8. SOURCES, IPPT Reports, Table 2.** "About 1%" mixes two columns.
> One greased spur tooth pair loses 0.2 to 0.8% in the teeth, and 0.6 to 3.0% in total, at 1.15 to 5.5 N·m and 50 to 500 rpm.

**9. SOURCES, DGUV FBHM-005.** Only Table 2 item 1.1 speaks of double weight. Row A3 is a different demand.
> Table 2 item 1.1: parts must withstand static and dynamic stress at double weight load. Table 1 row A3: a redundant fall-protection device where people cannot be kept from under the axis.

**10. SOURCES, forum thread 518014.** It is about twisted hexagon shafts on many gearboxes, not breakages of this kit's output. Several of the shafts were steel. Give it its own row:
> Twisted half-inch hexagon shafts, aluminium and steel. One user estimates 175 to 231 ft·lb (237 to 313 N·m) for steel shafts twisted by about 60°.

This matters to the advice: steel alone does not make the shaft safe. `SECOND.md` already asks for a stated strength.

**11. SOURCES, Mechanical Design 1.4071656.** The numbers are right, but the link given refuses access. The copy that opens is not linked.
> [Mechanical Design, 1.4071656](https://doi.org/10.1115/1.4071656), [open copy](https://www.iris.santannapisa.it/retrieve/c966b2af-40d9-4f00-ae12-674c9b95831b/md-25-1816.pdf)

**12. SOURCES, Machine Design 2001.** The article promotes one maker's gear, but it does not credit "10 to 15" to that maker or to a test. Change the evidence type:
> Trade article, no test cited

## Outside sources

### Kit and makers

| Citation | What the source says | Verdict |
|---|---|---|
| REV load ratings | 3:1 held 290 N·m; 5:1 failed at 240; socket at 250; brake cartridge held 1,200. Still load; shock and side-load warnings; no test shaft named | Right |
| Same page, two chart images | The tool cannot show images | **Could not open** |
| REV-25-2109 | Shaft REV-21-2813, 3.0 in, 27 g; both cartridges out of stock | Right |
| REV rounded hexagon shafts | "Aluminum 7075"; no temper | Right |
| REV-21-2131 | 16.95 N·m working, 1,200 still; not for long lever arms | Right |
| REV-21-2140 | Closest to the motor; fails at 185 N·m | Right |
| REV-21-2101, 2103, 2129 (3) | 155 g, $32, held 290. 138 g, $32, fails at 240. 122 g, $60, fails at 180 | Right (3) |
| Assembly guide, NEO | "highest gear reduction is closest to the motor"; snug the screws in turn | Right |
| Assembly guide, NEO Vortex | Same rule | Right |
| System, features, tips, UltraPlanetary pages (4) | No play, friction, speed or life figure found | Right (4) |
| Motor comparison | Stall torques, 3 to 4.21 N·m at 12 V | Right |
| FAQ | 80 A default current limit | Right |
| REV drawings | 21-1135: aluminium 7075, 12.7 and 13.75 mm, 4.0 mm hole. It is the 36 in shaft, not the kit's own part | Right |
| WCP load ratings | 3:1, 4:1 and output held 320; 5:1 failed at 310 | Right |
| Neugart PLE, pp. 20–23 | At 15:1, PLE060: 35, 70, 88 N·m. PLE080: 93, 176, 220 N·m, 2.6–2.7 kg. "Permitted 1000 times" | Right |

### Friction

| Citation | What the source says | Verdict |
|---|---|---|
| Harmonic Drive HPGP, pp. 20–23 | Back-driving 1.1 and 1.8 N·m at 15:1. Our reading at 17.3 N·m: about 88% and 85%, so 2.4 and 3.1 N·m lost. Cold factor 0.5 at a tenth of rated load, which gives about 8.4 | Right |
| Harmonic Drive HPG, tables 26.1, 26.2, 27.1 | Same friction tables | Right |
| arXiv 2110.01562, equation 3 | 0.37 N·m and 8.8% of nominal torque | Right |
| Actuators 2021, 10, 203, equation 5 | Slope printed as 0.14 per degree a second. At 330 that gives over 40 N·m, so "printed slope is wrong" is fair | Right |
| Zhu and others | 1 to 2 N·m to overcome static friction, 7:1 | Right |
| Yu and others | 0.4 N·m, 8:1 | Right |
| CubeMars AK80-9 | 0.51 N·m | Right |
| CubeMars AK60-6 | 0.2 N·m. The address says AK70-10, but the page is the AK60-6 | Right |
| CubeMars AK10-9, local sheet | 0.8 N·m | Right |
| Wang, MIT 2012, abstract | Up to 17%, for a 16 and 120 tooth pair | Right |
| arXiv 2011.02506, equation 15 | Backward efficiency as a function of forward | Right |
| IPPT Reports 1/2026, Table 2 | 0.2 to 0.8% in the teeth, 0.6 to 3.0% in total | **Wrong**, 8 |

### Play, stiffness and wear

| Citation | What the source says | Verdict |
|---|---|---|
| Post 151 | "approximately 15 degrees" after about an hour near 75 N·m; ratio and cause not given | Right |
| Post 154 | About 2.0° on "a couple" of units | **Wrong** wording, 5 |
| Thread 505971, page 8 | Same two posts, one writer | Right |
| Thread 505971, page 9 | Rival gear: 0.3 to 1.2° | Right |
| Thread 496363 | 15 to 20° at 125:1 after overload | Right |
| Threads 497884, 430022 (2) | Shims, retaining compound, pins | Right (2) |
| arXiv 2604.21541, 5.4.2 | Roll joint: 5 arcmin from the gearbox average, then about 50 "after extended usage"; no hours | Right |
| arXiv 2202.12395, 4.5 | 57 hours, 250 ± 30 µrad an hour per actuator, 7.5:1, printed | Right |
| arXiv 2404.05039, II-D | 0.15° | Right |
| arXiv 2510.07197, V-B | 0.59 and 2.6°; 242.7 and 201.6 N·m/rad | Right |
| arXiv 2611.24142, Table II | 0.311°, 822 N·m/rad. This is the baseline gear, not the one the paper proposes | Right |
| arXiv 2504.17249, IV-B to E | 0.0229 rad at most, 319 N·m/rad, 60 h | Right |
| Mechanical Design 1.4071656, Tables 3 and 4 | Play 0.53, 0.114, 0.195°; 723, 972, 654 N·m/rad | **Wrong** link, 11 |
| arXiv 2611.04334, Fig. 5 | Running-in: play rises, static friction falls | Right |
| arXiv 2410.16591, V-B | 7.0 ± 1.3 arcmin; 4140 steel discs | Right |
| Tokyo Institute of Technology | Sun gear broke after about 2 h; ring gear of a second build after about 46 h | Right |
| How To Mechatronics | Planetary about 30, then 60 arcmin; belt 25, then 35 | Right |
| Machine Design 2001 | 3 arcmin may grow to 10 to 15 | **Wrong** label, 12 |

### Strength and failure

| Citation | What the source says | Verdict |
|---|---|---|
| Thread 397835, post 47 | "the limiting factor of this gearbox is mainly the hex shaft" | Right |
| Encyclopedia, 7075 | T6: 430–480 MPa; 2.81 g/cm³; no 503 | **Wrong**, 1 |
| Thread 442216, post 265 | Ran to 30,000 rpm before trouble | Right |
| Threads 494107, 522225, 475673, 417117 (4) | Housing broken near the bolts; output socket shattered; "a few years" without failure. 417117 reports only a bearing | Right (4) |
| Thread 518014 | Twisted shafts, many of them steel | **Wrong** label, 10 |
| arXiv 2304.13653 | Knee stress "caused gear breakage"; hip joints came loose | Right |
| Set-screw log | About 1 N·m on a 4 mm shaft; the screw kept freeing itself | Right |
| Collapsed gearbox log | A planet's axle moved out | Right |
| CN109591045A, US10969001B2 (2) | Ring gear slips under friction; broken teeth can lock the gear | Right (2) |
| US12228201B2, US10337561B2 (2) | Falls overload gears; overload clutch | Right (2) |
| DGUV FBHM-005 | Item 1.1 yes, row A3 no | **Wrong** in part, 9 |
| Carlson thesis, abstract | Mean time between failures 6 to 20 h | Right |
| Machine Design on keys | Reversals hammer the key | Right |
| Kübler manual, p. 47 | A loosened coupling must be considered | Right |
| arXiv 2010.09308 | No gear broken since June 2018 | Right |

## Line numbers in our own files

| Right (20) | Wrong (2) |
|---|---|
| `joint/outside/data.py` 14, 22, 38; `PARTS.md` 11; `boards.py` 26; `studies/watcher/watcher.c` 47; `joint/cases/faults.py` 85; `studies/legratio/parts.py` 22; `bench/joints.json` 5, 7 | `topics/BENCHDAY.md` 65, replacement 6 |
| `topics/LEGRATIO.md` 34, 47, 199, 202, 205; `topics/GEARING.md` 106; `OPEN-HARDWARE.md` 97; `CALIBRATION.md` 157; `library/guesses/mechanics.md` 188; `rank.md` 116 | `topics/HOLDARM.md` 38, replacement 7 |

Other sessions are editing these pages, so line numbers will drift again. A section heading would last longer.

The report says our 1,614 N·m/rad was calculated for a cable-driven leg. That is correct: [arXiv 1806.10632](https://arxiv.org/abs/1806.10632) says the constant "was calculated".

## Background links, outside the score

SOURCES lists these as not used for a number, so only the title was checked. Ten open and match their labels: arXiv 2410.08650, 2011.03085 and 1905.05626, the high-ratio review, Stocco 2017, Berri and others, Actuators 2025, the qdd100 test, the MIT Cheetah paper and the Unitree G1 report. The maxon file exists locally; its content was not checked.
