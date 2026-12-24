# Which motions tell a joint's numbers apart

> **Read first:** this is the first draft of the research. The [report](REPORT.md) and the [count of second opinions](SECOND.md) correct it and win where they differ. Fallen there: the gentle sweep in place of quick strokes, the one-minute minimum and the locked push for play.

**No single motion does it. Use four short tests, each of which hides all but one or two numbers:** the bare motor, a weighed arm moved slowly both ways, a gentle sweep of rising speed, and a push against a locked output. Published work that skipped this order found wrong numbers that still copied the recorded motion well.

**A good match is not proof.** In one study two sets of numbers matched the recording equally well, and one set was far off ([F1](#findings)). In another the "motor inertia" of a real leg came out four times too high, probably mostly because the leg itself had been modelled too light (F3).

**Three things we would change:**

1. **Swap most of our quick strokes for a gentle sweep** of ±0.1 rad from 0.1 to 3 Hz, arm hanging. By hand it reaches two thirds of the acceleration with a tenth of the motion energy.
2. **Record for at least a minute.** Our bench plan moves for about 6 s. Our own calibration page says 5 s was not enough on servos.
3. **Measure delay on its own first.** By hand, 3 ms of unnoticed delay in the drive's own speed signal makes the rotor look 36% too light. A late order makes it look too *heavy* ([review](REVIEW.md#the-delay-sum)).

Nothing here argues for a custom drive. These limits come from mechanics and sensors, not from the drive.

Written 2026-12-23. **We measured nothing and ran nothing.** Project numbers are estimates or simulation, and sums are by hand.

## Words

- **Excitation:** a motion chosen because it makes the unknown numbers visible.
- **Rotor inertia, as felt at the joint** (simulators say *armature*): how hard the spinning rotor is to speed up. It grows with the gear ratio squared.
- **Dry friction** does not depend on speed. **Speed friction** grows with speed. **Load friction** grows with the torque carried.
- **Torque per ampere (Kt):** how hard the motor pushes for each ampere.
- **Chirp:** a back-and-forth motion that gets steadily faster.
- **Fourier motion:** a repeating motion made of a few added sine waves.
- **Base parameters:** the combinations of masses and inertias that motion can reveal. The single values behind them stay hidden.
- **CMA-ES:** a search that tries many sets of numbers in a simulator and keeps the best.
- **Held-out data:** recordings that the fit never saw.

## What each test can and cannot separate

Our joint, by hand: rotor at the joint 5.688e-4 kg·m² × 15² = **0.128 kg·m²**, arm **0.180**, together **0.308**.

| Mixed up | Why | What separates them |
|---|---|---|
| Kt with every torque number | Without a known load, all of them can be scaled together (F2) | A weighed load |
| Rotor with arm inertia | Both resist acceleration in the same way (F3) | Spin the bare motor, or put a torque sensor between gear and arm |
| Rotor with delay | A late speed signal acts like negative inertia ([sum](#hand-sums)) | Measure delay first, with a step on a resting joint (F6) |
| Dry with speed friction | At one speed they are one number | Many speeds, both directions |
| Dry with load friction | At one load they are one number | Several loads. A weighed arm swept through its angles gives many |
| Kt with uneven friction | The up-and-down average only cancels friction that is equal both ways (F6) | Torque sensor, or the bare-motor test |
| Friction with load at rest | A still gear can hold a range of loads | Nothing on the motor side (F6). It needs a force sensor |
| Play with stiffness | Both let the output lag | Small push for play, large push for stiffness (F9) |
| Drive gains with inertia and speed friction | They scale together (F2) | Do not fit the gains. Read them from the open drive |

## What it would change in our design

1. **Fixed order on the bench.** Delay, bare motor, slow both ways, sweep, locked push. Each step fixes numbers that the next one needs.
2. **Sweep in place of quick strokes.** See the [sums](#hand-sums). Keep one quick stroke as the held-out test.
3. **Stop the sweep at 3 Hz on this joint.** At 10 Hz a gear with half our assumed stiffness would be close to resonance.
4. **At least 60 s in all, in two recordings.** Fit on one, score on the other, and use other drive settings for the second (F3).
5. **Add slower strokes.** Our "slow" strokes run at 1.4 and 2.6 rad/s. Friction near standstill needs strokes well under 0.5 rad/s too.
6. **Weigh and swing the bare arm** before it goes on the gear. That removes the arm from the fit.
7. **Do not trust a fit's own error bars.** Compare two methods (F5).
8. **On a whole robot, hang it up and move the legs in the air.** Then add one known weight and repeat. Without a sensor after the gear, accept that rotor and leg inertia arrive as a sum unless the rotor was measured before assembly.
9. **Do not buy or write a clever motion planner first.** On real hardware its gain over ordinary walking commands was small (F1).

## Hand sums

**Sweep against our quick strokes.** The strokes go 1.2 rad in 0.36 s along a smooth curve (`independent/commercial/studies/benchday/steps.py`, `fast`). These are planned values.

| | Quick strokes | Sweep, ±0.1 rad at 3 Hz |
|---|---:|---:|
| Peak speed | 1.875 × 1.2 ÷ 0.36 = 6.25 rad/s | 0.1 × 18.85 = 1.89 rad/s |
| Hand speed, 0.4 m out | 2.5 m/s | 0.75 m/s |
| Peak acceleration | 5.77 × 1.2 ÷ 0.36² = 53 rad/s² | 0.1 × 18.85² = 35.5 rad/s² |
| Rotor torque at the joint | 6.8 N·m | 4.5 N·m |
| Motion energy, ½ × 0.308 × speed² | 6.0 J | 0.55 J |
| Lift energy, 17.28 × (1 − cos angle) | 6.5 J at 0.9 rad | 0.09 J |

The sweep shows 35.5 ÷ 53 = 67% of the acceleration with 0.55 ÷ 6.0 = 9% of the motion energy. It also keeps the arm within 6° of hanging. Its weak point is play: 30 mrad would be 15% of the 200 mrad travel.

**Current for the sweep:** 0.308 × 35.5 = 10.9 N·m, divided by 15 × 0.0817 N·m/A = 8.9 A. Friction adds less than 1 A. Gravity helps here rather than adding.

**Why 3 Hz.** Seen from the motor, the arm feels heavier by 1 ÷ (1 − (f ÷ f₀)²), where f₀ = √(stiffness ÷ arm inertia) ÷ 2π.

| Gear stiffness | f₀ | Arm feels heavier at 3 Hz | Rotor error if ignored | At 10 Hz |
|---:|---:|---:|---:|---|
| 1,614 N·m/rad (assumed) | 15.1 Hz | 4% | 0.0074 ÷ 0.128 = 6% | 1.8 times |
| 807 (our low end) | 10.7 Hz | 9% | 12% | about 8 times, near resonance |

**Delay against rotor.** Our speed gain at the joint is 1.4 × √(400 × 0.308) = 15.5 N·m·s/rad. A delay T in the speed signal lowers the apparent inertia by 15.5 × T.
- 1.8 ms, the age our kit assumes for a speed reading: 0.028 kg·m², or 22% of the rotor.
- 3 ms: 0.047, or 36%.
- This holds when a simulator replays *commands*. A fit on *measured* current avoids it, but still needs current and angle on one clock.

**Rotor from a total, without a sensor after the gear.** Worst-case error of the rotor = (0.308 × Kt error + 0.180 × arm error) ÷ 0.128.
- Kt 2% and arm 3%: (0.0062 + 0.0054) ÷ 0.128 = **9%**.
- Kt 10% and arm 3%: (0.0308 + 0.0054) ÷ 0.128 = **28%**.

**Uneven gear friction and Kt.** Suppose a gear passes 88% of the torque in both directions of power flow. Up needs 1 ÷ 0.88 = 1.136 of the load, down 0.88. The average is 1.008, so Kt reads 0.8% off. If it passes 88% up and 80% down, the average is 0.968, 3% off.

**Swinging the bare arm.** Frequency = √(17.28 ÷ 0.18) ÷ 2π = 1.56 Hz. Twenty swings take 12.8 s. A 0.2 s timing error is 1.6%, so 3% in inertia.

## Findings

**F1. A motion that mixes parameters gives a good match and wrong numbers.**
- Value: on a two-number test system, both motions matched to the noise floor. Only the one that alternated between fast changes and steady speed found the true numbers. The other also predicted new motion worse.
- In simulation of a quadruped with 50 unknowns, average error fell from 10.3% to 7.3% of the search range when motions were chosen to separate parameters. With 68 unknowns on a humanoid it fell from 3.7% to 1.3%.
- **Evidence against clever planning:** on the real humanoid, prediction cost fell 14.4% against the untuned model. Ordinary commands already gave 11.9%, and the older "most information" method only 10.0%. The authors report limited gains in control.
- Source: [arXiv 2610.10905](https://arxiv.org/abs/2610.10905), sections IV-A, V-A to V-C, Tables I and IV.
- Type: simulation, plus one real robot scored on prediction only. The real robot had no known true values.
- Confidence: high for the principle, which also follows from algebra. Medium for the sizes.
- Affects: [CALIBRATION](../../CALIBRATION.md), [BENCHDAY](../../topics/BENCHDAY.md).

**F2. Motor-side data in the air fixes only ratios.**
- Value: scaling inertia, damping and both drive gains together leaves the motion unchanged. The authors therefore take the gains as known.
- A second group fitting a small servo met the same mix-up between stiffness and inertia once the drive hit its torque limit. It narrowed the allowed stiffness to cope.
- Source: [arXiv 2509.06342](https://arxiv.org/abs/2509.06342), section 2.2, Eq. 7. [arXiv 2610.02728](https://arxiv.org/abs/2610.02728), appendix A.
- Type: algebra, and a report from practice.
- Confidence: high. **Our reading:** with moteus the gains are known in the drive's own N·m, so a Kt error scales everything fitted. A weighed load removes that freedom.
- Affects: [FIRSTJOINT](../../topics/FIRSTJOINT.md) step 12, `servo.pid_position` settings.

**F3. The best-documented recipe for legs: hang the robot, sweep all joints for 20 to 60 s, fit with CMA-ES.**
- Unknowns: 4 per joint (inertia, speed friction, dry friction, angle offset) plus one delay. That is 49 for 12 joints.
- Sweep: from 0.1 Hz to 2 Hz on ANYmal, 8 Hz on the hung Tytan, 10 Hz on a small robot. About 20 s of encoder data was enough for a fit. The search took 10 to 24 h on one graphics card.
- Accuracy on a single bench drive: inertia within 2% for the rotor alone, 6% with a holder, 15% with a weight on a lever.
- **Accuracy on a leg was much worse.** One hip fitted 0.106 kg·m² where 0.025 was expected. A swing test then found the thigh at 0.079 ± 0.032 kg·m² against 0.023 in the drawing. That is 0.056 of the 0.081 gap, or about 70%.
- The match held when the drive gains were raised from 60 to 145 N·m/rad.
- Not fitted: Kt, load friction, play, stiffness.
- Source: [arXiv 2509.06342](https://arxiv.org/abs/2509.06342), sections 2.1, 2.2, 3.2, 4.1, appendix C, Tables 5 and 6.
- Type: measured. Confidence: high for the recipe. Medium for the inertia split, because the swing test's own error is 40%.
- Affects: [robots.md](../reality/robots.md) card 1, the whole-robot plan.

**F4. Kt needs a known weight, and labels are off by about 9%.**
- Method: run the same motion empty and with a weighed load, then solve for all numbers together.
- Value: on a six-joint Stäubli RX-90, four corrections came out at 0.92, 0.95, 1.10 and 0.87 of the controller's own values. The 95% ranges were ±8.7, 3.7, 3.3 and 5.5% (from Table 4, our division).
- Check: a second load of 4.275 ± 0.050 kg was then read as 4.34 kg, 1.5% high.
- Limit: a 7 kg weight was too small to calibrate the two wrist joints. **The weight must load the joint you calibrate.**
- Source: [Gautier and Briot, CDC 2011](https://skoge.folk.ntnu.no/prost/proceedings/cdc-ecc-2011/data/papers/0663.pdf), section IV, Tables 3 to 5.
- Two more cases. A UR10 study needed the same payload step and could only find combined values for its last two joints ([arXiv 2502.11940](https://arxiv.org/abs/2502.11940), section III-D). A servo arm used 1.3 times the catalogue Kt, with no torque check ([arXiv 2605.15949](https://arxiv.org/abs/2605.15949)).
- Type: measured. Confidence: high for the need, medium for 9% as a typical size.
- Affects: `kt_share` ±10% in `studies/firstjoint/predict.py`. This supports that range.

**F5. A fit's own error bars can be far too small.**
- Value: on one Panda arm, two methods gave the same inertia combination as 0.0292 and 0.0204 kg·m². Their stated deviations were 0.37% and 2.4%. The values differ by 30%.
- Large terms agreed well: the biggest gravity term read −3.103 and −3.136, 1% apart.
- The first set and one from a third method predicted torque about equally well on ten new motions. Squared errors ran from 0.03 to 1.03 (N·m)², so 0.16 to 1.0 N·m RMS. The 0.0204 set was not scored there.
- Motion: five sine waves per joint, base frequency 0.075 Hz, 21 s, 20,544 samples. The arm has a torque sensor in every joint.
- Source: [Panda supplement](https://panda-safe-hrc.readthedocs.io/en/latest/_downloads/af8082ee8504cc070ab037e7f5ef0641/PandaDynamicIdentification_SupplementaryMaterial.pdf), sections II to III, Tables II to IV.
- Type: measured. Confidence: high. The maker publishes no true values, so we cannot say which method was right.
- Affects: stated ranges in BENCHDAY lines 198 to 207.

**F6. Peeling the numbers off one at a time works with only commands and encoders.**
- Order: hold still poses, reached from both sides, and average them for gravity. Then measure delay from the start of motion after a step on a resting joint. Then fit inertia, using sums over time instead of noisy accelerations. Friction comes last.
- Value: position error at the tip fell from 10.8 to 0.86 mm on a Franka arm and from 9.0 to 0.75 mm on a small servo arm. The scored runs lasted 46 to 147 s. We did not find how much motion the fit itself used.
- The authors state that delay and inertia are coupled in motion, which is why delay goes first.
- They also state that at rest, friction and outside load cannot be told apart from commands and angles.
- Limit: link masses from drawings, or a known load, set the scale. Uneven friction stays in the friction part.
- Source: [arXiv 2612.10060](https://arxiv.org/abs/2612.10060), section III-B, Tables I and II.
- Type: measured, scored on held-out motion. Confidence: medium. It is a preprint of 6 December 2026 that nobody else has repeated, and it scores position, not torque.
- Affects: FIRSTJOINT step 12. It agrees with [SECOND](../reality/SECOND.md) change 1.

**F7. Friction models need many loads and speeds. About ten minutes of data was used per servo.**
- Protocol: a weight on a lever, four motions: growing frequency, slow swings with small fast ones on top, slow raise and lower, and lift then let go. About 100 recordings of 6 s with three to five weights and four drive gains.
- Value: the best model cut angle error 1.5 to 2.9 times against dry plus speed friction. Three repeat fits gave the same numbers.
- Warning: the richest model won on the single joint and lost on one real arm. The authors suspect overfitting.
- Source: [arXiv 2410.08650](https://arxiv.org/abs/2410.08650), sections III to V, Table I. Our [actuators page](../reality/actuators.md) covers its accuracy.
- Type: measured, 25% held out. Confidence: high for these servos, low for our planetary gear.
- **Safety:** the "let go" motion drops a loaded lever. Do not copy it on our joint.
- Affects: BENCHDAY step 6.

**F8. On a biped, known added inertia separated Kt from rotor inertia. The real rotors were up to 26% lighter than the maker's sheet said.**
- Method: connect different known pulleys to the same motor, and fit each time. Kt and rotor then have different fingerprints.
- Value: rotor inertia came out at 0.93, 0.74, 0.93 and 0.76 of the maker's sheet. The matching left and right joints agreed within 3%.
- Motion: steps of rising frequency from 0.5 to 50 Hz, ten periods each. The body was fixed and the springs were blocked, then added back later with separate still tests.
- Source: [Park and others, MABEL](https://grizzle.robotics.umich.edu/files/SysIDMABEL_TRO_2010.pdf), section IV, Tables III and IV.
- Type: measured, using pulley inertias from drawings. Confidence: medium. The motors were custom wound.
- Affects: our motor inertia estimate, which spans 17% below to 43% above its middle value (`independent/commercial/joint/outside/data.py`).

**F9. Play and stiffness come from a locked output, not from sweeps.**
- Value: compound planetary gears were loaded slowly to ±2 N·m for play and ±20 N·m for stiffness, three times at three output angles. Play read 0.213 ± 0.014° and 0.311 ± 0.004°.
- A second group used both encoders and a small slow motion with no load: 0.59° for one stage, 2.6° for a compound gear.
- Finding play from the motor side alone gave 19.3 and 23.6 mrad against 19.05 with two encoders. So one of two tries was 24% high.
- Source: [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), section on backlash and stiffness. [arXiv 2510.07197](https://arxiv.org/abs/2510.07197), backlash test. [arXiv 1802.06246](https://arxiv.org/abs/1802.06246), sections 4.2 and 4.4.
- Type: measured. Confidence: medium. These are other gears, two of them research builds.
- Affects: BENCHDAY steps 4 and 6. Our brake sits before the gear, so it cannot lock the output. That needs a clamp on the arm.

**F10. Friction spoils small sweeps, and strong sweeps can damage a gear.**
- Value: on an industrial arm, small mixed sines worked only on top of a steady turning speed, which keeps the joint from stopping. They took 10 × 5 repeats. Strong chirps reached the wanted torque after 6 rounds of adjusting.
- The authors warn that high amplitudes may damage the robot and must be chosen with care.
- Source: [DLR preprint](https://elib.dlr.de/91416/1/MSSP_FRF_Estimate.pdf), sections 5 to 8.
- Type: measured on one arm, plus simulation. Confidence: high for the trade-off.
- Affects: sweep amplitude. Our 0.61 N·m of fixed friction is 14% of the rotor's 4.5 N·m at 3 Hz. At 0.3 Hz it is 13 times larger than the rotor's part.

**F11. Constraints that keep masses physical make small data sets usable.**
- Value: one Cheetah 3 leg, swung in the air, was fitted from 10,000 samples at 1 kHz, so 10 s. On the next 10 s it erred by 1.48, 1.69 and 1.16 N·m RMS. Its dry friction was 3.12, 1.25 and 0.95 N·m.
- The model treated three links and three rotors as six bodies, with friction. The worst miss came while a joint stood still.
- On a Spot standing and walking, 10,000 samples at 100 Hz gave joint errors of 1.0 to 3.9 N·m on held-out crawling and 1.3 to 4.2 on walking. A neural network erred by 3.3 to 8.6 on walking.
- Source: [arXiv 1701.04395](https://arxiv.org/abs/1701.04395), section VI. [arXiv 2409.09850](https://arxiv.org/abs/2409.09850), section V, Table II.
- Type: measured. The Cheetah's torque is the *commanded* one, and Spot's comes from its own sensors. Confidence: high.
- Affects: any later whole-robot fit.

**F12. A wrong picture of the mechanism cannot be fixed by better data.**
- Value: on a quadruped whose knee is driven through a linkage, knee torque errors were about ten times too large until the linkage itself was modelled. The paper gives no figures in N·m.
- Source: [arXiv 2602.16358](https://arxiv.org/abs/2602.16358), section IX-F.
- Type: measured. Confidence: medium, because only plots are given.
- Affects: any joint of ours with a belt, linkage or tendon.

**F13. Fitting on walking data can hide errors in the wrong place.**
- Value: with a 4.7 kg load on a quadruped, the fitted body inertia rose more than the load can explain. The authors suspect mixed-up parameters. Even so, real task errors fell by 27 to 63% against an untuned model.
- Source: [arXiv 2505.14266](https://arxiv.org/html/2505.14266), appendix A.5 and Table 9 for the fitted numbers, results for the task errors.
- Type: measured. Confidence: medium. **It cuts both ways:** wrong numbers can still make a better controller for the same kind of motion. They are unsafe for stop distances, which are a different motion.
- Affects: [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) stop predictions.

**F14. Free tools now do the fitting, and none designs a safe motion for you.**
- MuJoCo ships a fitting toolbox. It fits any model number, sensor delays included, and reports confidence ranges. Its page says nothing on choosing motions.
- NVIDIA's Isaac Sim documentation advises varied speeds and reversals, several amplitudes, a held-out part, narrow bounds and low limits first on hardware.
- Source: [MuJoCo sysid page](https://github.com/google-deepmind/mujoco/blob/main/python/mujoco/sysid/README.md). [Isaac Sim guide](https://docs.isaacsim.omniverse.nvidia.com/6.3.0/robot_setup/ext_isaacsim_robot_setup_sysid.html).
- Type: makers' documentation. Confidence: high that they exist. We did not try them, and did not check Isaac Sim's licence.
- Affects: tool choice. F5 applies to their confidence ranges too.

## Safety limits found

**No paper we opened gives a full safety procedure for these motions.** What they do state:

| Limit | Value | Source |
|---|---|---|
| Top frequency, large legged robot | 2 Hz on ANYmal, 8 Hz on hung Tytan | F3 |
| Sudden random steps | Small robot only, to spare the gears | F3 |
| What broke | A lever, at high gain and high weight | F3 |
| Joint, speed and torque limits built into the motion | Yes | F12, and [arXiv 2401.16566](https://arxiv.org/abs/2401.16566), which adds self-collision |
| Travel cap | ±45°, for torque margin and to clear the desk | [arXiv 2605.15949](https://arxiv.org/abs/2605.15949) |

**For our joint** the rules of FIRSTJOINT and BENCHDAY stay in force: nobody within reach of a powered joint, brake and silence tests before any raised motion. **The maker's `utils/measure_inertia.py` is for a free motor only.** It pushes with rising torque, holds no position and ignores position limits. It also does not subtract friction, so it reads high. [Clamp and supply](../procedures/clamp-and-supply.md) (not yet approved for use) step C6 already says not to use it, and gives a gentler method that does subtract friction.

## Contradictions with our pages

| Where | It says | What we found |
|---|---|---|
| `CALIBRATION.md` 122, against `studies/benchday/steps.py` 67 to 72 | "One minute of varied motion" is enough and five seconds is not | The kit's strokes last about 3.9 s (slow) plus 2.2 s (quick), so **6 s**. The kit has a torque sensor and the servos did not, so it may need less. Nobody has shown that |
| `topics/BENCHDAY.md` 37 | "Slow strokes" show friction | They run at 1.4 and 2.6 rad/s. Published friction tests include much slower motion and holds (F6, F7) |
| `topics/BENCHDAY.md` 198 | Torque per ampere within ±1.7% | Simulation. The published field method reached ±3.3 to 8.7% (F4). The kit uses more instruments, but expect worse than 1.7% |
| `topics/BENCHDAY.md` 199 | Rotor inertia within ±10.6% | Believable with the torque sensor in place. Without it, 9 to 28% by our sum |
| `topics/FIRSTJOINT.md` 257 | No step measures the rotor's inertia | Still true. A bare-motor push or a sweep would. `library/reality/robots.md` line 35 asked for this first |
| `library/reality/robots.md` card 1 (246 on) | One sweep gives rotor, both frictions and delay "after subtracting the arm" | Only if Kt is known to about 2% and the arm to 3%. Delay must be in the fit, and is better measured first: 3 ms left out of a fit on commands makes the rotor read about 38% high |
| `library/reality/SECOND.md` change 2 | Spin the bare motor for its drag | Agrees. **Use the same spin for rotor inertia** |

## What remains unknown

- **Any of this on a moteus drive with a planetary gear.** Two general searches found no such published identification. That is a short search, not proof.
- **How uneven our gear's friction is between lifting and lowering.** The maker publishes no figure. One paper on another planetary gear shows both directions only as plots.
- **How long a recording our joint needs.** Published figures run from 10 s to 10 minutes, for different numbers of unknowns.
- **Whether temperature or wear moves the numbers faster than we can measure them.** The recipe in F3 lists both as open.
- **How far play up to 30 mrad spoils a ±0.1 rad sweep.** Card 1 asks this.
- **Whether better numbers improve stop predictions.** Every source scores tracking or walking. None scores a brake stop.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**1. Sweep against quick strokes in the rehearsal**
- Question: does a 60 s sweep find rotor, friction and play as well as the quick strokes?
- Why: it would cut motion energy about elevenfold on the first real joint.
- Method: the existing blind kit, 20 healthy and 20 "other form" machines, play 2 to 30 mrad. Same fits, same marks.
- Expected by hand: rotor within 10% up to about 15 mrad of play, worse above.
- Would change our minds: rotor error over 15% on healthy machines, or friction worse than today.
- Load: heavy. Priority: **high**.

**2. Which numbers move together?**
- Question: for each test, which pairs of parameters are nearly the same in their effect?
- Why: it shows the weak pairs before any hardware exists.
- Method: change each parameter by 1% in the simulator, record the change in current and angle, and compare the changes pair by pair. Do it for slow strokes, quick strokes and sweep, with and without the torque sensor.
- Expected by hand: without the sensor, rotor and arm inertia almost coincide below 3 Hz. With replayed commands, delay and rotor overlap strongly.
- Would change our minds: rotor and arm clearly separate without a sensor.
- Load: light. Priority: **high**.

**3. Plant a delay**
- Question: does the kit notice 1, 3 and 7.5 ms of extra delay, or does it blame the rotor?
- Why: 7.5 ms was fitted on two real robots (F3).
- Method: add the delay to hidden machines, then run the unchanged fits.
- Expected by hand (corrected): with commands replayed, rotor high by about 12, 38 and 100%. With measured current, almost no change.
- Would change our minds: a rotor error over 10% even with measured current.
- Load: light to heavy. Priority: medium.

**4. Swing and weigh the arm alone**
- Question: what are the arm's true weight torque and inertia?
- Why: every other number leans on them.
- Method: arm off the gear, on a plain bearing, unpowered. Weigh it at a known radius. Time 20 small swings, five times.
- Expected by hand: 1.56 Hz, 12.8 s for 20 swings, inertia within about 3%.
- Would change our minds: more than 5% from the drawing.
- Load: hardware, no power. Priority: **high**.

**5. Bare motor: drag and rotor in one spin**
- Question: what are drag and rotor inertia without a gear?
- Why: it removes the largest mix-up before the gear is fitted.
- Method: step C6 of [Clamp and supply](../procedures/clamp-and-supply.md) (not yet approved for use), with its limits, on a clamped motor with a guard. Repeat with a disc of known inertia, which also checks Kt (F8).
- Expected by hand: about 5.3e-4 kg·m² for the motor alone. At 0.05 N·m that is 0.05 ÷ 5.3e-4 = 94 rad/s², less drag.
- Would change our minds: outside 4.4e-4 to 7.6e-4, our present range for the motor alone.
- Load: hardware. Priority: **high**.

**6. One hung leg, twice**
- Question: how far off are rotor and leg inertia on an assembled leg?
- Method: robot hung, nobody within reach. Sweep each joint gently, then repeat with a known weight on the foot. Fit once with the rotor fixed from card 5 and once free.
- Expected: the free fit moves drawing errors into the rotor, as in F3.
- Would change our minds: both fits agree within 10%.
- Load: hardware, much later. Priority: low.

## Sources opened

"Text" means we read the paper's own extracted text in the sections named. "Page tool" means a tool read the page and answered our questions, so details carry a little more risk.

| Source | How | What we read |
|---|---|---|
| [2610.10905](https://arxiv.org/abs/2610.10905) separating motions | Text | Introduction, method start, all results |
| [2509.06342](https://arxiv.org/abs/2509.06342) legged recipe | Page tool, three passes | Method, results, Tables 5 and 6, appendices |
| [2612.10060](https://arxiv.org/abs/2612.10060) ActuatorTwin | Text | Whole paper |
| [CDC 2011 paper 0663](https://skoge.folk.ntnu.no/prost/proceedings/cdc-ecc-2011/data/papers/0663.pdf) drive gains | Text | Method, case study, tables |
| [Panda supplement](https://panda-safe-hrc.readthedocs.io/en/latest/_downloads/af8082ee8504cc070ab037e7f5ef0641/PandaDynamicIdentification_SupplementaryMaterial.pdf) | Text | Tables I to IV |
| [1701.04395](https://arxiv.org/abs/1701.04395) Cheetah leg | Text | Section VI |
| [2409.09850](https://arxiv.org/abs/2409.09850) Spot | Text | Sections IV to VI |
| [MABEL](https://grizzle.robotics.umich.edu/files/SysIDMABEL_TRO_2010.pdf) | Text, in extracts | Sections I, III, IV, conclusions |
| [2410.08650](https://arxiv.org/abs/2410.08650) servo friction | Page tool and text extracts | Protocol, Table I, results |
| [2611.24142](https://arxiv.org/abs/2611.24142), [2510.07197](https://arxiv.org/abs/2510.07197), [1802.06246](https://arxiv.org/abs/1802.06246) play | Text, in extracts | Play and stiffness tests only |
| [DLR preprint](https://elib.dlr.de/91416/1/MSSP_FRF_Estimate.pdf) | Text, in extracts | Sections 5 to 8 |
| [2610.02728](https://arxiv.org/abs/2610.02728) small quadruped | Text, one extract | Servo fitting appendix |
| [2505.14266](https://arxiv.org/abs/2505.14266), [2502.11940](https://arxiv.org/abs/2502.11940), [2602.16358](https://arxiv.org/abs/2602.16358), [2605.15949](https://arxiv.org/abs/2605.15949), [2401.16566](https://arxiv.org/abs/2401.16566) | Page tool | Method and results. The first half only of 2605.15949 |
| [2604.11090](https://arxiv.org/abs/2604.11090) | Page tool | Read, not used: it fits walking behaviour, not joint numbers |
| [MuJoCo sysid](https://github.com/google-deepmind/mujoco/blob/main/python/mujoco/sysid/README.md), [Isaac Sim guide](https://docs.isaacsim.omniverse.nvidia.com/6.3.0/robot_setup/ext_isaacsim_robot_setup_sysid.html) | Page tool | Data advice and features |
| [MDPI Actuators 14/4/173](https://mdpi.com/2076-0825/14/4/173) | Page tool | Efficiency by direction. Plots only, no numbers in the text |
| moteus `utils/measure_inertia.py`, in our stored copy | Code | Whole file |

**Could not open, so nothing rests on them:**

- Swevers and others, 1997, the paper that introduced Fourier motions. One copy came back empty and another timed out.
- Gaz and others, 2019, the main Panda paper. The file came back empty. We used its supplement.
- Briot and Gautier on parallel robots. The site showed a check for automated visitors, which we did not try to pass.
- Ayusawa and others, 2014, and Hamon and others, 2010. We saw only abstracts in search results. The first says that a legged robot's masses can be found from body motion and contact forces without joint torque. The second says that load friction needs runs with several weights. Both would be worth reading in full.
