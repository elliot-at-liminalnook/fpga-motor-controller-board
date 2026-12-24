# Knowing which way is up: catch a frozen tilt sensor, and measure the load under each foot

*2026-12-23. Reading and hand sums only. Nothing was built or measured. Robot numbers are our simulation or estimates. Details: [sensors](sensors.md), [failure](failure.md), [feet](feet.md), [review](REVIEW.md). Links and pages: [SOURCES](SOURCES.md).*

## The answer

- **Chip noise is not the problem.** Zero error, heat, vibration and frozen readings are.
- **Our planned check misses a frozen tilt sensor.** By hand, the robot then has 0.15 to 0.5 s on one foot.
- **The robot does not know which foot carries weight.** Our simulation uses the plan's clock.
- **We found no published fall of a legged robot blamed on a broken tilt sensor.** The searches were general.

*Gyro:* measures turning speed. *Accelerometer:* measures push, including gravity. *Push point:* where the floor's push acts under the sole.

## What it changes in our design

Proposals, not owner decisions.

1. **Check that the sensor is alive, not only that its message is recent** (findings 1, 2).
2. **Separate "tilt lost" from "program dead"** (3). With a good second sensor: foot down, stand, call a person. That sensor is not decided or priced.
3. **Add load cells to each sole before trusting "both feet down"** (4, 5), fed from the stop board's side. A first slow walk under a support can do without: 22 of 24 simulated robots finished with no contact check.
4. **Keep a raw chip with our own open filter, but shake-test it first** (6, 7). Choose its range on purpose (8).

## Findings

**1. A frozen tilt sensor passes requirement 14.**
- *Value:* the rule checks age (8 ms), finite numbers and unnamed limits. Blind time sideways on one foot is 0.34 s from 10 mm off centre. If the sensor froze while the trunk turned at 10 °/s, it can be roughly 0.2 s: our filter keeps adding the frozen speed.
- *Source:* [robot-stop-logic](../../specs/robot-stop-logic.md) line 88; `stepping/walk.hpp`, `estimate()`.
- *Type:* code reading, estimate. *Confidence:* high on the gap, medium on times (not simulated). *Affects:* robot-stop-logic.md, stop-button.md.

**2. "Same value three times" is not a safe alarm for every chip.**
- *Value:* robot still, 230 Hz bandwidth, 250 readings a second, gyro at ±2,000 °/s. BMI088: about 0.02 false alarms in 500 h. ICM-42688-P: one about every 40 s. Requiring gyro **and** accelerometer to repeat makes both negligible. A gyro that freezes alone then needs its own, longer count.
- *Better:* also read the chip's clock (BMI088 accelerometer half, pp. 16, 27; ICM packets, pp. 36 to 38). It proves only that the chip runs. Whether the pi3hat board passes it on is unverified.
- *Type:* maker's specification, estimate. *Confidence:* medium; real noise is not perfectly random. *Affects:* robot-stop-logic.md.

**3. Stale tilt would trigger the wrong action in mid step.**
- *Value:* it ends the pulse, and silence closes all brakes. In the nearest simulation 34 of 39 fell when everything braked with a foot in the air. One joint had also stopped there.
- *Source:* robot-stop-logic lines 88, 89; [ROBOTSTOP](../../../topics/ROBOTSTOP.md) line 64.
- *Type:* our simulation. *Confidence:* medium. *Affects:* robot-stop-logic.md.

**4. "Both feet down" is a clock in our simulation, and a stopped drive cannot replace it.**
- *Value:* the brake timer starts when the plan's speed is zero. A stopped or faulted moteus reports zero torque.
- *Source:* `robotstop/plant.cpp` line 38; moteus `bldc_servo_control.h` lines 529 to 549, 620.
- *Type:* code reading. *Confidence:* high. *Affects:* ROBOTSTOP.md, robot-stop-logic.md.

**5. On a healthy leg, use hip, knee and ankle torque together.**
- *Value:* with full weight near the toe, the knee alone would report about 20 N instead of 427 N. Three joints cancel the push point and the sideways push:
  load = (half ankle + half hip − knee) / 0.117 m, each being the floor's torque about that joint.
- *Friction error, worst case, half load (214 N):* (1.05 + 1.05 + 4.2) N·m / 0.117 m = **±54 N**; about ±88 N with the push near the heel. Half the weight can still be told from none.
- *Left out:* leg weight, torque scale, motion. All joints get the knee's guessed friction.
- *Source:* `stepping/__init__.py` lines 25, 26, 37, 116.
- *Type:* estimate. *Confidence:* medium on the method, low on the newtons. *Affects:* STEPPING.md.

**6. A raw chip is quiet enough, but no robot we found proves our combination.**
- *Value:* BMI088 noise gives about 0.009° of tilt; 20 K of warming gives 0.23°. Our walk finished 23 of 24 with 0.25° of mounting error on top. Three of the five low-cost robots listed use chips with built-in filters.
- *Source:* BMI088 sheet pp. 9, 10; STEPPING line 109.
- *Type:* maker's specification, estimate, our simulation. *Confidence:* high on noise, medium overall. *Affects:* BALANCE.md, STEPPING.md.

**7. Shaking can move the tilt answer.**
- *Value:* one VN-100 module passed its 1° roll limit after about 80 s at 4 g peaks. One 3DM-GX5-15 stayed in specification at 4 and 8 g. The 3DM-CX5 sheet lists 0.03% accelerometer shift from vibration. If that is of ±8 g, it is 0.14°.
- *Source:* Frontiers 2023, sections 5.1 to 5.3; 3DM-CX5 sheet p. 2.
- *Type:* measured on a rig; maker's specification. *Confidence:* medium: one part each. *Affects:* BALANCE.md.

**8. The open board has a small range, and our model has none.**
- *Value:* the pi3hat fixes ±6 or ±8 g. A 0.7 m/s knock clips at ±6 g if shorter than 14 ms (even push) to 22 ms (rounded push).
- *Source:* pi3hat `imu.h`; `stepping/step.cpp`.
- *Type:* code reading, estimate. *Confidence:* high on the code, low that slow walking clips. *Affects:* BALANCE.md.

**9. Evidence both ways from other machines.**
- *Value:* on a 150 kg walking exoskeleton the planned contact was right 70% of the time, the best estimate 77%. A humanoid program trained without a tilt sensor survived 90.4% of simulated pushes, against 96.1% with one.
- *Source:* arXiv 2412.03462v2, section IV-B; arXiv 2608.29487, Table I.
- *Type:* measured (12 s, labelled from video); their simulation. *Confidence:* medium. *Affects:* STEPPING.md, and it weakens the case for a second sensor.

## Contradictions with our pages

Lines read again today.

| File, line | Problem |
|---|---|
| `library/specs/robot-stop-logic.md`, 88 | Age should count from the measurement. No test for a frozen value |
| Same, 166, 175 | "Both feet still" names no signal. By the simulation's clock, a leg locked in the air **would** settle |
| Same, 215 to 237 | No row for wrong, frozen or late tilt |
| `library/followup/stop-button.md`, 118 | "Fresh" is undefined; a repeat passes |
| `topics/ROBOTSTOP.md`, 29 | Reads as if the robot knows both feet are down |
| `topics/STEPPING.md`, 37 | "When it lands" is really "when the plan loads it" |
| `topics/STEPPING.md`, 56 | "Delay did no harm" covers late orders, not late tilt |
| `topics/BALANCE.md`, 179 | pi3hat firmware also supports the ICM-42688-P |

## What remains unknown

- How our simulated robot behaves with any tilt fault or false foot signal.
- How often tilt sensors freeze on walking robots.
- How far a sensor's zero moves after a fall.
- Real gear friction, and the life of cheap load cells.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **1.** How long may tilt freeze? Sets the alarm time | Freeze all six values, 20 to 400 ms | Falls from 100 to 200 ms | Falls at 50 ms, or none at 400 | Heavy, 1 |
| **2.** Best action when tilt is lost, joints healthy? | Brake all; blind foot-down; second sensor | Braking in mid step fells most | Blind foot-down fells under 20% | Heavy, 1 |
| **3.** Does the three-joint estimate work? | Compare with simulated floor force; move the push point | Within 54 to 88 N at half load | Over 107 N | Light if traces exist, 1 |
| **4.** What does a false foot signal cost? | Feed SETTLE false "down" and "air" | False "down" plus lock: most fall | False "air" fells robots too | Heavy, 1 |
| **5.** Does our filter survive shaking? | Raw chip, 4 g, 3 minutes | Under 0.3° | Over 0.5° | Hardware, 2 |

## What changed after review

**Fixed:** the load estimate; the freeze alarm; the condition on 34 of 39; the blind time; Yim's swapped angles (pitch 1.10°, roll 0.91°); AGILOped's gait (hand-written, not learned); film sensors (refused for poor precision, not range); robot weight (427 N empty, 446 N with 1 kg in each hand).

**Withdrawn (7):**
1. Knee torque alone tells half the weight from none.
2. Hip and ankle torque "help little".
3. Vibration is a worry removed.
4. Wrong axes are the commonest fault: a few trackers cannot rank causes.
5. The BNO055 report shows a tilt jump.
6. The Walker Tienkung guide shows drift: it says only "balance correction".
7. Segway's spare sensors end the ride: the manual does not say so.

**Objections rejected, wholly or in part:**
- *Closing brakes with tilt gone breaks rule 6:* in part. The specification (line 63) already lets silence lock a robot nobody holds, and our program cannot balance without tilt. It stays an unsimulated last resort.
- *The blind humanoid paper is about manipulation:* its Table I tests locomotion.
- *A false alarm every 100 s:* that sum treated repeats as independent. Ours gives 40 s, which strengthens the objection.
