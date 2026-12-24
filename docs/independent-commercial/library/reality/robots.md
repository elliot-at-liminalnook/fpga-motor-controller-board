# Sim-to-real on legged robots and arms: which numbers mattered, and how our ranges compare

> **Status 2026-12-23.** This is the first research file, kept as written apart from marked corrections. Where it differs, [REPORT](REPORT.md) and [SECOND](SECOND.md) win. Corrected since: the 0.6% on Kt is the drive's own error, not a spread between units; per-machine delay and speed friction up to 0.8 fell; the zero in F10 has a fair partner of 0.67, not 0.89; only one of the three papers in F3 tests friction as its own step.

**No single parameter wins. On walking legs the papers point to delay, the spinning rotor's inertia and torque that fades near the limit. On geared arms, friction is the largest part of the gap.** Our 15:1 joint does both kinds of work, so all four count.

**Our friction range is reasonable. Four other things in our virtual joint are too certain:**

| What | Our virtual joint | What others found or used |
|---|---|---|
| Friction that grows with speed | none | in most joint models here, and in our own fits of ANYmal (0.9–2.5 N·m·s/rad) |
| Delay of an order | 0.3 ms, the same on every machine | under 4 to 20 ms on real robots; 0 to 40 ms in training |
| Torque per ampere (Kt) | no spread between motors (±0.6% is the drive's own error), plus a loss when hot | ±10 to ±20% in training |
| Torque lost at high current | one estimate for every machine | 20–26% lost near the limit on one real robot |

**A training range is not an error bar.** Robot learners vary parameters widely to make a control program tolerant. That does not mean that real joints vary that much. We should not copy those ranges into our predictions. They tell us which parameters nobody trusts.

Written 2026-12-23. Our numbers are **our simulation or estimates**. We measured nothing.

## Words

- **Sim-to-real:** training or testing in simulation, then running on the real machine. The *gap* is the difference in behaviour.
- **System identification:** moving the real joint and fitting the simulator's numbers until both move alike.
- **Randomisation:** giving every simulated robot slightly different numbers.
- **Reflected inertia** (simulators call it *armature*): how heavy the spinning rotor feels at the joint. It grows with the gear ratio squared.
- **Dry friction** does not grow with speed. **Viscous friction** does.
- **Saturation:** the motor gives less torque than ordered near its limit.
- **Chirp:** a back-and-forth motion that gets faster and faster.

## What it would change in our design

1. **Add viscous friction to the virtual joint**, with zero as the low end. It mostly helps a falling arm to stop, so our stop distances are probably not too short because of it. Current and heat at speed are probably too low.
2. **Draw the order delay for each machine.** By hand, 7.5 ms at our top speed is 14 mm at the hand. That alone exceeds the worst "behind the plan" figure in our locked prediction (12.7 mm).
3. **Widen Kt and the high-current torque loss**, or measure them before the second prediction. Our two bench pages already disagree: one uses ±10%, the other about ±0.6%.
4. **Add a chirp test to the bench plan.** No step in FIRSTJOINT measures the rotor's inertia, and its tests noticed a doubled rotor on only 2 of 24 simulated joints.
5. **Measure with the firmware settings you will use.** Drive compensation can look like extra inertia.
6. **Nothing here changes the advice to buy moteus drives.** It also does not prove it: many successful transfers used closed drives, such as those in Unitree robots and Dynamixel servos. An open drive helps because its filters, gains and delays can be read.

## Our ranges beside theirs

Ours: `independent/commercial/joint/outside/data.py` lines 22–42 (heavy virtual joint) and `studies/firstjoint/predict.py` lines 16–21 (first bench joint). "×" means a multiple of the nominal value.

### Friction

| Source | Range or value | Kind |
|---|---|---|
| **Ours, heavy joint** | ×0.5–1.5 on 0.61 N·m + 11.9% of load. No viscous part | estimate |
| **Ours, first joint** | 0.25–1.0 N·m + 5–40% of load | estimate from others' measurements |
| Unitree A1 / Go1 actuator | 0.45 / 0.15 N·m, plus 0.023 / 0.016 N·m·s/rad | measured [F6] |
| Go1 shank / sealed hexapod shank | 0.048 / 0.44, plus 0.034 / 0.070 N·m·s/rad | measured [F5] |
| Mini Cheetah hips / knee with belt | 0.2 / 0.5 N·m; trained with 0–0.3 / 0.1–0.7 | reported for the robot [F13] |
| Minitaur | 0–0.05 N·m | training [F4] |
| Berkeley Humanoid | ×0.9–1.1 | training, after tests of each actuator [F8] |
| Hexapod | dry ×0–1.2, viscous ×0.8–1.2 | training [F5] |
| UR7e arm | friction, inertia and damping ×0.8–1.2 | training, after identification [F3] |
| Cassie, two papers | viscous ×0.5–3.5; ×0.75–1.15 | training [F13] |
| Fetch arm / robot hand | viscous ×0.2–20 / ×0.3–3 | training [F10, F11] |

**Our ×0.5–1.5 is wider than teams use after measuring, and narrower than teams use without measuring.** That fits a joint nobody has built. What is missing is the viscous part.

### Delay

| Source | Value |
|---|---|
| **Ours** | Orders every 2 ms, each arriving 0.3 ms later. Fixed (`joint/host.py` line 6) |
| ANYmal and Tytan legs | 7.5 ms, identified [F1] |
| Unitree Go1 | about 20 ms, measured [F13] |
| Minitaur | 3 ms motor loop, 15–19 ms walking program, measured; 0–40 ms in training [F4] |
| Laikago | under 4 ms, estimated by its authors; 0–20 ms in training [F9] |
| Berkeley Humanoid | 0.5–2 ms, stated by its authors [F8] |
| Cassie / Unitree G1 | 0–30 ms / 20–40 ms in training [F13] |

These include different things: some only the wire, some the whole control program.

### Inertia

| Source | Range or value |
|---|---|
| **Ours, rotor at the joint** | 0.128 kg·m² nominal, 0.108–0.180 (×0.84–1.41) |
| **Ours, arm and load** | ±3% (one standard deviation) |
| **Ours, first joint's rotor** | ×0.8–1.2, "design judgment" |
| Tytan hip | Fitted value about **4 times** the expected one [F2] |
| Tytan thigh, swung as a pendulum | 0.079 against 0.023 kg·m² from the drawing. Measuring error ±0.032 [F2] |
| Berkeley Humanoid rotor / Disney biped rotor | ×1.0–1.05 / up to 20% off [F8, F6] |
| Minitaur, Laikago | ×0.5–1.5 [F4, F9] |

Our ±3% is fine for a known weight on a known bench arm. It is too narrow for a real leg with cables and covers.

### Torque per ampere

| Source | Range |
|---|---|
| **Ours, heavy joint** | 0.6% (one standard deviation), and up to 5.5% low when the winding is at 110 °C |
| **Ours, first joint** | ±10%, "design judgment" |
| RMA, Rapid Locomotion, Walk These Ways | "motor strength" ×0.9–1.1; RMA tested ×0.88–1.22 [F13] |
| Minitaur, hexapod, RoboGauge | ×0.8–1.2 [F4, F5, F13] |
| Berkeley Humanoid | Deliberately not varied [F8] |

"Motor strength" mixes Kt, supply voltage, gear loss and saturation. **We found no paper in this set that measured the spread of Kt between units of one motor.**

## Findings

**F1. Two very different legged robots both showed 7.5 ms of hidden delay.**
- Value: one global delay per robot, 7.5 ms on ANYmal and on Tytan; 0.0 ms is listed for the third robot, Minimal. Fitted from about 20 s of hanging-leg motion per robot.
- Source: Bjelonic and others, [PACE](https://arxiv.org/html/2509.06342v1), section 4 and Table 5. The paper does not split the delay into causes.
- Type: fit to measurements. Confidence: high for these robots, low for ours.
- Affects: `joint/host.py`, VIRTUALJOINT.md.

**F2. Fitted inertia can be far from the datasheet's rotor.**
- Value: one Tytan hip fitted 0.106 kg·m², about four times the 0.025 expected from rotor and drive compensation. The authors name three causes: thigh inertia too low in the drawing, inertia added by the drive's compensation, and the rotor. On a single drive the compensation alone looked like 0.0081 kg·m² of extra inertia.
- Counter-evidence: with compensation off, the same method matched the calculated inertia within 2–15%.
- Source: PACE, sections 4.1.1–4.1.2 and 5, Tables 5 and 6.
- Type: fit to measurements. Confidence: high that it happens, medium on the cause.
- Affects: `data.py` line 39, FIRSTJOINT.md.

**F3. On geared arms, identification removed most of the motion error, and friction was the largest part.**
- UR7e: about 7° error with friction, rotor inertia and delay left at zero. Under 2° after fitting all three. [Yin and others](https://arxiv.org/pdf/2603.15789), appendix on system identification, Fig. 13.
- Franka FR3: 10.8 mm hand error with nominal numbers, 6.4 after gravity and inertia, 0.86 after learned friction. SO101 arm: 9.03, 8.52, 0.75 mm. [ActuatorTwin](https://arxiv.org/pdf/2612.10060), Table II.
- Two arms in SimVLA: 83 mm with default numbers, 13–15 mm after identification. The parameters are not listed. [SimVLA](https://arxiv.org/html/2610.11248), Appendix C, Table 3.
- Type: measured. Confidence: high that friction matters on geared arms, medium for our gear: these arms are not planetary 15:1 joints.
- Affects: conclusion 5 in STATUS.md, which it supports in kind.

**F4. The first well-known quadruped result needed both a motor model and delay.**
- Value: walking failed on the real Minitaur if either the motor model or the delay was removed. Randomisation helped further and lowered top performance.
- Ranges: mass ×0.8–1.2, inertia ×0.5–1.5, motor strength ×0.8–1.2, friction 0–0.05 N·m, delay 0–40 ms, battery 14.0–16.8 V.
- Source: Tan and others, [1804.10332](https://arxiv.org/pdf/1804.10332), Table I, sections V-A and VI-B.
- Type: measured on one small robot. Confidence: high for that robot.
- Affects: VIRTUALJOINT.md. We also vary the battery: 9 cells at 3.5–4.2 V.

**F5. A sealed joint on one robot had about nine times the dry friction of a joint on another robot of similar torque.**
- Value: 0.44 against 0.048 N·m (Unitree Go1), tested without load. The paper prints the unit as N, but uses it as a torque. That is 0.98% against 0.13% of peak torque. Removing the seals cut dry friction by about 70%.
- Result: policies trained without dry friction fell when walking forward on the real robot. Policies trained with it walked and climbed stairs. No success rates are given.
- Source: [2503.01255](https://arxiv.org/pdf/2503.01255), Tables II and III, section VI.
- Type: measured; the walking comparison is a report in words. Confidence: medium.
- Affects: the preset rule in REALITY.md. **A seal added later makes an old friction measurement useless.**

**F6. One team measured friction, play and speed limits on a bench, and transferred a biped with them.**
- Values, A1 / Go1 actuator: dry friction 0.45 / 0.15 N·m; viscous 0.023 / 0.016 N·m·s/rad; play 5–15 / 2–5 mrad; angle offset ±20 mrad; reflected inertia 0.011 / 0.0043 kg·m².
- Source: [2501.05204](https://arxiv.org/html/2501.05204), Appendix B, Table VI.
- Type: measured, then used as training ranges. Confidence: high for the values; the paper does not show which one mattered.
- Affects: our play range of 2–30 mrad covers all of these.

**F7. On jumps, torque fading near the limit mattered, and a plain torque scale made things worse.**
- Value: a per-motor saturation curve cut the forward-jump error to 0.55 of the simple model and the yaw-jump error to 0.76. A plain scale factor raised them to 1.30 and 1.54. The paper gives 20–26% torque loss near the limit for thigh and calf.
- Source: [SPI-Active](https://arxiv.org/html/2505.14266v1), section 5.5, Table 2, Appendix A.5.
- Type: measured on one Unitree Go2. Confidence: medium. Its fitted body inertias look implausible, and the authors suspect overfitting, so some of the torque loss could be other errors.
- Affects: `data.py` line 33. We use one estimated value (`flux_half_a`, 258 A) on every machine. By hand, torque at 60 A is 1 / (1 + (60/258)²) = 0.949, so 5% low.

**F8. A robot with simple 9:1 gears needed only narrow ranges.**
- Value: friction ×0.9–1.1, rotor inertia ×1.0–1.05, link mass ×0.9–1.1. The authors measured each actuator type's friction and chose not to vary motor strength or gains. Forward speed error was 0.058 m/s on the real robot against 0.051 in simulation.
- Source: Berkeley Humanoid, [2407.21781](https://arxiv.org/html/2407.21781), sections 3.2, 4.2 and 5.2, Table 6.
- Type: measured speed error; the ranges are design choices. Confidence: medium. It is the closest gear to ours, but it is one robot from its own makers.
- Affects: the aim for our second prediction. After measurement, ±10% is a realistic goal.

**F9. Good design choices can make randomisation unnecessary, and too much of it does harm.**
- Value: Laikago trotted and paced without randomisation. Policies trained without it failed above 17 ms of delay. Training with 0–20 ms allowed 32 ms.
- Source: Xie and others, [2011.02404](https://ar5iv.labs.arxiv.org/html/2011.02404), sections IV–VI, Tables I–III. PACE also uses no randomisation of dynamics, and BeyondMimic calls a compact set most effective.
- Type: measured. Confidence: high that it is possible.
- Affects: how we use ranges. Widening everything would hide faults instead of finding them.

**F10. When a robot arm pushed objects, timing mattered more than link mass.**
- Value: success on the real Fetch arm was 0.89 with all randomisation, 0.29 with a fixed time step, 0.25 without sensor noise, 0.48 with fixed puck friction, 0.64 with fixed link masses. A network without memory reached 0.67 with randomisation and 0.0 without.
- Source: Peng and others, [1710.06537](https://ar5iv.labs.arxiv.org/html/1710.06537), Tables I–III.
- Type: measured, 10–28 trials a row. Confidence: medium. Joint friction was not tested alone.

**F11. A robot hand needed physical randomisation and modelled hardware flaws.**
- Value: 18.8 rotations on average with everything, 3.5 without varied physics, 3.5 without unmodelled effects (which include play and delay), 1.1 with none. The spread is large: ±17.1 on the first number.
- Source: OpenAI, [1808.00177](https://ar5iv.labs.arxiv.org/html/1808.00177), Tables 1 and 4, Appendix C.2.
- Type: measured. Confidence: medium.
- Affects: the hand pages. It supports measuring play in tendon fingers.

**F12. Friction that depends on load beats the usual simple model.**
- Value: the best friction model cut the error 1.5–2.9 times on four geared servos against dry plus viscous friction alone. One 50:1 gear gained nothing beyond simple load dependence.
- Source: [2410.08650](https://arxiv.org/html/2410.08650v4), section VI.
- Supporting case: on a small humanoid with 353:1 gears, a model with different losses when driving and when driven balanced 3 of 3 times. Without that difference it balanced 0 of 3. [2204.03897](https://arxiv.org/html/2204.03897v4), Table III.
- Type: measured. Confidence: high for these gears.
- Affects: supports our load term. Our gear loses the same share in both directions, which these results question.

**F13. Other published ranges, for the tables above.** All are training ranges except where marked. Confidence: high that these were used, low that they describe real spread.
- RMA, [2107.04034](https://ar5iv.labs.arxiv.org/html/2107.04034), Table I: motor strength ×0.9–1.1.
- Rapid Locomotion, [2205.02824](https://ar5iv.labs.arxiv.org/html/2205.02824), Table I: motor strength 90–110%.
- Walk These Ways, [2212.03238](https://ar5iv.labs.arxiv.org/html/2212.03238), section 3.3 and Table 6: about 20 ms delay (measured), strength 90–110%, angle offset ±0.02 rad.
- Mini Cheetah, [2202.05481](https://ar5iv.labs.arxiv.org/html/2202.05481), section II.C: friction reported for the real robot and trained ranges.
- Cassie, [2103.14295](https://ar5iv.labs.arxiv.org/html/2103.14295), Table II, and [2105.08328](https://ar5iv.labs.arxiv.org/html/2105.08328), Table II.
- ASAP on the Unitree G1, [2502.01143](https://arxiv.org/html/2502.01143), Table VI: delay 20–40 ms, gains ×0.925–1.05. Fast motions overheated motors, and two robots broke during data collection.
- RoboGauge, [2602.00678](https://arxiv.org/pdf/2602.00678), Table I: strength ×0.8–1.2, delay 0–20 ms.

**F14. A few milliseconds of extra delay can break fast, dynamic motion.**
- Value: 2 ms of added delay raised speed error, 5 ms caused one failure, 10 ms failed two of three trials. Setting rotor inertia to zero caused overswing.
- Source: BeyondMimic, [2508.08241](https://arxiv.org/html/2508.08241), "MDP Design and Parameters".
- Type: measured, as far as the text shows. Confidence: medium, because of the few trials.
- Counter-evidence: Laikago tolerated 17 ms in slower gaits (F9), and the UR7e arm worked with roughly 40 ms from camera to action.

## Hand checks on our joint

**Which is larger at our joint, rotor or friction?**
- Rotor at the joint: 5.69 × 10⁻⁴ kg·m² × 15² = 0.128 kg·m².
- Moving 1 rad in 0.4 s on a smooth curve peaks near 5.77 × 1 / 0.4² = 36 rad/s².
- Rotor torque: 0.128 × 36 = **4.6 N·m**.
- Friction at full load: 0.61 + 0.119 × 17.28 = **2.7 N·m**.
- So in the fast move the rotor costs more than friction. While holding, only friction is left.

**What would a hidden delay do?**
- Top speed 4.7 rad/s × 7.5 ms = 35 mrad. At 0.4 m that is **14 mm**.
- The watching board allows 100 mrad off the path, and the largest healthy value was 57. Adding 35 gives 92, which leaves 8 mrad.
- This is a worst case. It assumes that both peaks coincide and that the delay lies after the point where the board hears the order. Delay inside the robot computer would not count, because the board compares with orders it overhears.

**What would viscous friction do?** Torque = coefficient × 4.7 rad/s.

| Coefficient, N·m·s/rad | From | Torque at top speed |
|---:|---|---:|
| 0.016 | Go1 actuator | 0.08 N·m |
| 0.070 | sealed hexapod joint | 0.33 N·m |
| 0.83 | highest Tytan forward-hip fit | 3.9 N·m |

The last is 23% of our load. These joints have other ratios and sizes, so the table shows the possible scale, not our value.

**What would 10% less Kt do?**
- The planned torque would fall short by up to 1.73 N·m. With our stiffness of 400 N·m/rad that is 4.3 mrad, or 1.7 mm at the hand.
- Winding heat for the same torque would rise by 1 / 0.9² = 1.23, so 23%. **For us, a wrong Kt is mainly a heat problem.**

## Contradictions with our pages

| Page and line | It says | The sources say |
|---|---|---|
| `topics/REALITY.md` 115 | ANYmal acted as if damping were about 5.3, not the recorded 0.6. "We do not know why; the units may differ" | **Probably real, not a unit error.** PACE fitted 4.3–5.5 N·m·s/rad on ANYmal, separate from the drive's own damping. Average 4.98, plus 0.6 is 5.6, close to our 5.3. **Medium confidence:** PACE lists 0.6 for walking, but does not state the setting used in its fit, and names no single physical cause |
| Same study, `report.txt` 33–35 | Orders act 4 samples late, 10 ms at 400 readings a second. Not mentioned on the page | Agrees roughly with PACE's 7.5 ms. Worth adding |
| Same study, `report.txt` 32 | Fitted knee rotor inertia 0.14–0.16 kg·m² | PACE fitted 0.051–0.067 on ANYmal knees. **About 2–3 times apart and unexplained.** Its robot version, load and torque scale may differ from ours |
| `topics/REALITY.md` 119 | Rotor inertia matters more than dry friction on a walking leg | Supported in kind by PACE and BeyondMimic. Arms show the opposite (F3) |
| `topics/REALITY.md` 113 | A friction number belongs to one gear, not a gear type | Strongly supported (F5). Add: and to one seal |
| `data.py` 33 and 36 | No viscous friction in motor, gear or link | Most models include it. **One exception:** the paper on the Franka Panda treats viscous friction as negligible, using joint torque sensors |
| `data.py` 39 | The drive's own error in Kt varies by 0.6%; the motor's Kt has no spread | FIRSTJOINT's own script uses ±10%. The papers use ±10–20% |
| `joint/host.py` 6 | An order always takes 0.3 ms | Real systems: under 4 to 20 ms. Our figure is the wire and drive only, not the robot computer |
| `topics/FIRSTJOINT.md` 156, 257 | The tests notice a doubled rotor on 2 of 24 joints. No step measures it | Inertia is one of PACE's five fitted parameters, and it was four times off on one joint |

## What this does not show

- **No paper here identifies a moteus or ODrive joint.** One general search and the papers' own text showed none. A second search was refused because the shared search limit was reached. So this is "not found", not "does not exist".
- No paper here tests a frozen drive, a brake or a cut supply. Sim-to-real success says nothing about our stop boards.
- No clean ranking exists. No paper switched friction, delay, inertia and Kt off one at a time on the same real joint.
- Papers report the robots that worked. Failed transfers are rarely published.
- How friction changes with temperature and wear is named as an open limit by PACE and by the friction-model paper.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**1. Chirp on the first bench joint**
- Question: what are its rotor inertia, viscous friction, dry friction and delay?
- Why: these four explain most of the published gap, and our plan measures only dry friction.
- Method: no added weight, arm hanging, end stops fitted, nobody in reach. Swing ±0.1 rad from 0.1 to 3 Hz for 40 s. Record order, angle and current. Fit on one run and predict another. Get Kt first from a known weight, moved slowly up and down, because Kt scales every other fitted number.
- Expected by hand, for the heavy joint at 3 Hz: speed 0.1 × 18.8 = 1.9 rad/s. Acceleration 0.1 × 18.8² = 35.5 rad/s². Rotor torque 0.128 × 35.5 = 4.5 N·m, or 4.5 / (15 × 0.083) = 3.7 A. At 0.3 Hz the rotor needs only 0.04 A, so friction stands alone.
- Would change our minds: inertia outside 0.108–0.180 kg·m² after subtracting the arm, viscous friction above 0.5 N·m·s/rad, or delay above 3 ms.
- Load: hardware. Priority: **high**.

**2. Virtual joint with four wider unknowns**
- Question: do the stop results survive viscous friction of 0–0.8 N·m·s/rad, delay of 0.3–10 ms, Kt ×0.9–1.1 and high-current loss of 0–25% at 60 A?
- Why: these are fixed or nearly fixed today.
- Method: change one at a time on 16 development machines, then all together. Leave the locked prediction untouched. Count false stops as well as distances.
- Expected by hand: "behind the plan" grows by about 14 mm at 7.5 ms. Stops get slightly shorter with viscous friction. False stops by the "off its path" rule begin near 9 ms, since (0.100 − 0.057) / 4.7 = 9.1 ms.
- Would change our minds: false stops below 5 ms, or a frozen-drive distance more than 10% longer.
- Load: heavy. Priority: **high**.

**3. Can the bench tests see a wrong rotor?**
- Question: does adding the chirp raise "rotor twice as heavy" from 2 of 24 to nearly all?
- Method: repeat FIRSTJOINT's planted mistakes with the chirp as an extra test.
- Expected by hand: a doubled rotor adds up to 3.7 A at 3 Hz on the heavy joint, far above current noise. So 24 of 24.
- Would change our minds: under 20 of 24.
- Load: light to heavy. Priority: medium.

**4. Why do two fits of ANYmal differ in inertia?**
- Question: is our 0.14–0.16 or PACE's 0.051–0.067 kg·m² right for the knee?
- Method: refit the stored walks with the inertia fixed at PACE's value and compare the hidden-half error. Check the robot version in both sources.
- Expected: error grows clearly if ours is right. By hand, halving the inertia removes about 3.5 of the 7.0 N·m that we attribute to the knee's rotor.
- Would change our minds: an error increase under 5%. Then our fit cannot see inertia, and REALITY line 119 weakens.
- Load: light. Priority: medium.

## Sources opened

Most were read as web pages through a tool that answers questions about the text. Where marked **PDF**, the numbers were also checked in the PDF's own text.

| Source | Read |
|---|---|
| [2509.06342](https://arxiv.org/html/2509.06342v1) PACE | Method, results, Tables 5–7. The PDF was too large to open. Search limits for the fit were not found |
| [2603.15789](https://arxiv.org/pdf/2603.15789) UR7e | **PDF**: identification section, range table, latency notes |
| [2612.10060](https://arxiv.org/pdf/2612.10060) ActuatorTwin | **PDF**: Tables I–II, limits |
| [2610.11248](https://arxiv.org/html/2610.11248) SimVLA | Appendices C and E |
| [1804.10332](https://arxiv.org/pdf/1804.10332) Minitaur | Table I (partly checked in the **PDF**), motor model, latency |
| [2503.01255](https://arxiv.org/pdf/2503.01255) Dry friction | **PDF**: Tables II–III |
| [2501.05204](https://arxiv.org/html/2501.05204) Disney biped | Appendix B |
| [2505.14266](https://arxiv.org/html/2505.14266v1) SPI-Active | Tables 1–9, Appendix A |
| [2407.21781](https://arxiv.org/html/2407.21781) Berkeley Humanoid | Sections 3–5, Table 6 |
| [2011.02404](https://ar5iv.labs.arxiv.org/html/2011.02404) Laikago | Sections IV–VI, Tables I–III |
| [1710.06537](https://ar5iv.labs.arxiv.org/html/1710.06537) Fetch arm | Tables I–III |
| [1808.00177](https://ar5iv.labs.arxiv.org/html/1808.00177) Robot hand | Tables 1 and 4, Appendix C.2 |
| [2410.08650](https://arxiv.org/html/2410.08650v4) Friction models | Sections II–VII. Errors per model are only in charts, so not quoted |
| [2204.03897](https://arxiv.org/html/2204.03897v4) Geared humanoid | Tables I, III, IV |
| [2508.08241](https://arxiv.org/html/2508.08241) BeyondMimic | Delay and inertia tests, Tables S2–S3 |
| [2107.04034](https://ar5iv.labs.arxiv.org/html/2107.04034), [2205.02824](https://ar5iv.labs.arxiv.org/html/2205.02824), [2212.03238](https://ar5iv.labs.arxiv.org/html/2212.03238), [2202.05481](https://ar5iv.labs.arxiv.org/html/2202.05481), [2103.14295](https://ar5iv.labs.arxiv.org/html/2103.14295), [2105.08328](https://ar5iv.labs.arxiv.org/html/2105.08328), [2502.01143](https://arxiv.org/html/2502.01143) | Range tables or sections |
| [2602.00678](https://arxiv.org/pdf/2602.00678) RoboGauge | **PDF**: Table I |
| [Franka Panda identification](https://mural.maynoothuniversity.ie/15321/1/MC_dynamic.pdf), Gaz and others 2019 | **PDF**: friction model. Its friction values were not found in the text |

**Opened, no usable number for this question:** [1901.08652](https://ar5iv.labs.arxiv.org/html/1901.08652) (ANYmal with a learned actuator model; without it the robot fell at the first step), [1810.05687](https://ar5iv.labs.arxiv.org/html/1810.05687), [2508.04696](https://arxiv.org/html/2508.04696v1), [2604.10351](https://arxiv.org/html/2604.10351), [2607.18135](https://arxiv.org/html/2607.18135), [2607.02205](https://arxiv.org/html/2607.02205), [2510.07094](https://arxiv.org/html/2510.07094v1), [2512.19562](https://arxiv.org/html/2512.19562).

**Could not read in full:** the range supplement of [2303.03381](https://ar5iv.labs.arxiv.org/html/2303.03381) (Digit) and the values behind [2405.01792](https://arxiv.org/html/2405.01792) (wheeled legs). The PDFs of PACE, SPI-Active, the Disney biped and BeyondMimic exceeded the reader's size limit, so their numbers rest on the web version only.
