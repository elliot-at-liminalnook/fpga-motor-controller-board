# Gear friction hides far more torque than the current sensor loses

**In geared joints, torque calculated from motor current, the motor's own constant and the gear ratio is typically wrong by 14–73% of the load. A fitted friction model still leaves about 5–27%.** The 5% is a 95% limit at 8.64 N·m, reported from the authors' own fit. The same limit is 24% of a 1.6 N·m load. The 27% is an average error on motion the fit never saw.

Revision E is working on current errors of 2–20 mA. On its own example joints those limits are worth 0.15–0.5% of the load. So 2 mA accuracy is no reason to build a custom controller for a geared joint. If a joint needs accurate force, put the money into a force sensor after the gears.

There are exceptions. A rope capstan lost only 4–5%, and a single-stage cable drive measured under 0.4% torque error at steady load. On drives like the cable stage, or on direct drive with no gears, 20 mA starts to show. **The light finger is the least forgiving joint: 200 mA there is worth 20–29% of the load, which is too coarse.**

## Four quantities that are easy to confuse

- **Motor current** is what the drive measures. Project currents are peak phase. Each published data set uses its own motor current definition, which we pair with the motor constant fitted or stated for that same current.
- **Calculated torque** is current × motor constant × gear ratio. It assumes perfect gears.
- **Output torque** is what the joint delivers. A hanging weight or a torque sensor measures it.
- **Contact force** is what the hand applies. No raw data set we analysed measured it. One paper on hobby-servo arms reports 0.66 N average force error for its best standard method and 0.12 N for a learned one ([NeuralActuator](https://arxiv.org/abs/2607.11734)).

**Friction** resists motion. It adds to the torque the motor needs when lifting and helps hold the load when lowering. **MAE** (mean absolute error) is the average size of the miss.

## The two errors in the same units

The joints and limits come from the project at commit `b4a9646`. The arm row uses the 20 mA limit, because the contract gives no separate arm limit.

| Joint and load | Current limit | As calculated torque, perfect gears | Friction in a comparable gear | Ratio |
|---|---:|---:|---|---:|
| Finger, 0.14 N·m | 2 mA | 0.0004 N·m, 0.29% | Tendon over two small pulleys: 0.0047 N·m, 3.3% | 12× |
| Finger, 0.14 N·m | 2 mA | 0.0004 N·m, 0.29% | Real tendon finger (PACT), first joint: 0.023 N·m, 16% | 57× |
| Finger, 0.14 N·m | 2 mA | 0.0004 N·m, 0.29% | XL330 hobby servo, held still: 0.084 N·m, 60% | 210× |
| Arm, 1.6 N·m | 20 mA | 0.008 N·m, 0.5% | AK80-9 planetary: 0.56 N·m, 35% | 70× |
| Heavy, 8.64 N·m | 20 mA | 0.0128 N·m, 0.15% | AK80-9 planetary: 1.24 N·m, 14% | 97× |
| Heavy, 8.64 N·m | 20 mA | 0.0128 N·m, 0.15% | Rope capstan: 0.45 N·m, 5.3% | 36× |
| Heavy, 8.64 N·m | 20 mA | 0.0128 N·m, 0.15% | Cable pulley: 0.035 N·m, 0.4% | **2.7×** |

Friction is the extra motor torque needed to lift the load. The AK80-9 paper gives 0.37 N·m plus 8.8% of the *calculated* motor-side torque, not of the load, so 8.64 N·m needs 1.24 N·m extra, not 1.13. The current column is an **estimate** by unit conversion. With the project's assumed gear losses, the output changes by 0.7, 0.8 and 0.9 times these amounts: 0.20%, 0.40% and 0.13% of the load. The AK80-9, PACT, capstan and cable rows are **published measurements** applied to our loads. The capstan was tested only at 16–32 N·m. The tendon row is an **estimate**: the project's own projection from Raven robot measurements. It covers two bearing pulleys only and is probably low. The XL330 row is **vendor code executed**, using the BAM authors' fitted model.

After fitting, the AK80-9 authors report 95% of errors under 0.39 N·m, which is 30 times the 20 mA limit. They name no separate test data and applied a 2 Hz filter, so live use would probably do worse.

## When current error starts to matter

Current error adds 10% to the total once leftover friction falls below these shares of the load. This is an **estimate** that treats the two errors as independent.

| Joint | 2 mA | 20 mA | 200 mA |
|---|---:|---:|---:|
| Finger, 0.14 N·m | 0.62% | 6.2% | 62% |
| Arm, 1.6 N·m | 0.11% | 1.1% | 11% |
| Heavy, 8.64 N·m | 0.032% | 0.32% | 3.2% |

These use calculated torque. For output torque, multiply by 0.7, 0.8 and 0.9.

- **2 mA:** no source here reaches such low friction on these joints.
- **20 mA instead of 2 mA:** this adds 31% to the finger's total error with our low tendon projection, but only 1.5% with the loss measured on PACT. If a friction fit halved each, it would add 91% and 5.6%. On the heavy joint it adds 6.6% with the cable stage.
- **200 mA instead of 20 mA:** on the heavy joint with an AK80-9 it adds 5%, comparing 0.39 N·m with the current limit directly. It adds 19% if 0.39 N·m is converted to an RMS error of 0.20, which assumes bell-shaped errors.

## Each gear type, as measured

*Own constant* means the motor's true torque per ampere. For the servos we found it from voltage and speed. *Best straight line* means a fitted slope and offset, which already hides some friction.

| Gear type | Before a full friction model | After it | Source |
|---|---|---|---|
| Planetary 9:1, AK80-9 | 0.37 N·m plus 8.8% | 95% under 0.39 N·m | Paper, load cell |
| Planetary 9:1, AK10-9 | 0.63 N·m MAE with a fitted motor constant and constant friction | 0.42 N·m MAE after adding motor saturation and load-dependent friction | Paper, torque sensor |
| Cycloidal 10:1 | 1.99 N·m to back-drive from rest | 0.97 N·m RMS, learned | Paper, torque sensor |
| Metal spur servo, XM430, XM540, XH540 | Own constant: 0.49, 0.83, 0.47 N·m MAE (49%, 73%, 43%). Best straight line: 0.30, 0.43, 0.32 (30%, 38%, 29%) | 0.24, 0.23, 0.16 N·m (24%, 20%, 14%) | Raw data, our analysis |
| Harmonic 100:1, no load | 4.1 and 4.4 N·m of torque that is not there | 1.0–1.9 N·m MAE | Raw data, our analysis |
| Harmonic about 160:1, up to 30 N·m | Best straight line: 3.3–3.8 N·m MAE (23–36%) | 2.3–3.0 N·m | Raw data, our analysis |
| Harmonic robot arm joints | 2.3–3.1 N·m with a standard friction model | 0.5–0.9 N·m, learned from under a minute of new data | Paper, joint torque sensors |
| Rope capstan 6:1 | 4–5% loss | Not reported | Paper, torque sensor |
| Cable pulley, one stage | Under 0.4% | Not needed | Paper, torque sensor |
| Direct drive | No gear error | Not applicable | No data found |

**The AK10-9 also shows a motor limit.** Its catalog constant missed by 3.07 N·m RMS over the full 50 A range. That is mostly motor saturation (less torque per ampere at high current), not gear friction: within ±15 A it did about as well as the fitted constant. The paper fitted the load-dependent term on this type of test and does not say which data gave 0.42.

**The harmonic example is the clearest.** The ergoCub robot's hip yaw joint turns about a vertical axis, so gravity gives it under 0.1 N·m to carry. It still draws a median 0.87 A on the left and 0.94 A on the right to turn slowly. Read as torque, that is over 4 N·m. While the joint was not moving at all, the current reached 0.98 A with no visible result.

**Lifting and lowering differ by about 2 to 3 times.** The XM540 gave 2.27 N·m per ampere while lifting and 6.55 while lowering. A separate check using only voltage and speed put the motor itself at 3.81, within 4% of the friction fit. All three servos agree within 8%. So the servo's current reading is consistent, and the gap comes from the gears.

## How much a friction model removes on unseen data

The model uses only current and motor angle. It includes constant, load-dependent, low-speed and viscous (speed-proportional) friction, plus a memory of which way the teeth last moved. The comparison is a fitted straight line with an offset. Every score comes from data the fit never saw.

| Held out | Friction error removed |
|---|---|
| Servo, new kind of motion | XM430 22%, XM540 47%, XH540 51% |
| Servo, new weight | 27%, 52%, 55% |
| Servo, heavier than any training weight | 21%, 44%, 46% |
| Harmonic hip roll, new motion | 15–33% |
| Harmonic hip roll, fitted on the other hip | 26% and 30% |
| Harmonic hip yaw, new motion | 40–59% |
| Harmonic hip yaw, fitted on the other hip | 61% and 65% |

**Friction models work while the joint moves and mostly fail when it is nearly still.** For the XM540 below 0.03 rad/s, the model did slightly worse than the straight line: 0.48 against 0.43 N·m. At rest, a range of currents holds the same load, so current cannot reveal which load is there. Gentle holding happens in exactly this condition.

A simple constant-plus-speed friction model made one harmonic case 6% worse. The servo data has one unit of each model, so it says nothing about new servos.

Friction also drifts. A German Aerospace Center test found harmonic drive friction at top speed fell to 42% of its starting value between 24 and 50 °C. A calibration made cold will be wrong when warm.

## What this says about project assumptions

| Project assumption | Verdict | Evidence |
|---|---|---|
| Motor current is not joint force | **Supported** | Every geared data set here |
| Friction acts the same driving and back-driving | **Supported** for loaded, moving servos | Efficiency lifting and lowering: 63/62%, 60/58%, 70/71% |
| Light joint gears are 70% efficient | **Plausible, slightly high** | 58–71% in those servos |
| Heavy joint gears are 90% efficient | **Slightly optimistic** | AK80-9 gives about 87% at 8.64 N·m |
| Friction scales with load alone | **Contradicted** | AK80-9 has a fixed 0.37 N·m. The unloaded harmonic joint needs over 4 N·m |
| Test drag of 0.2% of working torque | **Far below measured gears** | 0.017 N·m against 0.37 N·m |
| Extra drag of 0–5% of the load | **Possibly too narrow** | Warming alone cut one harmonic drive's friction by 58% at top speed |
| 0.33° of play | **Plausible** | 0.12° cycloidal, 0.25° XM540 (maker), 0.59–2.6° printed planetary, 0.95° hobby servo |
| Heavy joint stiffness of 21,762 N·m/rad, resonance 175 Hz | **Speculative, probably too stiff for cheap gears** | 243 N·m/rad printed planetary, 1,614 calculated for a cable leg. The same joint would then resonate near 18 or 48 Hz |
| At least 50 Hz output torque | **Near the edge of real hardware** | 28 Hz capstan, 34 Hz cycloidal, 59 Hz AK10-9 |
| Finger tendon resistance | **Our projection is probably low** | [PACT](https://arxiv.org/abs/2611.05302) measured about 14%, 24% and 32% loss at three finger joints, at one pose, against our 3.3%. As extra motor torque that is 16%, 32% and 47% |

## Where current accuracy still matters

1. **Direct drive or a very low-friction cable stage.** Friction no longer hides the current error.
2. **Small changes while moving steadily one way.** Friction is then nearly constant, so a small change in current can still reach the output. This study did not test the smallest visible change.
3. **Ripple and noise.** Current ripple can be felt or heard even when the average is right. The AK10-9 already had 1.86 N·m peak to peak of torque ripple at zero current.
4. **Sensing rotor angle from the windings.** That is an electrical job, and gears do not enter it.

A force sensor after the gears lets the controller correct both slow friction and slow current offset. It needs a drive that responds quickly. It does not need an accurate absolute current.

## What this does not show

- We measured nothing. The servo reference is a known weight on an arm, with no stated uncertainty. The ergoCub reference is the makers' body model, not a torque sensor.
- Servo current comes from the servo's own register. A current offset error would be mixed into the fit.
- The servo scores leave out fast motion, where the arm's own inertia exceeds 10% of the gravity torque. Signals were smoothed over 105 ms using future samples, so a live estimator would do worse. With 55 ms of smoothing the friction model removed less, 12–37% instead of 22–51%. The straight-line error barely changed.
- The project joints are synthetic. Friction from a real gear at a similar load is a guide, not a prediction. An AK80-9 is large for a 1.6 N·m arm joint.
- The BAM authors publish fitted parameters but **not their raw logs**. Their three MD-300 units show holding bands that differ by 1.5 times at the same load.
- PACT estimated tendon tension from motor current, so its losses also contain motor and gear errors. We found no friction-fit result for a tendon finger.
- We found no open raw data for tendons, capstans, or dynamometer runs on Damiao, Unitree or CubeMars motors. One RobStride set exists without a licence, so we did not download it.
- "Stribeck" readings in the SO-101 data were rejected, because the servo's load register was at its limit.

## Reproduce

```
cd independent/commercial/external/mechanics
./fetch.sh                                  # about 325 MB, resumable
../../bin/light python3 library.py --verify # sizes and SHA-256
./run.sh                                    # analyses, comparison, 22 tests, about 40 s
```

[library.json](../../independent/commercial/external/mechanics/library.json) lists every source with its licence, instrument, conditions and hash, including those rejected and why. Results are in `dxl_result.json`, `ergocub_result.json`, `bam_result.json` and `compare_result.json` beside it.

Sources by name: [AK80-9](https://arxiv.org/abs/2110.01562), [AK10-9](https://tuprints.ulb.tu-darmstadt.de/server/api/core/bitstreams/6720369c-1ee4-45f1-a18c-cf3c1f4a25c6/content), [cycloidal](https://arxiv.org/abs/2410.16591), [PACT tendon finger](https://arxiv.org/abs/2611.05302), [capstan](https://www.osti.gov/pages/servlets/purl/1340266), [cable pulley](https://arxiv.org/abs/1806.10632), [printed planetary](https://arxiv.org/abs/2510.07197), [temperature](https://elib.dlr.de/120472/), [servo logs](https://doi.org/10.5281/zenodo.25367741), [ergoCub](https://huggingface.co/datasets/ami-iit/sensorless-torque-control), [SO-101](https://doi.org/10.5281/zenodo.23872294), [XM540 play](https://emanual.robotis.com/docs/en/dxl/x/xm540-w270/). All read 2026-12-21.
