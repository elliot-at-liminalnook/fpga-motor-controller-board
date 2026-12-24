# How well do published actuator models predict real joints?

> **Status 2026-12-23.** This is the first research file, kept as written apart from marked corrections. Where it differs, [REPORT](REPORT.md) and [SECOND](SECOND.md) win. Corrected since: "35% less torque" (F10) may only be RMS against peak amperes; the cycloidal network "without memory" (F6) saw 24 samples, the winner 30; the KUKA and servo "simple models" already contain friction; the 0.061 N·m (F2) was fitted to the same moving test.

**A model fitted on the same joint misses by about 3 to 8% of the load in the best slow tests, and by 11 to 21% in [our analysis](../../CALIBRATION.md) of three servos recorded by others. A simple model without friction misses by 12 to 41%.** The simple model is "motor current × torque per ampere × gear ratio".

**Three things were usually missing:**

1. **Friction that grows with load, and its direction.** Richer friction models cut the error by 34 to 80% in the studies below.
2. **Memory.** The error depends on which way the joint last moved, on rotor spin-up and on delay. Without memory, a joint at rest is predicted worst.
3. **The true torque per ampere.** One motor gave 35% less torque than its listing promised. Another differed by 12% between its spinning test and its torque test.

**The measurement that fixed most of it is cheap:** a known weight, moved slowly up and then down, on the joint you will use. After that comes a fast motion, to fit rotor inertia and delay. A torque sensor is needed to *check* the result, and to know the torque of a joint at rest.

**For our project:** nothing here argues for a custom drive. The errors sit in the gear, the motor and the command path, so every drive would have them. But our virtual joint has never been compared with a planetary joint, and one line of its locked prediction can fail a healthy joint (see [below](#what-it-would-change-in-our-design)).

Written 2026-12-23. No program was run and nothing was measured by us. Numbers are other people's measurements unless marked "ours".

## Words

- **RMSE, MAE:** two ways to average an error. RMSE counts large misses more. They cannot be compared directly.
- **Fixed friction** is there without load. **Load friction** grows with the torque carried.
- **Planetary gear:** small gears circling a central one. Ours is of this kind, 15:1 in two stages.
- **Harmonic gear:** a flexing-ring gear with a high ratio. It rubs more, so its numbers do not transfer to ours.
- **Held-out data:** recordings the model did not see while it was fitted. An error on the fitting data itself flatters the model.

## Error numbers side by side

| Joint | Simple model | Better model | What was added | Reference for the truth | Held out? |
|---|---:|---:|---|---|---|
| Exoskeleton hip, gears and cable | 1.54 N·m RMSE, 12% | 0.36, 2.8% | Fixed and load friction, by direction | Calculated weight | Partly |
| Same, knee | 1.89 N·m, 41% | 0.38, 8.3% | Same | Calculated weight | Partly |
| AK80-9, 9:1 planetary, steady | not given | 95% of errors under 0.39 N·m | Fixed and load friction, falling torque per ampere | Load cell | No |
| Same, pushed by hand at 1 to 2 Hz | 0.28 N·m RMSE | 0.061 | Rotor inertia | Load cell | First number yes, second no |
| qdd100, 6:1 planetary, at rest, 0 to 2 N·m | 0.164 N·m RMSE | 0.032 | A torque sensor instead of current | Known weights | Not stated |
| ANYmal joint, high-ratio gear and spring | 3.55 N·m | 0.740 | Network that sees the last 20 ms | Joint torque sensor | Yes |
| Same, while walking | 5.74 N·m | 0.966 | Same | Same | Yes, new kind of motion |
| 10:1 cycloidal | 1.71 N·m RMSE (network without memory) | 0.97 | Memory of 30 samples, 0.15 s | Torque sensor | Test set |
| KUKA arm joint 2 / joint 4, harmonic | 2.62 / 2.33 N·m average | 0.48 / 0.66 | 43 s of new motion on the same joint | Joint torque sensor | Yes |
| Four servos | error = 1 | 1/1.51 to 1/2.93 | Load friction, sticking, direction | Joint **angle**, not torque | Yes, 25% |
| Walking robot, ours ([REALITY](../../topics/REALITY.md)) | 5.9 to 14.0 N·m | 1.8 to 2.9 | Friction, inertia, spring | Joint torque sensor | Yes |

The ANYmal "simple model" is an instant, perfect drive. It is not a current-to-torque model, so its 3.55 N·m contains delay as well as friction.

## What it would change in our design

1. **Write how the arm arrives before reading the holding current.** Friction may help or hinder the motor. At 0.3 rad our own model allows this range (hand calculation, ours):
   - Load: 17.28 × cos 0.3 = 16.51 N·m. Friction: 0.609 + 0.1189 × 16.51 = 2.57 N·m.
   - Torque per ampere at 50 °C: 0.083 × (1 − 0.00107 × 0.6 × 25) = 0.0817 N·m/A. Times 15: 1.225 N·m/A at the joint.
   - Arrived from above: (16.51 − 2.57) ÷ 1.225 = **11.4 A**. No friction: **13.5 A**. Arrived from below: (16.51 + 2.57) ÷ 1.225 = **15.6 A**.
   - The locked prediction is 10.8 to 12.9 A. It holds only for a joint that settles down onto the motor. A healthy joint that was lifted reads outside it. The [guess register](../guesses/mechanics.md) found the same by another route.
2. **Calibrate torque per ampere with a weight, not only by spinning.** Move the weight slowly up and down. The mean of the two currents gives torque per ampere. Half the difference gives friction.
3. **Fit a moving test as well as a slow one.** A slow or steady test cannot show rotor inertia or delay.
4. **Warm the joint up, and record its temperature.** Friction on one industrial arm started up to 70% above its warm value and needed about 1.5 h to settle.
5. **Keep the force sensor after the gears** where torque at rest matters. Every source that looked at rest found current weak there.
6. **Do not add a neural network first.** Physics plus a short fit gets most of the gain. This agrees with our advice.
7. **Keep buying the drive.** No study reduced these errors with finer current sensing. None tried, so this is absence of evidence, not proof.

## Findings

**F1. Load friction, fitted by direction, removed 77 to 80% of the error on a low-friction joint.**
- Value: 1.54 to 0.36 N·m at the hip (−77%), 1.89 to 0.38 N·m at the knee (−80%). Slow, constant speed.
- Source: [arXiv 2606.15997](https://arxiv.org/abs/2606.15997), Table II and section V.
- Missing: friction by direction. What fixed it: six slow paths, each run both ways.
- Type: measured, against *calculated* gravity. Remaining errors sit at reversals and near zero speed.
- Confidence: medium. One device, no torque sensor.
- Affects: [`joint/outside/data.py`](../../../../independent/commercial/joint/outside/data.py) friction, [MEASURE](../../MEASURE.md) test 7.

**F2. The AK80-9 model, which our joint borrows, is good at steady torque and incomplete in motion.**
- Value: 95% of errors under 0.39 N·m, for 0 to 25 N·m and 0 to 300 °/s, after a 2 Hz filter. Fixed friction 0.37 N·m, load friction 8.8%.
- In a separate test, moved by hand at 1 to 2 Hz, the same model missed by 0.28 N·m RMSE. The signal itself was only 0.36 N·m. Adding rotor inertia brought it to 0.061 N·m.
- Source: [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), sections on constant torque and speed, system identification, and inertia.
- Type: measured with a load cell. The 0.39 and the 0.061 are errors on the fitting data.
- Confidence: high for this unit, low for our 15:1 kit. One actuator was tested.
- Affects: [EVIDENCE-MECHANICS](../../EVIDENCE-MECHANICS.md), `studies/legratio/parts.py`.

**F3. That same actuator lost 15% of its torque per ampere by 20 A.**
- Value: 0.147 N·m/A near zero, 0.125 at 20 A: 0.125 ÷ 0.147 = 0.85.
- Source: as F2. Type: measured, fitted together with friction, so the split between the two is uncertain.
- **Do not carry the 20 A over to a moteus reading.** The scale of this drive's current is not explained in what we read, and scales differ by up to √(3/2) = 1.22 between conventions ([arXiv 2310.00080](https://arxiv.org/abs/2310.00080), Eq. 33 and 36).
- Counter-evidence: a U8 motor from the same maker was straight, with R² 0.999, over the range tested ([Lee and others, 2019](https://par.nsf.gov/servlets/purl/10297861), section on torque constant).
- Confidence: medium. Affects: `flux_half_a` in `data.py`. Our model loses only 5% at 60 A: 1 ÷ (1 + (60 ÷ 258)²) = 0.949.

**F4. On a moteus-family actuator at rest, current missed by 0.16 N·m, five times worse than a sensor.**
- Value: 0.1638 against 0.0317 N·m RMSE, loads up to about 2 N·m. That is roughly 8% of the top load.
- Source: [arXiv 2510.10843](https://arxiv.org/abs/2510.10843), Fig. 7. The hardware section names an mjbots qdd100, 6:1.
- Type: measured with known weights. The paper does not say whether friction was corrected, or how the load was approached.
- Confidence: medium. It is the closest published check of our drive family that we found. The authors sell the idea of the sensor, so they had no reason to tune the current estimate.
- Affects: [TORQUECELL](../../topics/TORQUECELL.md), [CALIBRATION](../../CALIBRATION.md) section 2.

**F5. An ideal drive model missed by 3.55 to 5.74 N·m on ANYmal. A network with 20 ms of history reached 0.74 to 0.97.**
- Source: [arXiv 1901.08652](https://arxiv.org/abs/1901.08652), actuator modelling section and Fig. 6. Under 4 minutes of data.
- The authors also tuned a physical model by hand, with several delays. Policies trained on it fell at the first step. They blame delay, "probably".
- Error rose 31% on a new kind of motion: 0.966 ÷ 0.740 = 1.31. **An error from the fitting motion is too kind.**
- Type: measured with joint torque sensors. Confidence: high for the numbers, low for transfer: that joint has a spring and a high-ratio gear.
- Affects: [REALITY](../../topics/REALITY.md), which found the same need for memory on a newer ANYmal.

**F6. Memory matters most at rest.**
- On a six-joint arm, a method that remembers past motion cut RMSE by 11 to 56% against a standard friction model, joint by joint (3.92 to 2.49, 5.30 to 3.90, 3.90 to 3.49, 9.60 to 5.77, 6.49 to 3.56, 8.08 to 3.55, in % of rated current).
- Models without memory missed badly when the joint stood still. The best memory was 1 to 1.5 s long.
- Source: [arXiv 2309.16219](https://arxiv.org/abs/2309.16219), section V and Table II.
- On a cycloidal gear, memory cut 1.71 to 0.97 N·m RMSE ([arXiv 2410.16591](https://arxiv.org/abs/2410.16591), Table III). The rival there was a network, not a physical model.
- Type: measured. Confidence: high for the direction of the effect, medium for its size on a planetary gear.
- Affects: CALIBRATION, REALITY. Our regression used 0.2 s, and the longest memory tried won. A trial at 1 to 1.5 s is worth a card.

**F7. A friction model fitted on one data set lost its accuracy on the same joint later. 43 s of new motion restored it.**
- Value: a network that had reached 0.79 and 0.60 N·m erred by 2.40 to 2.51 and 1.91 to 2.48 N·m when loads and directions changed. The standard model erred by 2.33 to 3.1. After the short refit: 0.48 and 0.66 N·m.
- Source: [arXiv 2310.16688](https://arxiv.org/abs/2310.16688), Figs. 8, 11, 12 and 14. The refit needed no outside load, but the robot has joint torque sensors.
- Type: measured. Confidence: high for this arm. Affects: CALIBRATION section 4, which found 15 to 60 s on other joints.

**F8. A bench map at steady speed predicted motion worse than three numbers fitted to motion.**
- Value: position error 14.2 mrad with the bench map of 8,705 numbers. It was 8.73 mrad with three fitted numbers (stiffness, damping, inertia), and 7.54 with a small network.
- Source: [arXiv 2604.10351](https://arxiv.org/abs/2604.10351), section on results and Appendix A.
- Missing from the bench map: anything that changes quickly. The rig also broke shafts above 7 to 8 N·m, so slow, heavy braking was hardly sampled.
- Type: measured. It scores angle, not torque, and a wrong torque can hide behind a right angle. Confidence: medium.
- Affects: [FIRSTJOINT](../../topics/FIRSTJOINT.md) steps 12 to 16.

**F9. Extended friction models helped every servo tested, but the richest one was not always best.**
- Value: angle error divided by 2.93, 2.02, 2.34 and 1.51 against fixed plus speed friction. On a two-joint arm, more than 2.
- One richer model won in the single-joint test and lost on the arm. The authors suspect overfitting.
- Source: [arXiv 2410.08650v4](https://arxiv.org/html/2410.08650v4), sections VI-A and VI-B. Temperature, sideways load and time at rest are left out, by their own list.
- Type: measured. Confidence: high for the servos. Affects: the friction law in [`bench/plant.hpp`](../../../../independent/commercial/bench/plant.hpp).

**F10. Torque worked out from a listing or a spinning test missed the measured torque by 3 to 35%.**
- **3%:** U8 motor, 0.141 from torque against 0.137 from voltage (Lee, as F3).
- **12%:** RI50 motor with a moteus r4.5, 0.105 against 0.094 ([arXiv 2202.12395](https://arxiv.org/abs/2202.12395), characterization results). moteus takes its value from a spinning test.
- **5 to 10%:** measured voltage above the listed one, on a KV100 motor ([arXiv 2310.00080](https://arxiv.org/abs/2310.00080), section III-A2).
- **35%, perhaps only a unit mix-up:** 13.0 N·m expected at 100 A, 8.4 measured. With the speed constant measured, 9.8 expected and 9.5 measured ([user report](https://discourse.odriverobotics.com/t/testing-servo-motor-max-instantaneous-torque/12829)). It is unexplained why the reading itself also rose from 8.4 to 9.5.
- In that thread a speed limiter in the drive's program also cost 1.3 N·m, at a standstill. **The missing part of a model can be software.**
- Our 0.083 N·m/A equals 8.27 ÷ 100, ODrive's formula from the speed constant. The [motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) calls its figures approximate and shows no torque curve.
- Type: measured, and user report for the last. Confidence: medium. Affects: `KT25` and the 0.6% spread in `data.py`.

**F11. One geared actuator stopped following current at about 60% of its rated peak.**
- Value: AKE60-8, 8:1 planetary. Torque matched up to 7 to 8 A, then levelled near 1 N·m at the motor, against 1.56 rated at 12 A.
- Source: [user report](https://discourse.odriverobotics.com/t/too-little-torque-at-max-current-under-torque-control-mode/13717). Suspects: sticking gear, the test rope, the encoder. No cause was confirmed.
- Type: user report. Confidence: low. Affects: MEASURE test 8.

**F12. Lifting and lowering do not lose the same share.**
- Value: about 90% efficient when driving, 84% when driven, on a 22:1 planetary actuator at working loads.
- Source: [arXiv 2611.04334](https://arxiv.org/abs/2611.04334), Fig. 6. Static friction also fell while the gear ran in, as play grew.
- Our model at 16.51 N·m gives 16.51 ÷ 19.08 = 87% lifting, and 13.94 ÷ 16.51 = 84% lowering. **This is support for our estimate,** although the gear is a different type.
- Hand check of the up-and-down method: currents scale as 1 ÷ 0.90 = 1.111 and 0.84. Their mean is 0.976, so torque per ampere would read 2.5% high. That is acceptable.
- Type: measured. Confidence: medium. Affects: `data.py` friction, MEASURE test 7.

**F13. Cold friction reached 1.7 times warm friction.**
- Value: up to 70% above the final value, after 8 h of rest at about 20 °C. Steady after about 1.5 h.
- Source: [Pagani and others](https://zenodo.org/records/7531322), results and Fig. 1. An industrial arm of type ER3A-C60, joint 3.
- Type: measured. Confidence: medium. The gear type is not stated in the paper, and we found no figure for a planetary robot joint.
- Affects: `joint/cases/work.py`, whose 1.6 times for cold was a guess. This is mild support. It says nothing about −10 °C.

**F14. Delay sits in the command path more than in the motor.**

| Path | Delay | Source |
|---|---:|---|
| Current loop of one drive, dead time | about 0.4 ms | [arXiv 2509.06342](https://arxiv.org/html/2509.06342v1), section 4.1.1 |
| Whole robot, ANYmal and Tytan, one fitted number | 7.5 ms | same, section 4 |
| New humanoid, command to first motion | 13 ms, and 14.3 by a second method | [arXiv 2612.03747](https://arxiv.org/abs/2612.03747), section III-B |
| Minitaur, motor board / main computer | 3 ms / 15 to 19 ms | [arXiv 1804.10332](https://arxiv.org/abs/1804.10332), section V-A |
| Low-cost servo robot, command to first motion | about 46 ms | [arXiv 2612.01882](https://arxiv.org/abs/2612.01882), abstract |

- "First motion" includes play, friction and the sensor's own step, so it is longer than pure message time.
- What fixed it: step tests on the hanging robot, compared with the same step in simulation.
- Type: measured; the 7.5 ms is fitted. Confidence: high that it varies by a factor of ten or more.
- Affects: `joint/host.py` bus timing, FIRSTJOINT step 14.

**F15. Fitted numbers can be right for the wrong reason.**
- Value: rotor inertia fitted on a whole robot was four times the expected value (0.106 against about 0.025 kg·m²). On the bench the same method was within 2 to 15%.
- Source: arXiv 2509.06342, sections 4.1.1, 4.1.2 and 5. The authors blame a leg heavier than its drawing, plus inertia added by the drive's program.
- Type: measured and fitted. Confidence: high. Affects: any fit on our whole joint. Measure the bare motor first.

## Contradictions with our pages

| Page and line | It says | The source says |
|---|---|---|
| `EVIDENCE-MECHANICS.md` 34 | The AK80-9 authors name no separate test data | They did apply the first model to a separate moving test: 0.28 N·m RMSE (F2). The page's guess that live use does worse is thus partly answered: inertia was missing |
| `topics/VIRTUALJOINT.md` 268 and `joint/predict.py` (`holding_current_a`, `wrong_if`) | 10.8 to 12.9 A while holding; two readings outside a range mean that the model is wrong | Friction direction alone moves a healthy joint from 11.4 to 15.6 A in our own model. F6 shows that real joints do depend on their past |
| `joint/outside/data.py` 39 | The drive's own error in torque per ampere varies by 0.6% | Published gaps between spinning and torque tests are 3% and 12% (F10) |
| `topics/REALITY.md` 131 | Borrowing 0.37 N·m plus 8.8% is weakened | Still fair. But F12 gives one planetary result close to the efficiency our two-stage estimate implies |
| `CALIBRATION.md` 37 | Physics first is the safe choice | Mostly agrees (F8, F9). On harmonic arms a learned base did beat the standard model by 10 to 22% before any refit (F7) |

**Supported:** one minute of data repairs a stale fit (`CALIBRATION.md` 122, F7). A joint at rest hides its load (`CALIBRATION.md` 54, F4, F6). Rotor inertia must be in any torque estimate (`REALITY.md` 119, F2).

## What remains unknown

- **No published blind test of a planetary joint on a moteus or ODrive drive** was found. We searched for planetary friction, current-to-torque error, dynamometer tests of AK, GIM and Damiao actuators, and moteus saturation. The shared search allowance ran out before a last search for moteus user measurements.
- **Nothing on our own parts:** no friction for the REV 15:1 gear, no torque curve or drag for the M8325s.
- **Spread between units.** Almost every source tested one actuator.
- **Planetary friction against temperature.** The 70% is from an industrial arm.
- **Whether the qdd100 current estimate had any friction correction** (F4).
- **Torque during fast impacts.** Most fits were filtered at low frequency; the AK80-9 at 2 Hz.
- **How much of these errors came from the drive's current reading.** No study separated it.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A1. Which way did it arrive?**
- Question: does holding current depend on the last direction as much as our model says?
- Why: a healthy joint could fail the locked prediction.
- Method: guarded bench joint, nobody within reach. Hold one angle ten times after a slow lift and ten times after a slow lowering.
- Expected by hand: 11.4 A from above, 15.6 A from below, a gap of 4.2 A.
- Would change our minds: a gap under 1 A (friction overestimated), or over 7 A.
- Load: hardware. Priority: high.

**A2. Repair the prediction before buying.**
- Question: what range holds when both arrivals are allowed?
- Why: the locked file cannot be edited, so a second one is needed.
- Method: add a "lift, then hold" job next to "hold", same 40 machines, under a new name.
- Expected by hand: middle near 15.6 A for the lift. Friction × 0.5 to 1.5 moves it by ±2.57 × 0.5 ÷ 1.225 = ±1.05 A.
- Would change our minds: both jobs giving the same current.
- Load: heavy, as the old one was. Priority: high.

**A3. Torque per ampere, three ways.**
- Question: do the listing, the drive's spinning test and a weighed lever agree on the M8325s?
- Why: every torque we state is proportional to it.
- Method: bare motor on a guarded lever with a scale, at 5, 10, 20, 40 and 60 A in short bursts. Then compare with the drive's own calibration.
- Expected by hand: 0.083 × 20 = 1.66 N·m at 20 A, and 60 × 0.083 × 0.949 = 4.73 N·m at 60 A.
- Would change our minds: more than 5% between methods at 20 A, or under 4.0 N·m at 60 A.
- Load: hardware. Priority: high.

**A4. Fit slow, score fast.**
- Question: does a friction fit from slow up-and-down moves predict a quick move?
- Why: F2 and F8 say no, until inertia and delay are added.
- Method: fit on slow cycles. Store predictions for quick moves. Score against a torque sensor. Add inertia, then delay, and score each step. Put a regression with 0.2 s and 1.5 s of memory beside it.
- Expected by hand: rotor torque at the joint is 5.69e-4 × 225 × 40 rad/s² = 5.1 N·m, twice the friction. Leaving it out should dominate the error.
- Would change our minds: the slow fit alone staying within 10% of load.
- Load: hardware, then light. Priority: medium.

**A5. Cold start.**
- Question: how far does the friction of our gear fall in the first two hours?
- Why: watcher limits and the bench pass mark assume a value.
- Method: after a night at rest, repeat the slow weight cycle every 10 minutes with a thermometer on the gear.
- Expected by hand: if F13 carries over, 1.7 × 2.57 = 4.4 N·m cold against 2.57 warm.
- Would change our minds: under 20% change (then drop temperature), or over 2.5 times.
- Load: hardware. Priority: medium.

**A6. Longer memory on recordings we already hold.**
- Question: does 1 to 1.5 s of memory beat our 0.2 s on the walking robot?
- Why: F6 found the best length there, and our longest trial won.
- Method: refit the regression in `studies/reality` at 0.2, 0.5, 1 and 1.5 s, with the same hidden half.
- Expected: no hand value. A guess is 0 to 15% less error.
- Would change our minds: more than 20% less. Then our gear model lacks a slow effect.
- Load: light. Priority: low.

## Sources

**Read in full text or in the parts named:**

| Source | What was read |
|---|---|
| [2110.01562](https://arxiv.org/abs/2110.01562) AK80-9 orthosis | Bench tests and identification |
| [2606.15997](https://arxiv.org/abs/2606.15997) exoskeleton friction | Model, Tables I and II, discussion |
| [2510.10843](https://arxiv.org/abs/2510.10843) joint torque sensor | Hardware section, Fig. 7 and its text |
| [1901.08652](https://arxiv.org/abs/1901.08652) ANYmal actuator network | Actuator parts and ablation |
| [2410.16591](https://arxiv.org/abs/2410.16591) cycloidal actuator | Tables I and III, section V |
| [2309.16219](https://arxiv.org/abs/2309.16219) arm with hysteresis | Section V, Tables II and III |
| [2310.16688](https://arxiv.org/abs/2310.16688) friction adaptation | Results, Figs. 7 to 15 |
| [2604.10351](https://arxiv.org/abs/2604.10351) fit from motion | Results and Appendix A |
| [2410.08650](https://arxiv.org/html/2410.08650v4) servo friction | Models, identification, limits. The errors themselves are only in graphs |
| [2509.06342](https://arxiv.org/html/2509.06342v1) legged identification | First 100,000 characters, through an automatic page reader |
| [2611.04334](https://arxiv.org/abs/2611.04334) humanoid arm | Gear tests, Figs. 5 and 6 |
| [2612.03747](https://arxiv.org/abs/2612.03747), [2612.01882](https://arxiv.org/abs/2612.01882), [1804.10332](https://arxiv.org/abs/1804.10332) | Delay sections; for the second, abstract and summary of results |
| [2202.12395](https://arxiv.org/abs/2202.12395) printed actuators with moteus | Motor constants, dynamics, efficiency text |
| [Lee 2019](https://par.nsf.gov/servlets/purl/10297861) U8 motor | Identification results |
| [2310.00080](https://arxiv.org/abs/2310.00080) motor conventions | Conversions, through an automatic page reader |
| [Pagani](https://zenodo.org/records/7531322) thermal friction | Results of the two-page paper |
| ODrive [motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) and two forum threads linked above | Through an automatic page reader, threads read twice |

**Opened, little or no use here:**

- [mjbots on saturation](https://blog-575.pages.dev/2020/07/31/dealing-with-stator-magnetic-saturation/) and its [fitting tool](https://blog-575.pages.dev/2025/12/04/fitting-moteus-motor-saturation-models/): the method is explained, the error is only in pictures. The maker's [configuration page](https://mjbots.github.io/moteus/reference/configuration/) says this model must be set by hand.
- [2507.10105](https://arxiv.org/html/2507.10105v1) humanoid torque estimation: 1.08 against 2.03 N·m RMSE with and without a friction network. The reference for the truth is not stated, so it is not used.
- [2607.11734](https://arxiv.org/html/2607.11734) learned servo model: scores force, not joint torque.
- [2503.01255](https://arxiv.org/html/2503.01255v1) joint friction of two quadrupeds: no error against reality given. Seals caused about 70% of one motor's static friction.
- [Planetary gear review](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00103/full) and [Berri and others](https://iris.polito.it/retrieve/handle/11583/2837051/412856): catalogue values and calculation, not measurement.
- [Robot with belt drives](https://arxiv.org/abs/1910.00093): torque from current alone, but no error figure.

**Could not be opened:** the MIT actuator thesis (server refused), the AK10-9 thesis (refused; [EVIDENCE-MECHANICS](../../EVIDENCE-MECHANICS.md) read it earlier), the Linköping study of load and temperature friction (not reachable), and [2610.18991](https://arxiv.org/abs/2610.18991) (file too large).
