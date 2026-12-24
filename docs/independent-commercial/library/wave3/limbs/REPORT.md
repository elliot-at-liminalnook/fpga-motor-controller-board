# Limb strength and bending: report

**Buy no limb tube now: the first bench joint uses a solid bar. For a later robot, a plain 40 × 2 mm tube of certified 6061-T6 aluminium survives the arm's worst expected brake stop, 165 N·m, with a factor of 3.2 (hand sum).** The joining is the open risk. Nothing here shows that a limb survives a fall.

2026-12-23. Reading and hand sums only; nothing is built or measured. Loads are simulation or estimates. Details: [strength](strength.md), [bending](bending.md), [materials](materials.md), [review](REVIEW.md), [sources](SOURCES.md). This page overrides them and follows the [count](SECOND.md).

**Words.** *Yield*: the stress where metal stays bent. *Factor*: yield ÷ load. *Structure*: hub, clamp and tube, all beyond the joint sensor. *Stub*: the short steel output shaft. *N·m/rad*: stiffness. †: read through a page reader.

## What it changes in our design

Proposals that stand:

1. **Any limb tube: 6061-T6 with a certificate.** For the arm, 40 × 2 mm is strong enough, dents aside.
2. **Test hub, clamp and limb at real load, on a separate fixture, never through the joint.** The stub yields at 147 N·m. Bench: 118, then 148 N·m.
3. **Prove 210 N·m (165 × 1.25) before an arm moves at 4.7 rad/s.** The leg's 290 is provisional.
4. **Pins that hold alone, in rings we make.** Do not drill a bought sensor.
5. **Robot only: size the end-stop pad to keep the tube under 165 N·m,** for a stated speed.
6. **Simulate 100, 200 and 400 N·m/rad with damping matched to the arm.** Keep 400 until then.
7. **Give "standing still" a number and a time limit** (finding 10).

**Fallen:** the 60 × 2 arm tube; the 60 × 3 leg tube; loop stiffness of 80 to 145 now; fall pads now; "clamp without holes" as a rule. [Reasons](SECOND.md).

## Findings

**1. The tube survives brake stops.**
- Value: 165 N·m ÷ 2,161 mm³ = 76 MPa, against 241 guaranteed. The lookalike 6063-T5 yields at 110.
- Source: [Aluminum Association, Table 12.1](https://www.aluminum.org/sites/default/files/2022-12/Table_12.1.pdf); [true arm](../../followup/true-arm.md), finding 7.
- Type: industry limit, estimate. Confidence: high for a plain tube.
- Affects: PARTS, PACKAGE.

**2. The end stop can load the tube more than the brake.**
- Value, shoulder at 4.7 rad/s: a damped stop over 0.1 rad makes 230 N·m. A stiff tube carries about 160. A springy tube can take 0.976 × 145 × 2 + 19.8 = 303 N·m, factor 1.7.
- Rubber over 0.05 rad: about 515 N·m in a stiff tube, factor 1.0. With the springy rise, about 860: **the tube bends.**
- Pad travel that keeps the tube under 165: 0.10 to 0.26 rad, depending on pad and tube.
- A runaway at 26.4 rad/s holds ½ × 1.104 × 26.4² = 385 J. No tube here survives that in 0.1 rad.
- Source: [review](REVIEW.md), sum A; [second opinion 2](SECOND-2.md), sum 5.
- Type: estimate. Confidence: medium. Our bench has its stop 0.27 m out, not at the hub.
- Affects: mechanics, joint mechanics.

**3. The ends may set the bending. Nobody has measured ours.**
- Value: the smooth 40 mm tube is 22,300 N·m/rad. A stop from 2 rad/s hides about 2 mm at the hand from both angle sensors.
- Example, not a forecast: two hips of one 100 kg humanoid measured 4,900 and 2,180. At 2,180 ours would hide 15 mm.
- Source: [TALOS](https://arxiv.org/pdf/2210.15205), VI-B.
- Type: measured elsewhere, estimate. Confidence: low for us.
- Affects: precision, VIRTUALJOINT, whose limb cannot bend.

**4. At untested friction, the screw ring needs pins.**
- Value: seven M6 on a 50 mm circle at friction 0.10 hold about 184 N·m by the standard's slip rule (eq. 5). Our older page has 138: it takes the full 35 % scatter off every screw, a form (eq. 4) the standard keeps for other checks. Needed: 206 at 4.7 rad/s, 148 on the bench.
- Bare metal cleaned by a qualified process may use 0.20, which doubles these values.
- Source: [NASA-STD-5020B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf), eq. 4 and 5, 4.4.6, A.10. A twisting load needs a test, a computer model or a screw-by-screw check (eq. 86). With its fitting factor of 1.15, 184 becomes 160.
- Type: standard, estimate. Confidence: high for the rule, medium for the values.
- Affects: creeping-clamp, mechanics.

**5. Our position loop may be too stiff for the bench arm.**
- Value: with the planned gear (640 to 1,170 N·m/rad) the arm shakes at 4.7 to 6.3 Hz. A rule of thumb then allows 80 to 145 N·m/rad. We use 400.
- **Not a stability limit.** At 145 a healthy joint would fail our start test, and resting error grows from 2.7 to 7.3 mm.
- Source: [Handbook of Robotics, ch. 11](https://www.diag.uniroma1.it/~labrob/pub/papers/Springer_HB_Robotics_2Ed_Chap_11.pdf), after eq. 11.23; [second opinion 3](SECOND-3.md), sum E.
- Type: textbook rule. Confidence: medium.
- Affects: virtual joint two, `joint/outside/data.py`.

**6. In falls, pads work. We found no measured load inside a limb.**
- Value: a bare 42 kg robot was badly damaged after one or two dynamic falls. Padded, it took over 30.
- A stand-in robot measured 82 to 113 g, apparently bare, and 23 g with an airbag.
- Source: [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857); [IEEE Spectrum](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls)†.
- Type: measured, press report. Confidence: medium; low for our robot.
- Affects: falling, ROBOTSTOP. No change now: nothing built can fall.

**7. A hole on the most stretched side of a leg tube uses up its fatigue allowance.**
- Value: 5.5 mm hole, 40 × 2, knee 0 to 73 N·m: ±52 MPa. In the source's cautious column (unknown built-in stress) the allowance ends at about 28,000 strides. For the walking load alone: about 1.8 million. In 60 × 3: ±15 MPa, over 10 million either way.
- Without a hole, 40 × 2 passes 10 million.
- **This is no crack forecast.** The source already cut its curve by 2 on stress or 20 on cycles.
- Source: [Yahr](https://digital.library.unt.edu/ark:/67531/metadc1385799/m2/1/high_res_d/10157028.pdf), Table 1.
- Type: fit to measured data, estimate. Confidence: medium.
- Affects: leg design.

**8. In open robots, ends and mounts broke. No report describes a snapped mid-tube.**
- Value: printed studs, a printed pelvis, brackets, screws. One snapped leg could not be placed.
- Source: [PANDORA](https://doi.org/10.1017/S0263574723000395)†, 6.1; [materials](materials.md), findings 1 to 5.
- Type: user reports. Confidence: medium.
- Affects: RECOMMENDATION. Spend design effort on the ends.

**9. One common carbon tube is lighter, not stiffer.**
- Value: 64 GPa lengthways; aluminium has 68.9. It is not designed for twist.
- Source: [Easy Composites](https://easycomposites.co.uk/60mm-woven-finish-carbon-fibre-tube)†. Type: maker's specification. Confidence: high, this tube only.
- Affects: precision.

**10. After a brake stop the arm may shake for 1 to 5 s.**
- Value: 2.1 to 3.4 % damping, measured on one industrial arm.
- After 0.5 s a good stop could read 79 to 87 mrad. The limit is 65.
- First guess for "still": swing under 10 mrad over a 0.5 s window; give up after 5 s.
- Source: [Padua, IFIT 2022](https://www.research.unipd.it/retrieve/fbd4ac3c-be56-463c-8844-4ef6f786642e/IFIT%202022%20-%20A%20Modal%20Approach%20for%20the%20Identification%20of%20Joint%20and%20Link%20Compliance%20of%20an%20Industrial%20Manipulator.pdf), Table 3; [bending](bending.md), finding 10; [count](SECOND.md).
- Type: measured elsewhere, estimate. Confidence: low.
- Affects: joint mechanics, lines 81 and 166.

## Contradictions with our pages

| File, line | It says | We found |
|---|---|---|
| [creeping-clamp](../../followup/creeping-clamp.md) 7, 30 | Seven M6 hold 279 N·m | Clean bare steel only; else 184 |
| [mechanics](../../guide/mechanics.md) 24, 27 | 138 N·m | 138 to 184. Still add a pin |
| [joint mechanics](../../specs/joint-mechanics.md) 48 | Ring lasts 0.157 s | That is one swing (its line 174) |
| Same, 81, 166 | "Standing still" | No speed given |
| [precision](../../guide/precision.md) 31 | Bending 0.31 mm | Smooth tube only |

## Still unknown

- Slip, denting and stiffness of a clamped tube.
- Leg and fall loads, above all sideways.
- Any fatigue failure of a robot limb tube: three searches found none.

## Experiment cards

*Proposals only. Hardware steps need the owner's decision first.*

| | A. Clamp and limb | B. Tap test | C. Loop stiffness | D. End-stop pad |
|---|---|---|---|---|
| Question | Does it hold, how far does it bend? | How long does it shake? | Is 400 too stiff? | What is the peak? |
| Why | Strength, unseen bend | Stop rules | Finding 5 | Finding 2 |
| Method | Own fixture, unpowered, guarded lever: 118, 148 N·m, both ways, sideways, twist | Supply off, brake closed, arm hanging, motion chip | Simulate 100, 200, 400, matched damping, board limits active | Unpowered arm, remote release, force sensor |
| By hand | 2.1 mm at 118, 40 × 2 tube alone | 4.7 to 6.3 Hz, 1 to 5 s | 400 overshoots 15 to 32 % | Twice the average |
| Changes our minds | Slip or a curved line. (bend limit undecided) | Gone in 0.5 s | Overshoot under 10 % | Over three times |
| Load, priority | hardware, 1 | hardware, 2 | heavy, 1 | hardware, 2 |

## Corrected after the citation audit

Each fix was checked at the source on 2026-12-23, as text except IEEE Spectrum (page reader). Audit: [limbs](../../audit/wave3/limbs.md).

- **Finding 4:** eq. 5 is the slip rule and eq. 4 is not. The standard does offer a check for a twisting load (eq. 86).
- **Finding 7:** 28,000 strides is the cautious column; 1.8 million added.
- **Finding 6:** the article does not say that the 82 to 113 g falls were bare.
- **Sources:** wording fixed for NASA-STD-5001B, SafeFall, the 6061-T6 sheet, Tsukamoto and KUKA.
- **One audit fix rejected:** it called the Padua paper unopened. It opened this time, and Table 3 gives 3.4, 2.1 and 3.4 %.
- **After the second opinions:** five changes marked as fallen; tests moved off the joint; bench load 148 N·m; shaking 1 to 5 s; the 290 N·m fall sum removed, because no source puts the sensor's reading in a limb.
- **Atalante removed from finding 3 and the OPEN-PATH row dropped:** the paper places that machine's bending in its joints, not its structure.
- **Withdrawn earlier:** a crack at 28,000 strides; 15 mm as likely; the humanoid hip "as soft as our gear"; PANDORA's 8.9 mm as a real part; metal limbs surviving falls that broke printed ones; two arms both "softer than ordered".
- **Detailed pages:** a notice on top of each; Atalante, the fatigue headline and the Tsukamoto location corrected there.
- **Confidential sources:** none named in this folder, and no such mark in the nine PDFs reopened. The other sources were not reopened.
