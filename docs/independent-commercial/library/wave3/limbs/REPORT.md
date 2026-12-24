# Limb strength and bending: report

**A plain 40 × 2 mm tube of 6061-T6 aluminium survives the arm's worst expected brake stop, 165 N·m, with a factor of 3.2 (hand sum). What joins the tube to the joint is the open risk, for strength and for bending.** End stops need a soft pad. Nothing here shows that a limb survives a fall.

2026-12-23. Reading and hand sums only; no limb is drawn, built or measured. Our loads are simulation or estimates. Details: [strength](strength.md), [bending](bending.md), [materials](materials.md), [review](REVIEW.md), [sources](SOURCES.md). This page overrides them.

**Words.** *Yield*: the stress where metal stays bent. *Factor*: yield ÷ load. *Structure*: hub, clamp and tube, all beyond the joint sensor. *N·m/rad*: stiffness. †: read through a page reader.

## What it changes in our design

A proposal:

| | Arm | Leg |
|---|---|---|
| Tube, 6061-T6 **with certificate** | 40 × 2 is strong enough; 60 × 2 if it fits | 60 × 3 |
| Brake load | 165 N·m | 230 N·m, rough |
| Joint must hold (× 1.25) | **210 N·m** | **290 N·m** |
| Joining | Clamp, no holes | Clamp; wide-spaced bolts only after a test |

1. **Why 60 × 2 for the arm:** stiffness. To reach 16,000 N·m/rad in all, its ends may be 20,000. With 40 × 2 they must be 56,600. Cost: about 0.09 kg.
2. **Test the structure to 118 N·m, not with 10 N.** A clamp can be stiff at 4 N·m and slip at 100.
3. **Give torque-carrying screw rings pins that hold alone.**
4. **Choose an end-stop pad that keeps the tube under 165 N·m.** Otherwise the clamp needs a harder test.
5. **Retune the drive for the real arm** (finding 5).

## Findings

**1. The tube survives brake stops.**
- Value: 165 N·m ÷ 2,161 mm³ = 76 MPa, against 241 guaranteed. The lookalike 6063-T5 yields at 110.
- Source: [Aluminum Association, Table 12.1](https://www.aluminum.org/sites/default/files/2022-12/Table_12.1.pdf); [true arm](../../followup/true-arm.md), finding 7.
- Type: industry limit, estimate. Confidence: high for a plain tube, low for the leg's 230. Dents and wall buckling are not calculated.
- Affects: PARTS, PACKAGE.

**2. The end stop can load the tube more than the brake.**
- Value, shoulder at 4.7 rad/s: a damped stop over 0.1 rad makes 230 N·m. A stiff tube carries about 160; the rest stops the motor. A springy tube can nearly double the moving part: 0.976 × 145 × 2 + 19.8 = 303 N·m, factor 1.7.
- Rubber over 0.05 rad: about 515 N·m before that rise, factor 1.0. **No margin.**
- A runaway at 26.4 rad/s holds ½ × 1.104 × 26.4² = 385 J. No tube here survives that in 0.1 rad.
- Source: [strength](strength.md), sum 2; [review](REVIEW.md), sum A; the doubling is ours.
- Type: estimate. Confidence: medium. It puts the stop at the hub; our bench has it 0.27 m out.
- Affects: mechanics, joint mechanics.

**3. The ends will probably set the bending. Nobody has measured ours.**
- Value: the smooth 40 mm tube is 22,300 N·m/rad. A brake stop from 2 rad/s then hides about 2 mm at the hand from both angle sensors.
- Example, not a forecast: two hips of one 100 kg humanoid measured 4,900 and 2,180. At 2,180 ours would hide 15 mm.
- Contrary evidence: for another leg machine, a linear spring is "vastly erroneous". Its fitted stiffness changed with pose.
- Source: [TALOS](https://arxiv.org/pdf/2210.15205), VI-B; [Atalante](https://cas.minesparis.psl.eu/~petit/papers/iros2020/main.pdf), flexibility model.
- Type: measured on others, estimate for us. Confidence: high for them, low for us.
- Affects: precision, VIRTUALJOINT, whose limb cannot bend.

**4. Friction alone is not enough for the screw ring.**
- Value: seven M6 on a 50 mm circle at friction 0.10 hold 138 to 184 N·m, depending on how preload scatter is counted. Needed: 206.
- Source: [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf), eq. 5, 4.4.6, A.10. Its simple slip formula excludes twisting loads.
- Type: standard, estimate. Confidence: high that a pin is needed, medium for the values.
- Affects: creeping-clamp, mechanics.

**5. Our position loop is probably too stiff for the bench arm.**
- Value: with the planned gear (640 to 1,170 N·m/rad) the arm shakes at 4.7 to 6.3 Hz. A rule of thumb then allows 80 to 145 N·m/rad. We use 400.
- Cost at 145: resting error grows from 2.7 to 7.3 mm.
- Source: [Handbook of Robotics, ch. 11](https://www.diag.uniroma1.it/~labrob/pub/papers/Springer_HB_Robotics_2Ed_Chap_11.pdf), after eq. 11.23.
- Type: textbook rule, estimate. Confidence: medium; it is not a stability limit.
- Affects: `joint/outside/data.py`.

**6. In falls, pads work. We found no measured load inside a limb.**
- Value: a bare 42 kg robot was badly damaged after one or two hard falls. Padded, it took over 30.
- A stand-in robot measured 82 to 113 g bare and 23 g with an airbag.
- By our sum, 3 kg of limb at 113 g is 3.3 kN, or 290 N·m at mid-tube.
- Source: [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857); [IEEE Spectrum](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls)†.
- Type: measured, press report, estimate. Confidence: medium; low for our robot.
- Affects: falling, ROBOTSTOP.

**7. A hole on the most stretched side of a leg tube uses up its fatigue allowance.**
- Value: 5.5 mm hole, 40 × 2, knee 0 to 73 N·m: ±52 MPa. The allowance ends at about 28,000 strides. In 60 × 3: ±15 MPa, over 10 million.
- **This is no crack forecast.** The source already cut its curve by 2 on stress or 20 on cycles.
- Source: [Yahr](https://digital.library.unt.edu/ark:/67531/metadc1385799/m2/1/high_res_d/10157028.pdf), Table 1.
- Type: fit to measured data, estimate. Confidence: high for the table, medium for our sum.
- Affects: leg design.

**8. In open robots, ends and mounts broke. No report describes a snapped mid-tube.**
- Value: printed studs, a printed pelvis, brackets, screws. We found no failure rate per hour.
- Source: [PANDORA](https://doi.org/10.1017/S0263574723000395), 6.1; [materials](materials.md), findings 1 to 5.
- Type: user reports. Confidence: medium.
- Affects: RECOMMENDATION.

**9. One common carbon tube is lighter, not stiffer.**
- Value: 64 GPa lengthways; aluminium has 68.9. It is not designed for twist.
- Source: [Easy Composites](https://easycomposites.co.uk/60mm-woven-finish-carbon-fibre-tube)†. Type: maker's specification. Confidence: high, this tube only.
- Affects: precision.

**10. After a brake stop the arm may shake for 2 to 4 s.**
- Value: 2 to 3 % damping, measured on one industrial arm.
- Source: [bending](bending.md), findings 5 and 10. Type: measured elsewhere, estimate. Confidence: low.
- Affects: rules that wait for stillness.

## Contradictions with our pages

| File, line | It says | We found |
|---|---|---|
| [creeping-clamp](../../followup/creeping-clamp.md) 7, 30 | Seven M6 hold 279 N·m | Clean bare steel only; otherwise 138 to 184 |
| [mechanics](../../guide/mechanics.md) 24, 27 | 138 N·m | Up to 184 by eq. 5. Same advice: add a pin |
| [joint mechanics](../../specs/joint-mechanics.md) 48 | Ring lasts 0.157 s | That is one swing (its line 174) |
| Same, 81, 166 | "Standing still" | No speed given |
| [precision](../../guide/precision.md) 31 | Bending 0.31 mm | Smooth tube only |
| [OPEN-PATH](../../../OPEN-PATH.md) 103 | Bending waits for a real limb | Other robots' limbs showed it matters |

## Still unknown

- Slip, denting and stiffness of a clamped thin tube.
- Fall loads, above all sideways at knee and elbow.
- Any published fatigue failure of a robot limb tube. Three searches found none.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | A. Clamp and tube | B. Tap test | C. Loop stiffness | D. End-stop pad |
|---|---|---|---|---|
| Question | Does it hold, how far does it bend? | How long does it shake? | Is 400 too stiff? | What is the peak? |
| Why | Strength, unseen bend | Stop rules | Finding 5 | Finding 2 |
| Method | Unpowered, guarded lever: 118, then 210 N·m, both ways and sideways | Supply off, brake closed, arm hanging, motion chip | Simulate 100, 200, 400 | Unpowered arm, remote release, force sensor |
| By hand | 2.1 mm at 118, tube alone | 4.7 to 6.3 Hz, 2 to 4 s | 400 rings | Twice the average |
| Changes our minds | Over 3.0 mm, slip, or a curved line | Gone in 0.5 s | Overshoot under 10 % | Over three times |
| Load, priority | hardware, 1 | hardware, 2 | heavy, 1 | hardware, 2 |

## What changed after review

**Fixed:** end-stop torque, shake frequency, clamp loads, stiffness test, one tube table. The screw ring now fails instead of passing by 1.1.

**Withdrawn (6):** a crack at 28,000 strides; 15 mm as likely; the humanoid hip "as soft as our gear"; PANDORA's 8.9 mm as a real part (it is computed); metal limbs surviving falls that broke printed ones; two arms both "softer than ordered".

**Objections limited or rejected:**
- *Bolts through a 2 mm wall have "no margin" in fatigue.* That sum puts the hole on the most stretched side. Bolts loaded as in the review's own sum lie along the bending axis, where the tube barely stretches. Bolt pressure is still uncalculated, so "test first" stays.
- *The tube sees 160 N·m.* Only a stiff one (finding 2).
- *Fall accelerations are unverified.* The press report opened. A [survey](https://elib.dlr.de/195344/4/J17__Subburaman__2023__RAS.pdf) repeats the same tests: 80 g cut to 22 g.
