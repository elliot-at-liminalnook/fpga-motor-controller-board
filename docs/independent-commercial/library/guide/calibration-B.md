# Self-calibration: rules (collector B)

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

23 December 2026. Searched mainly in open calibration tools, their users' reports, and papers that publish before-and-after errors.

**Conclusion.** Three mistakes recur.
People trust the datasheet torque constant, which was 8 to 38% too high in the three motors found here.
They judge a calibration on the same data that produced it.
They lose the link between a joint's stored zero and the hardware it belongs to.
None needs an expensive instrument to catch.

Nothing here was measured by this project. Lines marked "our arithmetic" are hand estimates for the virtual joint: 20 pole pairs, 15:1 gear, hand 0.4 m out.
Any check that powers a joint belongs on a guarded rig, read from a distance, with the arm off unless stated.

**Terms.**
*Torque constant*: torque per amp of motor current.
*Kv*: motor speed per volt; in theory it fixes the torque constant.
*Pole pairs*: how many times the magnetic pattern repeats per motor turn.
*Commutation*: steering current to match the rotor's magnetic angle.
*Joint zero*: the stored number that says where 0 degrees is.
*Held-out poses*: poses kept out of the fit and used only for checking.

## The rules

### 1. Measure torque per amp at the joint output; until then, derate the datasheet value by about 15%

- **Why it works.** The sheet may use another current convention, and motors and current sensors vary. A lever and a scale measure all of it together, gear loss included.
- **Evidence.**

| Motor or actuator | Sheet, N.m/A | Measured, N.m/A | Sheet too high by | Source |
|---|---|---|---|---|
| GL60 KV25 | 0.450 | 0.326 | 38% | [1], Table I |
| GL40 KV70 | 0.150 | 0.1392 | 7.8% | [1], Table I |
| 76 mm frameless motor with 10:1 gear | 0.115 | 0.09888 | 16% | [2], Torque Estimation |

- The authors of [2] say makers' values are often 15 to 20% high.
- A moteus-based geared servo also gave less torque per amp than its Kv predicted, and the loss grew faster than expected at high current [3].
- **When it fails.** One low-current slope does not cover high current. The moteus firmware has a correction for this, but it is off by default and must be fitted by hand [4]. A stalled test also says little about friction while moving.
- **Strength.** Strong that a gap exists: three independent groups measured one. Medium for 15%, which is a starting guess from three motors, not a bound.
- **Check in an hour.** Push a lever of known length against a scale. Take five currents up and five down, in both directions. Fit the slope, and compare the top point with the line.
- **Affects.** `topics/VIRTUALJOINT.md` and `joint/outside/PARTS.md`, which list 0.083 N.m/A. Our arithmetic: holding 17.3 N.m needs 17.3 / 15 / 0.083 = 13.9 A before gear loss. If the sheet is 16% high, it needs 16.1 A.

### 2. Judge a calibration only on poses it never saw, spread over the whole working space

- **Why it works.** A fit with many free numbers can hide errors in the poses it was given. New poses expose that.
- **Evidence.**
  - A dual-arm study fitted all geometry from contact data alone. Its own contact error fell to 0.59 mm, while a laser tracker found 224 mm of error over the workspace [5, sections 5.6 onward].
  - Another arm's fitted model predicted 0.18 to 0.22 mm of error. Held-out poses showed 1.5 to 1.8 mm [6, Tables VII and VIII].
  - On one industrial arm, the best fixed correction gave 1.17 mm mean error on 1,500 test poses. The uncorrected model gave 1.08 mm [7, Table IV].
- **When it fails.** Held-out poses from the same small region, or measured with the same faulty sensor, share the same blind spot.
- **Strength.** Strong: three independent measured cases.
- **Check in an hour.** Keep back 30% of the poses, including the far corners. Reject the new numbers if held-out error is not better than before calibration.
- **Affects.** `CALIBRATION.md`.

### 3. Find the motor angle with no load, sweep both ways, and average

- **Why it works.** The routine assumes the rotor sits exactly where the drive's magnetic field points. A load or friction drags it to one side. Friction reverses sign with direction, so averaging a forward and a backward sweep cancels it [8].
- **Why it matters.** Lost torque follows the cosine of the electrical angle error, which is pole pairs times mechanical error. Our arithmetic for 20 pole pairs: 1 degree costs 6%, and 2 degrees costs 23%.
- **Evidence.** The moteus manual requires a freely spinning motor [9]. An ODrive forum answer says a load makes the result imprecise [10]. One user's high-friction drive would not calibrate until the load was removed [11].
- **When it fails.** Averaging does not cancel gravity, which pulls the same way in both directions. Many gearboxes are acceptable; moteus says calibrate before assembly if friction is too high [12].
- **Strength.** Strong on the mechanism: two drive projects and one published method agree. No source gave the error in degrees against load.
- **Check in an hour.** Calibrate the bare motor three times and once with the gearbox fitted. Compare the stored angles.
- **Affects.** `COMMISSIONING.md`, `topics/FIRSTJOINT.md`. Forcing a known Kv limits moteus to one rotor turn each way [9]. Our arithmetic: that is 360 / 15 = 24 degrees at the joint.

### 4. Never accept "calibration succeeded" alone; stop if measured Kv is more than 25% from the sheet

- **Why it works.** Kv is a second, independent view of the same motor. A slipped magnet, wrong pole count or bad joint tends to spoil it.
- **Evidence.** The moteus guide warns that a broken setup can still report success, and names a grossly wrong Kv as a main sign [12]. Its developer reports that automatic Kv is nearly always within 25% of actual, and often within 5% [13].
- **When it fails.** A Kv inside 25% proves little: rule 1 still applies. Stiction, the extra force needed to start moving, caused poor Kv readings in older versions [13]. A forced Kv skips this check.
- **Strength.** Medium: one project, though it is the drive we plan to buy. The 25% stop limit is our reading of the developer's accuracy figure, not his rule.
- **Check in an hour.** Compare Kv with the sheet, then compare no-load current at equal speed in both directions. A clear difference suggests a wrong angle.
- **Affects.** `COMMISSIONING.md`.

### 5. Treat a joint zero as belonging to one assembled joint: redo it after any disassembly, and check it at every power-up

- **Why it works.** The zero depends on how the magnet or encoder disc happens to sit. A motor-side encoder also repeats every motor turn, so it cannot tell which turn the joint is in.
- **Evidence.**
  - The open Solo and finger robots need a new offset each time a joint is taken apart, if they home to an encoder mark [14].
  - A collaborative arm came back from a power cut with one joint 360 degrees out. Deleting the stored position file did not fix it [15].
  - One user found about half of 12 older absolute encoders changed position across power cycles. Swapping drives did not help [16].
- **When it fails.** A pose check only finds errors larger than the pose repeats.
- **Strength.** Strong for redoing after disassembly. Medium for how often power-up faults occur, since those are user reports.
- **Check in an hour.** Mark a rest pose. Power-cycle 20 times without moving, then 20 times after moving by hand while unpowered. Every reading should agree.
- **Affects.** `topics/ROBOTSTOP.md`, `topics/VIRTUALJOINT.md`. Our arithmetic: one motor turn is 24 degrees at a 15:1 joint, or 168 mm of travel at the hand. moteus can use an output sensor to pick the turn at startup [17]. That sensor must be right within 12 degrees, less gear play and margin.

### 6. Correct joint zeros first; add link lengths and other geometry only if an outside measurement supports them

- **Why it works.** Zero errors usually dominate, and there is only one per joint. Extra parameters can trade against each other without changing the data.
- **Evidence.**
  - One paper cites earlier work putting over 90% of arm position error on joint zeros. Correcting only the zeros cut its own average error about four-fold [6, abstract and section I].
  - Standing on two feet let two humanoids correct their legs with no external tool. Held-out foot-height error fell from 8.03 to 1.43 mm on one, and from 4.26 to 2.20 mm on the other [18].
  - The same paper warns that parallel hip, knee and ankle pitch joints reveal mainly the *sum* of their errors.
  - The 224 mm failure in rule 2 came from freeing all geometry without a camera [5].
- **When it fails.** Printed or hand-assembled links may have large length errors. Then zeros absorb faults that are not theirs.
- **Strength.** Strong: a measured arm, two measured humanoids and one measured failure.
- **Check in an hour.** Fit twice from different pose sets. If two joint zeros move in opposite directions by similar amounts, only their sum is known.
- **Affects.** `CALIBRATION.md`. Our arithmetic: a 1 degree shoulder error moves a hand 0.4 m out by 7 mm.

### 7. Zero a force sensor just before each contact, after 30 to 45 minutes of warm-up

- **Why it works.** Strain-gauge sensors drift as they warm. Zeroing removes the drift so far; it does not stop it.
- **Evidence.**
  - ATI, a sensor maker, recommends both steps, and says to zero before every cycle even when cycles are 30 to 60 s apart [19].
  - An iCub leg sensor warmed from 28 to 36 °C within minutes of use. Adding temperature to an in-robot fit cut force error (mean square) by at least 24.5% on every axis, and 68.9% on the worst [20, section V].
  - The best in-robot fit left 3.99 N of external-force error, against 10.46 N with the maker's bench calibration [20].
  - Zeroing helps motor-current torque too. A gripper policy using absolute torque succeeded in 26.7% of real trials; using the *change* in torque gave 100%. Both used the measured torque constant [1, Table VI].
- **When it fails.** Zeroing while touching something hides that load. A change of posture also shifts the reading by the weight beyond the sensor.
- **Strength.** Strong: maker's guidance plus two measured robot studies. The warm-up time is one maker's figure.
- **Check in an hour.** Log an unloaded sensor and its temperature from a cold start for 45 minutes.
- **Affects.** `topics/FORCESENSOR.md`, `topics/TORQUECELL.md`.

### 8. Measure gear play before fitting arm geometry; no table of fixed numbers removes it

- **Why it works.** Play lets one motor reading match a range of joint angles. Which one you get depends on load direction.
- **Evidence.** The same ball-and-socket method took three Franka Panda arms to 0.24 to 0.35 mm on test data. A Kinova Gen3 lite only went from about 5 to 2 mm, which the authors blame on play in its planetary gears [21, Table I and section IV-A].
- **When it fails.** An encoder on the joint output sees the play. A steady gravity load can also hold the gear against one side.
- **Strength.** Medium: one direct comparison, and the cause is the authors' explanation, not a separate test.
- **Check in an hour.** Lock the motor. Push the output gently each way and read the movement at a known radius.
- **Affects.** `topics/OUTPUTLOOP.md`, `topics/GEARING.md`. Our joint also uses a planetary gear, so expect the Kinova result, not the Franka one.

### 9. Build an encoder error table against a better encoder if you can borrow one, then redo the motor angle

- **Why it works.** An off-centre magnet gives a smooth error that repeats every turn, so a small table removes it. 128 points were enough in one design [8].
- **Evidence.**

| moteus test, off-axis magnetic encoder [22] | Worst error, % |
|---|---|
| Before the table | 2.496 |
| After six rounds using only rotor inertia | 0.292 |
| Table made from a reference encoder | 0.073 |

- If those percentages are of one turn, 0.292% is 1.05 degrees. The post was not explicit, so treat the conversion as ours.
- A SimpleFOC user's speed variation fell from 6.71 to 0.62 rad/s after a similar correction [23].
- **The trap.** Changing the table for the commutation encoder makes the stored motor angle wrong. The moteus tool says calibration must be run again [24].
- **When it fails.** Well-centred sensors on motors with few pole pairs gain little [23]. Users also hit software faults where the angle wraps from a full turn to zero [23]. moteus fixed a similar fault in its own scripts [25].
- **Strength.** Medium: two independent projects measured gains, each on one or two setups.
- **Check in an hour.** Plot error over one turn before and after, then plot a second run made with the table on.
- **Affects.** `topics/RIPPLE.md`, `topics/SMOOTHFINGER.md`.

### 10. Save every calibration with a version, robot identity and date; store its name in every log; keep the old one

- **Why it works.** A joint angle means nothing without the zero, sign and scale that made it.
- **Evidence.** LeRobot changed its zero pose and units. Older recordings then replay wrongly, and need a 90 degree shift on two joints and a sign flip on one [26]. In [6], the arm could not return to its earlier calibration, so the planned comparison was abandoned.
- **When it fails.** A version number does not help if someone swaps an actuator and records nothing. Rule 5 covers that.
- **Strength.** Medium: two documented failures, no measured rate.
- **Check in an hour.** Replay an old log through a new calibration in software. It should convert correctly or be refused.
- **Affects.** `topics/TELEMETRY.md`, `FIRMWARE.md`.

## Rules rejected, and why

| Proposed rule | Why it was rejected |
|---|---|
| "Always run anti-cogging calibration" (a table that cancels magnetic bumps) | ODrive calls its version experimental and warns that it can reduce stability margin [27]. Useful for slow, smooth motion, not a default. |
| "Compute the torque constant from Kv" | Fine for a first estimate. Measured torque came out lower [3], and automatic Kv itself can be 25% off [13]. |
| "A camera on the robot is enough" | Camera-only calibration gave about 12 mm on the independent tracker set, against 3.06 mm for the uncorrected arm [5]. Combined methods did better. |
| "Fit everything at once" | The same study found step-by-step calibration worked better [5]. |
| "A hard stop gives an accurate zero" | Good for finding the right motor turn. The stopping point varies with how hard the joint presses [14], and a pinched cable can act as a false stop [28]. |
| "If it will not calibrate through the gearbox, raise the current" | It sometimes works, but moteus warns of overheating the motor [12]. Unload it first. |
| "Rotate at least 30 degrees between camera poses" | No source found for 30 degrees. The easy_handeye tool says only to maximise rotation and use extra poses [29]. |
| "Self-calibration reaches 0.01 degrees" | Those figures come from recovering errors added on purpose, not from finding a joint's true zero. The humanoid paper [18] states this limit itself. |
| "Torque constant falls 12% at full current" | Appeared in a search summary of an MIT thesis that could not be opened. Unverified. |

## What was not found

- No measured accuracy figures from easy_handeye users. An October 2026 forum question asks how to tell whether such a result can be trusted; the copy read had no replies [30].
- No published after-calibration error in mm for SO-100, Koch or AR4 arms, from one general search.
- No measurement of motor-angle error against load during calibration.

## Experiment cards

**A. How wrong is 0.083 N.m/A?**
- Why it matters: every holding-current and heat estimate for the virtual joint uses it.
- Method: rule 1's lever test, first on the bare motor, then through the gear.
- Expected by hand: 0.071 to 0.077 N.m/A, which is the sheet value divided by 1.16 and by 1.078.
- Would change our minds: below 0.060 N.m/A (the 38% case), or a top-current point more than 10% under the line.
- Load: hardware. Priority: high.

**B. How much does load shift the motor angle?**
- Why it matters: it decides whether a joint can be recalibrated in the robot.
- Method: rule 3's repeated calibration, bare and with the gearbox.
- Expected by hand: no basis for a number. A shift of 1 degree would cost 6% of torque.
- Would change our minds: a shift above 1 degree means the motor must be calibrated before assembly.
- Load: hardware. Priority: medium.

## Sources

Read 23 December 2026. "PDF text" means the paper's extracted text was read directly. "Page extract" means a reading tool pulled the facts from the page, so check the original before quoting a number elsewhere.

1. Torque-observation alignment for a direct-drive gripper, [arXiv 2609.29031](https://arxiv.org/pdf/2609.29031). Measured. PDF text.
2. AthenaZero robot, [arXiv 2609.19194](https://arxiv.org/html/2609.19194). Measured. Page extract.
3. mjbots, [ground truth torque testing for qdd100](https://blog.mjbots.com/2020/03/25/ground-truth-torque-testing-for-qdd100/). Measured by the maker; values only in a plot. Page extract.
4. moteus source, `docs/reference/configuration.md` (`servo.rotation_current_cutoff_A`) and `fw/bldc_servo_structs.h`, default 10000 A. Code reading.
5. Self-contained dual-arm calibration, [arXiv 2012.07548](https://ar5iv.labs.arxiv.org/html/2012.07548), section 5. Measured. Page extract.
6. Robot accuracy in situ, [arXiv 1908.07273](https://arxiv.org/pdf/1908.07273v1). Measured. PDF text.
7. Configuration-dependent calibration, [arXiv 2510.19962](https://arxiv.org/html/2510.19962), Table IV, robot R2. Measured. Page extract.
8. [Encoder autocalibration for brushless motors](https://build-its-inprogress.blogspot.com/2017/03/encoder-autocalibration-for-brushless.html). Builder's write-up. Page extract.
9. moteus source, `docs/guides/calibration.md`. Maker's instruction.
10. ODrive forum, [calibration with load](https://discourse.odriverobotics.com/t/calibration-with-load-vs-tuning-with-load/8445). Forum answer. Page extract.
11. ODrive forum, [high friction load](https://discourse.odriverobotics.com/t/motor-not-calibrating-with-relatively-high-friction-load/8894). User report. Page extract.
12. moteus source, `docs/troubleshooting/calibration.md`. Maker's instruction.
13. mjbots, [improving motor constant calibration](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/). Measured by the maker. Page extract.
14. Open Dynamic Robot Initiative, [homing of the joints](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/homing.html) and [driver homing](https://open-dynamic-robot-initiative.github.io/blmc_drivers/doc/homing.html). Maker's instruction. Page extract.
15. Universal Robots forum, [axis 3 offset by 360 degrees](https://forum.universal-robots.com/t/axis-3-absolute-position-offset-by-360deg-after-power-loss/18694). User report. Page extract.
16. ODrive forum, [absolute encoder not consistent](https://discourse.odriverobotics.com/t/absolute-encoder-pos-abs-not-consistent-after-power-cycle/11716). User report, unresolved in the thread. Page extract.
17. moteus source, `docs/reference/encoders.md`, Output Configuration. Maker's specification.
18. Contact-constrained leg calibration, [arXiv 2609.02306](https://arxiv.org/pdf/2609.02306). Measured; the foot-height check assumes a flat floor. PDF text.
19. ATI, [reducing sensor drift](https://www.ati-ia.com/Library/Documents/DriftExplanation.pdf). Maker's instruction. PDF text.
20. In-robot force sensor calibration with temperature, [arXiv 1812.00650](https://arxiv.org/pdf/1812.00650). Measured. PDF text.
21. MUKCa calibration tool, [arXiv 2503.12584](https://arxiv.org/html/2503.12584). Measured. Page extract.
22. mjbots, [encoder compensation with no reference](https://blog.mjbots.com/2025/02/06/nonlinear-encoder-compensation-with-no-reference/). Measured by the maker. Page extract.
23. SimpleFOC forum, [sensor eccentricity calibration](https://community.simplefoc.com/t/simplefoc-sensor-eccentricity-calibration/2212). User reports. Page extract.
24. moteus source, `utils/compensate_encoder.py`, opening notes. Code reading.
25. moteus source, `CHANGELOG.md`, "Utilities and examples". Maker's record.
26. LeRobot, [backward compatibility](https://huggingface.co/docs/lerobot/backwardcomp), PR 777. Maker's record. Full page text.
27. ODrive, [anticogging guide](https://docs.odriverobotics.com/v/latest/guides/anticogging.html). Maker's instruction. Page extract.
28. NVIDIA, [SO-101 troubleshooting](https://docs.nvidia.com/learning/physical-ai/sim-to-real-so-101/latest/troubleshooting.html). Course guidance. Page extract.
29. [easy_handeye README](https://raw.githubusercontent.com/IFL-CAMP/easy_handeye/master/README.md). Tool instruction. Page extract.
30. Open Robotics forum, [validating a hand-eye result](https://discourse.openrobotics.org/t/has-anyone-found-a-reliable-way-to-validate-a-hand-eye-calibration-result/58556.md). User question. Page extract.
