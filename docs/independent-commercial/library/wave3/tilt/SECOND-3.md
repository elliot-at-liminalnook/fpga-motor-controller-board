# Second review 3 of 3: does each tilt and foot change really help?

*2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Robot numbers are our simulation or estimates. This reviewer assumed each finding in [REPORT](REPORT.md) is true and asked whether a builder should act differently.*

## The answer

- **Add the frozen-sensor check, but on the chip's raw numbers.** On the open pi3hat board, the turning speed that reaches the computer has a moving correction added. A frozen chip may then never look frozen.
- **Give "tilt lost" its own row and alarm.** This does not save a robot in mid step. Only a second sensor or the support could, and the second sensor should wait for a simulation.
- **Do not buy sole load cells yet.** No automatic action in the first version needs them, joint angles catch the named case for free, and soft cells could make the walk worse.
- **Do not make a shake test or a wider range a gate.** Log the data during the first supported steps instead.

## Verdicts

| Finding | The change | Verdict | Main reason |
|---|---|---|---|
| 1 | Check that the tilt sensor is alive, not only that its message is recent | **Uphold with correction** | Real gap. The check must see raw chip values, and it helps mainly before a step |
| 2 | Need gyro **and** accelerometer to repeat; also read the chip's clock | **Uphold with correction** | Say "three repeats after the first reading". Three equal readings give false alarms |
| 3 | Separate "tilt lost" from "program dead" | **Uphold with correction** | Add the row and the alarm. No better action exists in mid step with one sensor |
| 3 | Fit a second tilt sensor | **Not upheld yet** | Not priced, brings its own faults. Report card 2 should decide |
| 4 | Our pages must say that "both feet down" is a clock | **Uphold** | The code confirms it |
| 4 | Load cells in each sole | **Not upheld yet** | Changes no action in stage 1, may soften the sole too much |
| 5 | Load from hip, knee and ankle together | **Not upheld as a design change** | The sum is right, but nothing uses the answer yet |
| 6 | Keep the raw chip with our own filter | **No change needed** | Already the plan, and the warming error is already in the simulation |
| 7 | Shake-test first | **Not upheld as a gate** | Harsher than our walk. A cheaper check exists |
| 8 | Choose the accelerometer range on purpose | **Not upheld for now** | No sign that slow steps clip. Count clipped readings first |
| 9 | Evidence from other machines | **No change** | It supports waiting with the second sensor |

## Details

### 1. Liveness: the check must sit where the raw numbers are

- **The gap is real.** Requirement 14 of [robot-stop-logic](../../specs/robot-stop-logic.md) (line 88) asks for age, finite numbers and limits. Its failure table has no row for tilt. I found no other page that covers it.
- **The pi3hat hides a freeze in three ways** (code reading, main branch, 2026-12-23, through a page-reading tool):
  1. Its BMI088 reader fetches six bytes of push and six of turning speed. It reads no "new data" flag and no chip clock ([bmi088.cc](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/bmi088.cc)).
  2. It reads the BMI088 at a fixed interval, not when the chip says it is ready ([imu.h](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/imu.h)). So an old chip value goes out in a new message.
  3. The speed it sends is the gyro reading **plus** its own estimate of the gyro's zero error ([attitude_reference.h](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/attitude_reference.h)). That estimate can move while the chip is frozen. Then the values do not repeat.
- **This settles one of the report's open points.** Finding 2 left open whether the board passes the chip's clock on. As read, it does not even fetch it.
- **Correction:** run the check in the board's firmware, or send the raw values. Checking the repeated values in the robot computer is not enough on this board. *Confidence: medium. The code was read through a tool, not line by line, and we have not chosen this board.*
- **What the check buys.** Before a walk or with both feet loaded, the robot can refuse the next step and call a person. In mid step it buys a correct log, not a rescue (see 3).
- **New failure it brings:** a needless stop. So its action must be "no next step, alarm", not an immediate lock.

### 2. The count needs one clear word

"Same value three times" can mean three equal readings (two repeats) or three repeats (four equal readings). The difference is large.

- Chance that all three gyro axes repeat once: 2.7 × 10⁻⁴ ([failure](failure.md), finding 5, BMI088 at ±2,000 °/s).
- Readings in 500 h: 250 × 3,600 × 500 = 4.5 × 10⁸.
- **Two repeats:** (2.7 × 10⁻⁴)² × 4.5 × 10⁸ = **about 33 false alarms.**
- **Three repeats:** (2.7 × 10⁻⁴)³ × 4.5 × 10⁸ = about 0.01.
- The pi3hat sets the gyro to ±1,000 °/s. One digit is then half as large (BMI088 sheet, GYRO_RANGE table), so chance repeats are rarer still.
- *Type:* estimate from maker's typical noise. *Confidence:* medium, because real noise is not perfectly random.

**Write the rule as "four equal readings in a row".**

### 3. A new name for the fault does not create a new rescue

- **What happens today, by hand:** 8 ms age + 50 ms silence + 32 ms brake = 90 ms until the brakes grip. In the nearest simulation 34 of 39 fell when everything braked with a foot in the air. One joint had also stopped there.
- **What "foot down, then stand" needs:** up to about 1.7 s with good tilt. Blind time sideways is about 0.34 s from 10 mm off centre. 1.7 / 0.34 = 5 times too long.
- **So with one sensor, no known action is good in mid step.** The overhead support remains the answer there.
- **With both feet down it is different.** Braking felled 0 of 80 standing robots, but 11 of 37 that were walking with both feet on the floor ([ROBOTSTOP](../../../topics/ROBOTSTOP.md)). So wait until the plan has stopped, if tilt still allows it.
- **What to change now:** a separate cause in the log, a failure-table row for "tilt frozen, late or wrong", and "no next step". Keep the lock as the last resort.
- **Second sensor:** it would also need levelling to about 0.25°, its own wires, and a rule for disagreement. By the report's own sum, two sensors cannot find half a degree of drift. Report card 2 should run first. If blind foot-down fells under 20%, the sensor is hardly worth it.

### 4. Foot load: correct the words, wait with the parts

**The words are wrong today.** `robotstop/plant.cpp` line 38 starts its timer when the plan's speed is zero. It reads no force and no foot height. The specification says a leg locked in the air never settles (line 175). By that clock it would.

**But the first version hardly uses the answer.**

- SETTLE and STAND both keep balancing. The red button locks at once in either state.
- "Settled" decides two things in stage 1: whether the 3 s alarm sounds, and whether a battery under 24.8 V may lock the robot (requirement 33).
- Stage 2's timer runs from the press. It does not wait for "settled".

**A free check covers the named case.**

- A lifted foot is up to 40 mm high in our plan (`stepping/__init__.py` line 116).
- Three joint zeros of 3 mrad over 0.66 m give √3 × 0.003 × 0.66 m = 3.4 mm of error.
- So "both soles within about 10 mm of the same height" finds a leg locked in mid swing on a flat floor. *The 10 mm is a design decision.*
- The stop board has its own output angle chip ([STOPBOARD](../../../topics/STOPBOARD.md), lines 55 and 71), so the angle can exist while the drive is in reset. Whether the board reports it on the bus must be specified.
- **What it misses:** a foot just above the floor, an uneven floor, and touch without load.

**Load cells could harm the walk.**

- The sensor sits in series with the sole. At the 60 kN/m per corner that [feet](feet.md) asks for, on our modelled 20 kN/m: 1 / (1/20 + 1/60) = **15 kN/m**.
- In [STEPPING](../../../topics/STEPPING.md) 23 of 24 finished at 20 kN/m, and 16 of 24 at 14 kN/m.
- The feet page reached 60 by assuming a stiffer sole and floor of 30 kN/m. Nobody has measured either, and the maker gives no cell stiffness.
- It also adds a cable over two ankle joints, and only 1.2 times margin to the cell's limit (589 N against 490 N).

**Buy cells only when** an automatic lock or crouch depends on "both feet down", or when the floor is not flat. Measure sole stiffness first.

### 5. The three-joint sum is right but has no user yet

- **Check of the sum:** push and sideways force act on hip and ankle about equally on average, and the knee sits midway in height and 0.117 m ahead. So half ankle + half hip − knee leaves load × 0.117 m. The formula holds.
- **Why no change:** it fails on a stopped leg, which is when the stop rule asks. The other leg can answer by subtraction, but a nearly tight support carries an unknown part of the weight. All our first steps use that support.
- **Useful part:** if anyone writes a load estimate, use this sum and not the knee alone. Save the torques, so report card 3 can be run later.

### 6 to 8. Chip, shaking and range

- **Finding 6 confirms the plan.** The walk simulation already warms the sensor by 20 K and includes the drift (`stepping/__init__.py`, `IMU`, `warm_k` and `acc_drift`). Do not count that error twice.
- **Finding 7, consequence:** the rig's mildest landing was 1.9 m/s, ours is 0.7 m/s in simulation ([failure](failure.md), finding 13). The drift was seen in finished modules with their own filters, not in a raw chip with ours.
- **Cheaper check:** under the support, record tilt standing still before and after each set of steps. Compare it with tilt from the joint angles on two feet, good to roughly 0.2 to 0.3° by hand. A shift over 0.25° then justifies a rig.
- **Finding 8, consequence:** the 0.7 m/s knock is at the foot. The sensor is on the trunk, behind the leg. Nobody has shown the trunk sees it that sharply.
- **If clipping does appear, the fix is cheap.** The BMI088 has ±12 and ±24 g settings (sheet, register 0x41). At ±24 g one digit is 1/1365 g = 0.73 mg, against about 0.16 mg × √(230 × 1.57) = 3 mg of noise. It needs changed board firmware, which we would then have to maintain.
- **Do now:** count readings at the range limit. If liveness needs changed firmware anyway, set the range in the same change.

## What this review does not show

- No tilt fault was simulated. Every time above is a hand sum.
- The pi3hat files were read through a summarising tool. Someone should read the three files directly before writing firmware.
- I did not reopen the outside papers. The other two reviewers may weigh them differently.

## Order of work

| Step | Load | Why first |
|---|---|---|
| Correct the words in robot-stop-logic lines 88, 166, 175 and the failure table; ROBOTSTOP line 29 | light | Costs nothing |
| Report card 2: best action when tilt is lost | heavy | Decides the second sensor |
| Report card 1: how long tilt may freeze | heavy | Sets the alarm time |
| Sole height check in the simulated SETTLE | light to write, heavy to run | Replaces the clock for free |
| Load cells, shake rig, wider range | hardware | Only if a result above asks for them |
