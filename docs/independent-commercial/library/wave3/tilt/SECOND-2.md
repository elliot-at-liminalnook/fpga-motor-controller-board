# Tilt report, second review 2 of 3: does the physics hold in our robot?

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Robot numbers are our simulation or estimates. The other second reviews were not read.*

**Conclusion.** The frozen-sensor gap is real and large enough to matter. The alarm must count **four** equal readings, not three. The load cells and the shake test are sound ideas, but neither has to come before a first slow walk on a flat floor under a support. A cheap check of foot height closes the worst "leg in the air" gap first.

*Push point:* where the floor's push acts under the sole. *Capture point:* where the push point must go to bring the robot to rest. *LSB:* one digit of the sensor's output. *Clipping:* a push larger than the sensor's range.

## Verdicts

| Finding | Change | Verdict | Main reason |
|---|---|---|---|
| 1 | Check that tilt is alive, not only recent | **Uphold with correction** | Time is 0.05 to 0.43 s, not 0.15 to 0.5 s: our plan stands 15 mm inside the sole's middle |
| 2 | Alarm on repeated values of gyro and accelerometer | **Uphold with correction** | The sums are for four equal readings. Three equal ones give a false alarm every 10 h, not 0.02 in 500 h (gyro alone, BMI088) |
| 3 | Separate "tilt lost" from "program dead" | **Uphold** | A braked robot on one foot cannot stand: 98 against 317 N·m per radian |
| 3 | A good second tilt sensor as part of that | **Not upheld as a need yet** | Blind foot-down was never tried, and late in a step the plan already falls onto the landing foot |
| 4 | "Both feet down" is a clock: say so, and fix it | **Uphold** | Read in the code |
| 4, 5 | Load cells in each sole before trusting "both feet down" | **Uphold with correction** | Later. Joint angles show a foot 10 mm in the air at no cost. Load cells may soften a sole that is already near its limit |
| 5 | Use hip, knee and ankle torque together | **Uphold with correction** | Sum is right, but only for the hip straight above the ankle |
| 6 | Keep a raw chip with our own filter | **Uphold** | Noise 0.008°, against 0.23° for 20 K |
| 7 | Shake-test it **first** | **Not upheld as a first step** | The rig shook about 20 times harder than our slow walk. Do it before faster walking |
| 8 | Choose the range on purpose | **Uphold with correction** | Nearly free, but only for falls and hard knocks. Bent knees cannot push 6 g into the trunk |
| 9 | Weakens the case for a second sensor | No change to judge | That program was trained blind. Its falls still rose from 3.9% to 9.6% |

## Details

### Finding 1: how long is the robot blind?

- **The gap is real.** Requirement 14 tests age, finite numbers and limits. A repeated value passes all three.
- **The robot really is blind then, though its joint angles still work.** The program turns them into a weight position with the frozen tilt (`stepping/walk.hpp`, `kinematics()`). If the body leans about the ankle, only the 60 mm from ankle to sole appears to move. The real weight centre moves about 710 mm per radian.
- **Growth rate:** √(9.81 / 0.71) = 3.72 per second. From 10 mm to 35 mm: ln 3.5 / 3.72 = 0.34 s. The report's sum is right.
- **Its starting point is not.** The plan holds the push point 15 mm inside the middle of the standing foot (`stepping/__init__.py`, `inside=0.015`). So the inner edge is 20 mm away and the outer edge 50 mm.

| Error at the freeze | Inner edge, 20 mm | Outer edge, 50 mm |
|---:|---:|---:|
| 5 mm | 0.37 s | 0.62 s |
| 10 mm | 0.19 s | 0.43 s |
| 17 mm | 0.04 s | 0.29 s |

- **Falling inwards is the milder case.** The lifted foot comes down on that side.
- **Late in the step the plan falls inwards on purpose.** By hand, its capture point is about 34 mm inside the push point when the foot lands (150 mm shift × 0.225). It passes the inner edge about 0.14 s before landing. So a freeze then may be harmless if the foot still lands on time.
- **Frozen while turning at 10 °/s:** false tilt moves the asked push point by 10 × 16 mm × 2.36 = 378 mm per second. I get 0.17 s in the worse direction and 0.44 s in the other. "Roughly 0.2 s" holds. Whether our slow walk ever turns at 10 °/s is unknown.
- **Meaning:** an alarm after 12 ms uses e^(3.72 × 0.012) = 1.05, or 5% of the room. That is fast enough. Waiting 100 ms would use 45%.
- **Confidence:** high on the gap, medium on the times. The stick model is about 1.3 times too fast compared with our locked robot.

### Finding 2: how many equal readings?

For noise of σ digits, the chance that one axis gives the same digit is 0.092 / σ² for three readings and 0.032 / σ³ for four. Three axes: the cube.

| Chip, ±2,000 °/s, 230 Hz | σ | Three equal readings | Four equal readings |
|---|---:|---:|---:|
| BMI088: 0.014 × √(230 × 1.57) = 0.27 °/s | 4.4 | one false alarm per 10 h | 0.025 in 500 h |
| ICM-42688-P: 0.0028 × 19 = 0.053 °/s | 0.87 | one per 2 s | one per 36 s |

- The report's 0.02 and 40 s match the **four-reading** column. Its title says "same value three times". A programmer would build the wrong one. Write: *four equal readings in a row, 12 ms*.
- **The settings are not those of the board we modelled.** The pi3hat firmware sets ±1,000 °/s and reads at 400 Hz ([imu.h](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/imu.h), read today through a page reader). Twice the digits makes the ICM about 500 times better: 2³ per axis, cubed. One false alarm per 5 h. A narrower filter on the board would make it worse. The filter in use is unverified.
- **Gyro alone needs a count per chip.** The BMI088's gyro and accelerometer are separate halves, so one can stop alone. At 230 Hz, four readings are enough for its gyro. For the ICM at ±2,000 °/s, each further reading helps only about 10 times, so 9 to 12 readings are needed: 32 to 44 ms. Setting a smaller range is the better cure.
- **The test needs raw digits.** The pi3hat's answer to the computer has fields for attitude, turning speed and push, but no counter or time ([pi3hat.h](https://raw.githubusercontent.com/mjbots/pi3hat/master/lib/cpp/mjbots/pi3hat/pi3hat.h)). Its "attitude present" mark says that the board answered, not that the chip is alive. The test belongs in that board's firmware, or needs raw values passed on.
- **Checked:** the BMI088 clock is in the accelerometer half (sheet pp. 16, 27). It says nothing about the gyro.
- **Confidence:** high on the sums, medium on real chips.

### Finding 3: the wrong action in mid step

- **Why brakes fail:** on one foot sideways, the assumed floor gives back 4 × 20,000 N/m × (0.035 m)² = 98 N·m per radian. Gravity takes 446 N × 0.71 m = 317. A stiff robot must tip. This agrees with 34 of 39 falls.
- **So the change of logic is right and costs no parts.** Lost tilt should not end the sign of life while a foot is in the air.
- **A second sensor is not yet shown to be needed.** The cheaper answer is to finish or undo the step blind. That can work if the foot lands within the times in finding 1. The swing lasts 0.96 s, so early in the swing it probably fails and late it probably works.
- **Card 2 should therefore test the direction too:** always finish, always undo, and the nearer one, split by moment in the step.
- **After landing:** 0 of 80 standing robots fell when braked, but 11 of 37 with both feet down during a walk. So brake only when still.
- **Confidence:** high on the statics, low on blind foot-down.

### Findings 4 and 5: is the foot loaded?

- **Confirmed in code.** `robotstop/plant.cpp` line 38 starts its timer when the plan's rate is zero. moteus sets `torque_Nm` to 0 in stopped and fault modes (`bldc_servo_control.h`, `torque_on()`).
- **What a false "down" costs today is small.** In stage 1 the program never orders a lock (requirement 7). In stage 2 the timer locks at 3.2 s whether settled or not (requirement 18). Only the second battery level depends on STAND (requirement 33). The main cost is a missing alarm.
- **A free check comes first: foot height from joint angles.** Height error is horizontal lever × angle error. Knee: 0.117 m × 3 mrad = 0.35 mm. Toe about the ankle: 0.12 × 3 mrad = 0.36 mm. Trunk tilt of 0.5° over the 180 mm between the feet: 1.6 mm. Together about 2 mm.
- **So a foot 10 mm up is clear.** The plan lifts it 40 mm. The detail page's 2.0 mm for a hip error (`feet.md`, sum 4) is a **sideways** shift of the foot, not height.
- **Limits of that check:** it cannot tell touching from carrying. It needs tilt, and a stop board that still reports the angle.
- **The load cells carry a risk of their own.** 20 kN/m at each corner finished 23 of 24, and 14 kN/m only 16 of 24. With a sole and floor of 30 kN/m, each cell must be stiffer than 1 / (1/20 − 1/30) = 60 kN/m. No stiffness was found for the $7 cell. Measure one first.
- **When load cells do become necessary:** on floors that are not flat. If a foot lands 10 mm too low, a stiff robot leans 10 / 180 = 0.056 rad and its weight moves 0.71 × 0.056 = 39 mm. The program has 13 mm of room inwards and 43 mm outwards. By this harsh sum, only about 3 mm of floor error is free. The first walk needs a floor checked for that, or card B of `feet.md`.

**The three-joint sum is right for its pose.** With the hip above the ankle and the knee halfway up, the sideways push and the push point cancel:

- ankle = xN + 0.06H; knee = (x − 0.117)N + 0.39H; hip = xN + 0.72H. Half ankle + half hip − knee = 0.117 N. *(x: push point ahead of the ankle; N: load; H: sideways push.)*
- Lever: 0.35 m × sin(acos(0.66 / 0.70)) = 0.117 m. Knee alone near the toe: 427 × 0.0038 / 0.087 = 18 N. Both agree with the report.
- Friction at 214 N, worst joint: ankle and hip 2.06 N·m each, knee 4.23. Total (1.03 + 1.03 + 4.23) / 0.117 = **54 N**. Near the heel: (1.47 + 1.47 + 7.4) / 0.117 = **88 N**. Both agree.
- **Correction:** with 100 mm steps the hip is not above the ankle. The program must solve three equations for the real pose. The fixed 0.117 m formula is only for standing.
- A lifted leg can show about 16 N from friction plus 17 N from its own acceleration: 33 N. The AIR limit of 35 N has no real margin. The 107 N limit does.

### Findings 6 and 7: noise and shaking

- **Noise:** gyro 0.014 × √1 / 2 = 0.007°. Accelerometer 160 µg × √0.25 = 80 µg = 0.005°. Together 0.008°. Agreed.
- **Heat:** 20 K × 0.2 mg/K = 4 mg = 0.23°. Agreed, but it needs 20 K **since levelling**. Our walk lasts under 20 s. Level the sensor warm, just before walking, and most of this goes away.
- **Shaking:** the module that drifted took 80 s at 4 g peaks, landing at 1.9 m/s ([Frontiers 2023](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2023.1211531/full)). Nothing below 4 g was tested. Our hardest push on one foot is 490 N, or 1.15 g on the whole robot. That is 0.15 g above rest against 3 g on the rig: about **20 times less**, for a fifth of the time.
- **The 0.14° sum is right only as a guess.** 0.03% × 8 g = 2.4 mg = 0.14°. The sheet does not say at what shaking it applies.
- **So the test belongs before faster walking or hopping.** Before the first walk, log the filter's tilt at rest, before and after. Our motors and gears also shake the frame. Nobody has a number for that, and the simulation has none.
- **Confidence:** high on the ratio for simulated walking, medium for a real frame.

### Finding 8: range

- **The sum is right:** 0.7 / (9.81 × 5) = 14 ms, and × π/2 = 22 ms for a rounded push. But 0.7 m/s is the **foot's** speed. The trunk changes speed far less.
- **A bent leg cannot do it by motor torque.** Six g needs 6 × 427 = 2,560 N, or 1,280 N per leg. The knee's 60 N·m gives at most about 60 / 0.087 = 690 N. Only a straight or locked leg, a fall or a direct knock gets there.
- **Still choose a wider range.** The BMI088 offers ±12 g at 2,730 LSB per g, or 0.37 mg = 0.02° per digit. The price is one setting in the board's firmware. It is no reason to buy another board.
- Adding a clipping mark is worth more than the exact range, because a fall is when the reading is needed.

## What I would change first

1. Requirement 14: add "four equal raw readings of gyro and accelerometer = frozen", plus a count for each half alone.
2. Split "tilt lost" from "program dead", and run cards 1 and 2 before buying a second sensor.
3. Say "by the plan's clock" wherever a page says "both feet down". Add the foot-height check.
4. Put load cells and the shake test after the first supported walk on a checked flat floor.

## Not checked

- The outside papers in finding 9, and the exoskeleton's 70% and 77%.
- How the pi3hat firmware filters the chips, and what it repeats when a chip stops.
- All blind times: they are hand sums with a weight on a stick. The simulation has never frozen its sensor.
