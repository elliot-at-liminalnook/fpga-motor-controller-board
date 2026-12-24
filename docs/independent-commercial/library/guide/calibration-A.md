# Self-calibration: the 10 strongest rules (collector A)

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Conclusion: calibrate in this order: motor angle, encoder table, motor angle again, cogging map, joint zero, joint torque, arm geometry, force sensors. Judge every step on data that was not used for the fit. Published gains run from about 2 to 40 times. The one arm with planetary gears and play gained only about 2 times.**

Written 2026-12-23. Nothing was built, run or measured by us. Sums for "our joint" use the model inputs in [PARTS](../../../../independent/commercial/joint/outside/PARTS.md): 20 pole pairs, 15:1 gear, 17.28 N·m load with the arm level and the hand at 0.4 m. Its friction (0.609 N·m + 0.119 × load) is an estimate.

Terms used below:

- **Residual**: the error left over after a fit.
- **Held-out data**: poses or runs kept away from the fit and used only for the check.
- **Joint offset**: the difference between where a joint sensor says zero is and where it really is.
- **Torque constant**: motor torque per ampere.
- **Cogging**: the pull of the magnets towards the iron teeth. It is there with no current.
- **Electrical angle**: motor angle times pole pairs. The drive needs this angle to aim its current.
- **Tare** (also "bias"): call the present reading of a force sensor zero.

## The rules

### 1. Never judge a calibration by its own fit: keep about 10 poses back and check those

- **Why it works.** A fit with many unknowns can hide errors inside its own data. New poses expose that.
- **Evidence.** Five arms fitted with a cheap touch tool improved from 3.3–10.6 mm to 0.24–0.35 mm on held-out data (four Franka arms) and from 0.81 to 0.27 mm (KUKA). Their fit data looked better still, 0.11–0.18 mm. A small Kinova arm with planetary gears and play showed 1.52 mm on the fit but 2.66 mm held-out.
- **Second source.** A 1.75 m humanoid touched a table in 31 poses. Fit residual fell from 9.19 to 2.88 mm. In nine other poses the error only fell from 9.89 to 4.54 mm.
- **When it fails.** Held-out poses close to the fitted ones prove little. Held-out data also cannot reveal an error shared by the method, such as a table that is not flat.
- **Strength.** Strong: measured, two independent groups.
- **Sources.** [MUKCa, arXiv 2503.12584](https://arxiv.org/html/2503.12584v1), Table I and section IV-A. [Single-plane humanoid calibration, arXiv 2507.16369](https://arxiv.org/pdf/2507.16369), sections V-C and V-D.
- **Check in under an hour.** Yes. Touch one fixed point from 10 new poses. The spread of the computed positions is the real error.

### 2. Correct each angle sensor with a table made in place, against a better sensor; spinning alone gets you only part of the way

- **Why it works.** An off-centre or tilted magnet gives an error that repeats every turn. A table can subtract what repeats.
- **Evidence, one test on one motor.** Magnet beside the shaft, no reference used: worst error fell from 2.50 % to 0.29 % of a turn (9.0° to 1.05°) in six rounds. A table made from a precision ring encoder reached 0.07 % (0.26°).
- **Second source.** Three Hall sensors calibrated by their own motor improved from 5.7 to 2.2 mrad RMS, 2.6 times.
- **Maker's figure for a centred chip.** MA600: at most 0.6° at 25 °C before, 0.1° after a 32-point table. Warming adds up to 0.0045° per °C below 85 °C.
- **For our joint.** Electrical error is 20 times larger. 1.05° becomes 21°, which costs 1 − cos 21° = 7 % of torque. 0.1° becomes 2° and costs almost nothing.
- **When it fails.** The spinning method reads real speed changes as sensor error, so cogging, friction and gravity spoil it. A table is void once the magnet or board moves.
- **Strength.** Strong for the table. Medium for the size of the gain without a reference: two single-motor tests.
- **Sources.** [Encoder compensation with no reference](https://blog-575.pages.dev/2025/02/06/nonlinear-encoder-compensation-with-no-reference), results table; degrees are our conversion. [Self-calibrating position measurements, arXiv 2505.04245](https://arxiv.org/html/2505.04245v1), section 5.3. MA600 datasheet Rev. 1.0, accuracy table (local file `angle_ma600_r1.pdf`).
- **Low-hanging fruit.** The moteus source already has both methods: `utils/compensate_encoder.py`, with and without `--reference-encoder`.
- **Check in under an hour.** Yes. `utils/compare_encoders.py` plots one sensor against another.

### 3. Measure torque per ampere on the finished joint with a known weight, moving slowly up and down, and average the two

- **Why it works.** Friction adds to the current going up and subtracts going down. The average leaves the load; half the difference is friction.
- **Sum for our joint, level arm.** Friction 0.609 + 0.119 × 17.28 = 2.67 N·m. Going up needs 19.95 N·m, going down 14.61 N·m. The average is 17.28 N·m. Using one direction alone is wrong by 15 %.
- **Evidence for the method.** A current-controlled arm was calibrated this way from −90° to +90°, 50 times. Most current-to-torque ratios stayed in a narrow band. The friction of joint 1 kept drifting.
- **Evidence that the data sheet or KV is not enough.** One motor measured 0.105 N·m/A when held still but 0.094 V·s/rad when back-driven, where theory says equal: 12 % apart. Another team's motor tester gave lower constants than the maker's for three actuator types; the text gives no percentages.
- **What is left after a good fit.** On a 6:1 actuator, torque from current still missed by 0.16 N·m RMS over 0–2 N·m. A torque sensor missed by 0.03 N·m.
- **When it fails.** Near standstill, at reversal, on an upright axis, or if friction differs up and down. It gives no answer for high current, where the iron saturates. Heat also shifts it: a typical magnet grade loses 0.12 % per °C, so 60 °C hotter means about 7 % less torque per ampere. The magnet grade in our motor is unknown.
- **Strength.** Strong for the need and the method. Medium for our 15 %, which rests on an estimated friction.
- **Sources.** [Current-based impedance control, arXiv 2403.13079](https://arxiv.org/html/2403.13079v1), sections IV-A and VI-A. [Open-source actuators, arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), motor characterisation results. [StaccaToe, arXiv 2404.05039](https://ar5iv.labs.arxiv.org/html/2404.05039), section II-D. [Contact sensing with torque sensors, arXiv 2510.10843](https://arxiv.org/html/2510.10843v1), section V-B. [Arnold N42H sheet](https://www.arnoldmagnetics.com/wp-content/uploads/2017/11/N42H-151021.pdf), reversible coefficient of induction.
- **Check in under an hour.** Yes, once a guarded, supported test arm exists. Repeat it warm.

### 4. Correct joint offsets first; free the link lengths and axis angles only if held-out error falls

- **Why it works.** Offsets are few and usually the largest error. Lengths and angles are many and can trade against each other.
- **Evidence.** On the humanoid of rule 1 the largest angular errors found were joint offsets, up to about 1.5°. On an industrial two-arm robot, offsets fitted from touch and fixed cameras cut the error against a laser tracker from 3.06 to 2.73 mm; the tracker itself reached 2.63 mm. Freeing all geometry did not beat the maker's numbers over the whole workspace, and without cameras it gave absurd lengths, about 0.2 m wrong.
- **What a degree costs.** One degree on one surgical-robot joint added 3.4 mm at the tip. For our arm, 0.4 m × 0.01745 = 7 mm per degree.
- **When it fails.** Printed or hand-assembled arms may have real length errors. Then free the lengths too, but use rule 1. Very accurate arms with rich data do gain from the full fit (rule 1, Franka).
- **Strength.** Strong for offsets first. Medium for stopping there.
- **Sources.** [Self-contained dual-arm calibration, arXiv 2012.07548](https://ar5iv.labs.arxiv.org/html/2012.07548), sections 5.3, 5.4 and 5.6. [arXiv 2507.16369](https://arxiv.org/pdf/2507.16369), figure 8. [da Vinci research kit caveats, arXiv 2210.13598](https://arxiv.org/pdf/2210.13598), potentiometer section (simulated paths).
- **Check in under an hour.** Yes. Fit the same data twice, offsets only and everything, and compare held-out error.

### 5. Joints with parallel axes hide behind each other: orientation alone shows only the sum of their offsets

- **Why it works.** Turn the shoulder by +1° and the elbow by −1° and the hand keeps its angle. A tilt sensor (IMU) cannot see the difference; only the hand's position changes.
- **Evidence.** On humanoid legs, individual pitch offsets were wrong by 0.37° RMS while their sums were right to about 0.02°. Shifting one assumed knee angle by 2° moved single results by 0.6–1.9° and the sums by at most 0.007°. These figures are from simulation.
- **Real robots.** The same method reduced held-out foot-height error from 4.26 to 2.20 mm and from 8.03 to 1.43 mm.
- **What to do.** Set one joint of each parallel group by a mechanical reference, or measure position too, in poses with very different bends.
- **When it fails.** It matters less when only the hand's final angle matters.
- **Strength.** Strong: geometry, plus the test above. The humanoid in rule 1 likewise had to fix 50 values it could not identify.
- **Source.** [Contact-constrained joint-offset calibration, arXiv 2609.02306](https://arxiv.org/pdf/2609.02306), sections IV-C, V-C and V-E.
- **Check in under an hour.** Yes, on paper. Add +1° and −1° to two parallel joints in the arm model. If the predicted measurements barely change, that data cannot separate them.

### 6. No laser tracker is needed: let the arm touch itself, one fixed point, or a flat table

- **Why it works.** Each touch says "these two computed points are the same". Wrong offsets make them disagree.
- **Evidence.** Touching a fixed ball socket gave the results in rule 1, with at least 30 samples per socket and a few minutes per recording. Table touches gave the humanoid result. In the direct comparison, self-touch was the best single method, and touch plus cameras was better than any one alone.
- **When it fails.** Planes alone were poor: they asked for a tool-length correction of 13 ± 3 mm, where self-touch gave 4.31 ± 0.05 mm. On an arm that is already good, the gain is small (3.06 to 3.04 mm without cameras). Touch gives no tool angle. The arm bends under load and gear play adds error, so press lightly and always load the gears the same way.
- **Strength.** Strong: three groups measured gains.
- **Sources.** [arXiv 2503.12584](https://arxiv.org/html/2503.12584v1), section III. [arXiv 2507.16369](https://arxiv.org/pdf/2507.16369), section V. [arXiv 2012.07548](https://ar5iv.labs.arxiv.org/html/2012.07548), table 5 and section 5.4.
- **Check in under an hour.** Nearly. Recording takes minutes; the first set-up takes longer.

### 7. Calibrate a force sensor after it is bolted into the robot; the factory table no longer fits

- **Why it works.** Bolting strains the sensor body. The robot's own known weight, moved through many angles, provides the reference.
- **Evidence.** On one humanoid, false contact force fell from 10.46 to 3.99 N (62 %) with in-place calibration including temperature. A follow-up found 8.9 to 3.0 N and 11.2 to 2.4 N on the two sideways axes. The low-level controller then tolerated gains up to about 50 % higher in some joints.
- **Second robot type.** A torque-sensing robot hand calibrated by pressing fingertips together cut force error from 0.87 to 0.39 N in six minutes. It needed one outside force reading to set the scale.
- **When it fails.** The robot's mass model must be good. Forces never seen in the calibration are guesses. Self-contact alone cannot find the absolute scale.
- **Strength.** Strong: measured by two groups. The first two results come from the same group and robot.
- **Sources.** [In-place calibration with temperature, arXiv 1812.00650](https://arxiv.org/pdf/1812.00650), section V-B and table IV. [Follow-up, Sensors 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6960532/), tables 6, A1 and A2. [Hand torque sensors, arXiv 2612.06487](https://arxiv.org/pdf/2612.06487), results and table I.
- **Check in under an hour.** Yes. Hold the hand free in 10 directions and subtract its weight. What remains should be zero.

### 8. Warm a strain-gauge force sensor for 30–45 minutes and tare it before every task, never while touching

- **Why it works.** The reading creeps with temperature. A tare removes the creep so far; it does not stop it.
- **Evidence.** A leading maker gives both numbers and advises a tare before each cycle, even at 30–60 s cycles. On the humanoid of rule 7 the hip sensor went from 28 to 36 °C within minutes and to 50 °C in two hours. Adding temperature to the fit cut the mean square error on the vertical axis by 69 %.
- **When it fails.** A tare during contact hides a real force. A walking robot has no safe moment to tare, so it needs a temperature correction. The gain error stays.
- **Strength.** Strong: maker's advice plus an independent measurement. Other sensor types need their own time.
- **Sources.** [ATI drift recommendations](https://www.ati-ia.com/Library/Documents/DriftExplanation.pdf), page 1. [arXiv 1812.00650](https://arxiv.org/pdf/1812.00650), sections IV-A, IV-C and V-A.
- **Check in under an hour.** Yes. Log the unloaded sensor for 45 minutes from cold.

### 9. Map cogging once, in both directions, on the bare motor; expect half to nearly nine tenths of the ripple to go

- **Why it works.** Cogging repeats with rotor angle. Friction changes sign with direction, so the average of both directions leaves cogging.
- **Evidence.** Eleven cheap motors lost 49–88 % of their torque ripple using only the position sensor. The average was 69 % at coarse PWM steps. A direct-drive arm's path error fell from 7.38 to 3.52 mm.
- **When it fails.** Those were direct-drive motors. Behind a 15:1 gear, tooth ripple and friction may dominate, and we found no measured gain for such a joint. The map must be remade if the encoder table changes.
- **Strength.** Strong for the motor: measured against a torque sensor. Folklore for a geared joint.
- **Source.** [Piccoli and Yim, IJRR 2016](https://www.modlabupenn.org/wp-content/uploads/piccoli_matthew_anticogging_torque_ripple_suppression_modeling_and_parameter_selection.pdf), results, arm test and conclusion.
- **Low-hanging fruit.** The moteus source has `utils/compensate_cogging.py` with a 1,024-entry table. It asks for a free, unloaded motor, so run it before fitting the gearbox.
- **Check in under an hour.** Yes. Plot the current needed for slow motion before and after.

### 10. Redo the motor-angle calibration after any change to magnet, encoder table or mounting, then check KV

- **Why it works.** The drive aims current by the encoder. A wrong angle gives less torque for the same heat: torque scales with the cosine of the electrical error.
- **Evidence.** A badly placed magnet gave a 28° electrical error, peak to peak. The cure was a sweep of one full turn forward and back, averaged over one electrical cycle. The drive maker warns that a broken set-up can still report success, and names a grossly wrong KV as a main sign.
- **When it fails.** A loaded or sticky joint pulls the rotor off the commanded angle, so the result is biased. The motor must turn freely. The default routine spins fast; `--cal-force-kv` limits it to one turn each way.
- **Strength.** Medium to strong: physics and maker's guidance, but only one published error figure.
- **Sources.** [Encoder autocalibration](https://blog-575.pages.dev/2019/01/26/encoder-autocalibration). moteus `docs/guides/calibration.md` ("Limited rotation"), `docs/troubleshooting/calibration.md` ("The bad news") and the header of `utils/compensate_encoder.py`, in the local vendor copy.
- **Check in under an hour.** Yes. Run it three times and compare offset and KV. Compare KV with the motor's label.

## Rules rejected, and why

| Candidate | Why it is not in the ten |
|---|---|
| "Homing against a hard stop gives a precise zero" | An open robot-finger project says the found position varies a little with softness, and suggests stop **plus** encoder index when that is not enough. We found no published repeatability in degrees for a geared joint. Use a stop to find the right motor turn, not the fine zero. [Homing guide](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/homing.html) |
| "Use a pin or cup fixture for the zero" | Promising: about 3 µm repeatability at the pin and 0.18 mm at the tool over 96 cycles. But it is one thesis on one cobot, and we could open only the abstract. [Lund 2026](https://lup.lub.lu.se/student-papers/search/publication/9246445) |
| "Torque constant = 8.27 / KV is good enough" | Good as a first setting (ODrive documentation, `docs/getting-started.rst`, local vendor copy). The 12 % gap in rule 3 shows why it should not set a force or safety limit |
| "Map gear error with a Fourier series" | It worked on an industrial robot: 83 % better on one axis, 49 % on another. It needed a laser tracker, and the authors name load and temperature as missing. Too early for us. [arXiv 2610.23882](https://arxiv.org/pdf/2610.23882) |
| "More poses are always better" | The humanoid needed 31 well-chosen poses. We found no trustworthy fixed number or multiple. Pose variety matters more than count |
| "Use a high-order polynomial for force sensors" | One study found that the highest-order model fitted slightly better but did worse on validation data. [arXiv 2312.09846](https://arxiv.org/pdf/2312.09846), table II |
| "Free-spin self-calibration reaches arc-second accuracy" | Reported for precision spindles at high speed. We could not open the papers, and a geared joint cannot coast like that. Unverified |
| "Calibrate torque gains from the robot's own motion and one known payload" | Well-known work on industrial arms, but the full papers refused access, so their error figures are unverified. Rule 3 is the simple version |

## What this means for the project

| Finding | Affects | Confidence |
|---|---|---|
| Encoder and cogging tables are existing moteus tools, so we need not write them | RECOMMENDATION.md, WHERE-CUSTOM.md | High: code read, not run |
| Do both on the bare motor, before the gearbox goes on | topics/VIRTUALJOINT.md | High: the tool and guide ask for a free motor |
| A one-way current reading can be 15 % off in torque; do not use it as a load limit without the up-and-down test | topics/VIRTUALJOINT.md, topics/ROBOTSTOP.md | Medium: friction is an estimate |
| A planetary arm may stop improving at a few millimetres, however good the fit | topics/VIRTUALJOINT.md | Medium: one small arm, 2.66 mm held-out |

## Experiment card

- **Question.** How far apart are the up and down currents on our real joint, cold and warm?
- **Why it matters.** It decides whether current can stand in for a torque sensor.
- **Method.** Known weight on a guarded, supported test arm. Slow sweeps both ways, first cold, then after an hour of work.
- **Expected by hand.** Level arm: 19.95 and 14.61 N·m at the joint. With 15:1 and 0.083 N·m/A that is 19.95 / 1.245 = 16.0 A and 14.61 / 1.245 = 11.7 A.
- **Would change our minds.** An average more than 10 % from the known load, or a friction change of more than half between cold and warm. Then fit a torque sensor.
- **Load.** Hardware. **Priority.** High, as soon as a joint exists.

## Limits of this page

- Several papers were read as extracted text or through a page reader, so figures drawn only in graphs were not checked.
- The two drive-maker blog posts were read on a mirror address, not the maker's own site.
- No published before-and-after result was found for a 15:1 planetary joint calibrated only with its own sensors. That comes from about 20 general web searches, not a full literature review.
