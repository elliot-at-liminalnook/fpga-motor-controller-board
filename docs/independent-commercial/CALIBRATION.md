# Automatic calibration recovers most gear friction, but not a gentle hold

**On real recordings, calibration in software removed 30–61% of the torque error on servo motions and weights it had never seen. Finer current steps are unlikely to add to that.** Coarsening the servos' current reading from about 3 mA steps to 20 mA steps made joint torque error at most 0.2% larger. When a joint is nearly still, calibration helped little, because the same current then holds a wide range of loads.

We could not test a finer sensor than the servos have. Even so, this data gives no reason to build a board for milliampere sensing on a geared joint. If a joint must hold or feel small forces, add a fast force sensor after the gears and keep the bought drive.

Everything here is **our analysis of published measurements**, unless marked as simulated or estimated. We measured no hardware. Motor current is what the drive reads. Output torque is what the joint delivers.

## What was tested

| Joints | Reference for true torque | Amount |
|---|---|---|
| Three geared servos: XM430, XM540, XH540, one unit each | Known weight on a known arm | 656 recordings, about 55 minutes |
| ergoCub humanoid hip roll, left and right | Makers' body model, no sensor | 6 ramp and sine files, 9–11 minutes a side |
| ergoCub ankle pitch and roll, left and right, standing | **Six-axis force sensors in the feet** | 7 recordings, 3 minutes, on two days 20 days apart |

The ankle set is new to this project and adds a real force reference in real contact. We moved the foot forces to the ankle axes using the robot's published geometry. Our pressure centre matches the makers' within 0.4 mm. Total foot force is 0.4–2.7% below separate force plates.

Every estimate uses only past current and motor angle, as a live drive would. A test changes future samples and checks that nothing earlier moves. Joint angle is not an input, because with a weight on an arm the angle alone gives away the load.

## 1. How much error can calibration remove?

The comparison is a fitted straight line from current to torque. The servo test hides both the motion type and the weight. *Physics* is a friction model made of small springs that slip (Maxwell slip), plus load-dependent and speed-dependent friction. *Learned* adds a small neural network that corrects what physics leaves.

| Joint | Straight line | Physics | Physics + learned | Error removed (95% range) | Removed when nearly still |
|---|---:|---:|---:|---:|---:|
| XM430 | 0.310 N·m, 30% | 0.225 | 0.218, 21% | 30% (24–34) | 3% (−6 to 11) |
| XM540 | 0.440, 37% | 0.205 | 0.173, 15% | 61% (57–64) | 15% (6–23) |
| XH540 | 0.331, 29% | 0.159 | 0.129, 11% | 61% (57–64) | 29% (19–38) |
| Hip roll L / R | 3.29 / 3.59 | 2.22 / 3.35 | 1.98 / 2.59 | 40% / 28% | 3% / 5%, not distinguishable from zero |
| Ankle pitch L / R | 5.26 / 4.28 | 1.79 / 1.60 | 1.51 / 1.20 | 71% / 72% | 52% / 60% |
| Ankle roll L / R | 1.82 / 2.14 | 0.96 / 1.31 | 1.03 / 1.45 | 44% / 32% | **−43% / −50%, worse** |

Figures are average absolute errors. Percentages beside them are shares of the average load. Ranges resample whole recordings, so they do not cover new servo units. "Nearly still" means under 0.03 rad/s for servos and 0.01 rad/s for the robot.

- **While moving,** the same method removed 45–69% on servos and 66–83% on the robot.
- **Physics first is the safe choice.** On the servos, trees, networks and Gaussian processes on their own were all worse than physics plus a correction. On the ankles, trees alone came close, and beat physics plus network in roll.
- **We chose the network on the servos, and it was not best everywhere.** On new motions, physics plus decision trees did better on 6 of the 9 joints: both hips and both ankle rolls (49%, 36%, 56% and 49%), left ankle pitch (74% against 71%) and XM430 (32% against 30%). The error ranges overlap on all nine. *Corrected on 2026-12-23:* we had left out the last two. With few recordings, prefer the simpler correction.
- **A heavier weight than any in training** still worked: 41%, 66% and 63% removed.
- **Correcting while running** helped by 7–11% on servos and 11–23% on ankles. It needs the true torque, half a second late, so it needs a joint sensor.

## 2. Why it stops there

We looked for moments in different recordings where the motor signals almost matched, then asked how far the true torque still differed. That estimates the error no calculation on these signals can remove. RMS (root mean square) counts large misses more than the average error used above.

| Servo | Best model, RMS | Estimated floor, RMS | Same, nearly still |
|---|---:|---:|---:|
| XM430 | 0.307 N·m | 0.226 | 0.431 against 0.313 |
| XM540 | 0.276 | 0.204 | 0.520 against 0.365 |
| XH540 | 0.214 | 0.164 | 0.366 against 0.302 |

Better algorithms could therefore remove at most about a quarter of what is left. The floor includes errors in the reference and in the servo's own current reading.

**A still joint hides its load.** At one current, the middle 90% of true torques spans 1.10–1.46 N·m on these servos. Knowing which way the gear last moved cuts that band by 46–61% while moving, and not at all when still.

On one ankle joint the floor estimate came out above the error a model had achieved. That is impossible for a true floor, so we do not rely on it for the robot.

### What a sensor on the joint adds

| Added sensor | XM540 error | XM540 nearly still | Ankle pitch L | Evidence |
|---|---:|---:|---:|---|
| None, best model | 0.173 N·m | 0.373 | 1.51 | Real |
| Torque sensor, 20 ms late | 0.040 | 0.033 | 0.66 | Simulated sensor, real torque |
| Torque sensor, 100 ms late | 0.119 | 0.037 | **3.33** | Same |
| 100 ms late, plus motor signals | 0.093 | 0.037 | 1.37 | Same |

The simulated sensor has 1% gain error, 0.5% zero error and 0.3% noise. **It must be fast.** At 100 ms late it was worse than no sensor on a balancing ankle.

**A second encoder is a poor torque sensor here.** It can show the gears winding up. On the ankles wind-up followed torque well (typical correlation 0.80–0.96). Adding it to the physics model still cut error only 7–10% in pitch and 1–3% in roll. On the hips it showed nothing useful.

It does measure stiffness: about 21,000–22,000 N·m/rad for ankle pitch and 1,700–2,100 for ankle roll. Revision E's assumed 21,762 is thus realistic for one real joint and ten times too stiff for its neighbour.

## 3. Would better current sensing help?

We spoiled the recorded current, refitted the physics model and scored it again. This is the most direct test here of the milliampere effort.

| Added current error | XM430 | XM540 | XH540 | Ankle pitch L |
|---|---:|---:|---:|---:|
| Working current, RMS | 0.67 A | 0.55 A | 0.61 A | 1.26 A |
| Steps of 5 / 20 / 80 mA | 0 / 0.1 / 0.3% | 0 / 0 / 1.9% | 0 / 0 / −0.2% | 0 / 0 / 0.2% |
| Random noise, 20 / 100 mA | 0 / 1.0% | 0.1 / 3.1% | 0.1 / 2.9% | 0 / 0.5% |
| Zero drifts after calibration, 5 mA | 0.1% | 0.3% | 0.3% | 0% |
| Same, 20 mA | 1.5% | 4.8% | 4.5% | 0.3% |
| Same, 50 mA | 9% | 26% | 26% | 2% |
| Same, 100 mA | 33% | 82% | 85% | 8% |

Entries show how much larger the output-torque error became. All levels up to 400 mA are in the results file. The other three ankle joints and one hip gave the same picture: 20 mA of drift cost under 1%, and 100 mA cost 3–16%.

The learned model was more accurate and more sensitive. On the servos, 20 mA steps still cost at most 0.2%, but 80 mA steps cost 3–9%. A zero that shifted by 20 mA between recordings cost 1–12%.

**A steady zero matters more than fine steps.** An offset present during calibration is absorbed. One that moves afterwards is not. On the servos, drift of about 1% of working current cost under 1%. Drift of 3–4% cost up to 5%, and drift of 7–9% cost up to 26%.

As a rough guide for Revision E, 1% of its 30 A heavy holding current is 300 mA, and its goal there is 20 mA. For the brushed finger, 1% of the 0.75 A level is 7.5 mA, and the goal is 2 mA ([both listed here](topics/NEEDS.md)). This is an **estimate** that assumes similar gear friction, and a lightly loaded joint draws less current. It says nothing against those goals for direct drive.

**Hand check.** A zero that differs randomly between recordings should add as the square root of the sum of squares. For XH540, √(0.2305² + (2.10 × 0.020)²) = 0.234 N·m. The refit gave 0.238.

### Small changes during steady motion

This was a gap in round one. Friction is nearly constant while a joint moves steadily one way, so it cancels.

- Over 0.1–0.5 s, the error in a torque *change* was 0.063–0.103 N·m, equal to 31–64 mA.
- The direction of a change was right at least 95% of the time above 0.04–0.10 N·m.
- Current steps of 5 or 20 mA changed neither figure. Steps of 80 mA raised the error by 4–10%, and steps of 200 mA by 35–105%.

These figures are for the servos. On the robot's larger joints the error in a change was 0.7–2.2 N·m, and only four ankle recordings had enough steady motion to score.

Even in this best case, single milliamperes were invisible. Reference noise is included, so the true limit may be lower.

## 4. How fast does a calibration go stale?

| Calibration moved to | Error against one made there | After 15–60 s of new data |
|---|---|---|
| Same servo, 1–7 days later | 3–14% worse | 60 s: within 1–3% |
| Same servo, 4–8 °C warmer | 9–17% worse | 60 s: within 2–5% |
| Same servo, 4–8 °C cooler and lighter loads | 45–112% worse | 60 s: within 3–4% |
| Ankles, 20 days later | 12–29% worse | 15 s: from 18% better to 10% worse |
| Other side of the robot | 10% better to 22% worse | 60 s: 9% better to 7% worse |
| A different servo model | 80–177% worse | 60 s: within 6–9% |

The repair starts from the old model and may adjust every term. For the ankles, "new data" comes from the same later recording it is tested on.

**One minute of varied motion under known loads is enough.** Five seconds is not, and often made things worse. Correcting only the zero or overall friction size did not fix a different servo.

**One known weight works if it is near the working load.** About 90 s with a single weight gave a typical error of 0.18 and 0.22 N·m on other weights, against 0.13 and 0.16 for a full calibration. The heaviest weight was the worst teacher, at 0.33–0.34.

**We could not isolate temperature.** Hot recordings also carried heavier weights. Fitted friction change was −0.7, +1.6 and +2.5% per °C, with signs that disagree. We also cannot confirm that both ankle dates used the same robot.

## 5. Noticing unexpected contact

No recording contained a labelled collision. We told the detector the wrong weight, so the surprise torque was real gravity. We set the alarm on half the recordings and counted on the rest.

| Servo | Found 95% of the time above | False alarms on unseen half |
|---|---:|---:|
| XM430 | 2.0 N·m | 3.0 per minute |
| XM540 | 2.3 | 0.5 per minute |
| XH540 | 1.5 | 0.1 per minute |

The alarm was set for 0.5 per minute. **It did not hold on XM430**, and 6.5–7.4 minutes of test data is too little for a safety claim. These thresholds are 40–60% of the largest weight torque tested. Reacting only to sudden change found simulated steps of 0.9–1.1 N·m, with 1.2–8.9 false alarms per minute.

Motor signals can notice a hard bump. They cannot replace a touch or force sensor.

## What a drive can and cannot learn

| Property | Verdict | Evidence |
|---|---|---|
| Friction while moving | **Learnable** once a known load is supplied | 45–69% of error removed on servos, 66–83% on the robot |
| Torque per ampere, load friction | **Needs an independent reference**, such as one known weight | About 90 s with one weight: 0.18–0.22 N·m |
| Current sensor zero at calibration | **Learnable** | A 20 mA fixed offset did not raise the error on the servos |
| Later drift of that zero | **Needs a reference**, or a zero check with the motor off | 50 mA cost 9–26% on servos |
| Differences between units | **Learnable** in about a minute | Two sides of one robot; no second servo unit exists |
| Change over days | **Learnable** by repeating a short routine | 3–29% worse, mostly repaired in 15–60 s |
| Temperature effect | **Unknown here** | Mixed up with load |
| Small torque changes in steady motion | **Observable** above 0.04–0.10 N·m | Steps up to 20 mA made no difference |
| Gear stiffness | **Needs a second encoder** and a known torque | 21,000–22,000 and 1,700–2,100 N·m/rad |
| Load on a still joint | **Unobservable** from motor signals | 1.10–1.46 N·m band at one current |
| Light unexpected contact | **Unobservable** below about 1.5–2.3 N·m on these servos | Section 5 |
| Gear wear, play | **Not tested** | No suitable open data found |

## What this does not show

- Hobby-class servos and harmonic drives are not Revision E's gears. No planetary, tendon or cable recording was available.
- The servo's own current error is unknown and already in the data. We measured the harm of adding error, not the gain from removing it.
- Servo scores skip moments when the arm's own acceleration exceeds 10% of the weight torque.
- Each servo is one unit. The robot results come from few recordings, and the hips have no torque sensor.
- XM430 was used for tuning and XM540 for choosing. XH540 and the robot are the confirmation.
- We skipped one useful collision set because its single file is 788 MB, over our 500 MB limit ([record](https://zenodo.org/records/7240050)). Another was behind a bot check, which we did not try to pass.

## Reproduce

```
cd independent/commercial
external/mechanics/fetch.sh              # servo and hip recordings
studies/characterize/fetch.sh            # ankle recordings, 383 MB, hashes checked
studies/characterize/run.sh              # about 35 minutes, one core
bin/light python3 -B -m unittest tests.test_characterize
```

Every number is in [results.json](../../independent/commercial/studies/characterize/results.json). File hashes are in [sources.txt](../../independent/commercial/studies/characterize/sources.txt).

**Credits.** Servo logs: Jeong and Fernando, [10.5281/zenodo.25367741](https://doi.org/10.5281/zenodo.25367741), CC BY 4.0. Hips: [ami-iit/sensorless-torque-control](https://huggingface.co/datasets/ami-iit/sensorless-torque-control), BSD. Ankles: [ami-iit/actuator_net](https://huggingface.co/datasets/ami-iit/actuator_net), BSD-3-Clause, revision `5ab9722`. All read 2026-12-21.
