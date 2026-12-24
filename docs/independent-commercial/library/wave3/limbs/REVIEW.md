# Review of the limb pages: strength, bending, materials

**The sources and nearly all the arithmetic hold. The design advice does not yet: the three pages give conflicting orders for the same limb.** Settle these six points before anyone draws a limb.

1. **Bolts through the tube.** Materials says to bolt "through both walls". Strength calls that a bad joint and forbids holes near a joint. Both are half right: it depends on tube width and screw spacing (sum B).
2. **Which tube.** Strength wants 40 × 2 mm for the arm and 60 × 3 for the leg. Materials wants 50 to 60 mm for all, and calculates 60 × 2. Bending uses 40 × 2.
3. **Which load.** Materials tests its clamp at 118 N·m. Strength expects peaks of 165 to 230 and tests at about 290. A clamp could pass one page and fail the other.
4. **End-stop torque is not tube torque.** Strength puts the whole stop torque into the tube. Part of it stops the motor. The tube sees about 160 N·m, not 230, and about 510, not 630 (sum A).
5. **"28,000 strides" is a design limit, not a predicted crack.** The source has already divided life by 20 or stress by 2.
6. **Bending's pass test is too gentle.** It hangs 10 N, which is 4 N·m. The stop it must predict reaches about 100. One of its own sources says the bend of such a machine is far from a straight-line spring.

Written 2026-12-23. Reading and hand sums only. All project numbers are simulation or estimates; nothing was built or measured.

## Words

- **Upheld:** the source says it, or the sum works out. **Corrected:** right direction, wrong number, scope or wording. **Refuted:** the evidence says otherwise.
- **Bearing stress:** the pressure of a screw's side against the wall of its hole.
- **Preload:** the pull in a tightened screw.
- † means read through a page reader, not as original text.

## Claims checked: strength.md

| Claim | Verdict | Evidence |
|---|---|---|
| Tube table, sums 1 to 8 | **Upheld** as arithmetic | Reworked by hand: Z = 2,161, 4,912 and 7,293 mm³; pins 262 MPa; plate 72 N·m. All agree to rounding |
| 1. Factors 1.25 and 1.4 | **Upheld** | NASA-STD-5001B change 3, Table 1, p. 18: yield 1.25 (protoflight), 1.0 (prototype), ultimate 1.4. Bonded 2.0 at shape changes is in Table 2. A footnote allows 1.4 to 1.5 where safety is not at stake. The 1.15 joint factor and the life factor of 4 were not checked |
| 2. Yield by grade | **Upheld** | Aluminum Association Table 12.1: 6061-T6 35 ksi, 6063-T6 25, 6063-T5 16 (walls to 0.5 inch) |
| 3. Brake stop, factor 3.2 | **Upheld** for a plain tube | 165 comes from [true arm](../../followup/true-arm.md) and is a hand estimate |
| End stop: 230 and 630 N·m in the tube | **Corrected** to about 160 and 510 | Sum A. The 40 × 2 tube then has 3.2 on a damped stop. On rubber it has 1.02, not 0.8: still no margin |
| "No tube here survives the runaway energies" | **Corrected** | The page's own low case is 1,280 N·m, and its 60 × 3 tube yields at 1,758: factor 1.37. But 107 J belongs to the light model arm. The shoulder arm at the same 26.4 rad/s holds ½ × 1.104 × 26.4² = 385 J, more than the page's upper 289. **For the real arm the warning stands, and is stronger** |
| Sum 4: 10 mm of pad squeeze is enough | **Corrected: too hopeful** | It assumes the peak is twice the average. In the pad paper 5 kg from 1 m is 49 J. In 12 mm the average is at least 4.1 kN, and the peak was 11.2: up to 2.7 times. With 2.7, 24 J at 4.8 kN needs about 14 mm of squeeze, so a thicker pad |
| 4. PM01 falls and pads | **Upheld** | arXiv 2601.02857: one or two dynamic falls; joints fail after "around twenty" drops from 1 m; 86.8, 25.8 and 11.2 kN |
| 4. SafeFall numbers | **Upheld** | arXiv 2511.18509, Table IV, "Default Pose". Simulation of a Unitree G1. It is the largest contact anywhere on the body, not a hit at mid-shin |
| 5. Fatigue table | **Upheld** | Yahr, Table 1: 120.66 / 63.02 at 10,000 and 50.55 / 21.79 at 10 million. Between the rows for 20,000 and 50,000 I also get 28,000 |
| 5. "Could crack after about 28,000 strides"; card 4 "cracks after 28,000 at the earliest" | **Corrected** | Section 3 of the same paper: the curve was cut by two on stress or twenty on cycles. So 28,000 is where the *allowance* ends. A typical part should last far longer. Finding 5 says this; the headline, card 4 and finding 10's "10 hours" do not |
| 5. Hole factor 3.08 | **Upheld** as arithmetic | From the paper's Table 2† I get 3.076 |
| 5. "52 MPa may become 63" | **Could not check** | The text does not say which cross-section is meant†. The formula rises with hole size, which suggests the tube without its hole. Then 52 is the right one |
| 6. NASA's slip rule | **Upheld** | NASA-STD-5020B, eq. 5, p. 23, and appendix A.2.1. The 35 % is divided by √n for slip. The contradiction with [mechanics](../../guide/mechanics.md) is real |
| 6. "184 N·m passes 165 by only 1.1" | **Corrected: it fails** | The page's own factor of 1.25 asks for 206 N·m. The rule also has a wrench factor c_min, left out here. At ± 5 % it leaves 175. Appendix A.10 says the simple formula does not cover a twisting load |
| 7. Plates weak sideways | **Upheld** as a sum | The load is unknown, as the page says |
| 8. Screws through a thin tube | **Corrected** | 386 MPa is on the sheet, but as a typical value beside a typical yield of 276. Scaled to the guaranteed 241 it is about 337, so 383 **fails**. But the result belongs to M5 screws 30 mm apart in a 40 × 2 tube. Sum B shows a wide pattern passes |
| 9. Leg brace | **Upheld** | MIT report, conclusions 1 to 4. The notch is "apparently" a file groove |
| 10. 1.2 million steps in nine days | **Upheld** as a press claim | †The article itself says it is unclear whether one robot did it all |
| 11. 600 N, factor 2.5 | **Upheld** | arXiv 2610.16604, text beside Fig. 3 |

## Claims checked: bending.md

| Claim | Verdict | Evidence |
|---|---|---|
| Main table and sums 1 to 6 | **Upheld** as arithmetic | All five rows reworked |
| Shake at "6 to 7.5 Hz" | **Corrected** for our bench | The table uses a gear of 1,614 N·m/rad, borrowed from a cable drive. Our own [bench specification](../../specs/joint-mechanics.md), row 12, plans for 640 to 1,170. With 1,120 and the smooth tube: √(1,066 ÷ 0.702) ÷ 2π = 6.2 Hz. With 640: 4.7 Hz |
| Finding 9: about 200 N·m/rad obeys the rule | **Corrected** | True only for the 1,614 gear. At 6.2 Hz the same sum gives about 140 |
| Finding 9: the one-third rule | **Upheld** | Handbook of Robotics, text after eq. 11.23: "as a rule of thumb". It is not a stability limit, as the page says |
| Finding 9: Blue reaches 7.5 Hz at a similar shake frequency | **Could not check** | 7.5 Hz is called "nominal". The 4.6 Hz uses the heaviest of three loads. The text does not say they belong together |
| 1. TALOS 4,900 and 2,180 N·m/rad | **Upheld** | arXiv 2210.15205, section VI-B; the narrow link is in II-C |
| 1. "About as soft as our gear" | **Corrected** | They are 3.0 and 1.35 times *stiffer* than the 1,614 used on that page. Only the weaker hip is close. It is a compact hip bracket on a robot of about 100 kg, not a limb tube. **So "15 mm" is an illustration, not a forecast, and should leave the headline** |
| 2. Atalante, 4 cm and 1 cm | **Upheld** | Vigne 2020, introduction and results |
| 2. "We saw no stiffness value" | **Corrected: the reason matters** | The IROS 2020 paper calls a linear spring "vastly erroneous" for this machine. The fitted stiffness changed with posture and between prototypes. The page left this out |
| 3. PANDORA feet, 2 and 5 cm | **Upheld** | arXiv 2407.18558, sections IV-A and V-A |
| 5. Mitsubishi joints | **Upheld** | Tables 3 and 4: 20,789, 24,307, 21,243 N·m/rad; damping 3.4, 2.1, 3.4 %. The 135,500 and the KUKA figures were not checked |
| 6. ARMADA is a computer model | **Upheld** | †Section III-C says finite elements. The contradiction with precision-position is real |
| 7. "Both came out softer than ordered" | **Corrected** | True for Solo as quoted. For Blue the paper lists two stiffnesses; I found no ordered value to compare them with |
| 8. UR5e | **Upheld** | ICINCO 2019, Tables 1 and 2. The 0.34 damping comes from motors holding the arm |
| 10. Shake lasts 2 to 4 s | **Upheld** as a sum, weak as a forecast | 0.95 N·m·s/rad comes from `gear_of()`, whose own note calls it "Our estimate". It should not be a bold headline before card 2 is done |
| Design change 1: 16,000 N·m/rad, tested with 10 N | **Corrected** | The number is fine as a goal. The test loads the joint with 4 N·m, about 4 % of the peak. A clamp can be stiff at 4 N·m and slip or open at 100 |
| Contradictions on "0.157 s" and "standing still" | **Upheld** | Joint mechanics, rows 11 and 34, and its ringing sum: 0.157 s is one swing |

## Claims checked: materials.md

| Claim | Verdict | Evidence |
|---|---|---|
| Bar table | **Upheld** | All five rows reworked |
| 8. Carbon tube: 64 GPa, 408.5 g/m, not for twist | **Upheld** | †Maker's page. "Lighter, not stiffer" is true for this 0/90 tube only |
| 6. Printed beams sag 0.7, 1.7, 3.8 mm | **Upheld** | Tsukamoto 2024: 42.08 kg at 292 mm, 1,600 h, 25 °C. The aluminium reading came out slightly impossible, which the authors blame on calibration. So small differences mean little |
| 5. Aluminium plates bend and stay bent | **Upheld** | arXiv 2110.08377. One team's experience, no numbers |
| 7. Inserts at 428, 1,080 and 957 N | **Upheld, with a gap** | †M4 is named only for the *torque* tests. So the title's "plain M4 insert" is not shown for the pull tests |
| 7. Load of 118 N·m | **Corrected** | 118 is the bench stub's allowed limit. Limb peaks are 165 to 230. At 165 a screw sees 1,650 N, and all three inserts fail |
| 9. Glue: "the worst sample held nothing" | **Corrected** | †The test page says the third plain sample was pulled apart by hand and blames handling and preparation. It is not a fair strength value. The advice to add a pin still stands |
| 9. Glued frames: first cracks at 9, 7.1, 7.8 kN | **Upheld** | AUT thesis, test chapters; design load 14.33 kN |
| 1. Knee stud sheared | **Upheld** | †mjbots log: printed stud, "occasionally", now 6061 |
| 4. Metal limbs came through falls that broke printed parts | **Corrected: too strong** | MEVIUS† is upheld. The mjbots post† does not name the material that broke, as the page admits lower down. Two different robots are not a comparison |
| 10. MEVIUS2 metal parts, $6,150 | **Upheld** | †Supplement |
| PANDORA thigh, 8.9 mm, as "a real, soft part" | **Corrected** | †It is a computer result for a stand-in plastic (ABS). It is not a measured part |
| "Bolted through both walls, or clamped and pinned" | **Corrected** | Needs the limits in sum B |

## Sums

**A. What an end stop puts into the tube.** Assumes the stop acts at the hub and the gear is stiff.
- The stop also slows the rotor and resists the motor. Those loads pass through the gear, not the tube.
- Slowing rate, damped: (230 − 50 − 19.8) ÷ 1.104 = 145 rad/s².
- Tube: 0.976 × 145 + 19.8 = **161 N·m**. Rubber: (630 − 69.8) ÷ 1.104 = 507, so 0.976 × 507 + 19.8 = **515 N·m**.
- Our bench specification puts the stop on the arm, 0.27 m out. Then the worst bend is at the stop, and this sum does not apply.

**B. When a bolt through the tube is acceptable.** Take 230 N·m, a 60 × 2 tube, two M6 bolts 60 mm apart.
- 230 ÷ 0.06 = 3.83 kN per bolt, 1.92 kN per wall. Bearing: 1,920 ÷ (6 × 2) = **160 MPa** against about 337. Factor 2.1.
- Fatigue at the hole, knee 0 to 73 N·m: Z = 5,114 mm³, so 14.3 MPa, amplitude 7.1, times about 3.05 = **22 MPa**. The cautious allowance at 10 million cycles is 21.8. **No margin.**
- With a 3 mm wall it is 15 MPa, which passes.
- **Proposed common rule:** arm 60 × 2 or 40 × 2 clamped without holes; leg 60 × 3, where wide-spaced bolts are allowed. This is a proposal, not a tested design. Clamp dents and wall buckling are still uncalculated on every page.

## Contrary evidence the pages missed

- **A linear spring may be the wrong picture** (Atalante, [IROS 2020](https://cas.minesparis.psl.eu/~petit/papers/iros2020/main.pdf)). It weakens bending's table and card 1. Fix: hang loads in steps up to at least 60 N·m, both directions, and plot them.
- **Strengthening the broken part often moves the break** ([DyRET lessons](https://arxiv.org/pdf/1905.05626)). None of the three pages cites it. It supports testing the whole chain, not the tube alone.
- **Fall tests of a human-size robot** report 82 to 113 g, and about 60 g with padding. I saw this only in a search summary of work on HRP-2Kai, and the paper would not open as text. **Unverified,** but it is the likeliest source of measured fall loads, which strength says it could not find.
- Three searches for a robot limb tube that snapped found none. That agrees with materials. It does not show that it never happens.

## Fix first

1. One shared table for all three pages: load case, tube, joint type, factor.
2. Use 165 (bench) and 230 (robot) N·m times 1.25 in every clamp test: about 210 and 290.
3. Reword "28,000 strides" as "the design allowance ends at 28,000".
4. Take "15 mm" and "2 to 4 seconds" out of bending's opening lines until cards 1 and 2 are done, or label them as examples there.
5. Correct the end-stop rows with sum A.

## Not checked

- KUKA, Solo, Forte, Poppy type, LOLA, TOPS clamps beyond one reading†, Stoch, NimbRo, ToddlerBot, Berkeley, AGILOped, Duke and the chain-driven quadruped.
- The robot table's torques and masses in materials, and all prices except the carbon tube.
- The weld strength page, the drone clamp, the hexapod, and the Kanazawa stiffness table.
- The LANDCATCH leg sum was reworked (308 and about 840 N·m agree), but its 8 kg and 43.5 kg inputs were not traced.
- Whether moteus has a filter for one shake frequency: a search of our copy's firmware for "notch" and "resonan" also found nothing. The newest upstream version was not looked at.
