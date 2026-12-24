# Limb strength: brake stop, end-stop hit, fall, fatigue

> **Overridden in part.** The [report](REPORT.md) and the [count of second opinions](SECOND.md) replace the design advice and headline figures here where they differ.

**A plain 40 mm aluminium tube survives our brake stops, by hand, with a factor of 2.3 to 3.2 before it stays bent. Its joints, holes and a fall are the real risks.**

- **Brake stop: yes.** Only if the tube is really 6061-T6, and the screw rings have pins.
- **End-stop hit: yes with a long soft pad at a known speed.** On bare metal the tube has its margin only below about 3 rad/s. A full runaway bends any tube we looked at.
- **Fall: not shown.** One group reports that an unpadded 42 kg humanoid broke after one or two hard falls. It names housings, circuit boards and actuators, not tubes.
- **Fatigue: a screw hole is the danger, not the tube.** A 5.5 mm hole in the most stretched side of a 40 mm leg tube uses up its design allowance after about 28,000 strides in the cautious case. That is not a crack forecast.

Written 2026-12-23 by reading and hand sums. **No limb is drawn, built or measured.** Tube, plate and pin sizes here are examples we chose. Loads are our simulation or hand estimates.

## Words

- **Yield:** the stress (force per area, in MPa) where metal stays bent. **Factor:** yield divided by our stress.
- **Z:** a section's bending strength in mm³. Stress = bending torque ÷ Z.
- **Fatigue:** cracks from many small loads. **Amplitude:** half the difference between the highest and lowest stress.
- **Kt:** how many times higher the stress is beside a hole.
- **Preload:** the pull in a tightened screw. **Dowel:** a tight steel pin that carries sideways load.
- **6061-T6, 6063-T5:** two common aluminium tube grades. They look alike.

## What it would change in our design

1. **Order tube by grade, with a certificate: 6061-T6.** 6063-T5 has less than half the yield strength (finding 2).
2. **Use a wider tube in the leg.** 60 mm with a 3 mm wall weighs 0.51 kg for 0.35 m. Our drawing already allows 0.9 kg for the shin and 1.4 kg for the thigh. For the arm, 40 × 2 mm is enough.
3. **No holes or welds on the most stretched side of a tube, near a joint.** Clamp around the tube. If a hole is needed, put it on the side that bends least.
4. **Give every torque-carrying screw ring two dowels,** sized to carry the load alone (finding 6).
5. **Never carry sideways load with one flat plate.** Use two plates spaced apart, or a closed housing (finding 7).
6. **Make joint housings wider than the tubes, and pad them,** so that they touch the floor first.
7. **Treat the speed limit as a structural part.** No tube here survives the runaway energies on our pages.

## The loads

| Case | Bending torque, N·m | Where it comes from |
|---|---:|---|
| Arm, 1 kg held straight out | 20.4 | [Brake sizes](../../followup/brake-sizes.md) |
| Knee in our simulated walk, peak | 73 | [Leg loads](../../legloads/walking.md) |
| Bench arm, frozen drive at 4.7 rad/s, strongest brake | 165 | [True arm](../../followup/true-arm.md), finding 7 |
| Hip roll, strongest size 90 brake | about 230 | Sum 1, rough |
| Shoulder on a damped end stop, 4.7 rad/s, 0.1 rad | about 230 | Sum 2 |
| Same on a rubber stop, 0.05 rad | about 630 | Sum 2 |
| Floor hits the middle of a 0.35 m tube with 3.1 / 5.5 kN | 271 / 483 | Sum 4, finding 4 |

## Tubes against loads

Factor on yield. **Aim for at least 1.25** (finding 1). Below 1.0 the tube stays bent.

| Tube | Z, mm³ | Yield torque, N·m | kg per metre | 165 | 230 | 271 | 483 | 630 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 40 × 2, 6063-T5 | 2,161 | 238 | 0.65 | 1.4 | **1.03** | **0.9** | **0.5** | **0.4** |
| 40 × 2, 6063-T6 | 2,161 | 372 | 0.65 | 2.3 | 1.6 | 1.4 | **0.8** | **0.6** |
| **40 × 2, 6061-T6** | 2,161 | 521 | 0.65 | 3.2 | 2.3 | 1.9 | **1.08** | **0.8** |
| 50 × 3, 6061-T6 | 4,912 | 1,184 | 1.20 | 7.2 | 5.1 | 4.4 | 2.5 | 1.9 |
| **60 × 3, 6061-T6** | 7,293 | 1,758 | 1.45 | 10.7 | 7.6 | 6.5 | 3.6 | 2.8 |

- These are plain tubes. Holes, clamps, dents and wall buckling are not included.
- **The tube is not the weak link.** On the bench joint the steel stub starts to yield at 147 N·m, and the gear's 5:1 stage broke at 240 ([joint mechanics](../../specs/joint-mechanics.md), [true arm](../../followup/true-arm.md)).

## Hand sums

**1. Brake stop.**
- Z of a 40 × 2 tube: π ÷ 32 × (40⁴ − 36⁴) ÷ 40 = 2,161 mm³.
- 165,000 N·mm ÷ 2,161 mm³ = 76 MPa. 241 ÷ 76 = **3.2**.
- Hip roll: a size 90 brake gives 7.9 × 15 = 119 N·m. If its spread is like size 80, the strongest gives 119 × 105 ÷ 82.5 = 151. Through gear friction that is 151 ÷ 0.881 = 171. We add about 60 for the swing, as in true arm: **230 N·m**.
- 230,000 ÷ 2,161 = 106 MPa. Factor 2.3.

**2. End stop, shoulder arm (0.98 kg·m² plus 0.128 for the rotor).**
- Motion at 4.7 rad/s: ½ × 1.104 × 4.7² = 12.2 J.
- Push of motor and weight: (50 + 19.8) × 0.1 rad = 7.0 J.
- Damped stop over 0.1 rad: 1.2 × 19.2 ÷ 0.1 = **230 N·m**. The 1.2 is from [mechanics](../../guide/mechanics.md), rule 3.
- Rubber over 0.05 rad: 15.7 ÷ 0.05 = 314 on average. A pad that stiffens evenly peaks at twice that: **630 N·m**.
- Runaway: our pages list 107 to 289 J. Over 0.1 rad that is 1.2 × 107 ÷ 0.1 = 1,280 N·m, up to 3,470. A 60 × 3 tube yields at 1,758.

**3. Bare metal stop.** Then only the bending tube takes up the energy.
- Energy at yield = torque² × length ÷ (6 E I) = 521² × 0.4 ÷ (6 × 68.9 × 10⁹ × 4.32 × 10⁻⁸) = 6.1 J.
- With the factor 1.25 it is 6.1 ÷ 1.56 = 3.9 J.
- Speed: √(2 × 3.9 ÷ 0.976) = **2.8 rad/s**. Yield itself comes at 3.5 rad/s.
- The tube is taken as even, with the load at its end. The rotor's energy goes into the gear and is left out. Trust it to about 30 %.

**4. Fall onto the middle of a tube.**
- Tube held at both ends: torque = force × length ÷ 4 = 3,100 × 0.35 ÷ 4 = 271 N·m.
- At 4 m/s, 3 kg of limb (our guess) carries ½ × 3 × 4² = 24 J.
- A 40 × 2 tube can spring back from 521² × 0.35 ÷ 17,866 = 5.3 J. A 60 × 3 tube manages 12 J. **Neither absorbs 24 J.**
- A pad must do it. For a 40 × 2 tube at factor 1.25, the force may be 417 × 4 ÷ 0.35 = 4.8 kN. An evenly stiffening pad then needs 24 ÷ 2,400 N = **10 mm of real squeeze**. The trunk's weight behind the limb would add to that.

**5. Fatigue at a hole.** Knee, 0 to 73 N·m once per stride, 5.5 mm hole through the most stretched side.

| | 40 × 2 | 60 × 3 |
|---|---:|---:|
| Highest plain stress, 73,000 ÷ Z | 33.8 MPa | 10.0 MPa |
| Amplitude | 16.9 | 5.0 |
| Kt from the formula in finding 5 | 3.08 | 3.03 |
| Amplitude beside the hole | **52** | **15** |
| Strides allowed, unknown built-in stress | **about 28,000** | over 10 million |
| Strides allowed, walking load alone | about 1.8 million | over 10 million |

- The first line of strides uses the source's "maximum mean stress" column, for parts with unknown stress left by clamping or drilling.
- The second corrects only for the walking load's own average: 1 − (52 ÷ 290)² = 0.97.
- No hole, 40 × 2: 16.9 MPa against 21.8 allowed at 10 million. That passes.
- Brake stops of 165 N·m: 38.2 × 3.08 = 118 MPa beside a hole, so about 3,000 stops.

**6. Screw ring and pins at 230 N·m.**
- One M6 at 15.3 N·m pulls about 12,750 N (rule of thumb used in mechanics).
- NASA's slip rule for n screws: preload × (1 − 0.35 ÷ √n) × 0.95.
- Seven screws on a 50 mm circle, friction 0.10: 7 × 12,750 × 0.868 × 0.95 × 0.10 × 0.025 m = **184 N·m**. At friction 0.20: 368.
- At friction 0.10, 230 N·m needs nine screws on 50 mm, or eight on 60 mm.
- Pins alone, with NASA's factors: 230 × 1.4 × 1.15 = 370 N·m. Two 6 mm pins on 50 mm: 7.4 kN each, 262 MPa in shear. In 8 mm of aluminium the side pressure is 154 MPa.

**7. Plates.**
- Two plates, 6 × 50 mm, bent in their own plane: Z = 5,000 mm³. 230 N·m gives 46 MPa.
- **One such plate bent sideways:** Z = 50 × 6² ÷ 6 = 300 mm³. It yields at 241 × 300 = **72 N·m**.
- Two plates 40 mm apart, bent sideways: 230 ÷ 0.04 = 5.75 kN in each, over 300 mm² = 19 MPa.

**8. Two M5 screws straight through a 40 × 2 tube, 30 mm apart.** 230 ÷ 0.03 = 7.7 kN per screw, 3.8 kN per wall. Side pressure 3,830 ÷ (5 × 2) = **383 MPa, against a typical limit of 386.** No margin.

## Findings

**1. Published factors for metal parts: 1.25 on yield, 1.4 on breaking, 1.15 more at joints, and 4 on life.**
- *Value:* 1.25 is for hardware proved without a separate sacrificed test part. With one, it is 1.0. Bonded composites need 2.0 where the shape changes.
- *Source:* [NASA-STD-5001B, change 3](https://standards.nasa.gov/sites/default/files/standards/NASA/B-w/CHANGE-3/3/2022-10-24-NASA-STD-5001B-w-Change-3-Approved.pdf), Tables 1 and 2, pp. 18 and 19; life factor section 4.4, p. 24. Joint factor: [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf), section 4.2.2.
- *Type:* standard for spacecraft. *Confidence:* high for the text, medium that it suits a robot. These factors assume well-known loads, and ours are not.
- *Affects:* `library/specs/joint-mechanics.md`, whose 1.25 on the stub is called a design decision. It now has a reference.

**2. The tube's grade changes its strength more than twofold.**
- *Value, lowest guaranteed yield, extruded tube:* 6061-T6 35 ksi (241 MPa), 6063-T6 25 ksi (172), 6063-T5 16 ksi (110). Another seller gives 240 MPa for drawn 6061-T6.
- *Source:* [Aluminum Association, Table 12.1](https://www.aluminum.org/sites/default/files/2022-12/Table_12.1.pdf); [Smiths data sheet](https://www.smithsadvanced.com/assets/pdf/6061-aluminium-tube.pdf), p. 1.
- *Type:* industry limits and maker's specification. *Confidence:* high.
- *Welding:* a calculator page lists 20 ksi (138 MPa) beside a weld in 6061-T6. [Amesweb](https://amesweb.info/Materials/Aluminum-6061-Tube-Pipe.aspx), read through a page reader. *Confidence:* medium.
- *Affects:* `PARTS.md` and the undrawn frame. No page names a grade for a limb.

**3. Brake stops do not threaten a plain 6061-T6 tube.**
- *Value:* factor 3.2 at 165 N·m and 2.3 at 230, for 40 × 2 mm.
- *Source:* sum 1. *Type:* estimate. *Confidence:* high for the tube, low for the 230.
- *Against us:* closed brakes do raise joint loads. They load the key, stub, gear and screws first.
- *Affects:* `topics/PACKAGE.md`, brake row. The planned stronger shoulder brake is no reason for a thicker arm tube.

**4. Bare humanoids break in falls. Pads change that. No source we read gives a measured load inside a limb.**
- *Whole robot:* EngineAI PM01, 42 kg. Unpadded, severe damage after one or two dynamic falls: cracked housings, damaged boards, jammed or broken actuators. Padded, more than 30 falls without visible damage.
- *Joint alone:* dropped from 1 m, unpadded joints failed after about 20 drops. Padded ones worked after more than 40.
- *Pad test:* 5 kg dropped 1 m gave 86.8 kN bare, 25.8 with 6 mm and 11.2 with 12 mm. That rig is rigid, so a limb should see less. Taken literally, 11.2 kN at mid-tube is 980 N·m: a 40 × 2 tube fails and a 60 × 3 has 1.8.
- *Source:* [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857), sections on impact, joint modules and whole-body falls. *Type:* measured, by the pad's developers. *Confidence:* medium. The number of bare robots is not given.
- *Simulated:* a falling Unitree G1 that holds its pose sees 3,132 ± 2,383 N on the floor, 3,064 ± 2,744 N in a joint and 402 ± 384 N·m. The sums use the mean (3.1 kN) and the mean plus one spread (5.5 kN). Some falls are worse than both.
- *Source:* [SafeFall](https://arxiv.org/pdf/2511.18509), Table IV. *Type:* simulation. *Confidence:* low for our heavier robot.
- *Affects:* `library/fall/falling.md`, `topics/ROBOTSTOP.md`.

**5. Aluminium has no safe stress for ever, and a hole triples the stress.**
- *Allowed amplitude for 6061-T6, unwelded:*

| Cycles | No average stress | Largest average stress |
|---:|---:|---:|
| 10,000 | 121 MPa | 63 MPa |
| 100,000 | 71 | 47.5 |
| 1 million | 55.5 | 26.7 |
| 10 million | 50.6 | 21.8 |

- The curve already has a safety margin: 2 on stress or 20 on cycles, whichever is stricter. Welds need half these values.
- *Source:* [Yahr, Oak Ridge National Laboratory](https://digital.library.unt.edu/ark:/67531/metadc1385799/m2/1/high_res_d/10157028.pdf), Table 1 and sections 2 to 4. *Type:* fit to measured data. *Confidence:* high.
- *Hole:* Kt is 3 for a small hole in a wide plate ([MIT notes](https://web.mit.edu/course/3/3.11/www/modules/airy.pdf)). For a tube in bending, [Rebora and Vernassa](https://www.mdpi.com/1996-1944/13/6/1331), equations 2 and 3 and Table 2, give 3.08 and 3.03 for our two tubes. We worked these out by hand.
- *Confidence:* medium. Their paper was read through a page reader, and we could not see whether "nominal" means the tube with or without its hole. If without the hole's metal, 52 MPa becomes about 63.
- *Not included:* rubbing between clamped parts, which also starts cracks.
- *Affects:* the undrawn leg.

**6. A screw ring should not rely on friction alone.**
- *Claim:* NASA lets friction carry sideways load in checks for slip and yield, but not for breaking strength. It advises dowels where friction cannot stop slip.
- *Value:* friction at most 0.20 for bare cleaned metal, 0.10 otherwise. Our seven M6 hold 184 N·m at 0.10.
- *Source:* NASA-STD-5020B, equation 5 (p. 23), section 4.4.6 (pp. 34 to 36). *Type:* standard, then estimate. *Confidence:* high for the rule, medium for the sum: the rule is written for load through the centre of the pattern, and ours is a twist.
- *Affects:* `library/followup/creeping-clamp.md`, `library/guide/mechanics.md`.

**7. Hinge joints are weakest sideways, and no brake limits that load.**
- *Value:* one 6 × 50 mm plate yields at 72 N·m sideways, against 603 N·m for the same plate in its own plane.
- *Why:* a knee's brake slips about the knee axis only. A side fall pushes across it.
- *Source:* sum 7. *Type:* estimate. *Confidence:* high for the plate, unknown for the load.
- *Support:* the PM01 paper finds damage mostly on the robot's sides, and names sideways slips.
- *Affects:* the undrawn joints; `library/fall/falling.md` finding 11, which treats turning about the axis only.

**8. Screws straight through a thin tube are a bad joint.**
- *Value:* 383 MPa of side pressure against a typical 386 (sum 8).
- *Source for 386:* [6061-T6 data sheet](https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf), bearing yield strength, edge distance twice the pin diameter. It is a typical value, not a guaranteed one.
- *User report:* a four-legged robot's screws wore wide holes in its carbon tubes. Clamps around the tube cured it ([build log](https://hackaday.io/project/192122-tops/log/223929-full-robot-build), read through a page reader).
- *Confidence:* medium. *Affects:* the undrawn frame.

**9. Small scratches start real fatigue cracks.**
- *Claim:* an aluminium leg brace worn by a person broke by fatigue. The crack began at a sharp notch, apparently from a file.
- *Source:* [MIT failure report, 1977](https://ocw.mit.edu/courses/3-a27-case-studies-in-forensic-metallurgy-fall-2007/d78a6470895913cec05d5174098782ca_12.pdf), pp. 1 and 2. *Type:* one examined part, no load given. *Confidence:* high for that part.
- *Affects:* build steps. Round and smooth every edge near a joint, and do not grip a tube in a bare vise.

**10. A walking robot reaches these stride counts quickly.**
- *Value:* 1.2 million steps in nine days on a treadmill, so about 600,000 strides per leg. At that rate the cautious allowance of 28,000 strides (finding 5) lasts about 10 hours.
- *Source:* [press report on Figure 03](https://interestingengineering.com/ai-robotics/figure-03-humanoid-robot-treadmill-test), read through a page reader. *Type:* vendor claim. *Confidence:* low. It does not say whether parts were replaced.
- *Affects:* `library/upkeep/service.md`.

**11. Another group sized a humanoid leg by one still load.**
- *Value:* 600 N upward at the foot, called a safety factor of 2.5. The weak spots were the back of the thigh and the knee attachment. The text warns that bigger impacts may break it.
- *Source:* [arXiv 2610.16604](https://arxiv.org/pdf/2610.16604), design section, Fig. 3. *Type:* computer calculation. *Confidence:* high for the text.
- *Affects:* nothing directly. The knee attachment is also our suspect.

## Contradictions with our pages

| File and line | It says | What we found |
|---|---|---|
| `library/guide/mechanics.md` 18 and 27 | 35 % less preload on every screw, so seven M6 hold 138 N·m at friction 0.10 | For slip, the cited standard divides the 35 % by √n (equation 5). The sum is **184 N·m**. That passes 165 by only 1.1 and misses 230, so the advice to add a pin stands |
| `library/followup/creeping-clamp.md` 7 and 30 | Seven M6 hold 279 N·m, factor 1.7 | True for clean steel by a gear maker's table. On coated or aluminium parts plan with 184 |
| `library/guide/mechanics.md` 3 and 41 | The end stop must take about 190 N·m | That is the bench arm. By the same method our robot's shoulder gives 230, and a short rubber stop about 630 |
| `library/fall/falling.md` 148 | Unpadded robots failed within three falls | The paper says both "first three trials" and one or two falls. The page leaves out the joint test: failure after about 20 drops |
| `library/guide/precision.md` 31 | 40 mm tube, 2 mm wall | Fine for the arm. For the leg it leaves too little for falls and holes |
| `topics/LANDCATCH.md` 316 | Leg forces "were not checked against any foot, knee or frame" | Still open. Our rough sum is below |

**Rough sum for LANDCATCH.** We assume 0.35 m thigh and shin, folded by 111 mm, so the knee sits 0.19 m off the force line. Then 1,630 N gives 308 N·m. That model carries 8 kg on the leg. Half of our 43.5 kg robot is 2.7 times as much, or about 840 N·m. A 40 × 2 tube would fail, and a 60 × 3 has 2.1. Confidence: low.

## What remains unknown

- The real loads in a fall, above all sideways at knee and elbow. Two web searches for measured limb loads in humanoid falls found only simulation and the pad paper.
- Any published case of a robot limb tube failing by fatigue. Three web searches found none. That does not show it never happens.
- How a thin tube dents under a clamp or a stop. Not calculated.
- The size 90 brake's strongest torque. We scaled it from size 80.
- The dowel's strength grade, and bearings under sideways load.
- Carbon and printed limbs. See the materials page beside this one.
- What a robot safety standard asks of link strength. The ISO 10218-1 preview refused us.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | 1. Loads across the joint | 2. Tube and joint, still load | 3. End-stop pad | 4. Fatigue of one clamped joint |
|---|---|---|---|---|
| Question | How large are the forces and side torques in walking, stops and falls? | Does a clamped joint hold 1.25 × 230 N·m both ways? | What does the pad really peak at? | Does a clamp without holes outlast one with holes? |
| Why it matters | We know only the torque about the axis | Joints fail before tubes | 230 or 630 N·m depends on it | Decides how the leg is joined |
| Method | Log all six joint loads in our existing robot model | Unpowered bench, slow lever and force gauge, behind a guard. In plane, then sideways | Unpowered weighted arm, remote release, force sensor in the stop | Motor-driven bending rig behind a guard, no robot, 0 to 73 N·m |
| Expected by hand | Knee about its axis 73 N·m walking; sideways unknown | No lasting bend at 290 N·m in 6061-T6 | About twice the average force | Hole, 40 × 2: allowance ends at 28,000 cycles; a crack probably comes far later. Clamp: none at 1 million |
| Would change our minds | Sideways torque above 200 N·m in ordinary walking | Any slip mark or lasting bend below 290 | Peak above three times the average | A crack in the clamped tube first |
| Load | heavy | hardware | hardware | hardware |
| Priority | 1 | 2 | 2 | 3 |

## Sources

**Opened and read as text:**
- NASA-STD-5001B change 3: Tables 1 and 2, sections 4.4 and 4.5.
- NASA-STD-5020B: sections 4.2, 4.3 and 4.4.6, appendices A.2 and A.10.
- Yahr, 6061-T6 fatigue curves: whole text and Table 1.
- Aluminum Association Table 12.1: rows for 6061, 6063 and 7075. Smiths 6061 tube sheet: page 1.
- 6061-T6 data sheet at Aerospace Metals: mechanical properties.
- MIT leg brace report: text. MIT stress notes: the sentence on the hole.
- arXiv 2601.02857: impact, joint and fall sections. arXiv 2511.18509: Table IV and its text. arXiv 2610.16604: leg design section.

**Read only through a page reader:** Rebora and Vernassa (the coefficients agreed in two separate readings), Amesweb, the TOPS build log, the Figure 03 article.

**Opened, not used for a claim:** a carbon-aluminium joint for an exoskeleton hip (Pappas and Botsis, 2019); a screw strength table; Project Valor, phase 2.

**Could not open:** MIL-HDBK-5J (not found), Bossard screw tables, the Idaho 6061 sheet, the NIST aluminium file, the Eurocode 9 workshop slides, the ISO 10218-1 preview. ASME BTH-1 factors appeared only in search summaries, so they are unverified and not used.

**Project pages read:** joint-mechanics, true-arm and its count, brake-sizes, creeping-clamp (parts), mechanics, precision, falling, the fall, landing and leg-load counts, walking (parts), LANDCATCH (parts), PACKAGE and ROBOTPACK (parts), `studies/robotpack/pack.py` for masses and lengths.
