# Self-calibration: challenge of collectors A and B

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

23 December 2026. This page tests the 20 rules in [calibration-A](calibration-A.md) and [calibration-B](calibration-B.md) against their sources.

**Conclusion.** No rule is rejected outright, but only 6 of the 20 stand as written.
The two lists overlap heavily: 20 rules become 10 after merging, and shared papers must be counted once.
Four corrections matter most:

1. **Up-and-down averaging is not exact.** At 60 % gear efficiency it reads 13 % high (our arithmetic).
2. **Encoder error does not cost torque the way A calculates.** moteus already stores a 64-point angle correction for commutation (code reading).
3. **"Derate the datasheet torque constant by 15 %" is a guess.** One motor A cites gave *more* torque per ampere than its back-voltage predicts.
4. **Both lists missed bending.** On our joint, sag under load is about as large as a typical zero error.

We built, ran and measured nothing. "Our arithmetic" means a hand sum using the project's estimated joint: 15:1 gear, 20 pole pairs, 17.28 N.m, hand at 0.4 m.

**Terms.** *Held-out*: kept away from the fit and used only to check it. *Commutation*: aiming the motor current by rotor angle. *Kv*: speed per volt. *Play*: free movement in the gear. *Residual*: error left after a fit.

## Verdicts on list A

| Rule | Verdict | Reason in short |
|---|---|---|
| A1 Held-out poses | **Keep** | Two groups. "About 10" is one paper's count (nine), not a proven minimum |
| A2 Encoder table | **Keep with condition** | Gain is real; the torque sum is wrong for moteus |
| A3 Torque constant, up and down | **Keep with condition** | Good first test; biased when gear loss is high |
| A4 Offsets first | **Keep** | Supported, but add bending |
| A5 Parallel joints hide | **Keep** | Geometry, and two papers show it |
| A6 Touch instead of a tracker | **Keep with condition** | Planes alone are weak; the best tool needs a back-drivable arm |
| A7 Calibrate force sensor in place | **Keep with condition** | One robot, and one hand with a different baseline |
| A8 Warm up and tare | **Keep** | The maker says it; a robot study shows the drift |
| A9 Cogging map | **Keep with condition** | Optional for a geared joint |
| A10 Redo motor angle | **Keep** | The tool's own notes require it |

## Verdicts on list B

| Rule | Verdict | Reason in short |
|---|---|---|
| B1 Measure torque; derate 15 % | **Keep the measuring, drop 15 % as a rule** | Too few motors, mixed definitions |
| B2 Held-out poses | **Keep with condition** | Same rule as A1; one of three examples is misread |
| B3 Motor angle, no load, both ways | **Keep** | Mechanism is sound; one user report is misread |
| B4 Kv within 25 % | **Keep with condition** | 25 % catches only gross faults |
| B5 Zero belongs to one assembly | **Keep with condition** | "Every disassembly" depends on where the sensor sits |
| B6 Zeros first | **Keep with condition** | Same rule as A4; "four-fold" was a calculation |
| B7 Zero force sensor before contact | **Keep with condition** | Same sources as A8; the gripper figure is overstated |
| B8 Measure play first | **Keep with condition** | Right for us; "no table removes it" is too strong |
| B9 Encoder table | **Keep with condition** | Same test as A2, not a second one |
| B10 Version every calibration | **Keep with condition** | Good practice, no measured benefit |

## Evidence for each merged rule

### 1. Held-out poses (A1, B2)

- The humanoid paper supports A exactly: 9.19 to 2.88 mm on 31 fitted poses, but 9.89 to 4.54 mm on nine new ones ([arXiv 2507.16369](https://arxiv.org/pdf/2507.16369), sections V-C and V-D). Measured, high confidence.
- The touch-tool paper has separate "test" columns, but the page text does not say how those data were collected. Its error is distance from the model's own average point, so it shows consistency, not absolute accuracy ([arXiv 2503.12584](https://arxiv.org/html/2503.12584v1), Table I, IV-A).
- **B misreads one example.** The 0.18 to 0.22 mm in [arXiv 1908.07273](https://arxiv.org/pdf/1908.07273v1), Table VII, covers uncertainty in the zeros *only*. The authors' full prediction, Table VI, was 1.19 to 1.44 mm. New poses gave 1.51 to 1.84 mm (Table VIII). The fair gap is about 1.3 times, not eight.
- **B shows only the bad robot.** In [arXiv 2510.19962](https://arxiv.org/html/2510.19962), Table IV, the same fixed correction made robot R2 worse (1.08 to 1.17 mm) but R1 better (1.29 to 0.53 mm).
- **Fails when** the check shares the method's own assumption. The leg paper says its foot-height test is not external ground truth ([arXiv 2609.02306](https://arxiv.org/pdf/2609.02306), V-E).
- **Our size.** Holds. Use one outside check too, such as a ruler-measured point.

### 2. Encoder table (A2, B9)

- A's mirror address and B's mjbots link are **one test on one motor**. Count it once.
- The figures are right: worst error 2.496 % before, 0.292 % after six rounds, 0.073 % with a reference encoder. The post itself gives about 1.05 degrees, so B's doubt about units is settled ([mjbots](https://blog.mjbots.com/2025/02/06/nonlinear-encoder-compensation-with-no-reference/)). Page extract.
- **A's 7 % torque loss does not follow.** Normal moteus calibration stores 64 electrical-angle corrections around the turn (`motor.offset`, `fw/bldc_servo_structs.h`). The firmware adds them before aiming current (`ISR_UpdateCommutation`, `fw/motor_position.h`). An error that repeats every turn is therefore mostly removed from commutation already. Code reading, high confidence; the leftover is not measured.
- The table still matters for **position and speed readings**. Behind 15:1 the motor sensor's error shrinks 15 times. Our arithmetic: 1.05 / 15 = 0.07 degrees, or 0.5 mm at the hand. The MA600's 0.6 degree limit becomes 0.04 degrees, or 0.3 mm.
- B's SimpleFOC gain (6.71 to 0.62 rad/s) used a sensor deliberately offset by 0.5 mm on a seven-pole-pair motor ([forum](https://community.simplefoc.com/t/simplefoc-sensor-eccentricity-calibration/2212)). It is not a typical gain.
- **Condition.** Do it for an off-axis motor magnet, or if slow motion is rough. A sensor on the joint *output* gets no 15-times help, so check that one first.

### 3. Torque per ampere (A3, B1)

- **What is agreed.** Measure it. Datasheet against measured: 0.450 / 0.326 and 0.150 / 0.1392 N.m/A ([arXiv 2609.29031](https://arxiv.org/pdf/2609.29031), Table I), and 0.115 / 0.0989 ([arXiv 2609.19194](https://arxiv.org/html/2609.19194)).
- **Mixed definitions.** The last figure comes from a locked actuator with a 10:1 gearbox and an output load cell. It may include gear loss, so it is not clean proof of a wrong motor sheet.
- **Counter-example.** One motor gave 0.105 N.m/A by torque and 0.094 V.s/rad by back-voltage ([arXiv 2202.12395](https://arxiv.org/pdf/2202.12395)). Torque was 12 % *higher* than back-voltage predicts. The authors blame an imperfect voltage waveform. A lists the gap but not that it points the other way from B's rule.
- **Averaging has a limit.** It is exact only if friction is equal both ways. If efficiency is the same both ways, lifting needs load / efficiency and lowering needs load × efficiency. Our arithmetic:

| Gear efficiency | Lifting, N.m | Lowering, N.m | Average, N.m | Error of average | Error of lifting alone |
|---|---|---|---|---|---|
| 90 % | 19.20 | 15.55 | 17.38 | +0.6 % | +11 % |
| 80 % | 21.60 | 13.82 | 17.71 | +2.5 % | +25 % |
| 60 % | 28.80 | 10.37 | 19.58 | +13 % | +67 % |

- This range is realistic. A printed 14:1 compound planetary gear measured about 60 %, and a 7.2:1 single stage 60 to 80 % ([arXiv 2510.07197](https://arxiv.org/html/2510.07197)). Ours is a metal two-stage gear with no published efficiency, so its place in the table is unknown.
- **Condition.** Measure the bare motor first, then the joint. Report lifting and lowering separately. Do not use the average as a force or stop limit.
- **A drive detail both missed.** moteus calculates its torque constant as about 8.27 / Kv (`kTorqueFactor`, `fw/bldc_servo.cc`). An error in the stored Kv therefore goes straight into reported torque. Code reading, high confidence.
- Our motor's 0.083 N.m/A equals 8.27 / 100 for a 100 Kv motor. It may be a calculated figure, not a torque test. That is our inference.

### 4. Zeros first, then geometry (A4, B6)

- The dual-arm paper supports it. Zeros with fixed cameras reached 2.73 mm against 3.06 mm uncorrected. Freeing all geometry without cameras gave 224 mm over the workspace ([arXiv 2012.07548](https://ar5iv.labs.arxiv.org/html/2012.07548), 5.4 and 5.6). A and B both use this paper: count it once.
- **B's "four-fold" was theoretical.** The authors' measured check on new poses showed nearly three-fold (1908.07273, section VI).
- "Over 90 %" is cited from earlier work. The authors' own calculation gives over 95 % before correction and only 15 % after it. So zeros dominate **once**; the next error is something else.
- **Our size.** Holds for the first pass. Then go to missed rule M1, not straight to link lengths.

### 5. Parallel joints hide behind each other (A5)

- Confirmed in 2609.02306, V-C: individual pitch errors 0.366 degrees RMS, sums within about 0.02 degrees. The humanoid paper also fixed 50 values it could not identify.
- **Weaker than it looks on real robots.** Outside checks improved less than the foot-height figures: vertical drift fell 25.5 %, and foot-to-foot angle only from 5.22 to 4.09 degrees (V-F). Neither list reports this.
- **Our size.** Holds for any arm with shoulder and elbow pitch axes in line.

### 6. Touch instead of a laser tracker (A6)

- Self-touch was the best single method, and combinations did better (2012.07548). Without cameras the arm gained almost nothing: 3.06 to 3.04 mm.
- The touch tool requires motors that can be pushed by hand and an arm with spare joints (2503.12584). A joint with a closed brake does not qualify, and a high-friction 15:1 gear may not.
- **Condition.** Use at least two kinds of touch, or touch plus a camera. Include one known length, since touch alone cannot set the scale.

### 7. Force sensor in place, warm, and zeroed (A7, A8, B7)

- ATI's advice is quoted correctly: 30 to 45 minutes, then zero before each task ([ATI](https://www.ati-ia.com/Library/Documents/DriftExplanation.pdf), page 1). The figure is for ATI strain-gauge sensors.
- The iCub result is confirmed: 10.46 to 3.99 N ([arXiv 1812.00650](https://arxiv.org/pdf/1812.00650), V-B). It is the best of many fit settings, on one sensor. The follow-up is the same group and robot.
- **The hand paper is not a second proof about factory tables.** Its 0.87 N "before" used average values from other fingers, not a factory calibration ([arXiv 2612.06487](https://arxiv.org/pdf/2612.06487)).
- **Exception to zeroing.** The iCub follow-up says temperature compensation removed the need to zero before each experiment ([Sensors 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6960532/)). Page extract.
- **B overstates the gripper result.** Using the change in torque alone succeeded in 62.2 % of trials. The 100 % also needed noise added in training (2609.29031, Table VI).
- **Our size.** Zeroing applies to our strain-gauge flange. The six-axis fitting results do not transfer directly to a single-axis flange. Never let an automatic zero feed a stop limit, because it can hide a real load.

### 8. Motor angle: unloaded, both ways, redo after changes, check Kv (A10, B3, B4)

- Confirmed in the moteus guides and in the header of `utils/compensate_encoder.py`.
- A says only one error figure is published. There are two: 28 degrees electrical ([mjbots copy](https://blog-575.pages.dev/2019/01/26/encoder-autocalibration)) and about 36 degrees, from 1.7 degrees at 21 pole pairs ([Katz](https://build-its-inprogress.blogspot.com/2017/03/encoder-autocalibration-for-brushless.html)). Both are peak to peak.
- **B misreads a user report.** Removing the load did not fix that drive at first. The user credits erasing the old configuration, then calibrating unloaded ([ODrive forum](https://discourse.odriverobotics.com/t/motor-not-calibrating-with-relatively-high-friction-load/8894)).
- **The 25 % limit is loose.** The developer reports "often within 5%" ([mjbots](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/)). Since Kv sets reported torque, a 20 % Kv error passes the check and makes torque about 20 % wrong.
- **Condition.** Stop at 25 %, investigate above 10 %. The 10 % is our suggestion, not a published limit.

### 9. Zero, play and records (B5, B8, B10)

- **Zero after disassembly.** The finger-robot guide supports this for encoder-index homing ([ODRI](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/homing.html)). The second ODRI page does not mention disassembly. An output sensor whose magnet was not disturbed may keep its zero, but check it.
- **Power-up jumps** rest on two user reports. The cause of the encoder one was never confirmed.
- **Our size.** B's sum is right: one motor turn is 24 degrees, or 168 mm at the hand. This check is cheap and the fault is large, so keep it.
- **Play.** Our estimate is 10 mrad, range 2 to 30. That is 4 mm at the hand, range 0.8 to 12 mm. Published planetary gears measured 10 and 46 mrad (2510.07197). This may be our accuracy floor.
- B's "no table removes it" is too strong. Play can be modelled if load direction is known, or avoided by always arriving from one side (missed rule M2). A fixed table of *zeros* cannot remove it.
- **Records.** LeRobot's change is confirmed ([docs](https://huggingface.co/docs/lerobot/backwardcomp)). In 1908.07273 the robot's own interface prevented a full rollback, so a saved file may not be enough: test restoring it.

### 10. Cogging map (A9)

- Confirmed: 49 to 88 % less ripple over 11 motors, and arm error from 7.38 to 3.52 mm ([Piccoli and Yim](https://www.modlabupenn.org/wp-content/uploads/piccoli_matthew_anticogging_torque_ripple_suppression_modeling_and_parameter_selection.pdf)).
- The same paper credits earlier work (Armstrong, 1988) with mapping ripple on arms **behind a gearbox**. So it has been done; we did not open that paper for its gain.
- It also names friction as the leading ripple source for its motors at most PWM frequencies. A cogging table does not remove friction.
- ODrive calls its version experimental and warns of reduced stability margin ([guide](https://docs.odriverobotics.com/v/latest/guides/anticogging.html)).
- **Condition.** Only if slow motion or fine force is visibly rough after rules 2 and 8.

## Strong rules both lists missed

### M1. Correct for bending under load, not only for zeros

- **Why it works.** A motor-side sensor cannot see the gear and arm twist. Gravity makes that twist change with pose.
- **Our arithmetic.** 17.28 N.m / 1614 N.m/rad = 10.7 mrad, or 0.61 degrees. At 0.4 m that is 4.3 mm. The stiffness is an estimate; its range of half to one and a half gives 2.9 to 8.6 mm.
- **Evidence.** On two wheeled humanoids, joint and waist flex moved the hands 5.1 to 8.1 mm with 5 or 10 kg per arm. Modelling it cut held-out error by 0.48 to 1.13 mm on the loaded arms where the gain was significant ([arXiv 2611.07560](https://arxiv.org/pdf/2611.07560), section G). An industrial arm went from 102.3 to 26.8 µm when bending and other effects were added to geometry ([arXiv 2601.16638](https://arxiv.org/pdf/2601.16638v1), Table I).
- **When it fails.** Part of the sag hides inside fitted zeros, so a fit at one payload can be wrong at another. An output sensor sees gear twist but not link bending.
- **Strength.** Strong: measured by two groups. Medium for our 4.3 mm.
- **Check in under an hour.** On a guarded, supported rig, hold one pose with no load and then with a known weight. Read the drop on a fixed ruler from a distance.

### M2. Calibrate warm, and reach every pose from the same side

- **Why it works.** Arriving from one side keeps gear play closed the same way. A warm machine has stopped drifting.
- **Evidence.** The 26.8 µm study approached every pose from one direction, warmed the robot, and confirmed steady temperature. It warns that accuracy is limited when one-sided arrival cannot be guaranteed (2601.16638). A separate study on a small industrial arm confirms that approach direction affects repeatability ([abstract](https://doaj.org/article/8e27215cd3204bc386c52486ae4b4021)); its full text refused access, so we have no size for the effect.
- **When it fails.** Normal work arrives from both sides. Then add the full play to the expected error: 4 mm for our estimate.
- **Strength.** Strong for the practice, medium for the size of the gain.
- **Check in under an hour.** Reach one pose ten times from above and ten from below. The gap between the two averages is what play and friction cost.

### M3. Before recording, check that the chosen poses can reveal each unknown

- **Why it works.** If changing an unknown barely changes the predicted readings, noise decides its value.
- **Evidence.** The classic pose-selection paper removes poorly identifiable values first, and quotes earlier advice to keep the condition number below 100 ([Nahvi and Hollerbach 1996](https://users.cs.utah.edu/~jmh/Papers/Nahvi_ICRA96.pdf), introduction). *Condition number*: how unevenly the data constrain the unknowns; lower is better. The humanoid paper chose its 31 poses from 1,500 candidates this way.
- **More poses can add little.** In 2609.02306 most of the gain came from the first added, different stance.
- **When it fails.** A good score limits only the error from noise. It does not detect play, bending or a wrong model. The figure of 100 also depends on how units are scaled.
- **Strength.** Strong for the method, medium for the number 100.
- **Check in under an hour.** Yes, on paper or in the arm model: nudge each unknown by 1 degree and list the change in every reading.

**Considered, not added: match sensor clocks.** An arm moving at 1 rad/s with a 10 ms timing error reads 10 mrad wrong, or 4 mm at 0.4 m (our arithmetic). The paper we opened gave no direct before-and-after figure. Until then, record while standing still.

## Suggested merged set for the guide

1. Judge on held-out poses plus one outside measurement (A1, B2).
2. Calibrate the motor angle unloaded, both ways; redo it after any encoder change; check Kv (A10, B3, B4).
3. Measure torque per ampere, bare motor then joint, and report both directions (A3, B1).
4. Measure play and approach from one side (B8, M2).
5. Correct zeros first (A4, B6).
6. Then correct bending (M1).
7. Check that the poses can separate the unknowns, especially parallel joints (A5, M3).
8. Use two kinds of touch and one known length (A6).
9. Warm and zero force sensors, never in contact (A7, A8, B7).
10. Tie each zero to one assembly, check it at power-up, and keep versions (B5, B10).

Encoder and cogging tables (A2, B9, A9) become optional steps for rough slow motion.

## Findings that affect project files

| Finding | Evidence type | Confidence | Affects |
|---|---|---|---|
| Sag of about 4.3 mm (2.9 to 8.6) at the hand under the 17.28 N.m load | Estimate | Medium: stiffness is estimated | `topics/VIRTUALJOINT.md`, `CALIBRATION.md` |
| Reported moteus torque inherits any Kv error | Code reading | High | `topics/VIRTUALJOINT.md`, `topics/ROBOTSTOP.md` |
| The 0.083 N.m/A may be calculated from Kv, not measured | Inference | Medium: the numbers match, the maker's method was not found | `joint/outside/PARTS.md` |
| moteus already corrects repeating encoder error for commutation | Code reading | High; leftover error not measured | `topics/RIPPLE.md` |

## Experiment card

- **Question.** Is up-and-down averaging good enough on our gear?
- **Why it matters.** It decides whether motor current can stand in for the force flange.
- **Method.** Known weight on a guarded, supported rig. Slow sweeps both ways, with the force flange as reference. Repeat warm.
- **Expected by hand.** At 80 % efficiency the average is 2.5 % high and lifting alone 25 % high.
- **Would change our minds.** An average more than 10 % off. Then current must not set any force limit.
- **Load.** Hardware. **Priority.** High, once a joint exists.

## Limits of this check

- Papers were read as extracted text or through a page reader. Values shown only in graphs were not checked.
- Not re-checked here: A's Lund thesis, the easy_handeye forum question, and the force-sensor polynomial figures. The Kinova arm's gear type rests on the touch-tool paper's own words.
- Page-reader extracts can contain mistakes. We read the extracted text directly for 2507.16369, 2609.02306, 1908.07273, 2609.29031, 2202.12395, 1812.00650, 2612.06487, 2611.07560, 2601.16638, the ATI sheet, Piccoli and Yim, and Nahvi and Hollerbach.
- We found no published before-and-after calibration of a 15:1 planetary joint of 10 to 60 N.m, in about seven general searches.
