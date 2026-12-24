# Citation audit: two joints at once

**The citations are sound. One is wrong: a section number. It changes no value and no design action.** Six more rows are right but should be worded more tightly.

*2026-12-23. Audits [REPORT](../../wave3/twojoints/REPORT.md) and [SOURCES](../../wave3/twojoints/SOURCES.md). Reading only. Nothing was run, built or measured.*

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 61 | 59 | 1 | 1 |

One row is one line of SOURCES, or one line of REPORT's table of contradictions. A row that names several files counts once. "Right" means that the source exists and says it, for the same part and conditions. It does not mean that our conclusion is right. The hand sums, including "New sums, not reviewed", were **not** repeated here.

- **Confidential:** no source here is marked confidential.
- **Private details:** none found in the two audited pages, and no home paths.
- **Links:** every web link opened, except the two forum threads in row 38. The links to our own pages lead to existing files.

## Replace this one

**Dietrich 2012: the timing is in section II-D, not IV-A.** The paper has no section IV-A. The 302 pairs and the 0.3 to 0.4 ms are in II-D, "Experimental Validation of the Self-Collision Avoidance". The limits that the authors name are in V-A.

- REPORT finding 5, "Source", replace the first link and its section with:
  > [Dietrich 2012](https://elib.dlr.de/79360/4/Dietrich_TRO2012.pdf), II-D;
- SOURCES, Dietrich 2012 row, replace "II-D, IV-A, Tables I and III" with:
  > II-D, V-A, Tables I and III
- selfhit, finding 1, has the same slip. Replace "sections II-D and IV-A" with:
  > sections II-D and V-A

## Right, but tighten the wording

**1. REPORT finding 4: "about 33 ms" has no direct source.** The value comes from stored runs of one joint: 33.4 ms in one run, 30.5 to 34.6 ms at random moments. Add to "Source":
> [part 11, review](../../failures/part-11-REVIEW.md), claim 1 (20 and 33 ms, one simulated joint);

**2. REPORT findings 1 and 7: our two board rules have no source.** Both limits are in `joint/outside/boards.py` line 26 and `studies/boardfirmware/fw/stopboard.c` line 15.
- Finding 1, add to "Source":
  > 1.5 rad/s rule: `joint/outside/boards.py` 26; moteus's 6 turns/s: `studies/package/spec.py`, `ERR`.
- Finding 7, add to "Source":
  > 0.10 rad rule: `joint/outside/boards.py` 26;

**3. ISO 13854: the finger and hand values come from the 1996 edition only.** The public preview of the 2017 edition shows body, head and leg, but not finger or hand.
- REPORT finding 7, replace "The machine standard asks for a 25 mm gap for a finger, 100 mm for a hand." with:
  > The machine standard (1996 edition) asks for a 25 mm gap for a finger, 100 mm for a hand. We could not see these two rows in the 2017 edition, which calls itself a minor revision.
- SOURCES, "Supports" cell, replace with:
  > Gaps: finger 25 mm, hand 100 mm (1996). The 2017 preview shows only body, head and leg

**4. KUKA patent: equation 6 is not the energy sum.** By the page summary, equation 6 defines one "total speed" from weighted squares of the joint speeds. The sum over single axes is in the text of the description. Replace the "Supports" cell with:
> Text: energy as a sum over single axes. Equation 6: a total speed from weighted squares

**5. Lite3: the 1 s is now confirmed.** The maker's README says "more than 1 second" before the robot's own controller takes over and damps. In SOURCES, replace "The 1 s for Lite3 was not confirmed by the reviewer" with:
> The 1 s for Lite3 is in the maker's README

**6. FAA directive: the linked file is named "superseded".** The finding about the counter stands. In SOURCES, replace "Regulator's finding" with:
> Regulator's finding (directive since superseded, by the name of the file)

**Also worth knowing**
- The KUKA sheet is a copy on a university server. It is not marked confidential, but its copyright note forbids passing it on without consent. We found no copy on the maker's own site in one search. Keep the citation and do not store the file.
- REPORT, "What remains unknown", gives "1 in 20 hand-steered trials" without a link. Add [arXiv 2511.10448](https://arxiv.org/pdf/2511.10448), section 3.4.

## Every citation

"Text" means that we read the document's own words. "Reader" means a page reader that summarises, so wording may be lost.

### Two joints stopping

| No. | Source | Claim checked | How read | Result |
|---:|---|---|---|---|
| 1 | Dietz and Verl | KR16, 10 kg: axis 3 halts, then "breaks away again"; most stops under 0.9 m and 0.4 s; end stops and self-hits left out | Text, III, IV, abstract | Right |
| 2 | KUKA KR AGILUS sixx V12 | 4.10.1, p. 50: several axes can stop later | Text | Right. See the note above |
| 3 | Doosan 3.5.0 | The same; joints 2 and 3 are parallel, one may slip | Reader | Right |
| 4 | ABB CRB 1300, p. 67 | Longer "if more than one axis is used" | Reader | Right |
| 5 | arXiv 2306.06525 | Stop planned for all joints after a transformation; simulation | Text, sections 2 and 3 in part; abstract | Right |
| 6 | Arai and Tachi 1991 | Coupling places a joint without a motor; prototype, horizontal | Reader, abstract | Right |
| 7 | Lindqvist 2017 | Tests 1 and 2 use axes 2 and 3, test 3 uses axis 1, so no comparison | Text in part | Right |
| 8 | US 8583285 | Sum over axes, largest inertias | Reader | Right, tighten (4) |
| 9 | English and Maciejewski 2001 | Points to Arai and Tachi | Text, introduction. The link redirects | Right |
| 10 | Modern Robotics 8.1.3 | Inertia depends on pose | Reader | Right |

### Self-hits and pinching

| No. | Source | Claim checked | How read | Result |
|---:|---|---|---|---|
| 11 | Dietrich 2012 | 28 volumes, 302 pairs, 0.3 to 0.4 ms, T7400 at 2.16 GHz | Text | **Wrong section**, values right |
| 12 | Dietrich 2011 | Full force first, brakes last | Text, "Energy-based Emergency Stop" | Right |
| 13 | Täubig 2011 | Gaps 12, 41, 110 mm (fig. 8, robot); 27 to 41 mm spare (fig. 9 and Table I, simulation) | Text | Right |
| 14 | Täubig 2012 | The library made from it | Text, abstract and introduction | Right |
| 15 | arXiv 2207.00692 | A barrier can keep the leg from a needed step; simulation | Text, results | Right |
| 16 | arXiv 2502.02858 | Violation "cannot be bounded" when rules conflict; VI | Reader | Right |
| 17 | arXiv 2610.31923 | Filter led into a collision, one case on a real robot | Text, passages on fig. 5 | Right |
| 18 | arXiv 2511.10448 | 1 self-hit in 20, operator unaware; 3.4 | Text | Right |
| 19 | arXiv 2411.07534 | Refusing orders gives "abrupt pauses" | Reader | Right |
| 20 | Franka package page, `errors.h` | 45 mm; publishes a yes/no message; separate error for one arm | Reader | Right |
| 21 | Universal Robots C403, forum, pinch page | Clamping stop; 37.5 and 28 mm from a user; 750 and 200 mm zones | Reader | Right |
| 22 | Spot release notes, arm manual 2.0 | 3.1.0; 2.6.4, 0.75 m/s; 2.7.4, points that "cannot be entirely eliminated" | Reader; text | Right |
| 23 | Reachy 2, two pages | No arm-against-arm or arm-against-trunk limit | Reader | Right |
| 24 | Unitree, two files | Only joint limits in the solver; collision weight 0 | Reader | Right |
| 25 | NAO 1.12 | Arms against body; joint orders only | Reader | Right |
| 26 | Pink, Mink | 20 mm; 50 mm, 5 mm, 0.85 | Reader | Right |
| 27 | ISO 13854, 1996 and 2017 | Finger 25, hand 100 mm; Table 1, p. 3 | Page images (1996); text (2017) | Right for 1996, tighten (3) |
| 28 | STC toy table | 5 and 12 mm rods, 250 g; pp. 1 and 3 | Text | Right |
| 29 | ABB YuMi data sheet | "No pinch points", padding, 1.5 m/s | Text | Right |
| 30 | US 10137579 | Soft zones, about 5 mm finger | Reader | Right |

### Orders or supply lost

| No. | Source | Claim checked | How read | Result |
|---:|---|---|---|---|
| 31 | Spot `estop.proto` | `timeout`: safe state, then power off. `cut_power_timeout`: off at once | Reader | Right |
| 32 | Agility Robotics | Controlled stop, then power cut, also when communication is lost | Reader | Right |
| 33 | arXiv 2608.02809 | S6: four methods, three trials each, no fall, 0.5 to 1.3 s | Text | Right |
| 34 | arXiv 2602.22118 | 4.5 kW peak, up to 20 V sag | Reader | Right |
| 35 | AAIB 11/2019, pp. 69 to 73 | 22.5 V shown as 100 %; one settings bit; both batteries | Text | Right |
| 36 | FAA AD 2015-09-07 | 248 days, four units at once, 120 days | Text | Right, tighten (6) |
| 37 | Atkeson and others | Settings changed (PDF p. 2), link lost for six minutes (p. 11) | Text | Right |
| 38 | ODRI threads 335 and 632 | Supply dips stopped a small quadruped | Site not found. A search extract of 335 agrees; nothing seen of 632 | **Could not open** |
| 39 | Lite3, AgiBot X2 5.1.9 | One damps after 1 s, one has "no timeout" | Reader | Right, tighten (5) |
| 40 | US 6377013, 7148645, 10059393, 6356806 | Predict the order; soften after return; lower the body; brake near the path | Reader | Right |
| 41 | TI SLVSDY6A, p. 15 | Low supply reported at 8.0 to 8.8 V (DRV835x; 8.6 V at most for the R versions) | Text | Right |

### Our own files

| No. | Source | Claim checked | Result |
|---:|---|---|---|
| 42 | `pack.py`, `make.py` | Elbow -2.4 to +0.05 rad; shoulder yaw ±2 rad (the default) | Right |
| 43 | `spec.py` | 60 and 20 A; 400 and 100 N·m/rad; error limits 14 and 6 turns/s | Right |
| 44 | `data.py` | Load 17.28 N·m, ratio 15, friction | Right |
| 45 | `joint.patch`, `kHealthy` | Time-out left out on purpose | Right |
| 46 | `body.cpp`, robot `README.md` | Links touch floor and boxes only | Right |
| 47 | `studies/capstone` | Coupled three-joint arm. `sweep.json` seen to exist, its numbers not repeated | Right |
| 48 | `stopboard.c`, `b.live` | 20 V | Right |
| 49 | `bldc_servo_control.h` | 1350 to 1380 faults; 1586 to 1602 zero extra torque; 4 V at 1790 | Right |
| 50 | `hardware.md` | x1: 10 V minimum | Right |
| 51 | ROBOTSTOP, RECOVER, STEPPING | 8, 11, 56 against 3, 2, 45; 12 and 9 of 12; lines | Right |
| 52 | VIRTUALJOINT, HOLDARM, PACKAGE, NEWFAULTS | Named lines; 98 mm is the middle value at line 273 | Right |
| 53 | true-arm, brake-sizes | 0.61 m, 0.976 and 0.224 kg·m², friction, 28 ms | Right |
| 54 | numbers, finding 5 | 140 N for a hand. The page names its public source | Right |

### REPORT, table of contradictions

| No. | File, line | Result |
|---:|---|---|
| 55 | VIRTUALJOINT 22; PACKAGE 140, 141; RECOVER 238; STEPPING 283 | Right: 20, 50 and 30 ms, and "hold" |
| 56 | PACKAGE 142 | Right: 100 rad/s² at the joint |
| 57 | ROBOTSTOP 158 | Right |
| 58 | ROBOTSTOP 257 to 267 | Right: self-hits are not listed |
| 59 | HOLDARM 158 | Right |
| 60 | NEWFAULTS 112 (N26), and 20 | Right |
| 61 | brake-sizes 146, 148 | Right: 20° each, for the "lean, cool" brake |

## What this audit does not cover

- The arithmetic, and whether the drawn arm resembles a real one.
- [armstop](../../wave3/twojoints/armstop.md), [selfhit](../../wave3/twojoints/selfhit.md) and [common](../../wave3/twojoints/common.md) were opened to find where a claim came from. They were not audited line by line.
- Rows marked "Reader" were not compared word for word with the original page.
