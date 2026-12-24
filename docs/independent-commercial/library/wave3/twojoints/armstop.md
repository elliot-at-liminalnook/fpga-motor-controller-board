# Two arm joints stopping together: when is the single-joint result wrong?

> **Status after the reviews: partly overtaken.** [SECOND](SECOND.md) and [REPORT](REPORT.md) hold where they differ. In a forward reach the elbow end stop applies, so 0.40 and 0.53 m do not. Fallen: "bending the elbow is the best cure", planned stops at 16 to 25 rad/s², "its brakes happened to match" (finding 9) and the 10.5 J shortfall of the patent (finding 10). The elbow's speed rule is 2.0 rad/s, not 1.5.

**It is wrong when the arm is nearly straight and moves fast, or when one joint brakes hard and its neighbour has only its drive to hold on with.** At job speed, about 1.1 m/s at the hand, adding two single-joint sums came within 4% in our one hand sum.

- **Both joints lower a straight arm at top speed and both drives die:** the hand goes about **0.53 m** by hand. Adding two single-joint sums gives 0.39 m. The published virtual joint says 0.098 m, for one joint with a lighter load on a shorter lever.
- **The shoulder brake alone stops a straight arm:** the elbow must suddenly carry about **27 N·m**. Its drive gives about 17. By hand the healthy elbow is thrown forward, passes our board's speed limit after about 14 ms and moteus's own speed-error limit after about 25 ms. **One fault then looks like two.**
- **A stronger shoulder brake does not help a straight arm.** With 82.5 instead of 60 N·m at the shoulder, the elbow brake is overpowered. The hand goes just as far.
- **Bending the elbow is the best cure.** At 90° the torque thrown across is halved, at 120° it is a quarter.

Written 2026-12-23. **Everything about our arm is a hand sum for a drawn arm with estimated masses.** Nothing was run, built or measured. No distance here is clear space for a person.

## Words

- **Coupling torque:** when one joint speeds up or slows down, the moving links push on the other joint too.
- **Inertia** (kg·m²): how hard a body is to speed up or stop.
- **Limp:** drive off, brake not gripping yet. We use 28 ms, as [true-arm](../../followup/true-arm.md) does.
- **Slipping brake:** closed, but still turning, because the load is more than it holds.
- **Straight / bent 90°:** the angle at the elbow. "Level" means gravity pulls hardest.

## What it would change in our design

1. **When the shoulder of an arm brakes on a fault, close the elbow brake at the same moment, and leave the elbow's drive on.** The brake alone needs 17.6 N·m of net grip and has 19.7. With the drive's help it has 36.7. This is for arms only. It does not touch the rule for stepping legs.
2. **So give arms the wiring that cuts only the bad joint.** A healthy elbow drive that loses its supply cannot help.
3. **Plan stops for both joints together.** Send each joint the torque that the other one's slowing causes. For a straight, level arm the *elbow's* drive sets the pace: about 25 rad/s² at the shoulder, not 100.
4. **Limit hand speed, not only joint speed.** For this arm: 0.61 × shoulder speed + 0.34 × elbow speed.
5. **Do not choose the two arm brakes separately.** For a straight arm, the net grip of the elbow brake should be 0.41 to 0.58 of the shoulder's. The maker's spread (−10 to +75%) is wider than that window, so matching cannot be guaranteed. Speed and pose have to do the rest.
6. **Teach the watching rules about the neighbour.** For a short time after a joint stops, "faster than ordered" in the next joint is expected.
7. **Add a padded end stop at the elbow.** A straight arm is at the end of the elbow's range, and there the coupling is largest.

None of this favours a custom drive. The arm, the brakes and the program decide it.

## The arm we used

Our 24-joint drawing with 1 kg in the hand, from [true-arm](../../followup/true-arm.md) and [brake-sizes](../../followup/brake-sizes.md). Shoulder and elbow turn in one vertical plane. Other joints are stiff.

| | Value | Where from |
|---|---:|---|
| Shoulder to elbow | 0.27 m | `studies/robotpack/pack.py` 54 |
| Hand from shoulder / from elbow | 0.61 / 0.34 m | true-arm, brake-sizes |
| Forearm, hand and load: mass, weight moment about the elbow | 3.36 kg, 0.820 kg·m | brake-sizes |
| The same, inertia about the elbow | 0.224 kg·m² | brake-sizes |
| Upper arm with elbow motor | 0.289 kg·m, 0.067 kg·m² | true-arm table |
| Rotor seen at the joint: shoulder / elbow | 0.128 / 0.027 kg·m² | true-arm; the elbow's worked back from brake-sizes (c = 0.23) |
| Friction, shoulder | 0.609 N·m + 11.9% of load | `joint/outside/data.py` 22 |
| Friction, elbow | 0.406 N·m + 9.65% | brake-sizes |
| Brake at the joint, shoulder / elbow | 60 or 82.5 / 26.6 N·m | mayr size 80 (4 or 5.5 N·m × 15), size 60 (1.9 × 14) |
| Drive at the joint, shoulder / elbow | about 70 / 17 N·m | our 60 A and 20 A limits: true-arm, [PACKAGE](../../../topics/PACKAGE.md) |

**The three inertias.** *q* is the elbow angle, 0 when straight. All in kg·m².

- Shoulder: 0.535 + 0.443 × cos *q*
- **Coupling: 0.224 + 0.221 × cos *q***, where 0.221 = 0.27 m × 0.820 kg·m
- Elbow: 0.224

Check: straight gives 0.978 at the shoulder. true-arm found 0.976 by another route.

| Elbow angle | Shoulder | Coupling | Coupling ÷ elbow inertia |
|---:|---:|---:|---:|
| 0° (straight) | 0.978 | 0.445 | 2.0 |
| 60° | 0.757 | 0.335 | 1.5 |
| 90° | 0.535 | 0.224 | 1.0 |
| 120° | 0.314 | 0.113 | 0.5 |
| 150° | 0.152 | 0.032 | 0.1 |

**How to read the last column.** Each N·m that slows the forearm, beyond what holds its weight, asks this many N·m extra of a shoulder that holds still.

## Hand sums

### 1. Torque thrown on the neighbour

Coupling torque = coupling inertia × slowing. Gravity comes on top: 8.0 N·m at the elbow and 19.8 at the shoulder, straight and level.

| Elbow angle | On the elbow, shoulder slows at 44 rad/s² | at 54 | at 100 | On the shoulder, elbow slows at 86 |
|---:|---:|---:|---:|---:|
| 0° | 19 N·m | 24 | 45 | 38 |
| 60° | 15 | 18 | 34 | 29 |
| 90° | 10 | 12 | 22 | 19 |
| 120° | 5 | 6 | 11 | 10 |
| 150° | 1 | 2 | 3 | 3 |

- **44 and 86 rad/s²** are what each brake does alone (60 and 26.6 N·m). **54** is the most the shoulder drive can do with a stiff elbow. **100** is what our planned stop orders.
- **Straight arm, shoulder brake:** the elbow needs 8.0 + 0.445 × 43.7 = **27.5 N·m**. Its drive has 17. Its closed brake holds (26.6 + 0.4) ÷ 0.9035 = 29.9, so it only just holds. A brake that lost 30% to heat does not.
- **With 82.5 N·m at the shoulder** the elbow would need 8.0 + 0.445 × 66.4 = 37.6 N·m. Its closed brake slips.
- **Straight arm, elbow brake:** the shoulder needs 19.8 + 0.445 × 86 = **58 N·m**. Its brake holds (60 + 0.6) ÷ 0.881 = 69 when cold and 48 when hot. A hot shoulder brake slips because of its neighbour.
- **These are steady values.** The springy gear can add a short overshoot, up to about twice the change. A slipping brake limits it. We did not work out the peaks for two joints.

### 2. Both brakes slip at once

Two equations, straight and level, both joints moving down. *a* is slowing in rad/s², the right side is the net grip of each brake: brake + friction − gravity.

- Shoulder: 0.989 *a₁* + 0.392 *a₂* = B₁ + 0.6 − 17.4
- Elbow: 0.402 *a₁* + 0.229 *a₂* = B₂ + 0.4 − 7.3

The coupling terms differ (0.392 and 0.402) because friction in each gear differs.

| Case | Net grip, shoulder / elbow | Shoulder slows at | Elbow slows at |
|---|---:|---:|---:|
| Each joint alone, 60 and 26.6 N·m | 43.2 / 19.7 | 44 | 86 |
| **Both together** | 43.2 / 19.7 | **31** | **31** |
| Both, shoulder brake 82.5 N·m | 65.7 / 19.7 | 106 | **−100: it speeds up** |
| Shoulder brake 60, elbow held by its 17 N·m drive | 43.2 / 10.1 | 86 | **−107: it speeds up** |
| Both limp, no brake | −16.8 / −6.9 | −17 | about 0 |
| Both, elbow bent 90°, upper arm level | 50.3 / 27.0 | 64 (alone 84) | 62 (alone 118) |

- **The straight-arm answer is touchy.** 10% more shoulder brake changes the elbow from slowing at 31 to speeding up at 4. So trust the direction, not the digits.
- **The window.** The elbow brake holds only if its net grip is over 0.402 ÷ 0.989 = **0.41** of the shoulder's. The shoulder holds only if the elbow's is under 0.229 ÷ 0.392 = **0.58** of its own.
- **Our arm's older 7 N·m elbow brake has a net grip of 0.1 N·m.** It holds nothing against a moving shoulder.
- **Bent 90°** leaves out the speed terms of section 5.

### 3. How far the hand goes

Straight and level all the way, 28 ms limp, then braking. Travel = 0.61 × shoulder angle + 0.34 × elbow angle.

| Speed, shoulder / elbow, rad/s | Hand speed, m/s | Shoulder brake, N·m | Both together, m | Two single sums added, m | Difference |
|---|---:|---:|---:|---:|---:|
| 1.0 / 1.4 | 1.1 | 60 | 0.066 | 0.064 | +4% |
| 2.0 / 2.3 | 2.0 | 60 | 0.15 | 0.13 | +18% |
| 2.5 / 5 | 3.2 | 60 | 0.30 | 0.23 | +33% |
| 2.5 / 5 | 3.2 | 82.5 | 0.30 | 0.21 | +46% |
| 4.7 / 5 | 4.6 | 60 | **0.53** | 0.39 | +36% |
| 4.7 / 5 | 4.6 | 82.5 | 0.53 | 0.33 | +61% |

**Worked example, 4.7 / 5, 60 N·m.**
- Limp: the shoulder gains 17 × 0.028 = 0.475 rad/s and turns 0.138 rad. The elbow stays at 5 and turns 0.140.
- Braking: 5.175² ÷ (2 × 31.3) = 0.428 rad and 5² ÷ (2 × 31.1) = 0.402 rad. Both take about 0.16 s.
- Hand: 0.61 × 0.566 + 0.34 × 0.542 = 0.345 + 0.184 = **0.53 m**.
- **Energy check.** Motion at the grip 29.5 J + fall 11.7 J = 41.2 J. Brakes 36.4 J + friction 4.8 J = 41.2 J.

**Why the small-speed row agrees.** Two errors cancel. A lone limp elbow falls at 30 rad/s², but beside a limp shoulder it hardly speeds up. Later the pair brakes worse than the two alone.

**With 82.5 N·m** the elbow turns 1.07 rad (61°) in the last row, against 0.54 with the weaker brake. The sum keeps the arm straight, which is then plainly untrue. A real elbow could hit its end stop.

**These are likely upper values** for a falling arm. Gravity pulls less as the arm sinks, and an arm that bends couples less. Turning the joints in opposite directions also shortens the stop, because the coupling then helps both.

### 4. One joint stops, the other is healthy

Shoulder brake 60 N·m, elbow drive healthy and at its limit, arm straight and level.

| Shoulder speed when it freezes | Hand, elbow taken as rigid | Hand, elbow drive only | Elbow thrown by |
|---:|---:|---:|---:|
| 2.5 rad/s | 0.11 m | 0.15 m | 12° |
| 4.7 rad/s | 0.27 m | 0.40 m | 38° |

- **Limits that trip in the healthy elbow,** at 107 rad/s²: "faster than ordered" (1.5 rad/s) after 14 ms. moteus's `fault_velocity_error` (6 motor turns/s = 2.7 rad/s at 14:1) after 25 ms. Its `fault_position_error` (0.2 motor turns = 0.090 rad) after √(2 × 0.090 ÷ 107) = 41 ms.
- **From which shoulder speed?** The shoulder must slow for that long. By hand our speed rule trips from about 0.7 rad/s. moteus's position fault trips from about 1.4, late in the elbow's swing, and its speed-error fault from about 1.7.
- **Then the elbow drive lets go** and its brake needs another 28 ms. That part is not in the table.
- **If the elbow brake closes with the shoulder's,** the elbow holds and the "rigid" column is right, when the brake is cool.

### 5. Two bounds without any brake figure

- **A joint that locks at once.** If the shoulder locks and the elbow is free, the elbow gains 0.445 ÷ (0.224 + 0.027) = 1.8 times the shoulder's speed. From 4.7 rad/s that is +8.3 rad/s. If the elbow locks at 5 rad/s with the shoulder free, the shoulder gains 0.445 ÷ (0.978 + 0.128) × 5 = 2.0 rad/s.
- **Speed alone makes torque.** Bent 90° at 4.7 and 5 rad/s, the spin of the links asks 0.221 × (2 × 4.7 × 5 + 5²) = **16 N·m** of the shoulder and 0.221 × 4.7² = 5 N·m of the elbow. At 2.5 and 5 rad/s it is 11 and 1. A single-joint model has no such term. It vanishes when the arm is straight.

### 6. The planned stop

- **Ordered today:** 100 rad/s² per joint. A straight arm then needs 8.0 + 44.5 = **52.5 N·m** at the elbow, three times its drive.
- **What the elbow drive allows** while the shoulder slows alone: (17 + 0.4 − 7.3) ÷ 0.402 = **25 rad/s²**.
- **Both slowing together** from 4.7 and 5 rad/s, so that they stop at the same time: (10.1) ÷ (0.402 + 0.229 × 1.06) = **16 rad/s²**. That takes 0.3 s and about 0.7 m. So a fast straight arm needs its brakes even in a planned stop.

## Can the single-joint result be used?

| Question | If yes | If no |
|---|---|---|
| Is the elbow bent by 120° or more? | Coupling is small. Use it, with the inertia of that pose | Go on |
| Is the hand slower than about 1.1 m/s? | Add the two single sums. +4% in our one case | Go on |
| Is only one joint moving, and can the other hold its weight **plus** coupling inertia × slowing? | Use it, with the whole outer arm as one body | **Wrong.** Use two joints |

Even where it can be used, it must be *this* arm: 0.98 kg·m² and 0.61 m, not the virtual joint's 0.18 kg·m² and 0.4 m.

## Findings

**1. A stopping shoulder asks more of the elbow than its drive has.**
- Value: 27.5 N·m needed, about 17 available. Straight, level, 1 kg, shoulder brake 60 N·m.
- Source: section 1; masses `studies/robotpack/pack.py` 25, 53 to 56; 20 A limit and error limits `studies/package/spec.py` 16 and 20.
- Type: estimate. Confidence: high for the direction, medium for the size (drawn masses).
- Affects: [ROBOTSTOP](../../../topics/ROBOTSTOP.md), [PACKAGE](../../../topics/PACKAGE.md), brake-sizes.

**2. Two slipping brakes on a straight arm slow it much worse than each alone.**
- Value: 31 and 31 rad/s², against 44 and 86. Hand 0.53 m against 0.39 at 4.7 and 5 rad/s.
- Source: sections 2 and 3, with an energy check. Type: estimate. Confidence: medium. Gear spring, play and the change of pose are left out.
- Affects: brake-sizes 146 and 148, every "hand goes" figure for an arm.

**3. A stronger shoulder brake alone buys nothing for a straight arm.**
- Value: 0.53 m with 60 and with 82.5 N·m. The elbow turns 61° instead of 31°.
- Type: estimate. Confidence: medium for "little gain", low for the angle.
- Affects: the choice of mayr size 80 with size 60 in [CONFLICTS](../../CONFLICTS.md) 248 and 265. For *holding*, that choice stands.

**4. Others have simulated the same effect on an industrial arm.**
- Value: a KUKA KR16 with 10 kg. In part of one simulated path, axis 3 halted, broke loose again because of the other axes, and ended up moved *against* its first direction.
- Source: Dietz and Verl, [Simulation of the Stopping Behavior of Industrial Robots](https://publica-rest.fraunhofer.de/server/api/core/bitstreams/ff052016-81ba-4efc-84ee-95e3cbaafae8/content), section IV and figure 4.
- Type: their simulation. The model was compared with one measured stop. They call the agreement "still not satisfying" and blame their masses.
- Confidence: medium. The effect itself was not shown in a measurement.
- Affects: the assumption that a closed brake stays closed.

**5. That paper also finds the worst case hard to guess.**
- Value: most simulated stops stayed under 0.9 m and 0.4 s, but some were much worse. It says a model is needed to find them.
- Source: same paper, section IV, figure 5. It ignores end stops and self-collision, so some cases cannot happen. Type: their simulation. Confidence: medium.
- Affects: our own fault list, which strikes one joint.

**6. Two robot makers warn that single-axis stop figures can be too short.**
- KUKA: "Superposed axis motions can result in longer stopping distances." [KR AGILUS sixx specification V12](https://technologie.fsv.cvut.cz/aitom/podklady/vr/files/2/1-ff325a862fc7445d3941096e5214e79e.pdf), 4.10.1, p. 50.
- Doosan says the same of overlapping axes. It adds that joints 2 and 3 are parallel, so a forced stop of one **may make the other slip**, and that it measures that slip too. [Measurement methods](https://manual.doosanrobotics.com/en/user-manual/3.5.0/3-e-series/measurement-methods-and-conditions), read through a page summary.
- Type: maker's statement. Neither text gives a number for the difference. Confidence: high that they warn, none for the size.
- Affects: how we publish stop distances.

**7. Coupling is strong enough to steer a joint that has no motor.**
- Value: a real two-joint arm with a motor on joint 1 and only a brake on joint 2. The authors placed joint 2 by moving joint 1.
- Source: Arai and Tachi, 1991, [abstract](https://staff.aist.go.jp/h.arai/abstracts/tie91ab.htm). Only the abstract was read.
- Type: measured on a prototype, horizontal, so without gravity. Confidence: high that it happens. It gives no torque for us.

**8. A fast stop can be planned for all joints together.**
- Value: Hamad and others transform the joints into independent combinations at the moment of the stop, plan each within the torque limits, and transform back. They name the strong coupling as the reason.
- Source: [arXiv 2306.06525](https://arxiv.org/abs/2306.06525), section 3. Type: their simulation, seven-joint arm with three moving joints.
- Confidence: medium. It shows a method, not a result for our drives.
- Affects: `joint/host.py`, `SLOW` and `orders()`.

**9. Our own three-joint simulation has the coupling and saw no such trouble. The hand sums explain why.**
- Value: [CAPSTONE](../../../topics/CAPSTONE.md) uses exact coupled equations. Its worst supervised fault left the path by 83 mm. In the stored sweep the hand moved at up to 2.4 m/s when the fault struck.
- Its brakes were 45 and 16 N·m on a lighter arm. By hand, without friction, the net grips are about 32 and 12.6, a ratio of 0.40. For that arm the elbow holds from 0.32 and the shoulder up to 0.46. **So its brakes happened to match.**
- Source: `studies/capstone/arm.hpp`, `sim.py` 16 to 22, `results/sweep.json`. Type: code reading and estimate. Confidence: medium.
- **This is the best evidence against alarm.** At moderate speed with matched brakes, a coupled arm stopped well.

**10. We found no measured comparison of one-axis and two-axis stops.**
- Searched: general web searches for braking of several axes, stopping distance, coupling and locked joints. One thesis moved axes 2 and 3 of three ABB robots together ([Lindqvist 2017](https://www.diva-portal.org/smash/get/diva2:1139668/FULLTEXT01.pdf), chapters 4 and 5). Its one-axis test used another axis, so the two cannot be compared.
- A KUKA stopping patent ([US 8583285](https://patents.google.com/patent/US8583285)) adds up the axes' energies. By the summary we read, it has no coupling term. For our straight arm that would miss 10.5 J of about 26 J.
- Confidence: medium. Our search was short.

## Contradictions with our pages

| File, line | It says | What this page finds |
|---|---|---|
| [VIRTUALJOINT](../../../topics/VIRTUALJOINT.md) 273 | Frozen program: the hand moves 81 to 114 mm | True only for that one joint. A frozen shoulder on our drawn arm: 0.27 m with a rigid elbow, about 0.40 m with a yielding one. Both drives dead: about 0.53 m. **Not an error in the run** |
| VIRTUALJOINT 260 | Three copies on one branch; "do not push on each other" | Correct, and the gap matters. The 10 mm of the healthy joints does not carry over to one arm |
| [brake-sizes](../../followup/brake-sizes.md) 146, 148 | Shoulder stops in 20°, elbow in 20° | Holds for one joint at a time. Together, with those same brakes: about 15° and 61° at 4.7 and 5 rad/s |
| [true-arm](../../followup/true-arm.md) 117 | Shoulder B, frozen: 20 to 26° | Needs an elbow that holds 27 to 38 N·m. Its line 330 already names this gap |
| [true-arm count](../../followup/true-arm-COUNT.md) 14 | Shoulder at most 2.5 rad/s | Not enough alone. With the elbow at 5 rad/s the hand still goes 0.30 m |
| [PACKAGE](../../../topics/PACKAGE.md) 142 | Each drive slows by itself at 100 rad/s² after lost orders | A straight arm cannot do that at both joints. The elbow would need 52 N·m |
| PACKAGE 150 | `fault_position_error` 0.2 turns on arm joints, tested standing or with one joint moving | Will probably trip in a healthy elbow when the shoulder brakes from about 1.4 rad/s or more |
| PACKAGE 28 | Arm brake 7 N·m | Already withdrawn for holding. Here: no grip left for a moving neighbour |
| [ROBOTSTOP](../../../topics/ROBOTSTOP.md) 29 | "Stop the arms where they are" | Right aim. A healthy elbow drive cannot do it alone while the shoulder brakes a straight arm. Close its brake too |

ROBOTSTOP itself used a whole body, so coupling was in it. Its hands moved at up to 1.1 m/s, and there our sums also see little harm.

## What remains unknown

- **The real masses.** The arm is a drawing. A lighter forearm shrinks everything here.
- **Gear spring and play.** The forearm swings on its gear in about 2π√(0.224 ÷ 1614) = 74 ms, longer than some of the events above. That blurs short trips such as the 14 ms one.
- **The change of pose during the stop.** Large turns make our straight-arm sums crude.
- **How the brake grips.** We used full torque at 28 ms for both sizes. The figure was worked out for size 80 only. If one brake grips earlier, the other joint gets a push first.
- **The wrist, the shoulder's second axis and the trunk.** All were stiff here.
- **Peak gear torque** with two joints on springs.
- **Whether a planner would ever move a straight arm at 4.7 and 5 rad/s.** At the straight end the elbow should already be slowing. A fault does not ask.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| | 1. Two joints, two brakes | 2. Does one stop trip its neighbour? | 3. Planned stop of an arm | 4. Swing test without power |
|---|---|---|---|---|
| Question | How far does the hand go when both drives die? | Does a healthy elbow trip when the shoulder brakes? | Does sending the coupling torque ahead shorten the stop? | Are the drawn inertias right? |
| Why it matters | Our distances come from one joint | One fault would become two, and the elbow would lose its drive | 100 rad/s² cannot be followed | Every sum here rests on them |
| Method | Existing three-joint model (`studies/capstone/arm.hpp`), masses of this page, wrist locked. Shoulder brake 60 and 82.5 N·m, elbow 26.6. Four speeds from section 3, elbow at 0, 60, 90 and 120° | Same model with the vendor's code. Freeze the shoulder at 0.5, 1, 1.5, 2.5 and 4.7 rad/s. Elbow with drive only, with brake only, with both | Order 16, 25, 54 and 100 rad/s², with and without the coupling torque sent ahead | Finished arm parts on a free pivot, no motor, nothing powered. Weigh, balance, time small swings with the elbow fixed at 0 and 90° |
| Expected by hand | Straight: 0.07, 0.15, 0.30 and 0.53 m, or a little less. Shoulder brake size hardly matters | Drive only: our speed rule from 0.7 rad/s, position fault from 1.4, speed-error fault from 1.7. With the brake closed too: neither | Elbow at its 20 A limit above about 25 rad/s² | 0.98 and 0.54 kg·m² about the shoulder, rotor left out |
| Would change our minds | Under 0.35 m at 4.7 and 5 rad/s | No trip at 2.5 rad/s | 100 is still followed within 10 mm | More than 25% lower |
| Load, priority | light, 1 | light, 1 | light, 2 | hardware, 2 |

**Card 5, by hand first (no load, priority 1):** repeat section 2 with the final brakes once they are chosen, cold and hot. If the elbow's net grip is outside 0.41 to 0.58 of the shoulder's, one brake will slip.

## Sources opened

| Source | What was read |
|---|---|
| Dietz and Verl, Fraunhofer IPA (link in finding 4) | Text extracted from the PDF: model, table of brake torques, sections III to V. The file shows no year |
| KUKA KR AGILUS sixx specification V12, 26.03.2015, copy on a university server (finding 6) | Section 4.10.1 only |
| Doosan manual 3.5.0 (finding 6) | Page summary. Its figures are pictures and were not read |
| Hamad and others, arXiv 2306.06525 | Abstract; sections 2 and 3 in part |
| Arai and Tachi 1991 | Abstract page only |
| Lindqvist 2017, University West | Summary, chapters 1 and 4, parts of 2 and 5 |
| [English and Maciejewski 2001](https://mountainscholar.org/bitstream/10217/627/1/ECEaam00038.pdf) | Introduction. It steers loose joints by gravity and brakes, moving slowly on purpose. Used only as the way to Arai and Tachi |
| US 8583285, KUKA | Page summary |
| [Modern Robotics 8.1.3](https://modernrobotics.northwestern.edu/nu-gm-book-resource/8-1-3-understanding-the-mass-matrix/) | Page summary: inertia at a joint depends on whether the arm is stretched out. It does not print the two-link formula |
| Vendor source `moteus/fw/bldc_servo_control.h` 1350 to 1380 | A position error over the limit puts the drive in fault |
| Project pages and code | VIRTUALJOINT, HOLDARM, ROBOTSTOP, true-arm and its count, brake-sizes, `capstone/arm.hpp`, `joint/outside/data.py`. NEWFAULTS, BRIEF, CONFLICTS, PACKAGE, CAPSTONE and WATCHER in part |

**Not opened or not usable:** the Universal Robots UR5e manual with its stopping tables (file too large for the reader); a second copy of the KUKA sheet (login page); the full papers by Arai and Tachi; the TU Delft thesis on braking prediction that a search listed.

**The two-link formula** is standard mechanics, written out here from the masses. We did not find it printed in a source we could read. The check is that `arm.hpp` computes the same thing in general form, and that our straight-arm value matches true-arm's.
