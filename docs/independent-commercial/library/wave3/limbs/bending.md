# How far limbs bend and shake after a stop

> **Overridden in part.** The [report](REPORT.md) and the [count of second opinions](SECOND.md) replace the design advice and headline figures here where they differ.

**A wide metal tube is stiff enough on paper. The clamps, brackets and hubs around it are the real unknown. With the smooth tube alone, a brake stop from 2 rad/s bends our example limb by about 2 mm that neither angle sensor sees. If the structure is as soft as the weaker hip of one large humanoid (measured), that becomes about 15 mm. If the tube is printed in PLA plastic, about 31 mm.**

- **The arm shakes at about 6 to 7.5 times a second (Hz), or under 5 if printed.** The gear's twist sets most of that. The limb lowers it a little.
- **The motor sensor sees none of the shake,** because the closed brake holds the motor still. The joint sensor sees only the gear's share.
- **The shake may last 2 to 4 seconds,** not a fraction of a second. This rests on two damping values: our own guess and one measured on another robot.
- **The position loop is probably too stiff for the real arm, even before the limb bends.** This is a rule of thumb, not a proof.

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured by us. All figures for our joint are estimates.*

## Words

- **Stiffness at the joint (N·m/rad):** the torque that would turn the arm by one radian if only that part gave way. 1 mrad, a thousandth of a radian, moves the hand 0.4 mm at 0.4 m.
- **Structure:** everything between the joint sensor's magnet and the hand: hub, clamp, screws, tube.
- **Unseen:** movement of the hand that neither the motor sensor nor the joint sensor reports.
- **Damping ratio:** how fast shaking dies. At 0.02 each swing is about 12% smaller than the last. At 1 there is no swing.
- **Bandwidth:** the fastest movement a control loop still follows well.

## The answer in one table

Our heavier bench arm (inertia 0.702 kg·m², 17.3 N·m load), braked from 2.0 rad/s, so 2.55 rad/s when the brake grips. The rotor is taken to lock at once, the worst case. Play and damping are left out.

| Structure | Stiffness, N·m/rad | Peak torque, N·m | Full swing from unloaded, mm | **Unseen at the peak, mm** | Unseen at rest, mm | Joint sensor sees | Shake, Hz |
|---|---:|---:|---:|---:|---:|---:|---:|
| Perfectly stiff, as in our model | – | 104 | 26 | **0** | 0 | 100% | 7.6 |
| Aluminium tube, 40 mm, 2 mm wall, no clamps | 22,300 | 101 | 27 | **1.8** | 0.3 | 93% | 7.4 |
| Like the stiffer TALOS hip | 4,900 | 93 | 31 | **7.6** | 1.4 | 75% | 6.6 |
| Like the softer TALOS hip | 2,180 | 84 | 36 | **15** | 3.2 | 57% | 5.8 |
| Same tube in PLA | 896 | 70 | 49 | **31** | 7.7 | 36% | 4.6 |

- **The TALOS rows are examples, not predictions.** That robot weighs about 100 kg. Nobody knows where our limb falls between the rows.
- **A softer limb lowers the torque but lets the hand swing further.** That helps the gear and shaft, and harms the clear space.
- **The PLA row would probably not survive.** By hand its wall sees 70.4 N·m × 0.020 m ÷ 43,200 mm⁴ = 33 MPa. The yield figure quoted for PLA in finding 6 is 28 MPa.
- **From 4.7 rad/s** our pages expect 116 to 165 N·m. The smooth tube then bends 2.1 to 3.0 mm.
- **The bend adds to the stopping distance.** That distance is about 125 mm by hand from 4.7 rad/s, and shorter from 2 rad/s. So 2 mm hardly matters and 15 mm does.

### Hand sums

1. **Tube.** Stiffness at the hand = 3 × 68,900 N/mm² × 43,200 mm⁴ ÷ (400 mm)³ = 139.5 N/mm. At the joint: 139,500 N/m × (0.4 m)² = 22,300 N·m/rad. PLA: 22,300 × 2.768 ÷ 68.9 = 896.
2. **Gear and structure are springs in a row.** Softer tube-and-gear total: 1,614 × 22,300 ÷ 23,914 = 1,505. For 4,900: 1,214. For 2,180: 927. For 896: 576.
3. **Peak torque** = 17.3 + √(13.8² + 0.702 × stiffness × 2.55²), the formula of [joint mechanics](../../specs/joint-mechanics.md), sum 2. For 927: 17.3 + √(190 + 4,233) = 83.8 N·m.
4. **Unseen** = peak ÷ structure stiffness × 0.4 m. For 2,180: 83.8 ÷ 2,180 × 0.4 = 15.4 mm.
5. **Shake** = √(total ÷ 0.702) ÷ 2π. For 1,505: 46.3 rad/s = 7.4 Hz.
6. **Seen share** = structure ÷ (structure + gear). For 2,180: 2,180 ÷ 3,794 = 57%.

**The planned bench lever is stiff up and down but weak sideways.** It is a 12 × 40 mm aluminium bar ([joint mechanics](../../specs/joint-mechanics.md), sum 8). In the swing direction it has 64,000 mm⁴: 207 N/mm, 33,000 N·m/rad, about 1.2 mm unseen. Sideways it has 5,760 mm⁴: 3 × 68,900 × 5,760 ÷ 400³ = 18.6 N/mm. With about 4.4 kg at the hand that shakes at √(18,600 ÷ 4.39) ÷ 2π = 10 Hz, close to the main shake and seen by no angle sensor.

**If the gear is softer, the limb matters less.** At 640 N·m/rad, the low end in our specification, the unseen share with 2,180 falls from 43% to 23%.

## What this would change in our design

1. **Write one new requirement: structure at least 16,000 N·m/rad, clamps included.** That is ten times the gear, so at most about 9% stays unseen. Test: lock the joint, hang 10 N at 0.4 m. The hand may sink at most 0.10 mm relative to the arm hub. This is a design proposal.
2. **Do not use a plain printed tube for a heavy limb.** Print covers and brackets, and let metal or carbon carry the bending. Strength is on another page.
3. **Add the unseen bend to every stop distance,** as its own line. Use 2 mm only once card 1 has passed. Until then write "2 to 15 mm, not measured".
4. **Retune the drive for the real arm before the first test.** See finding 9. A loop within the rule needs about 200 N·m/rad, not 400. That doubles the resting error from 2.7 to 5.4 mm, so it is a trade.
5. **Give "standing still" a number and a time limit** in the stop rules. See finding 10.
6. **Put a small motion chip (accelerometer and gyro) near the hand of the bench arm.** It is the cheapest way to see what both angle sensors miss. For the test only, not as a stop input.
7. **No change to the drive choice.** Every drive has the same blind spot, a custom one too.

## Findings

**1. In a large humanoid the structure at the hip was about as soft as our gear.**
- Value: 4,900 ± 200 N·m/rad on the right hip, 2,180 ± 70 on the left, on the same robot (TALOS). The bend sits where the link narrows, between waist and leg.
- Effect: feet misplaced by about 3 cm on 90 cm legs. Balance errors of about 3 cm nearly vanished once the bend was estimated.
- Source: [arXiv 2210.15205](https://arxiv.org/pdf/2210.15205), sections II-C, VI-B, VI-C. Read directly.
- Type: identified from tests on the real robot, standing on one leg. Confidence: high for that robot, low for carrying it over to ours.
- Affects: [precision](../../guide/precision.md), VIRTUALJOINT. **It is the best evidence against trusting a tube formula.** The two sides also differ 2.2 times, so one measured limb does not describe its twin.

**2. A second legged machine shows the same size of error.**
- Value: about 4 cm of mismatch at the flying foot of the Atalante exoskeleton. When pushed, its rigid controller let it sway for several seconds. A controller that also fed back the bend settled in about one swing.
- Remedy: motion chips on the limbs brought the foot position to about 1 cm.
- Source: [Vigne 2020, RA-L](https://cas.minesparis.psl.eu/~petit/papers/ieeeRAL19/main.pdf), sections II, V; [Vigne, IROS 2020](https://cas.minesparis.psl.eu/~petit/papers/iros2020/main.pdf), sections II, V. Read directly, in extracts.
- Type: measured. Confidence: high for the size. The IROS paper places the bending at the joints, not in the structure (section II), so **it is no evidence about limbs**.
- Affects: ROBOTSTOP, any later leg work.

**3. The one open humanoid we found with this error published moves its feet by centimetres.**
- Value: PANDORA, mostly printed. Its foot appears up to 2 cm wrong when a person pushes the pelvis, and foot estimates vary up to 5 cm while balancing. It has motor and joint sensors, and they do not correct this.
- Source: [arXiv 2407.18558](https://arxiv.org/pdf/2407.18558), sections IV-A and V-A, figs. 6 and 7. Read directly.
- Type: measured. Confidence: high. Joint, gear and link shares are not separated.
- Affects: PACKAGE (choice of limb), any printed leg.

**4. Computed bends of its printed parts are millimetres each.**
- Value: thigh 8.9 mm, shin 4.3 mm, ankle bracket 3 mm, pelvis 2.4 mm, hip bracket 0.41 mm, under 685 N actuator force and body weight. The model used ABS plastic, though the parts are PLA+.
- Source: [Fuge and others, Robotica 2023](https://doi.org/10.1017/S0263574723000395), sections 6.1 to 6.5. Read directly.
- Type: computer stress model by the authors. They leave the comparison with tests to future work. Confidence: medium as an order of size.
- Affects: the same.

**5. In a stiff industrial arm the joints dominate, but the links are not zero.**
- Value, Mitsubishi RV-4FRL: joints 20,800, 24,300 and 21,200 N·m/rad. One structural bend 135,500, about six times stiffer. Joint shakes at 14.8, 19.2 and 38.8 Hz, the structure at 79 Hz.
- That bend is about an axis no joint sensor measures. The authors suspect a fork or a bearing, not a tube.
- Source: [University of Padua, IFIT 2022](https://www.research.unipd.it/retrieve/fbd4ac3c-be56-463c-8844-4ef6f786642e/IFIT%202022%20-%20A%20Modal%20Approach%20for%20the%20Identification%20of%20Joint%20and%20Link%20Compliance%20of%20an%20Industrial%20Manipulator.pdf), tables 3 and 4, sections 3 and 5. Read directly.
- Value, KUKA KR 270, 2.5 kN load: a model of the joints alone explained 84% of the bend. Adding the links explained 95%. Leftover error 0.73 to 0.75 mm against 0.21 to 0.22.
- Source: [ICINCO 2014](https://www.scitepress.org/Papers/2014/50987/50987.pdf), section 4, table 2. Read directly.
- Type: measured (hammer taps; hung loads). Confidence: high for these arms.
- Affects: supports our habit of treating the gear as the main spring, **if** the limb is built like theirs.

**6. No open arm we found has published a measured limb stiffness. One published figure is a computer model.**
- Value: the ARMADA arm, printed in PLA, sinks 1.69 mm under 10 N. With an aluminium elbow part: 1.58 mm. Sideways: 2.85 and 2.24 mm. That is 3.5 to 6.3 N/mm. Our PLA tube gives 5.6 N/mm by hand.
- Source: [arXiv 2502.16908](https://ar5iv.labs.arxiv.org/html/2502.16908), section III-C, fig. 4†.
- Type: computer stress model. Confidence: high that it is a model; reach not stated.
- The Forte arm says its shape was optimised for stiffness but gives no value†. Its PLA figures (2.768 GPa, yield 28.4 MPa) are taken from other work, not measured on the arm ([arXiv 2507.15693](https://arxiv.org/html/2507.15693v1), III-C)†.
- A printed Poppy-type humanoid treats its links as rigid and leaves link stiffness to future work ([ICINCO 2017](https://www.scitepress.org/Papers/2017/64320/pdf/index.html))†.
- Affects: precision-position, line 185.

**7. Two open designs measured the whole chain, and both came out softer than ordered.**
- Value, Blue arm: belt 1,300 N·m/rad, and 1,200 for gears, printed shells and printed coupling together. In a row that is 624 N·m/rad (our sum). With 0.76 kg·m², close to our bench arm, a 6° step overshot by 2.3°, or 28 mm at the hand.
- Source: [arXiv 1904.03815](https://arxiv.org/pdf/1904.03815), section V-C, fig. 7. Read directly. Type: measured.
- Value, Solo leg: 266 N/m measured where 360 was ordered. The authors name friction, soft transmission and position error.
- Source: [arXiv 1910.00093](https://ar5iv.labs.arxiv.org/html/1910.00093), section III-A†. Type: measured.
- Confidence: high for the values. Neither isolates the limb.
- Affects: BENCHDAY. Expect an overshoot of centimetres, not millimetres, from fast steps.

**8. After an ordinary planned stop, a small commercial arm shakes at 6 to 15 Hz.**
- Value: UR5e with 5 kg: 6.7 Hz stretched, 15.0 Hz folded. Damping ratio 0.34 and 0.14. Leftover shake 0.80 to 1.14 m/s². By our sum, 1.11 ÷ (2π × 6.7)² = 0.6 mm.
- Settling took up to 1.05 s. Smoothing the motion order cut the shake by 79 to 89% and added 34 to 74 ms.
- The authors judge the shake by the motion chip at the tool, as the most reliable way without outside cameras.
- Source: [ICINCO 2019](https://www.scitepress.org/Papers/2019/78345/78345.pdf), tables 1 and 2, section 4. Read directly.
- Type: measured, motors holding the arm. Confidence: high. **Not a brake stop:** with a closed brake no motor damps the arm.
- Affects: the planned stop in RECOMMENDATION. Smoothing suits planned moves. It must never delay an emergency brake.

**9. Our position loop is faster than the textbook rule allows for the real arm.**
- Rule: keep a motor-side loop below one third of the shake frequency with the motor locked. Faster is possible only with a controller that knows about the spring.
- Our loop: 400 N·m/rad. With the model's arm, √(400 ÷ 0.308) = 36 rad/s = 5.7 Hz against a limit of 15.1 ÷ 3 = 5.0 Hz. With the bench arm, √(400 ÷ 0.830) = 22 rad/s = 3.5 Hz against 7.4 ÷ 3 = 2.5 Hz.
- To obey: 0.830 × (2π × 2.46)² = about 200 N·m/rad. With the softer hip's stiffness: about 120.
- **Against this:** it is a rule of thumb for good damping, not a stability limit. Gear friction, left out here, adds damping. Blue reports 7.5 Hz with a similar shake frequency (4.6 Hz by our sum), at the price of the overshoot in finding 7.
- Source: [Handbook of Robotics, ch. 11](https://www.diag.uniroma1.it/~labrob/pub/papers/Springer_HB_Robotics_2Ed_Chap_11.pdf), text after eq. 11.23. Read directly. Our values: `joint/outside/data.py`.
- Type: textbook rule and our estimate. Confidence: medium.
- **Feeding back the joint sensor does not cure limb bend.** The limb lies beyond that sensor too. The same chapter warns that sensing on the far side of a spring makes control harder.
- moteus offers no filter for one shake frequency: a search for "notch" and "resonan" in its `docs` and `fw` folders found nothing. Type: code search. Confidence: high for the copy we hold.
- Affects: VIRTUALJOINT, `data.py`, the tuning step.

**10. With the brake closed, the shake may last for seconds.**
- Our model's gear damping is 0.95 N·m·s/rad, marked in the code as our own estimate. For the bench arm the damping ratio is 0.95 ÷ (2 × √(1,614 × 0.702)) = 0.014. Falling to 5% takes 3 ÷ (0.014 × 48) = **4.4 s**.
- Measured on the Mitsubishi arm: 0.021 to 0.034. At our 46 rad/s that gives **1.9 to 3.1 s**.
- After 0.5 s at a ratio of 0.02, 63% of the shake is left.
- Source: `openstack/twin/__init__.py`, `gear_of()`; finding 5, table 3. Type: code reading, others' measurement, our sum. Confidence: low to medium. Play, screwed joints and arm-side bearings will damp more, by an unknown amount.
- Affects: joint mechanics rows 11 and 34. Any rule that waits for stillness could wait for seconds, or store the angle while the arm still moves.

**11. Our simulation cannot show any of this.**
- The hand's position is the joint angle times 0.4 m, so bending is zero by construction.
- Source: `joint/cases/scoring.py`, `score()`. Type: code reading. Confidence: high.
- **One reassurance:** limb bend cannot by itself trip the rule that compares motor and joint angle. Both sensors sit before the limb.
- Affects: every millimetre figure in VIRTUALJOINT.

**12. Structural shake did limit a research humanoid, but we could not read the numbers.**
- The LOLA team says vibration of the structure limits further control gains, and redesigned the torso after hammer tests.
- Source: abstracts and search extracts only ([TUM record](https://portal.fis.tum.de/en/publications/experimental-analysis-of-structural-vibration-problems-of-a-biped/fingerprints/)). Frequencies: **unverified**. The university's server refused us.
- Type: the authors' statement. Confidence: medium.

## Contradictions with our pages

| File, line | It says | The source or sum says |
|---|---|---|
| [precision-position](../../guide/precision-position.md) 185 and 187 | ARMADA "bends 1.6 to 2.9 mm under 10 N", type "measured; the bending may be calculated" | It **is** calculated: a computer stress model (finding 6) |
| [precision](../../guide/precision.md) 31 | Link bending 0.31 mm | That is a smooth tube alone, without hub or clamp. With a structure like the softer TALOS hip: 3.2 mm. The page should say "tube only" |
| [joint mechanics](../../specs/joint-mechanics.md) 48 (row 11) | "The ring lasts 0.157 s" | 0.157 s is **one swing** (its own sum, line 174). The shaking may last 2 to 4 s (finding 10) |
| Same page, 81 and 166 | Judge or store the angle after 0.5 s "of standing still" | No speed is given that counts as still. After 0.5 s about 63% of the shake may remain |
| [OPEN-PATH](../../../OPEN-PATH.md) 103 | Bending is left out "until a real limb shows they matter" | The narrow hip links of TALOS have shown it (finding 1). In PANDORA joints and links are not separated, and Atalante bends at its joints. For a metal limb of ours it is still open |
| `joint/outside/data.py`, `KP = 400.` | One stiffness for the light and the heavy arm | 1.4 times the rule of thumb with the bench arm (finding 9) |

**Agreement:** our sums reproduce the 0.31 and 7.7 mm of the precision pages, and the 7.6 Hz (131 ms) of [true arm](../../followup/true-arm.md).

## What remains unknown

- **Stiffness of any real limb of ours,** clamps and hub included. No limb is drawn.
- **Sideways bend and twist of the limb.** No joint sensor sees them in any position. Only the bare bench lever is estimated above; twist is not.
- **Damping after a brake stop.** We found no published test of a small geared arm with its brake closed.
- **Hand movement after an emergency stop, against the joint angles.** Two searches found no published comparison in millimetres.
- **A stretched arm of 0.8 m with several joints.** Its shake will be slower than 5 to 7 Hz. We did not work it out.
- **Limb stiffness of OpenArm, Reachy 2, AR4, PAROL6, Berkeley Humanoid Lite, Bolt.** Three searches with these names found none. We did not open their repositories.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. How stiff is the limb with its clamps?**
- Why: it decides between 2 and 15 mm.
- Method: unpowered limb bolted to a bench by its own hub. Hang 5, 10 and 20 N at 0.4 m. Read a dial gauge at the hand and another at the hub. Repeat sideways.
- Expected at 10 N: 0.07 mm for the smooth tube, 0.7 mm at 2,180 N·m/rad, 1.8 mm for PLA.
- Changes our minds: over 0.10 mm at 10 N, or a hand that does not return.
- Load: hardware, small. **Priority: high,** before any limb is copied.

**Card 2. At what frequency does it shake, and for how long?**
- Why: tuning, stop rules and peak torque all use it.
- Method: arm hanging, supply off, brake closed. Tap the arm with a soft mallet from outside its swing. Record a motion chip at the hand and the joint sensor together.
- Expected: 4.6 to 7.6 Hz. Down to 5% in 2 to 4 s. A 1 mm shake at 7.4 Hz reads 2.1 m/s².
- Small taps may stay inside the gear's play, so repeat with a side load.
- Changes our minds: below 5 Hz (softer than thought), or gone within 0.5 s (finding 10 falls).
- Load: hardware, small. Priority: high.

**Card 3. Does a bending limb change the simulated stop?**
- Method: add one spring, 22,300, 4,900 and 2,180 N·m/rad, between joint and hand mass. Repeat the freeze and planned stops with the bench arm.
- Expected: peak torque down 3, 11 and 20%. Hand swing up by 1, 5 and 10 mm at 2 rad/s.
- Changes our minds: a new false stop, or over 25 mm extra.
- Load: heavy. Priority: medium, after card 1.

**Card 4. Is 400 N·m/rad too stiff for the bench arm?**
- Method: simulation, 6° step and a stop, with 120, 200 and 400 N·m/rad, soft and stiff gear, play of 10 and 35 mrad.
- Expected: 400 rings visibly, 200 settles in few swings but rests twice as far off.
- Changes our minds: 400 overshoots by less than 10%. Then keep it.
- Load: light to heavy, depending on the number of machines. Priority: high, because it costs nothing.

## Sources opened

† means read through a summarising page reader. The rest was read as extracted text, in the parts named.

| Source | What we read |
|---|---|
| [arXiv 2210.15205](https://arxiv.org/pdf/2210.15205), TALOS | Hip model, stiffness identification, both walking tests |
| [Vigne 2020](https://cas.minesparis.psl.eu/~petit/papers/ieeeRAL19/main.pdf) and [IROS 2020](https://cas.minesparis.psl.eu/~petit/papers/iros2020/main.pdf), Atalante | Extracts on mismatch, estimator error, oscillation |
| [arXiv 2407.18558](https://arxiv.org/pdf/2407.18558), PANDORA | Section IV-A, V-A |
| [arXiv 2411.11734](https://arxiv.org/html/2411.11734v1), PANDORA joint control | † First 100,000 characters. No stiffness or shake frequency of the printed limbs |
| [Robotica 2023](https://doi.org/10.1017/S0263574723000395), PANDORA lower body | Section 6 |
| [IFIT 2022](https://www.research.unipd.it/retrieve/fbd4ac3c-be56-463c-8844-4ef6f786642e/IFIT%202022%20-%20A%20Modal%20Approach%20for%20the%20Identification%20of%20Joint%20and%20Link%20Compliance%20of%20an%20Industrial%20Manipulator.pdf), Mitsubishi | Pages 1 to 8 |
| [ICINCO 2014](https://www.scitepress.org/Papers/2014/50987/50987.pdf), KUKA | Section 4, tables 1 and 2 |
| [ICINCO 2019](https://www.scitepress.org/Papers/2019/78345/78345.pdf), UR5e | Introduction, tables 1 and 2, section 4 |
| [arXiv 1904.03815](https://arxiv.org/pdf/1904.03815), Blue | Section V |
| [arXiv 1910.00093](https://ar5iv.labs.arxiv.org/html/1910.00093), Solo | † Section III |
| [arXiv 2502.16908](https://ar5iv.labs.arxiv.org/html/2502.16908), ARMADA | † Sections III-C, IV |
| [arXiv 2507.15693](https://arxiv.org/html/2507.15693v1), Forte | † Sections III-C, V |
| [ICINCO 2017](https://www.scitepress.org/Papers/2017/64320/pdf/index.html), Poppy type | † Stiffness model |
| [Handbook of Robotics, ch. 11](https://www.diag.uniroma1.it/~labrob/pub/papers/Springer_HB_Robotics_2Ed_Chap_11.pdf) | The loop-speed rule, eq. 11.56, parts on link bending |
| [arXiv 2508.17684](https://arxiv.org/html/2508.17684v1), MEVITA | † No stiffness given |
| [arXiv 2610.41702](https://arxiv.org/pdf/2610.41702), motion chips on long hydraulic links | Extracts. Links of 3.6 to 4.5 m, too unlike ours to use |
| [PMC7764711](https://pmc.ncbi.nlm.nih.gov/articles/PMC7764711/), 1.5 kg toy humanoid | † Its shake comes from the gyro loop, not the structure. Not used |
| Our files | The five start pages, `data.py`, `scoring.py`, `gear_of()`, true arm, EVIDENCE-MECHANICS |

**Could not open:** the LOLA papers and theses at mediatum.ub.tum.de (automated access refused) and their TUM record (403); the LOLA force-control paper at SAGE (403); a thesis on a printed arm at theseus.fi (403), whose 25 Hz is a computed value seen only in a search extract and not used.
