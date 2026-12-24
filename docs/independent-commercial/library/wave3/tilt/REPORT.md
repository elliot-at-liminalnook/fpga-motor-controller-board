# Knowing which way is up: catch a frozen tilt sensor first; foot load cells can wait

*2026-12-23, corrected. Reading and hand sums only; nothing was built or measured. Robot numbers are our simulation or estimates. What stands: [SECOND](SECOND.md). Details: [sensors](sensors.md), [failure](failure.md), [feet](feet.md), [review](REVIEW.md), [SOURCES](SOURCES.md).*

## The answer

- **Chip noise is not the problem.** Zero error, heat and frozen readings are.
- **Our planned check misses a frozen tilt sensor.** By hand, a robot on one foot, 10 mm off balance, then has about 0.2 to 0.4 s.
- **The robot does not know which foot carries weight.** Our simulation uses the plan's clock.
- **We found no published fall of a legged robot blamed on a broken tilt sensor.** Our searches were general.

*Gyro:* measures turning speed. *Accelerometer:* measures push, including gravity. *Raw reading:* the chip's own number, before any filter.

## What it changes in our design

Proposals, not owner decisions. **These stand:**

1. Alarm when gyro **and** accelerometer give four equal raw readings in a row. Set a separate count for each half alone (findings 1, 2).
2. Give "tilt lost" its own failure row, log cause and alarm (3). The action in mid step stays open.
3. Write "by the plan's clock" where a page implies the robot knows both feet are down (4).
4. Keep the raw chip and our own filter, as planned (6).
5. Model the sensor's range and mark readings beyond it (8).
6. Later: sole load cells, after measuring one sole and cell (4). A shake test, before faster walking (7).

**These fell:**

- *A second tilt sensor now.* Putting the foot down blind was never tried.
- *"Foot down, stand, call a person" as the decided action.* No evidence was found.
- *Load cells before trusting "both feet down".* Nothing in the first version needs them.
- *A shake test before the first walk.* Our walk is much gentler than the rig.

## Findings

**1. A frozen tilt sensor passes requirement 14.**
- *Value:* the rule checks age (8 ms), finite numbers and unnamed limits. From 10 mm off balance on one foot, blind time is 0.19 s inwards and 0.43 s outwards. If the trunk was turning at 10 °/s it can be roughly 0.2 s: our filter keeps adding the frozen speed.
- *Source:* [robot-stop-logic](../../specs/robot-stop-logic.md) line 88; `stepping/walk.hpp`, `estimate()`; `stepping/__init__.py` line 116.
- *Type:* code reading, estimate. *Confidence:* high on the gap, medium on times. *Affects:* robot-stop-logic.md, stop-button.md.

**2. "Four equal readings in a row" is not a safe alarm for every chip.**
- *Value:* gyro alone, robot still, 230 Hz bandwidth, 250 readings a second, ±2,000 °/s. Four equal raw readings (12 ms): BMI088 about 0.02 false alarms in 500 h; ICM-42688-P one about every 40 s. Three equal readings: BMI088 about 50 in 500 h. Requiring gyro **and** accelerometer makes both negligible. A gyro that freezes alone needs its own, longer count.
- *Not the pi3hat's settings:* it uses ±1,000 °/s and 400 readings a second by default. Its BMI088 gyro filter is then 47 Hz (p. 39). Redo the sum for the chosen board.
- *Raw values only:* the pi3hat's filtered speed includes a moving zero estimate, which can hide a freeze. Raw values are at register 33; the maker's host library reads only 34.
- *Chip clock:* covers the BMI088's accelerometer half only (pp. 16, 27). The pi3hat never reads it.
- *Source:* BMI088 p. 10; ICM-42688-P p. 11 (pre-production sheet, provisional); pi3hat code. We assume a noise bandwidth of 1.57 times the filter's corner. Without that factor, false alarms are roughly ten times more frequent.
- *Type:* maker's specification, code reading, estimate. *Confidence:* medium; real noise is not perfectly random. *Affects:* robot-stop-logic.md.

**3. Stale tilt would trigger the wrong action in mid step.**
- *Value:* it ends the pulse, and silence closes all brakes. In the nearest simulation 34 of 39 fell when everything braked with a foot in the air. One joint had also stopped there.
- *Source:* robot-stop-logic lines 88, 89; [ROBOTSTOP](../../../topics/ROBOTSTOP.md) line 64.
- *Type:* our simulation. *Confidence:* medium that braking is bad; no better action is shown. *Affects:* robot-stop-logic.md.

**4. "Both feet down" is a clock in our simulation, and a stopped drive cannot replace it.**
- *Value:* the brake timer starts when the plan's speed is zero. A stopped or faulted moteus reports zero torque.
- *Load cells may soften the sole:* 23 of 24 robots finished at 20 kN/m per corner, 16 at 14 kN/m. Cell stiffness is unknown.
- *New proposal:* compare both soles' heights from joint angles, error about 2 mm. It finds a leg locked high in the air, on a flat floor only, and cannot tell touching from carrying.
- *Source:* `robotstop/plant.cpp` line 38; moteus `bldc_servo_control.h` lines 529 to 549, 620; SECOND.
- *Type:* code reading, our simulation, estimate. *Confidence:* high on the code. *Affects:* ROBOTSTOP.md, robot-stop-logic.md, STEPPING.md.

**5. On a healthy leg, use hip, knee and ankle torque together.**
- *Value:* with full weight near the toe, the knee alone would report about 20 N instead of 427 N. With the hip straight above the ankle, load = (half ankle + half hip − knee) / 0.117 m, each being the floor's torque about that joint. In a step the program must solve for the real pose.
- *Friction error, worst case, half load (214 N):* (1.05 + 1.05 + 4.2) N·m / 0.117 m = **±54 N**; about ±88 N near the heel.
- *Source:* `stepping/__init__.py` lines 25, 26, 37, 116.
- *Type:* estimate. *Confidence:* medium on the method, low on the newtons (guessed friction). *Affects:* STEPPING.md.

**6. A raw chip is quiet enough, but no robot we found proves our combination.**
- *Value:* BMI088 noise gives about 0.009° of tilt. Warming by 20 K gives up to 0.23°. Our walk finished 23 of 24 with 0.25° of mounting error on top.
- *Others:* four of the five low-cost robots listed in [sensors](sensors.md) F1 carry a chip with a built-in filter. Only for ToddlerBot does the code show that the chip's ready-made tilt is used. Open Duck Mini reads only turning speed and acceleration.
- *Source:* BMI088 pp. 9, 10; STEPPING line 109.
- *Type:* maker's specification, estimate, our simulation. *Confidence:* high on noise, medium overall. *Affects:* BALANCE.md.

**7. Strong shaking can move the tilt answer.**
- *Value:* one VN-100 module passed its 1° roll limit after about 80 s at 4 g peaks. One 3DM-GX5-15 stayed in specification at 4 and 8 g. The 3DM-CX5 sheet lists 0.03% accelerometer shift from vibration. If that is of ±8 g, it is 0.14°.
- *Source:* Frontiers 2023, sections 5.1 to 5.3; 3DM-CX5 p. 2.
- *Type:* measured on a rig; maker's specification. *Confidence:* medium: one part each, no raw chip. *Affects:* BALANCE.md.

**8. The open board has a small range, and our model has none.**
- *Value:* the pi3hat fixes ±6 g (BMI088) or ±8 g (ICM-42688-P). Our fastest simulated **foot** landing is about 0.7 m/s (STEPPING line 228). If the trunk took all of it, ±6 g would clip when the knock is shorter than 14 ms (even push) to 22 ms (rounded push). How much reaches the trunk is unknown.
- *Source:* pi3hat `imu.h`; `stepping/step.cpp`.
- *Type:* code reading, estimate. *Confidence:* high on the code, low that slow walking clips. *Affects:* BALANCE.md.

**9. Evidence both ways from other machines.** No change asked.
- *Value:* on a 150 kg walking exoskeleton the planned contact was right 70% of the time, the best estimate 77%. A humanoid program trained without a tilt sensor survived 90.4% of simulated pushes; with one, 96.1%.
- *Source:* arXiv 2412.03462v2, IV-B; arXiv 2608.29487, Table I.
- *Type:* measured (12 s, labelled from video); their simulation. *Confidence:* medium. *Affects:* STEPPING.md.

## Contradictions with our pages

- `library/specs/robot-stop-logic.md` 88: count age from the measurement; test for a frozen value.
- Same, 166, 175: "both feet still" names no signal. By the clock, a leg locked in the air **would** settle.
- Same, 215 to 237: no row for wrong, frozen or late tilt.
- `library/followup/stop-button.md` 118: "fresh" is undefined; a repeat passes.
- `topics/ROBOTSTOP.md` 29: reads as if both feet are sensed.
- `topics/STEPPING.md` 37: "when it lands" means "when the plan loads it".
- `topics/STEPPING.md` 56: "Delay did no harm" covers late orders, not late tilt.
- `topics/BALANCE.md` 179: pi3hat firmware also supports the ICM-42688-P.

## What remains unknown

- How our simulated robot behaves with any tilt fault or false foot signal.
- How often tilt sensors freeze on walking robots, and how far their zero moves after a fall. Also real gear friction and sole stiffness.

## Experiment cards

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **1.** How long may tilt freeze? Sets the alarm time | Freeze all six values, 20 to 400 ms | Falls from 100 to 200 ms | Falls at 50 ms, or none at 400 | Heavy, 1 |
| **2.** Best action when tilt is lost? Decides the second sensor | Brake all; blind foot-down; second sensor. Split by moment in the step | Braking in mid step fells most | Blind foot-down fells under 20% | Heavy, 1 |

Later cards: [feet](feet.md) A, C, D; [sensors](sensors.md) E, starting from the trunk's simulated shock. No hardware step is approved.

## Change list

**Withdrawn in the first review:** knee torque alone shows half the weight; hip and ankle torque "help little"; vibration is a worry removed; wrong axes are the commonest fault; the BNO055 thread shows a tilt jump; the Walker Tienkung guide shows drift; Segway's spare sensors end the ride.

**Moved:** old cards 3, 4 and 5 are now pointers to the detailed files.

### Corrected after the citation audit

All five corrections from the [audit](../../audit/wave3/tilt.md) were checked at the source and applied. None was rejected.

- **Finding 2:** the figures belong to four equal readings, not three, and not to the pi3hat's settings.
- **Finding 6:** four of five robots carry a chip with a built-in filter, not three. REVIEW and SECOND-1 now say so too.
- **Finding 8:** 0.7 m/s is a foot's speed, not the trunk's.
- **SOURCES, ICM-42688-P:** marked as a pre-production sheet.
- **SOURCES, BNO08x:** the delays are measured; only the accuracy is simulated.
- **From the second reviews:** four changes marked as fallen; blind time and the raw-value rule updated.
- **Confidential sources:** a word search of this folder and its local data sheets found none, so nothing was deleted.
