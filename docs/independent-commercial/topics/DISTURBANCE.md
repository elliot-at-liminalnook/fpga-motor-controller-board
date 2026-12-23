# Feeling a contact without a sensor: bought drives do it, and software matters more than finer electronics

**A stock drive's current and position readings can catch a push of about 0.2 N on a cable finger or cable arm, 1 N on a geared finger, 1.4 N on a geared arm and 5–6 N on a heavy geared leg.** Each push was caught 90% of the time within 0.1 s, on a moving joint. We aimed at one false alarm an hour. On the 24 scoring joints the same detector gave 5.7 an hour on the geared finger, 3.4 on the cable finger, and 0 to 0.4 on the arms and the leg, in 2.65 hours each. These are our simulations.

**The first version of this report said 4 N for the geared arm and 30 N for the leg. That was our software, not the drive.** An outside review found that our filter search had stopped too early and that our detector ignored springiness in the gears. Fixing both, with the same 1 kHz data, made the leg about five times more sensitive.

**Perfect current sensing gained almost nothing over our assumed stock sensor.** The caution is the cable finger. If the drive is three times noisier than we assumed, the smallest catchable push rises from 0.19 to 0.30 N. Nobody has published the noise of the drive we would pick, the moteus c1.

**No detector softens a fast hit on bare metal.** Limit speed and torque first. **This gives no reason for custom hardware**, but nothing here was measured on a real joint.

## Words used here

- **Momentum observer:** compares how the joint's motion changed with how it should have changed. The difference is the outside push.
- **Matched filter:** compares the last few hundredths of a second with the 0.1 s before, so slow model errors cancel.
- **Flexible-gear detector:** a momentum check that also allows for the gear winding up like a spring. It is refitted on one minute of ordinary motion.
- **Learned detector:** a small neural network trained on simulated contacts, fed by the three above.
- **Current step:** the smallest change the drive's current sensor can report. 20 mA on the moteus c1, 81 mA on the n1 and x1.

## Smallest catchable push

1 kHz data from a stock drive. Force at the end of the link: 35 mm for fingers, 0.4 m for arm and leg.

| Joint | Momentum | Matched | Flexible-gear | Learned | Second encoder on output | Pad sensor |
|---|---:|---:|---:|---:|---:|---:|
| Finger, spur gears | 1.1 N | 1.2 | 1.0 | 1.0 | 0.19 | **0.11** |
| Finger, cable drive | 0.24 N | 0.23 | 0.19 | 0.18 | 0.18 | **0.10** |
| Arm, planetary gears | 3.0 N | 2.5 | 1.4 | 1.9 | not reached | **1.2** |
| Arm, cable drive | 0.59 N | 0.61 | **0.21** | 0.22 | 2.4 | 0.74 |
| Leg, planetary gears | 14 N | 18 | 5.7 | 4.6 | 41 | **3.2** |

- **False alarms:** 0–6 an hour. Each figure covers only 2.65 hours, so zero alarms still allows about 1.1 an hour. One odd joint can dominate: in an earlier run on other joints, one cable finger out of 24 raised all 106 alarms.
- **Two other classic filters** (disturbance observer and Kalman) gave 1.4–2.0 N on the planetary arm and 13–15 N on the leg.
- **Repeatability:** an earlier run on 24 different joints gave 1.4 N on the spur finger and 5.8 N on the leg with the flexible-gear detector. Treat differences under about 40% as noise.
- **The pad sensor is an ideal one** (0.05 N noise, 1 ms filter). It feels only what touches the pad.
- **The second encoder is promising on the spur finger only.** It was about five times better than motor current. The first version called it useless because we had not corrected the motor encoder's own once-per-turn error. The result depends on our assumed gear stiffness.

## What sets the limit

Smallest catchable push, momentum / flexible-gear detector:

| Joint | As built | No friction at all | 13 times stiffer gear, no play |
|---|---:|---:|---:|
| Finger, spur | 1.1 / 1.0 N | **0.10 / 0.13** | 1.6 / 1.5 |
| Arm, planetary | 3.0 / 1.4 N | 1.6 / **0.62** | 1.5 / 1.3 |
| Leg, planetary | 14 / 5.7 N | 14 / 3.0 | **5.1 / 2.4** |

- **On the leg, gear springiness sets the limit**, until the detector allows for it. The first report blamed friction everywhere, which was wrong.
- **On the spur finger, friction does.** On the planetary arm both count.
- **On real recordings, friction still rules.** We tried the flexible-gear correction on two real robot hips (ergoCub). It cut the worst errors by 12% at most, and slower filters did not help. So the large simulated gain on the leg may shrink on a real joint.

## Does better electronics help?

Best of the momentum, matched and flexible-gear detectors, in newtons:

| Joint | Perfect sensor | Stock, 1 step of noise | 3 steps | 4.7 steps | 10 times coarser |
|---|---:|---:|---:|---:|---:|
| Finger, spur | 1.1 | 1.0 | 1.1 | 1.3 | 1.8 |
| Finger, cable | 0.22 | 0.19 | **0.30** | **0.37** | **0.74** |
| Arm, planetary | 1.4 | 1.4 | 1.5 | 1.6 | 1.5 |
| Arm, cable | 0.19 | 0.21 | 0.27 | 0.34 | 0.69 |
| Leg, planetary | 5.7 | 5.7 | 6.3 | 5.3 | 5.7 |

- **One step is an assumption, and a kind one.** Nobody has published a figure for the c1. The maker's plot of one n1 shows 1.8–4.7 steps across its three channels. For the x1 the maker states 0.36 A, about 4.5 steps, with no raw data ([drive evidence](../EVIDENCE-DRIVES.md)).
- **Cable joints need a quiet, fine-current drive.** Geared joints do not.
- **Read current as a 32-bit or float value.** The 16-bit register moves in 0.1 A steps and roughly doubled the cable finger's figure, from 0.19 to 0.39 N.
- **Steady calibration matters on a cable arm.** A current scale that shifts by about 1% after calibration doubled its figure from 0.21 to 0.44 N.
- **8 kHz against 1 kHz** was tested only in the first pass: between 15% better and 22% worse, with no pattern.

## When the joint changes

Same alarm setting, changed joint. False alarms an hour, momentum / matched / flexible-gear:

| Change | Finger, spur | Finger, cable | Arm, planetary | Arm, cable | Leg |
|---|---:|---:|---:|---:|---:|
| Moves 1.5 times harder than calibration | 5 / 3 / 10 | 8 / 5 / 4 | 11 / 6 / 1 | 32 / 25 / 0 | **86 / 57 / 29** |
| Warm: 30% less sliding friction | **761 / 98 / 552** | 6 / 9 / **341** | 0 / 6 / 54 | 3 / 1 / 4 | 1 / 3 / 0 |
| Worn: 30% more friction, double play | **745 / 187 / 669** | 3 / 26 / 161 | 15 / 43 / 438 | 2 / 1 / 1 | 19 / 24 / 264 |
| Link 15% heavier, not told | 99 / 3 / 68 | 914 / 17 / 504 | 12 / 46 / 877 | **stuck on / 930 / stuck on** | 279 / 67 / 728 |

- **The finest detector is also the fussiest.** The flexible-gear version needs the right load and a fresh calibration. The matched filter is often the most forgiving.
- **Calibrating again fixed every case**, to 7 alarms an hour or fewer. It takes one minute of motion plus 100 s to set the alarm. A worn or harder-driven joint then missed more small pushes.
- **Calibrate with the hardest motion the robot will use.**

The warm case borrows a published harmonic-drive result. The wear case is our guess.

## What a hit does before anyone can react

Simulated peak force, body part clamped, median of 12 joints. "Host" is a robot computer that takes 2.5 ms to act. "In drive" acts in 0.25 ms and is also given its alarm 1 ms earlier, the most that faster sampling could save. Both use the momentum observer.

| Case | No reaction | Host | In drive | Host with pad sensor | Impossible: instant alarm |
|---|---:|---:|---:|---:|---:|
| Arm on hand, bare, 1.0 m/s | 150 N | 150 | 150 | 150 | 144 |
| Leg on shin, bare, 0.26 m/s | 116 N | 79 | 79 | 74 | 66 |
| Leg on shin, bare, 1.0 m/s | 293 N | 286 | 286 | 281 | 267 |
| Arm on hand, soft cover, 1.0 m/s | 55 N | 55 | 55 | 50 | 44 |
| Leg on shin, soft cover, 0.5 m/s | 118 N | 76 | 75 | **51** | 43 |
| Leg on shin, soft cover, 1.0 m/s | 136 N | 136 | 134 | **98** | 84 |

- **On bare metal, faster reaction hardly matters.** The median gain from reacting in the drive was zero. The largest on any single leg was 10 N, or 20 N with the flexible-gear detector.
- **With a soft cover, an earlier alarm does matter.** A pad sensor cut the covered leg's peak by about 25–75%. Moving the momentum reaction into the drive gained 0–4 N typically and at most 12 N. Stock drives run open firmware, so that is a software change.
- **Detection helps with trapping, but it frees nobody.** After the alarm our simulated joint stops and holds its position, with the motor still carrying the limb's weight. The arm's steady push fell from about 26 N to 0–5 N. **The leg went on pressing a trapped shin** with a typical 15–44 N bare and 23–67 N with a soft cover, down from 76–90 N. In a simpler run, on 6 development joints with a fixed delay in place of a detector, backing off a little took the steady push to 0–3 N on arm and leg (`impact.json`). We did not run that with a real detector.
- **Do not react by switching the motor off.** A raised arm or leg would fall until a brake grips, which takes 24 to 32 ms with the brakes we chose ([stop board](STOPBOARD.md)). Nobody may be within reach of a powered joint.
- **Use two detectors together.** The flexible-gear one is best for gentle pushes but slow, 23–41 ms on the bare leg. The momentum observer took 9–21 ms. One leg in 12 never raised the momentum alarm at 0.26 m/s.

Hand check: first peak = speed × √(moving mass × body stiffness). It matches our simulation within about 6% when the first bump is the largest. **That is a check on our simulation, not on a robot.** The paper we took the formula from [4] measured up to 427 N on a clamped hand gauge where it predicted 280 N.

### Against public contact limits

ISO/TS 15066 is a guide for robots working near people. We read reprints of its table [3][4], not the standard. Limits for a clamped part are 140 N for a hand and 130 N for a lower leg.

| Clamped case | Formula, no motor push | Simulated, typical joint | First of 12 joints |
|---|---:|---:|---:|
| Arm on hand, bare | 0.91 m/s | 0.93 | 0.88 |
| Arm on hand, soft cover | 2.7 m/s | not reached by 1.6 | not reached by 1.6 |
| Leg on shin, bare | 0.47 m/s | **0.39** | **0.08** |
| Leg on shin, soft cover | 1.3 m/s | **1.0** | **0.11** |
| Same, torque limited to 60% | 1.3 m/s | 1.1 | 0.67 |

**These are not safe speeds and we claim no compliance.** The first version quoted the formula, which leaves out the motor. The leg's motor can press with 96 N, so one covered joint passed 130 N while barely moving. A cover does not fix trapping. A torque limit helps most. The arm cannot exceed 2 m/s.

## Slip: use a sensor in the pad

**Finger motor current is a poor slip detector.** This is an estimate, not a slip simulation.

- An object sliding sideways across the fingertip gives no torque at the finger joint.
- Sliding along the finger at 1 N grip changes the torque by 0.0015 N·m, or 0.005 at best. The cable finger needs at least 0.006, and the spur finger about 0.035.
- An object that loses grip slides about 1 mm in 30 ms and 12 mm in 100 ms.

A published soft gripper with sensing in the fingers found slip within 100 ms [5].

## What to buy and do

1. Set a speed limit and a torque limit in the drive. No extra parts.
2. Run a momentum observer for hits and a matched or flexible-gear detector for gentle pushes, on the robot computer at 1 kHz. No extra parts. The reaction we tested here is stop and hold, not power off.
3. Calibrate warm, with the hardest motion you will use, and tell the detector what the robot carries.
4. Cover hard surfaces with something soft.
5. Where gentle touch or slip matters, put a force sensor in the pad. Our [force sensor study](FORCESENSOR.md) now puts that at $111–130 per small fingertip, or about $45 on a joint with more room. We did not price a skin.
6. Consider an output encoder on a spur-gear finger. Do not add one to a planetary arm or leg just for contact.
7. First bench job: record the c1's current noise at rest.

## Review objections, and what we did

We checked all eleven and rejected none outright.

| Objection | Result |
|---|---|
| Filter search stopped at its slowest setting; springy gear ignored | **Valid.** Search widened, detector added. Our gain is larger than the reviewer's (leg 5.7 N against 11.4) because we also refit inertia and friction |
| "Friction sets the limit" is wrong on arm and leg | **Valid for the leg.** On the planetary arm, removing friction did help every detector |
| Output encoder set up unfairly | **Valid** for the spur finger, and more so than claimed |
| Speed limits ignore motor push | **Valid.** Now simulated. Our covered leg reaches 130 N at 1.0 m/s, not the reviewer's 0.5, because touch speed is now controlled |
| Source paper measured more than its formula | **Valid** for hands. For backs, the same paper mostly measured less |
| Touch speeds were mixed | **Valid.** Touch now happens within 10% of the stated speed |
| Soft covers were not tested | **Valid.** Tested above |
| One step of noise is too kind | **Valid** for cable joints |
| Harder motion was not tried | **Valid.** Added |
| "Temperature matters more" is too broad | **Valid.** It depends on joint and detector. With the finer detector, warmth also upset the planetary arm |
| Coarse-current alarms and pad floor not shown | **Valid.** Alarm rates are in `result.json`. The spur finger's test range now goes four times lower, so its 0.11 N pad figure is a real result |

**Corrected on 2026-12-23, after another reader:** the headline now gives the false alarms we got, not only our target. The page now says what the joint does after an alarm, and that the leg keeps pressing.

**We found three more mistakes ourselves.** Our simulated current sensor changed its scale between recordings, which made perfect sensing look better than it should. An alarm that never switched off counted as a single alarm. The report also quoted an old force sensor price. The first two now have tests.

## What this does not show

- **Nothing was measured on hardware.** The owner has no motors, drives or robots yet.
- **The big gains are simulated.** The real hip recordings did not confirm them, and three hobby servo arms with a hidden 0.63 kg weight did badly: an extra 0.8–1.3 N·m was flagged in under 1% of moving samples.
- One joint at a time, a rigid link and a simple gearbox. No multi-joint coupling.
- Friction size, wear, damping and noise are partly estimates. The planetary joints borrow a stiffness measured on a cable-driven leg. The flexible-gear detector assumes the motor's inertia is known from its data sheet.
- Changed joints and shifts used 12 units, not 24. Each has only 1.3 hours of motion.
- Many detectors are compared on the same final joints, so small differences are not proof. We used new joints for these results, but had already seen two earlier sets.
- Pushes lasted 0.2 s and rose in 10 ms. Slow leaning is harder. At-rest results are probably too kind.
- Sharp edges, pressure, faces, children and whole-robot mass are not covered.

**What would change our mind:** a real cable joint where current noise dominates. Record an hour of normal motion, then hang known small weights on it.

## Reproduce

Code and results: [`studies/disturbance`](../../../independent/commercial/studies/disturbance). Tables come from the `.json` files there. `result_first_pass.json` and `result_second_pass.json` are the superseded runs. Reaction timing (2.05–3.00 ms) is from `docs/rev-c/REACTION.md` at `b4a9646`. Run from `independent/commercial`:

```
bin/heavy python3 -B studies/disturbance/study.py finger_spur finger_tendon arm_planetary arm_cable leg_planetary
for s in report slip impact real; do RTIMEOUT=280 bin/light python3 -B studies/disturbance/$s.py; done
for j in finger_spur arm_planetary arm_cable leg_planetary; do RTIMEOUT=280 bin/light python3 -B studies/disturbance/impact_detect.py $j; done
bin/light python3 -B -m unittest tests.test_disturbance
```

The first command takes about an hour, and continues where it stopped if repeated. Run the `impact_detect.py` lines one after another, because they share a file.

## Sources, read 2026-12-21

1. [Neural network collision detection on a cobot, 24 Hz current data](https://pmc.ncbi.nlm.nih.gov/articles/PMC8234637/). Missed 63 of 390 collisions and raised 52 false ones at its best setting. Read through a summary tool.
2. [Zurlo and others, collision detection on a LARA 5 cobot](https://iris.uniroma1.it/bitstream/11573/1683354/3/Zurlo_preprint_Collision-Detection_2023.pdf). Names static friction as an unmodelled effect.
3. [arXiv 2311.13814](https://arxiv.org/abs/2311.13814), Table 1: force limits, body stiffness and mass.
4. [arXiv 2203.02706](https://arxiv.org/abs/2203.02706), Table II: hand limit, formula and measured forces.
5. [FORTE soft gripper, arXiv 2506.18960](https://arxiv.org/abs/2506.18960).
