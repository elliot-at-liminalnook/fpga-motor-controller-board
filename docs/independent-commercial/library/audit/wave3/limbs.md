# Citation audit: limb strength and bending

**The main numbers hold. Six of 40 citations need new wording, and one source would not open.** No wrong citation overturns the report's advice. The most important fix is the fatigue figure: 28,000 strides is the source's *cautious* column, and the report does not say so.

Audited 2026-12-23: [REPORT](../../wave3/limbs/REPORT.md) and [SOURCES](../../wave3/limbs/SOURCES.md). The three detailed pages were not audited line by line.

## Score

| Checked | Right | Wrong or incomplete | Could not open |
|---:|---:|---:|---:|
| 40 | 33 | 6 | 1 |

- One row is one source or one project page. A source used in both files counts once.
- **Text** means I read the document's own text. **Reader** means a summarising page reader answered, so the wording is less certain.
- "Wrong" includes a right number with a missing condition or a wrong location.

## Every citation

### Used in the report

| # | Source | Claim checked | Opened | Result |
|---:|---|---|---|---|
| 1 | [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf) | Eq. 4 and 5, pp. 22 to 23; Table 3, p. 25; friction 0.20 and 0.10, p. 35; A.10, pp. 73 to 75 | Text | **Wrong in two places.** Pages and friction limits are right. But eq. 5 is the one for slip; eq. 4 is for separation-critical joints and fatigue. And A.10 does offer a method for a twisting load, eq. 86. Fixes 1 and 2 |
| 2 | [NASA-STD-5001B, change 3](https://standards.nasa.gov/sites/default/files/standards/NASA/B-w/CHANGE-3/3/2022-10-24-NASA-STD-5001B-w-Change-3-Approved.pdf) | Factor 1.25 on yield, Table 1, p. 18 | Text | **Incomplete.** 1.25 is the "protoflight" row. The "prototype" row gives 1.0. Fix 3 |
| 3 | [Yahr](https://digital.library.unt.edu/ark:/67531/metadc1385799/m2/1/high_res_d/10157028.pdf) | Table 1; cut of 2 on stress or 20 on cycles | Text | **Incomplete.** ±52 MPa falls between 20,000 cycles (53.37) and 50,000 (49.50), so 28,000 is right for the "maximum mean stress" column only. Fix 4 |
| 4 | [Aluminum Association, Table 12.1](https://www.aluminum.org/sites/default/files/2022-12/Table_12.1.pdf) | 241 and 110 MPa | Text | Right. 6061-T6: 35 ksi. 6063-T5: 16 ksi up to 0.5 inch wall. Extruded tube |
| 5 | [TALOS, arXiv 2210.15205](https://arxiv.org/pdf/2210.15205) | 4,900 and 2,180 N·m/rad, about 100 kg | Text | Right, VI-B. The paper gives ± 200 and ± 70 |
| 6 | [Atalante, IROS 2020](https://cas.minesparis.psl.eu/~petit/papers/iros2020/main.pdf) | "vastly erroneous"; stiffness changes with pose | Text | Right. Two-word quote. Better location: section III-A, after eq. 4 |
| 7 | [Handbook of Robotics, ch. 11](https://www.diag.uniroma1.it/~labrob/pub/papers/Springer_HB_Robotics_2Ed_Chap_11.pdf) | One-third rule after eq. 11.23 | Text | Right. The text itself says "rule of thumb" |
| 8 | [Padua, IFIT 2022](https://www.research.unipd.it/retrieve/fbd4ac3c-be56-463c-8844-4ef6f786642e/IFIT%202022%20-%20A%20Modal%20Approach%20for%20the%20Identification%20of%20Joint%20and%20Link%20Compliance%20of%20an%20Industrial%20Manipulator.pdf) | Damping 2.1 to 3.4 %, Tables 3 and 4 | No | **Could not open.** Four tries: one time-out, three empty pages. A search confirms the paper and its topic, not the damping. Fix 7 |
| 9 | [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857) | 42 kg; badly damaged after one or two falls; over 30 padded | Text | Right. The paper says "dynamic" falls, such as sideways slips |
| 10 | [IEEE Spectrum](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls) | 82 to 113 g, about 60 g, 23 g | Reader | Right, with a gap. The article does not state that the 82 to 113 g falls were bare; the context suggests it. Optional wording A |
| 11 | [Survey, Subburaman 2023](https://elib.dlr.de/195344/4/J17__Subburaman__2023__RAS.pdf) | 80 g cut to 22 g; minor neck and electronics damage | Text | Right, section 3.1.5. It cites the original Japanese paper |
| 12 | [PANDORA lower body](https://doi.org/10.1017/S0263574723000395) | Printed pelvis split along layers, 6.1 and Fig. 20; 8.9 mm is computed | Reader | Right |
| 13 | [Easy Composites, 60 mm tube](https://easycomposites.co.uk/60mm-woven-finish-carbon-fibre-tube) | 64 GPa, 408.5 g/m, not designed for twist | Reader | Right |

### Behind the detailed pages

| # | Source | Claim checked | Opened | Result |
|---:|---|---|---|---|
| 14 | [SafeFall, arXiv 2511.18509](https://arxiv.org/pdf/2511.18509) | "3.1 kN mean contact force", Table IV | Text | **Wrong wording.** 3,132 ± 2,383 N is the average over trials of each trial's *peak* force. Fix 5 |
| 15 | [Rebora and Vernassa](https://www.mdpi.com/1996-1944/13/6/1331) | Table 2; cross-section not stated | Reader | Right. I did not rework 3.08 and 3.03 |
| 16 | [MIT stress notes](https://web.mit.edu/course/3/3.11/www/modules/airy.pdf) | Factor 3 at a round hole | Text | Right |
| 17 | [6061-T6 sheet](https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf) | Bearing yield 386 MPa | Text | **Wrong evidence type.** The number is right, for edge distance twice the pin. But it is a general sheet hosted by a metal seller, and it says its Aluminum Association data are not for design. The 386 line itself is not marked "typical". Fix 6 |
| 18 | [Tsukamoto 2024](https://t2r2.star.titech.ac.jp/rrws/file/CTT100910166/ATD100000413/) | Sag in 1,600 h, "Tables I and II" | Text | **Wrong location.** Table I is weights and Table II is material properties. The sag (0.7, 1.7, 3.8 mm) is in the text of section VI. Fix 8 |
| 19 | [KUKA, ICINCO 2014](https://www.scitepress.org/Papers/2014/50987/50987.pdf) | Links matter less than joints, section 4 | Text | Right as our reading: 84 % by joints alone, 95 % with links. Optional wording B |
| 20 | [UR5e, ICINCO 2019](https://www.scitepress.org/Papers/2019/78345/78345.pdf) | Shake after a planned stop, Tables 1 and 2 | Text | Right |
| 21 | [Blue arm](https://arxiv.org/pdf/1904.03815) | Joint stiffness and overshoot, V-C | Text | Right: 1,300 and 1,200 N·m/rad; 2.3° at 0.76 kg·m² |
| 22 | [ARMADA](https://ar5iv.labs.arxiv.org/html/2502.16908) | Bending is computed, III-C | Reader | Right |
| 23 | [PANDORA feet](https://arxiv.org/pdf/2407.18558) | 2 and 5 cm | Text | Right. The 5 cm is variation of the *estimated* foot position |
| 24 | [MIT leg brace report](https://ocw.mit.edu/courses/3-a27-case-studies-in-forensic-metallurgy-fall-2007/d78a6470895913cec05d5174098782ca_12.pdf) | Fatigue crack from a notch | Text | Right |
| 25 | [MEVIUS](https://arxiv.org/html/2409.14721v1) | Only printed mounts broke | Reader | Right |
| 26 | [mjbots stud](https://blog-575.pages.dev/2020/02/10/mk2-leg-knee-stud/) | Printed stud sheared along layers | Reader | Right |
| 27 | [Starkit](https://arxiv.org/pdf/2110.08377) | Aluminium plates bent and stayed bent | Text | Right. Bent, not broken |
| 28 | [TOPS log](https://hackaday.io/project/192122-tops/log/223929-full-robot-build) | Screws wore holes in carbon tubes; clamps cured it | Reader | Right |

### Project pages and code

| # | Page | Claim checked | Result |
|---:|---|---|---|
| 29 | [true arm](../../followup/true-arm.md) | 165 N·m, 0.976 kg·m², 19.8 N·m | Right. 165 is a hand estimate with the strongest allowed brake |
| 30 | [joint mechanics](../../specs/joint-mechanics.md) | 118 N·m; 640 to 1,170; 0.27 m; lines 48, 81, 166, 174 | Right |
| 31 | [mechanics](../../guide/mechanics.md) | 138 N·m, lines 24 and 27; stop formula | Right |
| 32 | [creeping clamp](../../followup/creeping-clamp.md) | 279 N·m, lines 7 and 30 | Right. Optional wording C |
| 33 | [precision](../../guide/precision.md) | 0.31 mm, line 31; 2.7 mm | Right |
| 34 | [precision position](../../guide/precision-position.md) 185 to 187 and its [challenge](../../guide/precision-position-CHALLENGE.md) 141 | The page says "may be calculated"; the challenge confirms it | Right |
| 35 | [bench safety](../../bench/safety.md) 51 | 26.4 rad/s | Right |
| 36 | [OPEN-PATH](../../../OPEN-PATH.md) 103 | Bending waits for a real limb | Right |
| 37 | [PACKAGE](../../../topics/PACKAGE.md), [ROBOTPACK](../../../topics/ROBOTPACK.md), [true-arm count](../../followup/true-arm-COUNT.md) | No limb material or strength given | Right, by search only |
| 38 | `joint/outside/data.py` 21 | 400 N·m/rad | Right |
| 39 | `studies/robotpack/pack.py` 45 to 54 | Limb lengths and masses | Right |
| 40 | [strength](../../wave3/limbs/strength.md), [bending](../../wave3/limbs/bending.md), [review](../../wave3/limbs/REVIEW.md) sum A | Numbers carried into the report | Right. Reworked by hand: 303 and 515 N·m, 385 J, 56,600 and 20,000 N·m/rad, 4.7 to 6.3 Hz, 80 to 145 N·m/rad, 7.3 mm |

## Replacement wording

**Fix 1. REPORT, finding 4, value and source lines.**
> - Value: seven M6 on a 50 mm circle at friction 0.10 hold about 184 N·m by the standard's slip rule (eq. 5). Our older page has 138, because it takes the full 35 % scatter off every screw. The standard uses that stricter form (eq. 4) for other checks. Needed: 206.
> - Source: NASA-STD-5020B, eq. 4 and 5, 4.4.6, A.10. For a twisting load it asks for a test, a computer model or a check of each screw (eq. 86). That check also divides by a fitting factor. With 1.15, 184 becomes 160.

*The 160 is my sum: 184 ÷ 1.15. It assumes that all seven screws share the twist equally. The advice to add a pin gets stronger.*

**Fix 2. SOURCES, row NASA-STD-5020B, "What it supports".**
> Preload scatter; friction limits 0.10 and 0.20 (p. 35); the simple slip formula does not cover a twisting load, but a screw-by-screw check does (eq. 86, p. 74)

**Fix 3. SOURCES, row NASA-STD-5001B, "What it supports".**
> Factor 1.25 on yield when the flight part itself is tested ("protoflight"); 1.0 when a separate test part is used ("prototype")

**Fix 4. REPORT, finding 7, value line.**
> - Value: 5.5 mm hole, 40 × 2, knee 0 to 73 N·m: ±52 MPa. In the source's cautious column, for unknown built-in stress, the allowance ends at about 28,000 strides. Counting the walking load alone, it ends at about 1.8 million. In 60 × 3: ±15 MPa, over 10 million either way.

**Fix 5. SOURCES, row SafeFall, "What it supports".**
> Peak contact force per fall, averaged over trials: 3.1 kN, with a spread of 2.4 kN; smaller robot holding its default pose

**Fix 6. SOURCES, row 6061-T6 sheet, both cells.**
> Bearing yield 386 MPa at an edge distance of twice the pin; not a guaranteed value; about 337 scaled to the guaranteed yield | General data sheet hosted by a metal seller; its Aluminum Association data are marked not for design

**Fix 7. REPORT, finding 10, value and source lines** (the source could not be opened here).
> - Value: 2.1 to 3.4 % damping, measured on one industrial arm.
> - Source: Padua, IFIT 2022, Tables 3 and 4, read by the researcher and the reviewer; the final audit could not open it. Sums: bending, finding 10.

**Fix 8. SOURCES, row Tsukamoto 2024.** Keep the link and replace "Tables I and II" with:
> section VI, results text

## Optional wording

- **A. REPORT, finding 6:** "A stand-in robot measured 82 to 113 g, apparently bare, and 23 g with an airbag."
- **B. SOURCES, KUKA row:** "Joints alone explain 84 % of the bend, joints and links 95 %. The authors say links cannot be neglected."
- **C. REPORT, contradictions, creeping-clamp row:** "From a gear maker's table for steel, scaled to class 12.9 screws, with no allowance for scatter. By the NASA rule: 184 at friction 0.10."

## Other checks

- **Quotes:** one in the report, two words long. None over 15 words.
- **Confidential marks:** none seen in the documents read as text. Both NASA standards are marked for public release.
- **Private details and home paths:** none found in either file.
- **Links:** every project link leads to an existing file. Every outside link answered except Padua (row 8).

## What this audit does not cover

- Sources cited only in the strength, bending and materials pages.
- Whether the engineering advice is right. I checked what sources say and reworked the sums listed in row 40.
- Rows marked "Reader" against the original page.
