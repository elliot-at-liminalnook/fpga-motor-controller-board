# When the tilt reading goes wrong, the robot has about a third of a second, and today nobody notices a frozen sensor

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Project numbers are our simulation or estimates.*

> **Read with [REPORT](REPORT.md) and [SECOND](SECOND.md), which win where they differ.** The frozen alarm needs four equal raw readings (three repeats). The second tilt sensor and the decided action "foot down, stand, call a person" fell. Blind time from 10 mm is 0.19 s inwards and 0.43 s outwards.

## The answer

**How long.** On one foot, blind, with the weight 10 mm off centre, our robot passes the side edge of its sole after about **0.34 s** (0.52 s from 5 mm, 0.15 s from 20 mm). To keep half of the sole for the rescue, the program must have good tilt again after about **0.15 s**. These are hand sums.

| Fault | What the robot does (hand sums, our program) | Time or size that matters | Who notices today |
|---|---|---|---|
| **Everything freezes**, message still arrives | The lean grows and the program sees none of it | 0.15 to 0.5 s on one foot | **Nobody.** The value is fresh, finite and in range |
| **Gyro alone freezes** at some value | False tilt grows by that value every second | Held at 10 °/s: 0.5° after 0.05 s, 1.8° after 0.2 s | Nobody |
| **Jump:** one bad 4 ms cycle at full scale | 8° of false tilt at once, kept for about 3 s | A 0.8° jump already uses the whole side margin | Nobody |
| **Slow drift** | The robot stands off centre by 16 mm per degree | Simulated robots start to fall near 0.5° | Nobody. Hardest to see |
| **Late data** | Less room to hold a push: 3% at 8 ms, 17% at 50 ms | Our loop goes unstable near 0.14 s in total | The 8 ms age rule, on paper |

**Three results matter most:**

1. **The planned freshness rule does not catch a frozen sensor.** It checks the age of the message, not whether the number is alive.
2. **When the rule does fire, it takes the wrong action in mid step.** It ends the sign of life, so all brakes close. In our simulation 34 of 39 robots fell when everything braked with a foot in the air.
3. **The good action needs tilt.** "Foot down, then stand" may take up to about 1.7 s ([button page](../../followup/stop-button.md)). Blind time sideways is a third of that or less. So a stepping robot needs a **second source of tilt**, not only an alarm.

**Published falls caused by a dead tilt sensor on a two-legged robot: none found.** We ran 27 general web searches (frozen, stuck, drifting, late or disconnected tilt sensors, with humanoid, biped and the common robot names). They gave reports on drift, on drones and on a Mars lander, but no humanoid fall count. That does not mean it never happens. Three open robot programs we read cannot tell stale data from fresh.

## What it would change in our design

Proposals, not owner decisions.

1. **Add a liveness check beside the age check.** Three repeats in a row of the raw gyro, equal on all three axes to the last digit, mean "frozen" (12 ms). Real noise makes this very unlikely (finding 5).
2. **Fit a second tilt sensor,** on its own wires, and carry on with the good one. Two sensors show *that* one is wrong. A third witness shows *which*.
3. **Use the legs as the third witness.** With a sole flat on the floor, the joint angles give the trunk's tilt. By hand this is good on two feet, fair forward on one foot, and useless sideways on one foot with our guessed floor (finding 8).
4. **Split "program dead" from "tilt lost".** Tilt lost with a good second source: foot down, stand, call a person. Tilt lost completely, both feet down and still: close the brakes (0 of 80 standing robots fell). Tilt lost completely in mid step: no good answer exists, so the overhead support stays.
5. **Give the body sensor a "fresh" mark in the program.** The drives have one. The sensor does not (finding 4).
6. **Limit a gyro jump before it is added up.** Reject a change that the body cannot make in 4 ms. Set the limit from measured walks, not from this page.
7. **Watch slow drift by its cause.** Take a new zero while standing still before every walk, log sensor temperature, and refuse to step above a set change. Comparing two sensors will not find half a degree.

**What it costs:** one more sensor board, a second set of wires and a mounting face. Not priced. More checks also mean more false alarms. That is why the action must be "stand", not "lock".

## Words

- **Gyro:** measures turning speed. **Accelerometer:** measures which way is down, but shoves fool it.
- **Tilt filter:** adds up the gyro and lets the accelerometer pull the sum back slowly. Ours takes 1 s.
- **Capture point:** where the floor must push to bring the robot to rest. Outside the sole, the robot must step or fall.
- **Trust gate:** our filter ignores the accelerometer for a while when it suddenly disagrees.
- **Sign of life:** a pulse from the balance program. When it stops, hardware closes all brakes.

## Hand sums

Robot: 45.5 kg, weight centre 0.71 m up ([ROBOTSTOP](../../../topics/ROBOTSTOP.md)). Half sole 35 mm sideways, 90 mm forward (`stepping/__init__.py` line 25). The program keeps 6.75 mm free at each edge.

**A. Blind time.** Growth rate ω = √(9.81 / 0.71) = 3.72 per second. Time = ln(edge / start) / ω.

| Start off centre | One foot, sideways (35 mm) | One foot, forward (90 mm) | Two feet, sideways (125 mm) |
|---:|---:|---:|---:|
| 5 mm | 0.52 s | 0.78 s | 0.87 s |
| 10 mm | 0.34 s | 0.59 s | 0.68 s |
| 20 mm | 0.15 s | 0.40 s | 0.49 s |

- At the edge, even a perfect program cannot hold without a step. Stopping at half the edge costs ln 2 / 3.72 = 0.19 s. So 0.34 s becomes 0.15 s.
- This treats the robot as a weight on a stick. Our simulated locked robot grows by e every 0.33 to 0.36 s, not 0.27 s. Real times may be about 1.3 times longer.
- A badly placed step or a push starts further off. Then there may be no time at all.

**B. False tilt.** One degree moves the believed weight centre 0.71 m × 0.01745 = 12.4 mm. The program also reads the leaked gravity as acceleration: 9.81 × 0.01745 = 0.171 m/s². With its 3.4 Hz corner (21.4 per second) that adds 0.4 mm and a false speed of 1.4 × 0.171 / 21.4 = 0.011 m/s, or 3.0 mm. Together **about 16 mm per degree**.

- Room in the program sideways: 35 − 6.75 = 28 mm. So a steady error uses it all at 28 / 16 = **1.8°**.
- A sudden error is multiplied by 1 + 1.36 = 2.36, or 37 mm per degree. It hits the limit at 28 / 37 = **0.76°**.
- The simulation is stricter: 23 of 24 finished at 0.25° of mounting error, 14 of 24 at 0.5°, 8 of 24 at 1° (1 sigma). Other errors use up the rest of the room.

**C. Frozen gyro, live accelerometer.** False tilt = held rate × 1 s × (1 − e^(−t / 1 s)). Held at 10 °/s it is 0.5° after 0.05 s and 1.8° after 0.20 s. Held at 0.5 °/s it settles at 0.5°.

**D. One bad cycle.** 2,000 °/s × 0.004 s = **8°**. One bad raw sample out of the 8 averaged in a cycle gives 1°. The trust gate then sees a sudden disagreement of 0.14 against its limit of 0.025. Trust drops to 1 / (1 + 5.6²) = 3%. It returns after about ln 5.6 = 1.7 s, and the pull back takes another 1 s. So the false tilt outlives the robot. *The gate was built for shoves. It protects a wrong gyro.*

**E. Accelerometer jump of 0.1 g.** False speed 1.4 × 0.98 / 21.4 = 0.064 m/s, or 17 mm. Plus 2 mm, times 2.36: 46 mm. That is more than the 28 mm available, although the tilt itself hardly moves.

**F. Late data.** Our loop has gain 2.36 on the capture point. It turns unstable at arccos(1 / 2.36) / (3.72 × √(2.36² − 1)) = 1.133 / 7.95 = **0.14 s**, everything included. In use, stay far below it. Also: error = turning speed × age. At 30 °/s, 8 ms gives 0.24° and 50 ms gives 1.5°.

**G. From stale data to closed brakes, as specified.** 8 ms age + 50 ms silence + 32 ms brake = 90 ms. The lean grows e^(0.09 / 0.36) = 1.28 times. The brakes arrive in time. They are simply the wrong tool on one foot.

## Findings

### 1. A frozen sensor passes our planned check

- **Claim:** requirement 14 tests the age, that numbers are finite, and limits. A sensor that repeats its last value passes all three.
- **Value:** no detection time exists, against a blind time of 0.15 to 0.5 s.
- **Source:** [robot-stop-logic.md](../../specs/robot-stop-logic.md) line 88. [stop-button.md](../../followup/stop-button.md) line 118.
- **Type:** reading of our own specification, plus hand sum A. **Confidence:** high on the gap, medium on the times.
- **Affects:** `library/specs/robot-stop-logic.md`, `library/followup/stop-button.md`.

### 2. Flight software treats "same value" as a fault of its own

- **Claim:** PX4 (open drone autopilot) marks a sensor stale after 100 equal values, separately from its 40 ms time-out.
- **Value:** 100 equal values, counted across the axes together. If three axes repeat at our 250 readings a second, that is 34 readings, or 0.14 s. **Too slow for us.** Copy the idea, not the number.
- **Source:** [DataValidator.hpp](https://raw.githubusercontent.com/PX4/PX4-Autopilot/main/src/modules/sensors/data_validator/DataValidator.hpp), constants and their comments.
- **Type:** code reading, main branch, 2026-12-23. The 0.14 s is our estimate. **Confidence:** high on the constants, medium on the conversion.
- **Affects:** `library/specs/robot-stop-logic.md`.

### 3. PX4 says one sensor is not enough for bad values

- **Claim:** with one estimator, switching protects against lost data but not against wrong data. Several estimators, each on its own sensor, can find stuck data, sudden offset changes and saturation. With three sensors it can use the middle value, which reacts faster.
- **Value:** no detection times given.
- **Source:** [PX4 guide to its estimator](https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf.html), section on single and multiple instances.
- **Type:** maker's documentation. **Confidence:** high that they say it. Drones fall differently from robots.
- **Affects:** `library/specs/robot-stop-logic.md`.

### 4. Three open walking programs, and ours, cannot tell stale tilt from fresh

- **Claim:**
  - *Open Duck Mini* returns its previous sample when no new one is there. The walking loop has no age or fall check. It runs at 50 Hz.
  - *ToddlerBot* keeps the old state after a failed read and has no time mark.
  - *Unitree's example for real robots* waits for the first message only. If messages stop, it goes on with the last one.
  - *Ours* has a "fresh" mark for each drive but none for the body sensor. With no sample in a cycle it would use the starting values: no turning, 1 g straight along the trunk. That reads as "still and upright". Our simulation always delivers samples, so this has never happened there.
- **Value:** the time a stale value is accepted is unlimited in all four.
- **Source:** [raw_imu.py](https://raw.githubusercontent.com/apirrone/Open_Duck_Mini_Runtime/v2/mini_bdx_runtime/mini_bdx_runtime/raw_imu.py) and [walking loop](https://raw.githubusercontent.com/apirrone/Open_Duck_Mini_Runtime/v2/scripts/v2_rl_walk_mujoco.py); [IMU.py](https://raw.githubusercontent.com/hshi74/toddlerbot/main/toddlerbot/sensing/IMU.py); [deploy_real.py](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/deploy_real.py). Ours: `independent/commercial/studies/stepping/walk.hpp` line 34, `step.cpp` lines 43 and 87.
- **Type:** code reading. The outside files were read through a page reader, not line by line. **Confidence:** high for ours, medium for the others. A lower layer, such as the robot's own firmware, may check more.
- **Affects:** `studies/stepping`, `topics/STEPPING.md`.

### 5. Exact repeats are a safe sign of a frozen sensor

- **Claim:** a healthy gyro almost never repeats all three axes to the last digit.
- **Value, by hand:** Bosch BMI088 noise 0.014 °/s per √Hz. At 230 Hz bandwidth: 0.014 × √(230 × 1.57) = 0.27 °/s. One digit at ±2,000 °/s is 1 / 16.384 = 0.061 °/s, so noise is 4.4 digits. Chance that one axis repeats: 1 / (2 × √π × 4.4) = 6.5%. All three: 0.065³ = 2.7 × 10⁻⁴. Three repeats in a row: 2 × 10⁻¹¹. In 500 h there are 4.5 × 10⁸ readings, so about 0.01 false alarms.
- **Conditions:** raw newest sample every 4 ms, not the average. At a 47 Hz bandwidth noise is only 1.6 digits, and the count must rise.
- **Source:** BMI088 data sheet BST-BMI088-DS000-19, rev 1.9, pp. 10-11. We found no checksum described in it, so a corrupted transfer needs a check of our own.
- **Type:** maker's typical values plus estimate. **Confidence:** medium. Real noise is not perfectly random.
- **Affects:** `library/specs/robot-stop-logic.md`.

### 6. The best documented case: a sensor flag that stayed on too long lost a Mars lander

- **Claim:** Schiaparelli's turning-rate sensor went over its limit for a moment. The flag stayed set, and the software kept adding up the limit value. The attitude was then wrong by about 165°. Nothing checked whether that was possible.
- **Value:** 165° error. The flag was believed to last 15 ms. The board says that with 15 ms the landing would probably have worked.
- **Source:** [ESA inquiry DG-I/2017/546/TTN](https://sci.esa.int/c/portal/doc.cfm?fobjectid=59175), event list item f, root causes, 6.3.2 and 6.3.3.
- **Type:** accident inquiry, from flight data. **Confidence:** high.
- **Lesson for us:** it is our hand sum D in real life. Measure how long the sensor's flags last. The report also blames the choice to doubt only the radar and never the attitude. Our stop logic makes the same choice: it has no row for wrong tilt.
- **Affects:** `library/specs/robot-stop-logic.md`, failure table.

### 7. Real jumps and wild values exist

| Case | What happened | Source and type | Confidence |
|---|---|---|---|
| Iris drone, 2014 | About 26 s into the flight one sensor gave values about 10 times too large, perhaps with axes swapped. It hit a building. Cause unknown | [Developers' thread](https://groups.google.com/g/drones-discuss/c/XPkJhp-ZMmE), user report with logs | Medium |
| Hexacopter | The main sensor died in flight. The estimator did not switch at once, though the health flag had dropped | [ArduPilot forum](https://discuss.ardupilot.org/t/issue-imu-sensor-failure-while-flying-wont-trigger-ekf-core-switch/41200), user report | Medium |
| BNO055 sensor | The ready-made orientation jumped about every 12 to 15 s, on a bench and in a robot | [Robot builders' list](https://groups.google.com/g/hbrobotics/c/3VC2sGo3qDM), user report | Low to medium: one user |

- **Lesson:** the second case shows that a health flag nobody acts on is worth nothing.
- **Affects:** `library/specs/robot-stop-logic.md`.

### 8. The legs can stand in for the sensor, but not sideways on one foot

- **Claim:** joint angles plus a flat sole give the trunk's tilt. The sole's own tilt on the floor is the weak point.
- **Value, by hand:**
  - Joint zeros of 3 mrad give √3 × 3 = 5.2 mrad (0.30°) forward and √2 × 3 = 4.2 mrad (0.24°) sideways.
  - Weight 10 mm off centre gives 446 N × 0.010 m = 4.5 N·m on the sole.
  - One foot sideways: floor stiffness 4 × 20,000 × 0.035² = 98 N·m/rad, so the sole tilts 46 mrad = **2.6°**. Useless.
  - One foot forward: 648 N·m/rad, 0.4°. Fair.
  - Two feet sideways: 1,492 N·m/rad, 0.17°. Good.
- **Conditions:** our floor stiffness is a guess. A harder sole helps in proportion.
- **Type:** estimate. **Confidence:** medium on the ranking, low on the degrees.
- **Way out:** a tilt sensor in each foot measures the sole's tilt directly, and is a second sensor on other wires. Placement belongs to the neighbouring sensor and foot pages.
- **Affects:** `topics/STEPPING.md`, `topics/ROBOTSTOP.md`.

### 9. Evidence against us: a humanoid can walk without any tilt sensor

- **Claim:** a trained program walked a Unitree G1 from joint angles alone. It was less robust, but far from helpless.
- **Value:** in simulation with random pushes, 96.1 ± 0.5% survived with the sensor and 90.4 ± 1.1% without. Hardware runs are shown only as a demonstration.
- **Source:** [arXiv 2608.29487](https://arxiv.org/html/2608.29487), section V-A and Table I.
- **Type:** their simulation, plus unscored hardware runs. **Confidence:** medium. That program was trained blind. Ours was not, and would not survive the switch by itself.
- **Meaning:** a blind reserve program is possible in principle. That weakens "a second sensor is the only way". It does not weaken the need to notice.
- **Affects:** the second proposal above.

### 10. Every 10 ms of delay costs about 4% of the push the robot can hold

- **Claim:** the push a robot can hold without stepping shrinks as e^(−ω × delay). Late sensing and late motors count the same.
- **Value:** ω = 3.79 per second for a G1, 3.7% per 10 ms. Near the limit, 10 of 12 pushes were held with 0 or 10 ms, but only 3 of 12 with 20 ms.
- **For our robot (hand sum, ω = 3.72):** 8 ms costs 3%, 50 ms costs 17%, 100 ms costs 31%.
- **Source:** [arXiv 2611.38538](https://arxiv.org/html/2611.38538), Proposition 1 and section VI. A preprint.
- **Type:** their theory and simulation. They could not resolve the effect on hardware. **Confidence:** medium. The formula matches the standard pendulum equation.
- **Affects:** `library/specs/robot-stop-logic.md` line 88. The 8 ms limit is reasonable.

### 11. Published delay limits differ by a factor of 40, because the loops differ

| Robot and loop | Worked | Failed | Source | Type |
|---|---:|---:|---|---|
| Romeo, 37 joints, whole torque control late, walking | 3 ms | 5 ms | [arXiv 2008.08243](https://ar5iv.labs.arxiv.org/html/2008.08243), Table III | Their simulation |
| Same, balancing after a 100 N push for 0.2 s | 40 ms | 50 ms | Same, Table II | Their simulation |
| Same, walking, with a small fast loop on the robot | 25 ms | not shown | Same, Table III | Their simulation |
| Toro, only the balance order slow, body loop still at 3 ms | 120 ms | above that, an emergency stop from arm motion | [arXiv 1907.01805](https://arxiv.org/pdf/1907.01805), section VII | Measured on the robot |
| Any stick, best possible angle control | – | √2 / ω: 0.38 s for ours | [Stepan 2009](https://galilei.mm.bme.hu/~stepan/docs/Trans_Roy_Soc_stepan.pdf), eq. 3.14 | Theory |

- **Claim:** the fast inner loops are sensitive, the slow balance order is not.
- **Our case:** our 0.14 s (sum F) lies inside this range. Toro's rule gives ln(1 + 1 / 1.36) / 3.72 = 0.15 s for our gain, close to it.
- **Caution:** Toro's figure is how rarely an order is sent. It is not the age of an unnoticed stale reading.
- **Confidence:** medium. The Romeo tables were read through a page reader, and a [2026 survey](https://arxiv.org/html/2610.34740), section 3.4, repeats the same limits.
- **Affects:** `topics/STEPPING.md` line 56.

### 12. Small estimate errors need a wide foot

- **Claim:** for Toro, estimate and model errors that each vary by 1 cm can move the needed push point by 9 cm in the worst case. That is the whole width of its foot.
- **For us:** our half sole is 35 mm, so 70 mm between the outer contacts. By our sum B, 1 cm is 0.6° of tilt.
- **Source:** [arXiv 1907.01805](https://arxiv.org/pdf/1907.01805), section VI, near eq. 52.
- **Type:** their worst-case theory. **Confidence:** medium. It assumes the errors conspire, so it is harsher than real life.
- **Affects:** `topics/STEPPING.md` line 10. It supports the 0.25° goal.

### 13. Slow drift is real, comes from shaking, and one commercial humanoid has a routine for it

- **Claim:** repeated impacts push ready-made tilt sensors off, and rest brings them back.
- **Value:** at 4 g peaks one sensor (VN100) left its 1° band after about 80 s, at 8 g after about 40 s, at 16 g after about 20 s. It came back about 20 to 25 s after the shaking stopped. Another (3DM-GX5-15) stayed good at 4 and 8 g.
- **Source:** [Frontiers 2023, 1211531](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2023.1211531/full), sections 5.1 to 5.3. **Type:** measured, on a test rig, not a walking robot. **Confidence:** high for the rig. Our slow step (0.7 m/s landing, simulated) is gentler than their mildest (1.9 m/s).
- **On a product:** the Walker Tienkung guide lists unsteady standing or walking caused by the tilt sensor. The remedy: stiff stop, lift on the stand, hold upright for 1 minute. **Source:** [UBTECH user guide, chapter 12](https://docs.ubtrobot.com/walker-tienkung/en/docs/user-guide/13). **Type:** maker's instructions. **Confidence:** high that the maker expects it. No rate is given.
- **Our sum:** 20 K of warming shifts the BMI088 by 0.2 mg/K × 20 = 4 mg = 0.23°, and its gyro by 0.015 × 20 = 0.3 °/s, or 0.3° through our filter. Both are typical values (data sheet pp. 9-10).
- **Affects:** `topics/STEPPING.md`, `library/specs/robot-stop-logic.md`.

### 14. A machine that carries people uses five gyros and two tilt sensors

- **Claim:** the Segway PT watches all of them. If one fails, it slows down by itself, shakes the handle, flashes and sounds an alarm.
- **Source:** Segway PT x2 reference manual, pages [on the sensors](https://www.manualslib.com/manual/1296162/Segway-Pt-X2.html?page=57) and [on the shutdown](https://www.manualslib.com/manual/1296162/Segway-Pt-X2.html?page=67).
- **Type:** maker's documentation. No voting rule or time is given. **Confidence:** high.
- **Lesson:** after the first fault it uses the spare sensors to end the ride in order. It does not lock its wheels at once. That is our proposal 4.
- **Affects:** `library/specs/robot-stop-logic.md`.

### 15. Two sensors find jumps and freezes, not half a degree of drift

- **Claim:** a comparison limit wide enough to stay quiet is wider than the drift that starts to hurt.
- **Value, by hand:** each sensor drifts 0.23° (typical, taken as 1 sigma). The difference is √2 × 0.23 = 0.33°. A quiet limit at 3 sigma is 1.0°. Harm starts near 0.5°.
- **Type:** estimate. **Confidence:** medium. Two chips warm up together, which may help or may hide the fault from both.
- **Affects:** proposals 2 and 7.

## Contradictions with our pages

| File, line | It says | What we found |
|---|---|---|
| `library/specs/robot-stop-logic.md`, 88 | The pulse needs a body sensor reading at most 8 ms old, finite and in limits | Misses a frozen value (finding 1). The 8 ms itself is fine (finding 10) |
| Same, 88 and 89 together | Stale tilt ends the pulse, and silence closes all brakes | In mid step that fells most robots: 34 of 39 with a foot in the air (ROBOTSTOP). A dead sensor is not a dead program |
| Same, "Failure table" | No row for a wrong, frozen or late body sensor | "Program alive but balances badly: nobody" is the nearest. Add rows for tilt |
| `library/followup/stop-button.md`, 118 | The body sensor "gave fresh answers" | "Fresh" is not defined. A repeat counts as fresh |
| `topics/STEPPING.md`, 56 | Delay did no harm up to 6 ms | Only orders were late there, not tilt ([code review](../../code-studies/stepping.md), point 9). A published walking controller failed at 5 ms (finding 11). Say "orders" |
| `topics/BALANCE.md`, 229 | Only sudden jumps are ignored | True for the accelerometer. A gyro jump goes straight in, and the gate then keeps it (sum D) |
| `topics/STEPPING.md`, 10 | Level the sensor to about 0.25° | Supported. But that is for the start of a walk. The page has no limit for drift during use |

## What remains unknown

- How often a tilt sensor freezes or jumps on a walking robot. We found no published rate.
- How our simulated robot behaves with any of these faults. **It has never been tried.** All times here are hand sums.
- How fast the trunk turns in a normal step. It sets the jump limit and the harm of a frozen gyro.
- The floor and sole stiffness, which decides whether the legs can stand in.
- How long each flag of a chosen sensor stays set, and what it sends after a brown-out.
- Whether a plain written program can bring a foot down blind. The published blind walker was trained for it.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Card | Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| **T1** | How long may tilt freeze in mid step? Sets every time limit here | Stepping simulation, 40 robots. Freeze all six values for 20, 50, 100, 200, 400 ms, then give them back. Foot in the air and both down | 20 and 50 ms harmless. 100 to 200 ms: first falls. 400 ms: most fall in the air | Falls at 50 ms, or none at 400 ms | Heavy, 1 |
| **T2** | What is the best action when tilt is lost for good? | Same robots. Four actions: carry on, brake all, foot down blind, foot down with a second sensor that takes over after 12 ms | Brake: near 34 of 39 in the air. Second sensor: near the healthy rate | Blind foot-down falls under 20%: then a second sensor is less urgent | Heavy, 1 |
| **T3** | Does one bad gyro cycle fell the robot? | One 4 ms cycle at 250, 500, 1,000, 2,000 °/s, sideways and forward. With and without a jump limit | Error 1, 2, 4, 8°. Falls from 1 to 2° sideways without the limit | 8° survived | Heavy, 1 |
| **T4** | Does the filter alone behave as in sum D? | Feed a still trunk plus one bad cycle to the filter | 8° at once, still over 4° after 2 s | Gone within 0.5 s | Light, 1 |
| **T5** | How late may tilt be? STEPPING tested orders only | Delay only the body sensor: 2, 8, 20, 50, 100 ms | No loss at 8 ms, clear loss from 50 ms | Loss at 8 ms: tighten requirement 14 | Heavy, 2 |
| **T6** | How good is tilt from the legs? | Log true tilt and leg tilt over stored walks, by phase | Two feet about 0.3°, one foot sideways over 2° | Under 0.5° on one foot: use it as the second source | Heavy, 2 |
| **T7** | Do real sensors ever repeat? | Sensor on a bench board, no joint near it. Log raw values for 24 h, still and shaken. Pull each wire once and record what the bus returns | No three repeats in a row. A pulled wire gives all zeros or all ones | Three repeats from a healthy sensor | Hardware, 2 |

## Sources opened

| Source | What was read |
|---|---|
| Project: ROBOTSTOP, STEPPING, robot-stop-logic, code review of stepping | In full or the parts on tilt, silence and failure |
| Project: BALANCE, stop-button | The parts on the sensor, filter and sign of life |
| Project code: `stepping/walk.hpp`, `step.cpp`, `robotstop/plant.cpp`, `robotstop/hand.py` | The filter, sensor model and hand sums |
| BMI088 data sheet rev 1.9 (`docs/datasheets/library/tilt_bmi088.pdf`) | pp. 9-11 and 15-18; searched for a checksum |
| ESA Schiaparelli inquiry | Event list, root causes, 6.3.1 to 6.3.3 |
| Stepan 2009 | The section on critical delay, eqs. 3.10 to 3.14 |
| Villa and others, arXiv 1907.01805 | Sections VI to VIII |
| [Atkeson and others on the DARPA robot contest](http://chenggang-liu.com/publications/jfr-what.pdf) | Searched for tilt sensors and falls. **It names no fall caused by a tilt sensor.** It credits early error detection with preventing several |
| [arXiv 2504.00614](https://arxiv.org/pdf/2504.00614), foot-mounted sensors | Tables VI to VIII. With foot sensors its small robot managed descending steps that the other versions mostly failed. Not a fault test |
| Through a page reader, not line by line: PX4 code and guide, Open Duck Mini, ToddlerBot, Unitree example, Frontiers 2023, arXiv 2608.29487, 2611.38538, 2008.08243, Segway pages, UBTECH guide, the ArduPilot, drone and BNO055 threads | The parts cited above |
| Same way, not used for a claim: [ArduPilot change 11139](https://github.com/ArduPilot/ardupilot/pull/11139), [pi3hat header](https://raw.githubusercontent.com/mjbots/pi3hat/master/lib/cpp/mjbots/pi3hat/pi3hat.h), [people standing with added delay](https://pmc.ncbi.nlm.nih.gov/articles/PMC8480973/) | The change was closed unmerged. The header has an "attitude present" mark but, as far as the reader showed, no counter. People lost their balance at 200 ms of added delay |

**Could not open:** the TDK note on gyros that overflow (server error, twice), a community wiki on a 6° tilt offset in the Unitree G1 (secure connection refused), the B-Human page on sensor analysis (not found). **Nothing here rests on them.**
