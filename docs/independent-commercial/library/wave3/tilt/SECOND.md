# Tilt and foot load: what stands after three second reviews

*2026-12-23. Reading and hand sums only. Robot numbers are our simulation or estimates. Votes are uphold : not upheld; corrected upholds count. Reviews: [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md).*

**Conclusion.** The frozen-sensor check stands, but must count four equal *raw* readings. The second tilt sensor and "shake test first" fell. Load cells stand only as a later step.

## Changes that stand

| Finding | Final wording | Votes | Evidence | File |
|---|---|---|---|---|
| 1, 2 | Requirement 14: alarm when gyro **and** accelerometer give **four equal raw readings in a row**. Set a separate count for each half alone | 3:0 | Line 88 passes repeats. Three equal BMI088 gyro readings: 33 to 50 false alarms in 500 h (estimate) | robot-stop-logic, stop-button |
| 2 | Chip clock: only with changed board firmware; accelerometer half only | 2:0 | BMI088 pp. 16, 27; `bmi088.cc` never reads it | robot-stop-logic |
| 3 | Give lost tilt its own failure row, log cause and alarm, apart from "program dead". **Action in mid step stays open** | 3:0 | 34 of 39 fell when braked with a foot in the air, one joint already stopped (simulation) | robot-stop-logic |
| 4 | Say "by the plan's clock" where a page implies the robot knows both feet are down | 3:0 | `robotstop/plant.cpp` reads no contact | ROBOTSTOP 29, robot-stop-logic 166, 175 |
| 4 | Sole load cells: a **later** candidate. Measure one sole and cell first | 2:1 | Stiffness unknown. 23 of 24 finished at 20 kN/m per corner, 16 at 14 (simulation) | STEPPING |
| 5 | Any load estimate combines hip, knee and ankle, solved for the real pose | 2:1 | 0.117 m holds only with the hip above the ankle | STEPPING |
| 6 | Keep the raw chip and our own filter (already the plan) | 2:0 | Noise about 0.008° (estimate) | BALANCE |
| 7 | Shake-test later, before faster walking. Take the level from the trunk's simulated shock | 2:1 | Rig landed at 1.9 m/s; our fastest foot at 0.7 | BALANCE |
| 8 | Model the sensor's range and mark readings beyond it | 2:1 | 0.7 m/s is a foot's speed, not the trunk's | BALANCE |

Finding 9 asks for no change.

## Facts settled at the source

- **The open board already offers raw values.** Reviews 2 and 3 thought its firmware might need changing. The [pi3hat reference](https://raw.githubusercontent.com/mjbots/pi3hat/master/docs/reference.md) lists them at register 33. The maker's [host library](https://raw.githubusercontent.com/mjbots/pi3hat/master/lib/cpp/mjbots/pi3hat/pi3hat.cc) reads only register 34, the filtered answer. Our program must read 33 itself.
- **The filtered speed can hide a freeze.** The board adds its own moving zero estimate ([source](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/attitude_reference.h)).
- **The report's false-alarm numbers do not fit this board.** It defaults to 400 readings a second and ±1,000 °/s ([source](https://raw.githubusercontent.com/mjbots/pi3hat/master/fw/imu.h)). The BMI088 gyro filter is then 47 Hz (sheet p. 39), not 230 Hz.
- **Foot height error is about 2 mm, not 3.4 mm.** The larger sum used leg height as the lever, which gives sideways shift.
- **Blind time is 0.19 s inwards and 0.43 s outwards** from 10 mm of error, not one 0.34 s. The plan holds the push point 15 mm inside the sole's middle.

Confidence on the pi3hat: medium. A page reader read the files, not a person line by line.

## Changes that fell

- **Second tilt sensor now** (0:2; review 1 gave no vote). Blind foot-down was never tried.
- **"Foot down, stand, call a person" as the decided action.** No review found evidence.
- **Load cells before trusting "both feet down"**: nobody upheld it as written. No automatic action in the first version needs them.
- **Shake test before the first walk** (1:2). Our walk is much gentler than the rig.

## New proposal, not from the report

Reviews 2 and 3 suggest comparing both soles' heights from joint angles. It needs no parts and finds a leg locked high in the air. It cannot tell touching from carrying, and needs a flat floor.

## What would settle the rest

| Open | Settled by |
|---|---|
| Action when tilt is lost; second sensor | Report card 2, split by moment in the step |
| Alarm time | Report card 1 |
| Load cells | Stiffness of one sole and cell (hardware, owner's decision) |
| Shake level, range | The trunk's peak push in the simulated walk |
| ICM-42688-P numbers | Revision 1.8; ours is a pre-production sheet |
