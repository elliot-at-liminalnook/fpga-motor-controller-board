# Comparing every real run with the simulation

> **Read first:** this is the first draft of the research. The [report](REPORT.md) and the [count of second opinions](SECOND.md) correct it and win where they differ.

**Save the orders, play them again into the virtual joint, and compare torque as well as angle. Today our bench kit cannot do this: it saves the drive's answers but not the orders it sent.** So a real bench day could be judged, but not replayed.

Written 2026-12-23. **We ran nothing and measured nothing.** Project numbers are simulation, estimates or hand sums. Limits marked *proposal* are ours and nobody has tested them.

- **Nobody we opened has a general pass limit.** Projects that print numbers call them provisional, or tie them to their own machine. Aircraft testers have a rule of thumb, but it is too loose for us (finding 9).
- **Two questions need two limits.** "Has something changed?" is judged against the joint's own repeat spread. "Is the model good enough?" is judged against what an error does to the stop distance.
- **This does not change what to buy.** It neither supports nor weakens the choice of moteus.

**Nobody may be under or within reach of a powered or raised joint, at any step.**

## Words

- **Program replay:** recorded *answers* go into our program. It must send exactly the same orders again. This tests the program.
- **Model replay:** recorded *orders* go into the simulator. Its answers are compared with the real ones. This tests the model.
- **Lag:** how much later one curve runs than the other.
- **Flange:** the torque sensor between gear and arm.
- **Rival:** a simple formula with no gear physics, scored beside our model.

## The smallest loop for our joint

**Use only two steps of the bench day: slow strokes and quick strokes.** Together they last about 6.9 s (4.24 + 2.61 s, from `steps.py`). Both start with the arm hanging at rest, so the simulator gets a clean start each time. Brake steps come later, because their orders depend on where the arm stopped.

| | Part | What it does |
|---:|---|---|
| 1 | **Record** | One folder for each run: every order with its send time, every answer, both sensors with their own times, coil |
| 2 | **Describe** | One small text file: part serials, program and firmware checksums, all drive settings *read back from the drive*, supply voltage, weighed arm, brake, motor and room temperature |
| 3 | **Refuse** | Gaps, late orders, a frozen sensor, a changed setting or an unknown weight give NOT SCORED, never "pass" |
| 4 | **Replay twice** | A: orders in, compare angle, current and flange torque. B: measured current in, compare flange torque only |
| 5 | **Score** | For each curve: lag, average error, RMS error after removing the lag, peak error. Always print the lag |
| 6 | **Compare** | With this joint's own history, and with the rival on the same run |
| 7 | **Keep** | The run joins a fixed set. Every later change of the model replays the whole set |

**Why replay twice.** The pair shows where to look. This table is our reasoning, not a published rule.

| Orders to current | Current to flange torque | Look at |
|---|---|---|
| fits | fits | nothing |
| off | fits | drive settings, supply, message timing, control loop |
| fits | off | torque per ampere, gear, friction, flange. The weighed arm separates them |
| off | off | gear or arm first, because the control loop reacts to them |

### Limits (proposal)

**1. Has something changed?** Repeat both steps five times. For the next single reading allow the average ± 3 times the spread (standard deviation). By hand, the 95 % range for one new reading after five is 2.776 × √(1 + 1/5) = 3.04 times the spread.

- **Five runs in one hour are not enough.** They miss day and temperature. Add one run on each of at least three other days before trusting the limit.
- **Never go below the instruments.** For the flange that is about 0.5 N·m at 17.3 N·m, if all errors add up: 0.09 (0.5 % scale) + 0.2 (zero) + 0.17 (bend, 4 × 0.3 × 0.173 × 0.827). The first two are our estimates, the bend is from the maker (`joint/outside/sensors.py`).
- **One reading outside means: repeat.** Two steps, three curves and two numbers make 12 tests. At 5 % each, a healthy joint raises at least one alarm on 1 − 0.95¹² = 46 % of days. If only a repeated alarm counts, it is about 12 × 0.05² = 3 %. That assumes independent errors, so the true rate is higher.

**2. Is the model good enough?** Work back from the stop. From 6 rad/s, with 28 ms until the brake grips, 60 N·m of brake, 17.28 N·m of load, 0.308 kg·m² and no friction. The load is held constant, as if the arm stayed level:

| Error | Hand travel | Change |
|---|---:|---:|
| none | 158.6 mm | - |
| 1 N·m of torque | 163.2 mm | +4.5 mm |
| 3 N·m of torque | 172.9 mm | +14 mm |
| 1 ms of brake delay | 162.9 mm | +4.3 mm |

So **1 N·m RMS from current to flange torque** is a sensible first limit: about a fifth of our 25 mm counting limit. **Expect to miss it.** On two real robots our model was wrong by 1.1 to 4.2 N·m on average ([REALITY](../../topics/REALITY.md)).

**3. May a changed model replace the old one?** Only if it improves on runs it was not fitted on, and no stored run gets worse by more than its repeat spread.

**The verdict words:** NOT SCORED, SAME, REPEAT, CHANGED. Beside them, separately: GOOD ENOUGH, yes or no.

### Files and tools

- **Keep our own simple files.** A text file of messages, one table of numbers and one description are enough. 16 columns for answers, 8 for orders and 1 for the send time, × 8 bytes × 1,000 a second is 200 kB/s, or 1.4 MB for both steps.
- **Borrow three ideas from MCAP,** an open log format: a send time *and* a record time, a counter that shows gaps, and settings stored in the same file.
- **Look at curves in PlotJuggler** (open source, reads CSV and MCAP). It is a viewer, not a judge.
- **The judge can be a page of our own code.** SAGE and policydiff are useful examples, but both assume another simulator.

## What it would change in our design

1. **`kit.py`: store the orders.** Wrap the link in the recorder that already exists (`openstack/interface/live.py` line 83). It writes each message sent and received, plus clock readings. It does not see the coil or the two sensors, so those times must be added.
2. **`kit.py`: store the description file.** Today the folder holds no date, program checksum, drive settings or temperature.
3. **Add a replay command.** The virtual bench already accepts a list of orders (`rig.py`, `Bench.play`). It needs a machine file with measured values, and its safety limits opened, so that it does not end early. That is replay A. Replay B needs the gear model fed with measured current, as [`studies/reality/`](../../../../independent/commercial/studies/reality/) already does for other robots.
4. **Fit on one day, score on another.** The kit fits friction and inertia on the slow *and* quick strokes together (`judge.py` line 36). Scoring the same strokes would flatter the model.
5. **Test the loop with planted errors before hardware:** card 1.

## Findings

**1. Our kit cannot replay a real day.**
- *Value:* 16 stored columns, all answers, sensors or the coil. No ordered position, speed, torque or stiffness.
- *Source:* `independent/commercial/studies/benchday/kit.py` lines 11 and 73–79; `hardware.py` lines 42–57.
- *Type:* code reading. *Confidence:* high. Most orders could be rebuilt from the same version of `steps.py`, but the folder does not name the version.
- *Affects:* `kit.py`, BENCHDAY.

**2. We have a program replay, and it is a different test.**
- *Value:* it stops at the first message that differs. The answers come from the recording, so a wrong gear model cannot show.
- *Source:* `openstack/interface/live.py` lines 83–125; `run.py` line 102.
- *Type:* code reading. *Confidence:* high. *Affects:* GUARD, `openstack/`.

**3. Program replay is routine elsewhere, with strict limits.**
- *Value:* ArduPilot's checker demands equality by default (accuracy 0.0). openpilot uses about 2 × 10⁻¹⁶ by default and 0.01 for programs that depend on the processor type. It ignores clock fields and compares with stored references tied to a commit.
- *Source:* [check_replay.py](https://raw.githubusercontent.com/ArduPilot/ardupilot/master/Tools/Replay/check_replay.py); [compare_logs.py](https://raw.githubusercontent.com/commaai/openpilot/master/openpilot/selfdrive/test/process_replay/compare_logs.py); [process_replay.py](https://raw.githubusercontent.com/commaai/openpilot/master/openpilot/selfdrive/test/process_replay/process_replay.py).
- *Type:* code reading, through a page reader. *Confidence:* high. Such limits suit software, not machines. *Affects:* `openstack/interface`.

**4. A humanoid team does nearly what we need, and could not yet score a single case.**
- *Value:* bands around the robot's own values: tracking error 25 % + 0.5 mrad, response strength 30 %, timing 20°. The team calls them provisional. All three standing cases were NOT SCORED.
- *Why:* the simulated robot hung from its base, the real one stood on the floor. Played freely, it fell within 1.4 to 2.3 s.
- *Source:* [ETH Robotics Club, humanoid-sim, pull request 151](https://github.com/ETHRoboticsClub/humanoid-sim/pull/151); [its guide](https://raw.githubusercontent.com/ETHRoboticsClub/humanoid-sim/master/docs/replay-and-sysid.md). Apache 2.0.
- *Type:* user report with measured logs. *Confidence:* high for what they did, low that the numbers fit us.
- *Affects:* this loop. **Start with a fixed base, as we plan. Do not promise the same for a leg on the ground.**

**5. Angle can look right while torque is far off.**
- *Value:* in those cases simulated tracking error was 0.77 to 1.16 times the real one. Hip torque response from 3 to 6 Hz was 1.7 to 2.3 times too strong (463 against 278, 438 against 240, 347 against 150 N·m/rad).
- *Source:* pull request 151, table. *Type:* measured against simulated. *Confidence:* medium: part of the gap is the missing floor.
- *For our joint:* position stiffness is 400 N·m/rad (`data.py` line 21). By hand, 1 N·m of error moves it 2.5 mrad, or 1 mm at the hand. The angle sensor's own leftover error is near 1 mrad (0.06°).
- *Affects:* `openstack/path/compare.py`. Its trace test compares angle only.

**6. Timing errors look like model errors.**
- *Value:* pairing an order with a sensor reading 7 ms too early turned the phase by 20 to 27° at 3 to 12 Hz. The team says that is as large as the effects it looks for.
- *Another robot:* hardware lagged simulation by a median 14.3 ms (middle half 11.8 to 15.7 ms) over 12 leg joints. A separate step test gave about 13 ms.
- *For our joint:* quick strokes peak at 6.25 rad/s, so 1 ms is 6.25 mrad, or 2.5 mm at the hand. The kit stamps an answer when the computer reads it, once a millisecond.
- *Source:* the guide in finding 4; [arXiv 2612.03747](https://arxiv.org/html/2612.03747v1); `hardware.py`; `steps.py`.
- *Type:* measured; estimate for ours. *Confidence:* high. *Affects:* `hardware.py`, `compare.py`.

**7. Two open tools report the lag. Neither gives a pass limit.**
- *SAGE* (Apache 2.0) plays the same motion on robot and simulator, then prints RMSE, percentage error, correlation and lag. It lines up runs at a "motion start" event.
- *policydiff* plays a recording's position orders into MuJoCo and prints the error before and after removing the lag. In its example, lags were 67 to 100 ms. The gripper hardly improved, because the simulation lacked the real cube.
- *Source:* [SAGE analysis.py](https://raw.githubusercontent.com/isaac-sim2real/sage/main/sage/analysis.py), [README](https://raw.githubusercontent.com/isaac-sim2real/sage/main/README.md); [policydiff pull request 113](https://github.com/adammong/policydiff/pull/113).
- *Type:* code reading and user report. *Confidence:* high for SAGE, medium for policydiff (page only, licence not seen).
- *Affects:* score both numbers, never only the one with the lag removed.

**8. BAM is the closest open match for one joint.**
- *Value:* about 100 logs of 6 s for each servo, 75 % for fitting and 25 % for checking. It replays target positions and scores average angle error. It can restart the simulation from the log at a fixed interval, and it has a setting for order delay.
- *Result:* its best friction models cut the error 1.5 to 2.9 times against the common simple one.
- *Source:* [arXiv 2410.08650v4](https://arxiv.org/html/2410.08650v4), sections V-B and VI-A; `vendor/bam/bam/simulate.py`, `mae.py`, `fit.py`. *Type:* measured; code reading. *Confidence:* high.
- *Limit:* its score is angle only, and it prints no pass limit. *Affects:* copy the held-out split, not the score alone.

**9. The aircraft rule of thumb is too loose for us.**
- *Rule:* Theil's coefficient is the RMS error divided by the sum of both curves' RMS. It runs from 0 (same) to 1. Under 0.25 or 0.3 counts as an accurate aircraft model.
- *Our check:* on the walking robot's knee even a straight line from current gives about 14.0 ÷ (29 + 29) = 0.24, and passes. Our model gives 2.9 ÷ 58 = 0.05. This is rough: REALITY prints average errors, not RMS.
- *Source:* [Dorobantu 2013](https://dept.aem.umn.edu/~SeilerControl/Papers/2013/DorobantuEtAl_13AFM_ValidatingUncertainAircraftSimulationModels.pdf), eq. 1 (0.25); [Nadell 2022](https://www.sjsu.edu/researchfoundation/docs/VFS_2022_Nadell.PDF), p. 10 (0.3, citing Tischler); REALITY line 47.
- *Type:* published guideline; estimate. *Confidence:* high for the rule, medium for our sum. *Affects:* do not adopt it.

**10. A better idea from the same paper: let the model state its own spread.**
- *Method:* play the recorded input through many simulated machines with varied parts. If the real run differs from the middle machine no more than those machines do, the model can represent it. The authors say their field has no agreed measure.
- *For us:* we already draw such machines. 40 machines × 6.9 s is 276 simulated seconds, about 5 minutes at one second each (`joint/SPEC.md` line 87).
- *Trap:* wide guesses always pass. Use it only after friction, play and stiffness are measured.
- *Source:* Dorobantu 2013, sections II-B and III. *Type:* published method, tried on one small aircraft. *Confidence:* medium. *Affects:* the second prediction.

**11. Flight simulators are checked again every year against their own earlier results, with no fixed tolerance.**
- *Value:* the rule names no suggested tolerance between a repeat test and the stored one. Differences beyond normal repeatability should be investigated.
- *Source:* [14 CFR Part 60, Appendix A](https://www.law.cornell.edu/cfr/text/14/appendix-A_to_part_60), Attachment 2, paragraph 16.b; [§ 60.19](https://www.law.cornell.edu/cfr/text/14/60.19).
- *Type:* regulation. *Confidence:* high. It supports judging "changed" by the joint's own spread. *Affects:* limit 1.

**12. Point-by-point comparison fails on long, unstable motions.**
- *Value:* on walking robots small errors grow quickly. One team compares how often each angle occurs instead, using under five minutes of robot data.
- *Source:* [arXiv 2604.11090](https://arxiv.org/pdf/2604.11090), abstract and section IV. *Type:* measured and simulated. *Confidence:* high for walking.
- *For us:* a held joint on a fixed base is pulled back by its position control, so errors stay bounded. A falling arm is not. *Affects:* legs, later.

**13. Repeat spread and model error are far apart.**
- *Value:* on a UR5 arm, repeats differed by 0.3 to 0.6 N·m, while our model missed by 1.1 to 4.2 N·m. One limit cannot serve both questions.
- *Also:* moving a servo calibration by 1 to 7 days cost 3 to 14 %, and 4 to 8 °C of warming 9 to 17 %.
- *Source:* REALITY, arm table; [CALIBRATION](../../CALIBRATION.md) lines 113–114. *Type:* our analysis of published measurements. *Confidence:* medium: other joints, other gears.
- *Affects:* both limits, and why temperature must be written down.

**14. Recording quality decides whether replay works.**
- *Value:* PX4 wants replayed signals logged at full rate and warns that gaps harm the result. ArduPilot needs the same log layout in both programs. MCAP stores send time, record time and a counter for gaps.
- *Source:* [PX4 guide](https://docs.px4.io/main/en/debug/system_wide_replay.html); [ArduPilot guide](https://ardupilot.org/dev/docs/testing-with-replay.html); [MCAP specification](https://mcap.dev/spec).
- *Type:* makers' documentation. *Confidence:* high. *Affects:* `kit.py`.

**15. The moteus maker tests real drives this way, but against expected values, not a simulator.**
- *Value:* a test bench with a torque sensor checks each mode. Limits in the current test are 1.0 A and 0.15 N·m. The log of a failed test is kept.
- *Source:* `vendor/moteus/utils/firmware_validate.py`; `dynamometer_drive.cc`, about lines 1205–1230. *Type:* code reading. *Confidence:* high. The limits belong to that small bench.
- *Affects:* keep the logs of failures too.

## Contradictions with our pages

| File, line | It says | Found |
|---|---|---|
| `topics/BENCHDAY.md` 59 | Recordings are saved after every step | True for answers. The orders are not saved |
| `openstack/SPEC.md` 340 | `compare.py` plays a hardware run's commands through each level | It runs the *scenario script* in the simulator and compares the result (`compare.py` lines 55–60). No recorded order goes in |
| `openstack/SPEC.md` 354 | Swing angle within 2 mrad RMS | At 6.25 rad/s, 0.3 ms of timing error uses that up. The kit's clock is good to about 1 ms. The gate was written for a small joint |
| `openstack/SPEC.md` 360 | Fit on one recording and score on another | The kit has no second recording. It fits on both strokes (`judge.py` 36) |
| `studies/benchday/marks.json` 47 | Two of six readings outside mean that an estimate or the model is wrong | With independent 90 % ranges a right model fails 1 − 0.9⁶ − 6 × 0.1 × 0.9⁵ = 11 % of the time. The instrument margins lower this. BENCHDAY line 235 already calls it no proof |
| `topics/GUARD.md` 226 | Replay every recorded log through each new program | Right, but it tests the program only. Model replay must be added |

**Evidence against this page's own advice.** The one team with a similar suite had no scored case in its first version. BAM did well without torque curves. And a replay with measured current hides faults in the drive, so replay B alone is not enough.

## Still unknown

- **The repeat spread of our joint.** No limit can be fixed before it is measured.
- **How late an answer's time stamp is** on a real CAN adapter.
- **Whether anybody has published raw moteus logs beside a simulation.** One web search found none, and REALITY's earlier search found none. Both were short.
- **Whether the ISO 18571 score suits us.** It rates timing, size and slope separately, for car crash signals. Its weights and grades are behind a paywall: unverified. The open Python version asks for 10,000 readings a second.
- **How much a 1 N·m limit is worth to the owner.** It rests on 25 mm, which is only our counting limit.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| | 1. Would the loop notice? | 2. Does the recorder keep everything? | 3. How well does the joint repeat? | 4. Does the model beat the rival? |
|---|---|---|---|---|
| **Why** | A check that never fails is worthless | Without orders and times there is no replay | It sets the "changed" limit | A model that loses to a formula explains nothing |
| **Method** | The virtual joint plays the hardware. Plant one error at a time: friction × 1.5, torque per ampere −7 %, 2 ms delay, one wrong setting. Also ten healthy joints | Rehearse the kit with the recorder on the made-up drive. Rebuild every order from the file | Slow and quick strokes, five times in one day, then once on three other days. Note temperatures | Fit both on day one, score on the other days and with another weight |
| **Expected by hand** | Friction × 1.5 adds 0.5 × (0.61 + 0.12 × 17.28) = 1.3 N·m at full load, nearly three times the 0.5 N·m floor. 2 ms shows as lag, up to 12.5 mrad | 4,240 + 2,610 = 6,850 orders for both steps, plus the kit's still frames | 0.3 to 0.6 N·m, if like the UR5. If that is the standard deviation, limits are ±0.9 to 1.8 N·m | A tie, as in REALITY |
| **Changes our minds** | A planted error stays SAME, or more than one of ten healthy joints gives CHANGED | One order missing or without a time | Spread above 1 N·m: the loop cannot judge a 1 N·m model | The rival wins clearly on another weight |
| **Load** | light to heavy | light | hardware | hardware, then light |
| **Priority** | 1 | 1 | 2, with the first bench day | 3 |

## Sources opened

**Our files:** FIRSTJOINT (partly), CALIBRATION, REALITY, VIRTUALJOINT, BENCHDAY, `library/reality/SECOND.md`, `library/bench/REPORT.md`; `studies/benchday/` (kit, player, rig, steps, judge, score, hardware, end of marks); `studies/firstjoint/` (predict, score); `joint/` (SPEC, predict, recorder, part of scoring, data and sensors); `openstack/interface/live.py` and README; `openstack/path/compare.py`; `openstack/SPEC.md` section 6.

**Vendor source on disk:** BAM (`simulate.py`, `mae.py`, `fit.py`, `logs.py`, `process.py`); moteus (`firmware_validate.py`, parts of `dynamometer_drive.cc`); mjlib telemetry README.

**Read as text by us:** Dorobantu 2013, pp. 1–6; Nadell 2022, p. 10; arXiv 2604.11090, abstract and section IV; [arXiv 1711.10010](https://arxiv.org/pdf/1711.10010), the passage on Theil's coefficient (0.25); [arXiv 1401.5200](https://arxiv.org/pdf/1401.5200), definition 3.1 (closeness in time *and* value, the idea behind printing the lag separately); [draft ISO 18571](https://cdn.standards.iteh.ai/samples/85791/c75ec7ac30ef4802bda03b884eb2d54b/ISO-DTS-18571.pdf), free sample only.

**Read through a page reader that summarises,** so check a detail before relying on it: the openpilot, ArduPilot, PX4, MCAP, SAGE, policydiff and humanoid-sim pages; arXiv 2410.08650 and 2612.03747; 14 CFR Part 60 (Appendix A in part); [PlotJuggler README](https://raw.githubusercontent.com/facontidavide/PlotJuggler/main/README.md); [ISO 18571 Python README](https://openvt.eu/validation-metrics/ISO18571/-/raw/main/README.md); [pyfunnel README](https://raw.githubusercontent.com/lbl-srg/funnel/master/README.md) (a tolerance tube in time and value; not chosen, because the tube hides the lag).

**Opened, not used for a claim:** [arXiv 2612.10060](https://arxiv.org/html/2612.10060), page reader only (replays logs to find the cause of failures, and reports 0.17 N·m left-over torque error on one arm); [a NASA summary page](https://ntrs.nasa.gov/citations/20250010356), no pass limit in it.

**Could not be read:** Tischler and Remple's book (only cited by others); the full ISO 18571 text; the tolerance table A2A of Part 60; the source code of the ISO 18571 package.
