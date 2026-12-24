# Sources for the limb report

All read on 2026-12-23. **Nothing was saved under `docs/datasheets`**: every source is a link or a project page.

**Who opened it.** **C**: opened again as text for the citation correction. **F**: opened again for the final report. **V**: opened by the reviewer. **R**: opened by a researcher. The V and R marks come from their pages, not from our own check. † means read only through a summarising page reader, so check the page before quoting it.

## Used in the report

| Source | Part | What it supports | Opened | Evidence type |
|---|---|---|---|---|
| [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf) | Eq. 4 and 5, pp. 22 to 23; Table 3, p. 25; 4.4.6, pp. 34 to 35; A.10, pp. 73 to 75 | Preload scatter (eq. 5 for slip, eq. 4 for separation-critical joints and fatigue); friction limits 0.10 and 0.20 (p. 35); the simple slip formula does not cover a twisting load, but a screw-by-screw check does (eq. 86, p. 74) | C, F, V, R as text | Standard |
| [NASA-STD-5001B, change 3](https://standards.nasa.gov/sites/default/files/standards/NASA/B-w/CHANGE-3/3/2022-10-24-NASA-STD-5001B-w-Change-3-Approved.pdf) | Table 1, p. 18; Table 2, p. 19 | Factor 1.25 on yield when the flight part itself is tested ("protoflight"); 1.0 when a separate test part is used ("prototype") | C, V, R | Standard |
| [Yahr, 6061-T6 fatigue curves](https://digital.library.unt.edu/ark:/67531/metadc1385799/m2/1/high_res_d/10157028.pdf) | Table 1 and the text on Figs. 1 to 6 | Allowed stress per cycle count, with no average stress and with the largest; the cut of 2 on stress or 20 on cycles | C, F, V, R as text | Fit to measured data |
| [Aluminum Association, Table 12.1](https://www.aluminum.org/sites/default/files/2022-12/Table_12.1.pdf) | Rows 6061, 6063 | Guaranteed yield of tube grades | V, R | Industry limits |
| [TALOS hips, arXiv 2210.15205](https://arxiv.org/pdf/2210.15205) | II-C, VI-B, VI-C | 4,900 and 2,180 N·m/rad | V, R | Measured, one robot |
| [Atalante, IROS 2020](https://cas.minesparis.psl.eu/~petit/papers/iros2020/main.pdf) | Section II; section III-A | The bending sits at the joints, not in the structure. A linear spring fits badly; the fitted value changes with pose and prototype. **No evidence about limbs, so the report no longer uses it** | C, F, V, R as text | Motion capture and the authors' statement |
| [Handbook of Robotics, ch. 11](https://www.diag.uniroma1.it/~labrob/pub/papers/Springer_HB_Robotics_2Ed_Chap_11.pdf) | Text after eq. 11.23 | Loop speed below one third of the shake frequency | V, R | Textbook rule of thumb |
| [Padua, IFIT 2022](https://www.research.unipd.it/retrieve/fbd4ac3c-be56-463c-8844-4ef6f786642e/IFIT%202022%20-%20A%20Modal%20Approach%20for%20the%20Identification%20of%20Joint%20and%20Link%20Compliance%20of%20an%20Industrial%20Manipulator.pdf) | Tables 3 and 4 | Damping of 3.4, 2.1 and 3.4 % for joints 1 to 3 (Table 3) | C, V, R | Measured, one industrial arm |
| [PM01 falls and pads, arXiv 2601.02857](https://arxiv.org/pdf/2601.02857) | Impact, joint and whole-body fall sections | Damage bare and padded | V, R | Measured by the pad's developers |
| [IEEE Spectrum on airbags](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls)† | Whole article | 82 to 113 g on a stand-in (padding not stated), about 60 g with pads, about 23 g with an airbag; bent neck link on the real robot | C†, F | Press report of measurements. The stand-in's mass and floor are not given |
| [Survey of humanoid falls, Subburaman 2023](https://elib.dlr.de/195344/4/J17__Subburaman__2023__RAS.pdf) | Section on controlled falls | 80 g cut to 22 g; minor neck and electronics damage | F, searched text | Survey repeating the same Japanese tests; **not an independent measurement** |
| [PANDORA lower body](https://doi.org/10.1017/S0263574723000395) | 6.1 and Fig. 20 | Printed pelvis split along layers | R | User report and computer stress model |
| [Easy Composites, 60 mm tube](https://easycomposites.co.uk/60mm-woven-finish-carbon-fibre-tube)† | Table and questions | 64 GPa, 408.5 g/m, not for twist | V, R | Maker's specification |

## Behind the detailed pages

| Source | What it supports | Opened | Evidence type |
|---|---|---|---|
| [SafeFall, arXiv 2511.18509](https://arxiv.org/pdf/2511.18509), Table IV | Peak contact force per fall, averaged over trials: 3.1 kN, with a spread of 2.4 kN; smaller robot holding its default pose | C, V, R | Simulation |
| [Rebora and Vernassa](https://www.mdpi.com/1996-1944/13/6/1331)†, Table 2 | Stress at a hole, 3.08 and 3.03. We asked again: the reader found no statement of which cross-section is meant. The factor rises above 3 as the hole grows, which fits the tube without its hole | F, V, R | Fit to computed stress |
| [MIT stress notes](https://web.mit.edu/course/3/3.11/www/modules/airy.pdf) | Factor 3 at a small hole in a wide plate | R | Textbook |
| [6061-T6 sheet](https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf) | Bearing yield 386 MPa at an edge distance of twice the pin; not a guaranteed value; about 337 scaled to the guaranteed yield | C, V, R | General data sheet hosted by a metal seller; its Aluminum Association data are marked not for design |
| [Tsukamoto 2024](https://t2r2.star.titech.ac.jp/rrws/file/CTT100910166/ATD100000413/), section VI, results text | Sag of printed beams in 1,600 h: 0.7, 1.7 and 3.8 mm | C, V, R | Measured |
| [KUKA arm, ICINCO 2014](https://www.scitepress.org/Papers/2014/50987/50987.pdf), section 4 | Joints alone explain 84 % of the bend, joints and links 95 %. The authors say links cannot be neglected | C, R | Measured |
| [UR5e, ICINCO 2019](https://www.scitepress.org/Papers/2019/78345/78345.pdf), Tables 1 and 2 | Shake after a planned stop | V, R | Measured |
| [Blue arm](https://arxiv.org/pdf/1904.03815), V-C | Joint chain stiffness, overshoot | V, R | Measured |
| [ARMADA](https://ar5iv.labs.arxiv.org/html/2502.16908)†, III-C | Its bending is computed, not measured | V, R | Computer stress model |
| [PANDORA feet](https://arxiv.org/pdf/2407.18558), IV-A, V-A | Foot errors of 2 and 5 cm | V, R | Measured |
| [MIT leg brace report](https://ocw.mit.edu/courses/3-a27-case-studies-in-forensic-metallurgy-fall-2007/d78a6470895913cec05d5174098782ca_12.pdf) | Fatigue crack from a notch | V, R | One examined part |
| [MEVIUS](https://arxiv.org/html/2409.14721v1)†, [mjbots stud](https://blog-575.pages.dev/2020/02/10/mk2-leg-knee-stud/)†, [Starkit](https://arxiv.org/pdf/2110.08377), [TOPS log](https://hackaday.io/project/192122-tops/log/223929-full-robot-build)† | What broke in open robots | V, R; the reviewer read TOPS once | User reports |

Every other source is listed at the end of [strength](strength.md), [bending](bending.md) and [materials](materials.md). The report rests no claim on them.

## Project pages and code

| Page | Used for | Opened |
|---|---|---|
| [true arm](../../followup/true-arm.md), finding 7 and arm table | 165 N·m; 0.976 kg·m²; 19.8 N·m | F |
| [joint mechanics](../../specs/joint-mechanics.md), rows 9 to 12, 34 to 37, sums 1 to 3, 8 | Stub limit 118, gear stiffness 640 to 1,170, stop at 0.27 m, one swing 0.157 s | F |
| [mechanics](../../guide/mechanics.md), rules 1 to 3 | Screw ring 138 N·m, stop formula | F |
| [creeping clamp](../../followup/creeping-clamp.md), lines 7 and 30 | 279 N·m | F |
| [precision](../../guide/precision.md), budget table | 0.31 mm bending, 2.7 mm resting error | F |
| [precision position](../../guide/precision-position.md) 185 to 187 and its [challenge](../../guide/precision-position-CHALLENGE.md) 141 | ARMADA bending. The page already says it "may be calculated" and the challenge confirms it, so the report does not list a contradiction | F |
| [bench safety](../../bench/safety.md), line 51 | 26.4 rad/s no-load speed | F, that line |
| [PACKAGE](../../../topics/PACKAGE.md), [ROBOTPACK](../../../topics/ROBOTPACK.md), [true-arm count](../../followup/true-arm-COUNT.md) | Searched for limb, tube and structure: no limb material or limb strength given | F, searched |
| `independent/commercial/joint/outside/data.py`, line 21 | Loop stiffness 400 N·m/rad | F |
| `independent/commercial/studies/robotpack/pack.py`, lines 45 to 54 | Limb lengths and masses | F |

## Could not open

- The paper on a human-size robot that falls safely (SciSpace copy): the page came back empty.
- "An Upper Limb Fall Impediment Strategy for Humanoid Robots" (White Rose): the site did not answer. It may hold measured arm loads.
- The LOLA vibration papers, MIL-HDBK-5J and the ISO 10218-1 preview, as the researchers report.

## Searches in this step

Two web searches for measured forces in falls of human-size robots. They gave accelerations of the body, but no measured force inside a limb.
