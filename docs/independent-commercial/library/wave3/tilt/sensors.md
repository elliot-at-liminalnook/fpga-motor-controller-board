# Tilt and turn sensors on open legged robots

*Written 2026-12-23. Reading and hand sums only. Robot results of our own are simulation; nothing was built or measured.*

> **Read with [REPORT](REPORT.md) and [SECOND](SECOND.md), which win where they differ.** Its F9 claim that wrong axes are the commonest fault, and F11's "removes a worry", are withdrawn. In F1, four of the five robots carry a chip with a built-in filter.

## The answer first

**A cheap raw sensor chip is good enough. Its noise is not the problem.** Open robots walk with sensor chips and modules of about $13 to $50 (F1). By hand, chip noise gives about 0.01° of tilt error. Our walk needs roughly 0.3° (F2).

**Four other things decide whether the robot knows which way is up:**

1. **Zero error after mounting and warming.** It is about 25 to 120 times larger than the noise (F2, F3).
2. **What the tilt program does with footfalls.** In a bench test, one industrial module went past its 1° limit after 80 s of gentle bouncing. Another held 0.25° (F5).
3. **Old readings.** Two open robots keep handing out the last reading after a read fails, and never say so (F8).
4. **Axes and mounting angle entered wrongly.** This is the most common published fault we found (F9).

**We found no published report of a legged robot falling because its tilt sensor broke.** That is weak evidence: few projects publish causes of falls.

**Terms.** *IMU:* a chip or module holding a gyro (turning speed) and an accelerometer (push, including gravity). *Zero error:* what it reads when the true answer is zero. *mg:* a thousandth of gravity; 1 mg of zero error is 0.057° of tilt. *Fusion:* the program that joins gyro and accelerometer into one tilt. *Clipping:* the push is larger than the range, so the reading stops at the range limit.

## What it would change in our design

| # | Change | Why | Status |
|---|---|---|---|
| 1 | Keep a raw chip read over SPI (a fast wired link), with our own open fusion. Avoid modules with closed fusion for balance | F4, F5, F6 | Proposal; agrees with today's model |
| 2 | Do not buy an industrial module for lower noise | F1, F2 | Proposal |
| 3 | Set the accelerometer range on purpose: at least ±16 g. The open board we modelled is fixed at ±6 or ±8 g | F7 | Proposal; needs card A |
| 4 | Add range limits and stale readings to our simulated sensor. Today it can read any size of push | F7, F8 | Gap in the model |
| 5 | Count a reading's age from when it was **measured**, not from when it arrived | F6, F8 | Wording of requirement 14 |
| 6 | Rigid mount near the trunk's middle, three fixing points, away from hot parts and screws | F10 | Proposal |
| 7 | Check level again after every fall or hard knock, and after warming up | F3, F10 | Proposal |
| 8 | A start test: tilt the trunk by hand while supported and unpowered, and check all three signs | F9 | Proposal |

## Data sheets side by side

Typical values unless marked. "–" means we did not find it in the pages read.

| | BMI088 (chip) | ICM-42688-P (chip) | LSM6DSO (chip) | BNO055 (chip with fusion) | BNO08x (chip with fusion) | 3DM-CX5-AHRS (module) | VN-100 (module) |
|---|---|---|---|---|---|---|---|
| Gyro noise, °/s per √Hz | 0.014 | 0.0028 | 0.0038 | 0.1 °/s rms at 47 Hz | – | 0.005 | 0.0035 |
| Gyro zero, °/s | ±1 | ±0.5 | ±1 | ±1, max ±3 | – | ±0.04 | – |
| Gyro zero with heat, °/s per K | 0.015 | 0.005 | 0.010 | – | – | – | – |
| Accelerometer noise, µg per √Hz | 160, Z 190 | 65, Z 70 | 70 to 110 | 150, max 190 | – | 20 (at ±2 g) | 140 |
| Accelerometer zero, mg | 20 | ±20 | ±20 | ±80, max ±150 | – | ±2 | – |
| Same with heat, mg per K | under 0.2 | 0.15 | 0.1 | ±1, max ±3.5 | – | – | – |
| Largest range | ±24 g | ±16 g | ±16 g | ±4 g when fusing | – | ±40 g option | ±16 g |
| Tilt accuracy, moving | none stated | none stated | none stated | none stated | 2.5° | 0.25° rms | 1.0° rms |
| Shock it survives | 2,000 g for 1 ms | 20,000 g | 20,000 g for 0.2 ms | 2,000 g for 1 ms | – | 500 g for 1 ms | – |
| Source pages | 9, 10, 12 | 9 to 12 | 9, 10, 14 | 14, 15, 18, 28 | 49 | 2 | product page |

- **Survival is not accuracy.** None of the chip sheets we read says how far the zero moves after a shock.
- The 3DM-CX5 row describes the standard ±8 g, 300 °/s version except where marked.
- The ICM sheet read is revision 1.2, from a reseller. TDK lists a newer 1.8, which we could not fetch.

## Findings

### F1. Open humanoids walk with cheap sensors

- **Claim:** at least five open or published robots use low-cost chips.
- **Value:** Berkeley Humanoid: ICM-42688 in the torso, module $50. It walked about 364 m in 10 minutes, and 38 falls were recorded in all. The paper does not blame the sensor. Berkeley Humanoid Lite: BNO085, $13, near the torso's centre, 250 Hz loop. AGILOped: BNO085 with a small processor, about $30. ToddlerBot: two BNO08x. Open Duck Mini: BNO055.
- **Source:** [Berkeley Humanoid](https://ar5iv.labs.arxiv.org/html/2407.21781), Table 3 and results; [Lite](https://arxiv.org/html/2504.17249v1), parts list; [AGILOped](https://arxiv.org/html/2509.09364v1); [ToddlerBot code](https://raw.githubusercontent.com/hshi74/toddlerbot/main/toddlerbot/sensing/IMU.py); [Open Duck code](https://raw.githubusercontent.com/apirrone/Open_Duck_Mini_Runtime/v2/mini_bdx_runtime/mini_bdx_runtime/raw_imu.py).
- **Evidence:** measured (distance), code reading (chips). **Confidence:** high that they use them, medium that this carries over. These robots use learned controllers and most are far lighter than our 45.5 kg.
- **Counter-example:** the Solo four-leg robot uses a 3DM-CX5-25 with a widened range, ±20 g and ±900 °/s ([build page](https://raw.githubusercontent.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/master/mechanics/quadruped_robot_12dof_v1/README.md)). The project paid for range, but does not say why.
- **Affects:** `topics/STEPPING.md`, `topics/BALANCE.md`.

### F2. Noise is about 30 times too small to matter

- **Claim:** zero error and heat drift swamp noise.
- **By hand, BMI088, filter memory τ = 1 s:** gyro noise gives n·√τ / 2 = 0.014 × 1 / 2 = 0.007°. Accelerometer noise: 160 µg × √(1 / (4 × 1 s)) = 80 µg = 0.005°. Together 0.009°.
- **Against that:** 20 K of warming moves the accelerometer 0.2 × 20 = 4 mg = 0.23°. A gyro zero that is wrong by 0.3 °/s (0.015 × 20 K, never corrected) leans the answer 0.3 × 1 s = 0.30°.
- **An outside check:** the maker of the open pi3hat board measured gyro noise of about 0.016 °/s per √Hz on its BMI088, close to the sheet's 0.014, and a slow wander of about 6.5°/hour ([mjbots, March 2020](https://blog.mjbots.com/2020/03/09/bringing-up-the-imu-on-the-pi3-hat)).
- **Source:** BMI088 sheet BST-BMI088-DS000-19, pp. 9 and 10.
- **Evidence:** maker's specification, one outside measurement, estimate. **Confidence:** high.
- **Affects:** `topics/BALANCE.md`, `topics/STEPPING.md`.

### F3. Untrimmed, no chip meets our 0.25°. Trimmed, heat uses most of it

- **Claim:** levelling on the built robot is needed with every sensor in the table.
- **Value:** 20 mg = 1.1°. BNO055: 80 mg = 4.6° typical, 150 mg = 8.6° at most, before its own background calibration. Heat over 20 K: BMI088 0.23°, ICM-42688-P 0.17°, LSM6DSO 0.11°, BNO055 1.1°.
- **Why it matters:** our walk finished 23 of 24 at 0.25° of mounting error on top of 0.23° of heat drift ([code review](../../code-studies/stepping.md)). At 0.5° it was 14 of 24. Our simulation.
- **"Typical" as one sigma is fair.** ST says its zero-g tolerance is the standard deviation of a group of parts (LSM6DSO, DS12140 rev 3, p. 15). The BNO055's gyro maximum is three times its typical value.
- **Source:** sheets and pages in the table. **Evidence:** maker's specification, estimate. **Confidence:** high on the sums, medium on 20 K, which is our guess.
- **Affects:** `topics/STEPPING.md` line 114.

### F4. Modules with built-in fusion do not promise what our walk needs

- **Claim:** the BNO08x sheet gives 1.5° still and 2.5° moving for tilt. Turning drifts 0.5° a minute without a compass.
- **Conditions:** the maker calls these results of simulation, built on 210 real parts.
- **An industrial module is not automatically better:** the VN-100 page gives 0.5° still and 1.0° moving.
- **BNO055:** the sheet says the fusion was designed mainly to track human motion. It ignores the accelerometer while the device moves, and warns that tilt may then drift (p. 24).
- **Source:** [BNO08x sheet 1000-3927 v1.17](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf), p. 49; [VN-100 page](https://www.vectornav.com/products/VN-100); [BNO055 sheet rev 1.8](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bno055-ds000.pdf), p. 24.
- **Evidence:** maker's specification. **Confidence:** high.
- **Limit:** part of such an error is fixed and can be levelled out. The sheets do not say how much.
- **Affects:** `topics/STEPPING.md`.

### F5. Repeated bouncing pushes some tilt estimates off, without clipping

- **Claim:** the fusion, not only the chip, decides.
- **Value:** one VN-100 bounced at 4 g peaks passed its 1° roll limit after about 80 s, at 8 g after 40 s, at 16 g after 20 s. It recovered within about 25 s of stopping. One 3DM-GX5-15 stayed inside 0.25° at 4 and 8 g. The BNO055's pitch drifted and was called unreliable at 4 g.
- **Conditions:** bench rig with rubber bands, about 3 minutes per run, three runs per level, one part per model. Runs that clipped were thrown out. No robot.
- **Source:** Allione and others, 2023, [Frontiers in Robotics and AI](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2023.1211531/full), sections 3.3 and 5.1 to 5.3.
- **Evidence:** measured. **Confidence:** medium: one part each, and a soft landing. The paper names no cause for the tilt drift. That the fusion is to blame is our inference.
- **For our robot:** slow steps are far gentler. Our hardest simulated foot push was 490 N on a 427 N robot, or about 1.15 times its weight. Walking faster, hopping or falling is another matter.
- **A counterweight:** on a 0.10 kg hopping robot, a method using only gyro and leg joints held roll to 1.10° and pitch to 0.91° (standard deviations) for 200 s and about 300 jumps ([Yim and others, ICRA 2019](https://people.eecs.berkeley.edu/~ronf/PAPERS/jyim-icra2019.pdf)). Leg joints can replace the accelerometer.
- **Affects:** `topics/BALANCE.md`, `topics/STEPPING.md`.

### F6. Delay: raw chips are quick, fusion modules can break our 8 ms rule

- **Claim:** requirement 14 of the stop logic excludes some popular modules.
- **Value:** BNO08x: 6.6 ms at 100 Hz and 3.7 ms at 200 Hz (typical, p. 50). Worst age is one period more: 10 + 6.6 = 16.6 ms, and 5 + 3.7 = 8.7 ms. BNO055: fused data at 100 Hz only (p. 33), so up to 10 ms between readings, plus about 1 / (2π × 32 Hz) = 5 ms from its 32 Hz gyro filter (p. 28).
- **Raw chip:** the ICM-42688-P sheet lists 0.6 to 1.8 ms of filter delay at 1,000 readings a second, for 498 and 227 Hz filters (rev 1.2, pp. 30, 31).
- **BMI088:** its sheet gives no such figure. Our 1 ms is a guess. The ICM's 1.8 ms at a similar corner suggests it may be a little low.
- **In use:** one humanoid project proposed a warning (not merged when read) for when its sensor falls below 100 readings a second ([K-Scale change 10, April 2025](https://api.github.com/repos/kscalelabs/kos-kbot/pulls/10)).
- **Evidence:** maker's specification, estimate, user report. **Confidence:** high on sheet values, medium on worst age.
- **Affects:** `library/specs/robot-stop-logic.md` line 88.

### F7. The open board we modelled has a small range, and our model has none

- **Claim, board:** the pi3hat firmware fixes ±6 g for the BMI088 and ±8 g for the ICM-42688-P. It reads at 400 Hz unless told otherwise, and has no check for clipping.
- **Claim, model:** our simulated accelerometer has no range limit (`independent/commercial/studies/stepping/step.cpp`, lines 14 and 38 to 40).
- **By hand:** the trunk clips when it changes speed by Δv in less than t = Δv / (g × (range − 1)).

| Speed change | ±6 g clips below | ±8 g | ±16 g | ±24 g |
|---|---:|---:|---:|---:|
| 0.7 m/s (fastest simulated landing of a **foot**; the trunk sees less) | 14 ms | 10 ms | 4.8 ms | 3.1 ms |
| 2.0 m/s (0.2 m drop, stiff legs) | 41 ms | 29 ms | 14 ms | 8.9 ms |

- **What a clip does:** losing 2 g for 10 ms removes 2 × 9.81 × 0.01 = 0.2 m/s from a speed estimate that adds up the accelerometer, as ours does (`walk.hpp:83`).
- **Cost of a wide range:** at ±24 g one step of the BMI088 is 1 / 1365 g = 0.73 mg = 0.04°. That is small against 0.25°.
- **Others met this:** a small humanoid with foot sensors had to clip its simulated accelerometer to match the hardware ([EVAL-03](https://arxiv.org/html/2504.00614v2)).
- **Source:** [pi3hat imu.h](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/imu.h), read 2026-12-23; BMI088 sheet p. 9.
- **Evidence:** code reading, estimate. **Confidence:** high on both codes, low that slow walking ever clips.
- **Affects:** `topics/BALANCE.md`, `topics/STEPPING.md`.

### F8. Two open robots reuse old readings without saying so

- **Claim:** when a read fails, both programs print a message and go on serving the last value. Neither value carries a time.
- **Value:** no limit on age in either file.
- **Source:** ToddlerBot `IMU.py` and Open Duck `raw_imu.py`, links in F1.
- **Evidence:** code reading. **Confidence:** high for these files; other files may guard against it.
- **Related:** Upkie lists an open report that one thread may read the tilt while another writes it. Its author has not seen it happen ([report 413](https://api.github.com/repos/upkie/upkie/issues/413)).
- **Why it matters:** a frozen tilt looks like a perfectly still robot. A balance program would then push the wrong way with confidence.
- **Good news:** our requirement 14 already asks for this check. Neither of these two files has it.
- **Affects:** `library/specs/robot-stop-logic.md` line 88; `topics/ROBOTSTOP.md`.

### F9. The commonest published fault is a wrong axis or mounting angle

- **Claim:** field trouble is mostly set-up, not hardware.
- **Value:** Upkie's tracker shows at least five such items from 2023 to 2026: a fixed angle in the code, a flipped sensor after a model update, a speed given in the wrong axes, a wrong position in the robot model, and a default that was wrong for other robots. Open Duck users ask whether "upside down" should be set, and one proposes a script that tests each axis.
- **Source:** [Upkie search](https://api.github.com/search/issues?q=IMU+repo:upkie/upkie&per_page=30), items 21, 26, 59, 86, 536, 563; [Open Duck search](https://api.github.com/search/issues?q=IMU+repo:apirrone/Open_Duck_Mini_Runtime&per_page=30), items 3, 11, 36.
- **Evidence:** user report. **Confidence:** medium: only a few trackers read, and set-up faults are easier to notice than drift.
- **Affects:** `library/support/sequence.md` step E, which already checks that sensor and real tilt agree. It should name all three axes and both directions.

### F10. Mounting: no stress, no resonance, no heat

- **Claim:** board stress moves the zero, so mounting is part of the measurement.
- **Value:** ST says the zero can shift after soldering or "extensive mechanical stress" (LSM6DSO, p. 15). Bosch advises distance from hot spots and screws, avoiding spots where the board resonates, and three fixing points rather than four, because a fourth bends the board (BNO055 mounting guide, pp. 5 to 8). No distances are given.
- **In practice:** Solo fixes its sensor with three plastic M2.5 screws on a printed part (link in F1).
- **Drones:** ArduPilot calls vibration under 30 m/s² normal and over 60 m/s² nearly always a problem. A clip count that keeps rising means a fault to fix ([guide](https://ardupilot.org/copter/docs/common-measuring-vibration.html)). Drones shake continuously; legs knock. So use these as a log format, not as our limits.
- **Modules wear too:** MicroStrain warns that repeated shocks above twice the range do lasting damage, although its CV7 passed three 500 g tests ([shock page](https://files.microstrain.com/CV7+Online/user_manual_content/specifications/Mechanical%20Shock%20Limits.htm)).
- **Evidence:** maker's specification, user guide. **Confidence:** high on the advice, low on its size for our robot.
- **Affects:** a future body-sensor mount; no page today.

### F11. Vibration through the gyro is probably harmless for us

- **Claim:** this looked like a risk and mostly is not.
- **By hand:** the BMI088's gyro shifts by at most 0.1 °/s per g (p. 10). A lasting change of 0.2 g gives 0.02 °/s, so 0.02° with 1 s of memory. The 3DM-CX5 lists 0.001 °/s per g² for shaking: 4 g rms gives 0.016 °/s, or 0.016°.
- **Also:** over whole steps the average upward push equals the robot's weight, so a straight-line effect averages out.
- **Evidence:** maker's specification, estimate. **Confidence:** medium. The BMI088 sheet has no figure for shaking, and the accelerometer's own shift was not found.
- **Affects:** nothing. It removes a worry.

### F12. Ignoring the accelerometer at footfall can itself tilt the answer

- **Claim:** both our filter and the pi3hat's use only the **direction** of the push, and trust it less when it looks unusual. Over whole steps, sideways pushes cancel only if all of them are counted.
- **Pi3hat:** skips any reading more than 2 m/s² away from 9.81 ([attitude_reference.h](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/attitude_reference.h)). **Ours:** divides by the length and lowers its trust (`walk.hpp:52`).
- **By hand, an invented step of 0.5 s:** 20 ms at 3 g up and 1 g backwards. To balance, the other 480 ms must average 20 / 480 = 0.042 g forwards and (500 − 60) / 480 = 0.917 g up. Averaging the raw push gives 0° of error. Skipping the footfall gives atan(0.042 / 0.917) = 2.6°.
- **Evidence:** code reading, estimate. **Confidence:** high on the sum, low on the size. Our slow walk lands much more softly, and it did finish 23 of 24.
- **Affects:** `topics/STEPPING.md` line 337. This may add to the reported drift. It does not explain why longer memory made it worse.

### F13. Hard and soft floors: a very good sensor did not lose its tilt

- **Claim:** on a trotting four-leg robot, floor softness had no effect on the tilt estimate. It did harm height and speed.
- **Conditions:** the hydraulic robot HyQ, trotting on the spot on rigid ground and on foam of 2,400 N/m, with a fibre-optic KVH 1775. That is a far better class of sensor. The plots were left out of the paper.
- **Source:** [arXiv 2101.02279](https://arxiv.org/pdf/2101.02279), section IV.
- **Evidence:** measured, stated without numbers. **Confidence:** medium.
- **Affects:** `topics/STEPPING.md`: a soft floor's trouble there is more likely balance than tilt sensing.

## Contradictions with our pages

| Page and line | It says | The source says | Suggested fix |
|---|---|---|---|
| `topics/BALANCE.md` 179 | The pi3hat carries the BMI088 | The firmware looks for a BMI088 and otherwise uses an ICM-42688-P. Support came in April 2021 "on the r4.4b" ([history](https://api.github.com/repos/mjbots/pi3hat/commits?path=fw/icm42688.cc)). The page for today's r4.5 names no chip | "Carries a BMI088 or, on some later boards, an ICM-42688-P" |
| `topics/BALANCE.md` 181 to 187 | Table of the modelled sensor, no range | The board is fixed at ±6 or ±8 g. The model has no limit | Add a row: "range: not modelled" |
| `topics/BALANCE.md` 185 | 0.2 mg per K | Sheet: **under** 0.2 | Harmless, on the safe side. Say "at most" |
| `topics/STEPPING.md` 10 | The sensor must be level to about 0.25° | Robots with BNO085 walk, and its sheet says 2.5° moving | Say this is a need of **our controller**, not of walking in general |
| `library/specs/robot-stop-logic.md` 88 | The reading is at most 8 ms old | Right idea, but age needs a starting point. Fusion modules add 3.7 to 6.6 ms before the reading arrives | "At most 8 ms since it was measured" |

## What remains unknown

- **How far the zero moves after a fall.** No sheet or robot paper we read gives a number.
- **The real push on a trunk like ours at footfall.** Our simulation has no sensor mount or frame ringing.
- **Why the VN-100 drifted.** The paper does not say.
- **Which chip a pi3hat r4.5 carries today.**
- **Failures.** Two searches, for legged falls blamed on an IMU and for loose, dropped-out or failed IMUs, found none. We read the trackers of Open Duck, Berkeley Humanoid Lite, ToddlerBot, Upkie, pi3hat and part of K-Scale. A private failure would not show there.
- **BNO08x delay at 400 Hz,** and its accelerometer range while fusing.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Does the sensor's range matter?**
- *Why:* the open board is fixed at ±6 or ±8 g.
- *Method:* add a range limit to the simulated accelerometer. Repeat the 24 walks and one 0.2 m drop at ±6, ±8, ±16 and ±24 g. Save the largest trunk push.
- *By hand:* no change when walking (about 1.15 times weight). The drop clips at ±6 g if the legs stop it within 41 ms.
- *Would change our minds:* any walk lost to clipping.
- *Load:* heavy. *Priority:* 1.

**B. Old readings**
- *Why:* two open robots serve them silently.
- *Method:* freeze the simulated sensor for 4, 8, 20, 50 and 100 ms at random moments in a step.
- *By hand:* tipping grows by e^(ωt) with ω near 3.5 per second. After 20 ms that is 7%, after 100 ms 42%. So 8 ms should be harmless and 100 ms often a fall.
- *Would change our minds:* falls at 8 ms, or none at 100 ms.
- *Load:* heavy. *Priority:* 1.

**C. Average first, then take the direction**
- *Why:* finding F12.
- *Method:* replay saved walks through three filters: today's; one with a fixed trust of 1; one that averages the raw push over a whole step and then takes its direction. Compare with the true tilt.
- *By hand:* under 0.3° of difference on slow steps. More with harder landings.
- *Would change our minds:* today's filter wins on hard landings too.
- *Load:* light if traces are stored, otherwise heavy. *Priority:* 2.

**D. Level, warm up, knock, level again**
- *Why:* nobody publishes the shift after a knock.
- *Method:* sensor on its final mount, on a flat plate, no robot and no motors. Read it in two directions half a turn apart, so the plate's own slope cancels. Repeat after 20 K of warming, and after ten knocks of a measured size.
- *By hand:* heat 4 mg or less (0.23°) for the BMI088, 3 mg (0.17°) for the ICM-42688-P. Knock shift: no value to predict.
- *Would change our minds:* more than 0.1° after a knock. Then every fall needs a new levelling.
- *Load:* hardware. *Priority:* 1, before any walking.

**E. Shake test of the fusion**
- *Why:* F5 shows one industrial module drifting and another not.
- *Method:* repeat the published bounce at 4 g for 3 minutes with the raw chip and our filter. Compare with an angle sensor on the rig.
- *By hand:* under 0.3° if there is no clipping and no accelerometer shift.
- *Would change our minds:* more than 0.5°. Then use the leg joints to correct tilt, as the hopping robot did.
- *Load:* hardware. *Priority:* 2.

## Sources opened

**Data sheets, text read directly** (kept outside Git in `docs/datasheets/library/`, names starting `tilt_`, plus `angle_lsm6dso.pdf`):

- BMI088, BST-BMI088-DS000-19 rev 1.9: pp. 8 to 12, 39, 57, 58, and a word search of the rest.
- BNO055, rev 1.8: pp. 14 to 18, 23, 24, 28, 33.
- BNO08x, 1000-3927 v1.17: pp. 31, 32, 39, 49 to 52.
- ICM-42688-P, DS-000347 rev 1.2, reseller copy: pp. 9 to 12, 25 to 33.
- LSM6DSO, DS12140 rev 3: pp. 9, 10, 14, 15.
- 3DM-CX5-AHRS, 8400-0116 rev F, reseller copy: both pages.
- Bosch BNO055 handling and mounting guide, rev 1.0: pp. 5 to 8.

**Papers, text read directly:** arXiv 2101.02279 (sections III and IV); Yim 2019 (method, results). Camurri 2017 was only word-searched: it names a MicroStrain GX3-25 at 500 Hz, and nothing is cited from it.

**Read through a page-reading tool that summarises, so check wording before quoting:** the Frontiers 2023 paper; Berkeley Humanoid; Berkeley Humanoid Lite and its [sensor comparison](https://berkeley-humanoid-lite.gitbook.io/docs/in-depth-contents/imu-comparision); AGILOped; EVAL-03; [MEVITA](https://arxiv.org/html/2508.17684v1) (takes its IMU from a laser scanner); the pi3hat, ToddlerBot and Open Duck code; the tracker searches; the Solo build page; the VN-100, MicroStrain and ArduPilot pages; the mjbots post.

**Our own files:** `controller.hpp`, `walk.hpp`, `step.cpp`, both sensor tables in `__init__.py`; STEPPING, BALANCE, ROBOTSTOP, the stop logic and the stepping code review, in part.

**Could not open:** Bosch's BMI08x design guide (404); the BMI088 mounting guide (not served as a PDF); Analog Devices' article on vibration (no answer); the VN-100 and 3DM-CV7 data sheets (not served as PDFs); TDK's revision 1.8; Upkie discussion 85 (404).
