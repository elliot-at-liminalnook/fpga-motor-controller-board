# Force precision: gear friction and motor lumpiness set the limit on an arm, not current noise

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

*Reading and hand sums only, 2026-12-23. We built, ran and measured nothing. "Our sum" marks our own conversion of somebody else's number.*

## The answer

**On the 15:1 arm joint, slow current noise is worth about 0.2 N at the hand. Fixed gear friction is worth 1.5 to 4.5 N.** So a quieter drive would not make this arm noticeably gentler.

1. **Friction comes first.** It is about 10 to 30 times the noise. It also changes sign with direction, so averaging does not remove it.
2. **Wrong torque per amp comes level with friction once the arm carries load.** One measured motor made 14% less than its maker's figure. At 17.3 N·m that would be 6 N at the hand. Calibration removes most of it.
3. **Motor lumpiness (cogging) comes next,** at about 1 to 2 N peak to peak. This borrows a different motor's figure. Nobody has published it for ours.
4. **Slow drift of the current zero may beat noise.** It is up to about 1.2 N after 30 °C of warming in a bad case.
5. **At a finger the answer is closer.** Current noise is 0.01 to 0.07 N and modelled friction 0.08 N. A real 8:1 finger was much stickier than our model.
6. **A sensor past the gear is the real fix.** In one test it cut torque error five times. A sensor has limits too: one commercial wrist sensor has 0.1 N of noise, and its maker advises a 1 N contact threshold.

**The gap in the literature:** we found no published current noise with a stated bandwidth *and* raw data for moteus, ODrive, VESC, SimpleFOC or the Open Dynamic Robot Initiative (ODRI). See [what nobody has published](#what-nobody-has-published).

**Words.** *Cogging*: the motor's magnets pull it toward certain angles even with no current. *Torque ripple*: any torque wobble that repeats with angle; cogging is one cause. *RMS*: the typical size of a wobble. *Peak to peak*: top to bottom. *Torque axis*: the part of the three phase currents that makes torque. *Backdrive torque*: what it takes to turn an unpowered joint from outside. *Slow*: below 300 changes a second.

## Hand sums

### Arm: moteus x1, M8325s, 15:1, hand at 0.4 m

One amp on the torque axis gives 0.083 × 15 = 1.245 N·m, or 1.245 ÷ 0.4 = **3.1 N at the hand**. Gear loss is ignored here.

| Error | Sum | At the hand | Basis |
|---|---|---:|---|
| **Fixed friction** | 0.61 N·m (our model); 1.1 to 1.8 N·m (a maker's nearest 15:1 gears) | **±1.5 N; ±2.7 to 4.5 N** | Estimate; specification ([gears](../gears/friction.md)) |
| **All friction at 17.3 N·m** | 2.67 N·m | **±6.7 N** | Estimate |
| **Torque per amp wrong by 14%** | 0.14 × 17.3 = 2.4 N·m | **6.0 N** | Finding 6, another motor |
| **Cogging, power off** | 0.026 × 15 = 0.39 N·m peak to peak | **1.0 N peak to peak** | Finding 1, another motor |
| **Ripple at moteus's own test limit** | 0.060 × 15 = 0.90 N·m peak to peak | **2.3 N peak to peak** | Finding 2, a limit |
| Zero drift, one phase, 30 °C, no matching | 20 mA/°C × 30 × ⅔ = 0.40 A | 1.2 N | Finding 8, bad case |
| **Slow current noise** | 0.36 A × √(300 ÷ 10,000) × 0.82 = 0.051 A | **0.16 N RMS** | Below |

- **The noise row is rough.** It assumes 0.36 A per reading, 20,000 readings a second, independent phases and equal noise at all frequencies. The 0.36 A comes from a sum of three phases, which a motor does not feel ([noise, finding 4](../sensing/noise.md)). Extra low-frequency noise is left out.
- **It would have to be about ten times worse to match the smallest friction figure.** So the ranking is safer than the number.
- **The cogging rows assume that ripple passes straight through the gear.** Friction may hide part of it, and a moving arm's inertia smooths it.

### Finger: moteus c1, GL30, 8:1 cable, 35 mm

One amp gives 0.0329 × 8 ÷ 0.035 = **7.5 N at the fingertip**.

| Error | Sum | At the fingertip | Basis |
|---|---|---:|---|
| Friction, our model | | ±0.08 N | Estimate ([FINGERS](../../topics/FINGERS.md)) |
| Friction, a real 8:1 finger | | about 1.2 N | Our reading of a paper ([fingers, 3](../sensing/fingers.md)) |
| Ripple, uncorrected | 0.44 to 2.30 mN·m × 8 ÷ 0.035 | 0.10 to 0.53 N RMS | Finding 3, other motors |
| Ripple, corrected | 0.07 to 0.60 mN·m × 8 ÷ 0.035 | 0.02 to 0.14 N RMS | Finding 3 |
| **Slow current noise, gain 40** | 2 to 11 mA × 0.82 × 7.5 | **0.01 to 0.07 N RMS** | Estimate ([noise](../sensing/noise.md)) |
| Zero drift, one phase, per °C | 5 mA × ⅔ × 7.5 | 0.025 N per °C | Specification, typical |
| Fingertip button, repeatability | | ±0.01 N | Specification, typical ([sensing](../sensing/REPORT.md)) |
| Best published force from current alone | | 0.10 to 0.17 N RMS | Measured, by others ([fingers](../sensing/fingers.md)) |

**Take away: without a fingertip sensor, friction and ripple decide. With one, the loop corrects those slow errors, and current noise starts to matter.** That fits [SHOWDOWN](../../topics/SHOWDOWN.md), our simulation, where a sensed finger tolerated 6 to 8 mA. One gram is 0.0098 N, so noise alone can hide it when there is no sensor.

## What it would change in our design

- **Do not justify a custom arm drive by current noise.** This sum supports buying.
- **Add ripple to the virtual joint.** Its healthy runs have no current noise ([comparison](../blind/c1-noise-COMPARE.md)). The simulator accepts a `cogging` list (`studies/capstone/joint.hpp:39`), but nothing in `joint/outside/` sets one.
- **Calibrate torque per amp on every motor,** and repeat warm.
- **State hand force from current as "± friction".** For now that is no better than ±1.5 N, and more under load.
- **For touch detection, put the sensor beyond the gear.**

## Findings

Items marked † were read through an automatic page summary, not line by line.

**1. A moteus once doubled its motor's ripple, and firmware fixed it.**†
- Value: 0.026 N·m peak to peak unpowered; 0.047 when commanded to zero torque, before the fix. Afterwards the maker calls it nearly the same as unpowered, with plots but no number in the text.
- Conditions: turned at 0.01 turns a second, average removed, torque sensor on a bench. Motor and sensor bandwidth not named.
- Source: [mjbots, "Measuring torque ripple"](https://blog-575.pages.dev/2020/08/26/measuring-torque-ripple), August 2020 (a mirror of the maker's blog).
- Type: measured. Confidence: medium; one motor. In 2025 the maker called [the old sensor](https://blog-575.pages.dev/2025/06/03/improved-dynamometer/) worse than 0.2 N·m in rough accuracy. That hurts absolute torque more than ripple.
- Affects: `topics/VIRTUALJOINT.md`.

**2. moteus firmware has a ripple limit in its own bench test.**
- Value: below 0.015 N·m standard deviation and 0.060 N·m peak to peak, at the motor.
- Conditions: motor off, 0, ±0.05 and ±0.1 N·m, plus ±0.2 on most boards; 0.01 turns a second by default.
- Source: `vendor/moteus/utils/firmware_validate.py`, `test_torque_ripple`; `utils/dynamometer_drive.cc:855-895`, at `dfd74db`.
- Type: code reading. Confidence: high for the limit. It is a pass mark, not a result, and only for the maker's test motor.
- Affects: `topics/VIRTUALJOINT.md`, `EVIDENCE-DRIVES.md`.

**3. Correcting cogging removes most of the ripple, but not all.**
- Value: 0.57, 1.26, 0.44 and 2.30 mN·m RMS fell to 0.10, 0.13, 0.07 and 0.60. That is 73 to 88% less. Peak to peak, six motors gained 49 to 69%.
- Conditions: small motors (24 to 142 g), 5 V, the authors' own drive. The RMS figures use the best switching rate for each motor.
- Source: [anticogging paper](https://www.modlabupenn.org/wp-content/uploads/piccoli_matthew_anticogging_torque_ripple_suppression_modeling_and_parameter_selection.pdf), Table 1.
- Type: measured, with a separate torque sensor. Confidence: high there, low for an 840 g motor.
- Affects: `topics/FINGERS.md`.

**4. A sensor past the gear beat motor current five to one.**†
- Value: 0.032 N·m RMS error with a strain-gauge sensor, 0.164 from motor current. At 0.4 m the second is 0.41 N (our sum).
- Conditions: still weights of 0.1 to 1 kg on a lever, 0 to 2 N·m. The gear, drive and any friction correction for this test are not stated. The robot's hip is a 6:1 mjbots unit.
- Source: [arXiv 2510.10843](https://arxiv.org/html/2510.10843v1), section V-B, Figure 7.
- Type: measured. Confidence: medium, because of the missing conditions.
- Affects: `RECOMMENDATION.md`.

**5. At almost our ratio, a friction model cut the error by about 80%.**†
- Value: hip 1.54 to 0.36 N·m RMS, knee 1.89 to 0.38. At 0.4 m the hip goes from 3.9 to 0.9 N (our sum).
- Conditions: 15.125:1 with bevel gears and cables, not planetary. Slow, steady motion. Fitted and judged on the same experiment. The authors say the model fails near zero speed.
- Source: [arXiv 2606.15997](https://arxiv.org/html/2606.15997), section V, Table II, and section VI-B.
- Type: measured. Confidence: medium. A fresh test would probably look worse.
- Affects: `topics/VIRTUALJOINT.md`.

**6. A maker's torque constant can be well above the real one.**†
- Value: 0.0989 N·m/A measured, 0.115 on paper: 14% less. The straight-line fit was good (R² 0.997).
- Conditions: 76 mm motor with 10:1 planetary gear, output locked, load cell. No error in N·m given.
- Source: [arXiv 2609.19194](https://arxiv.org/html/2609.19194), supplement, "Torque Estimation".
- Type: measured. Confidence: high for that motor. One finger motor in [an earlier finding](../sensing/fingers.md) was 28% low, another 7%.
- Affects: `joint/outside/data.py:21`, where 0.083 N·m/A is [the maker's figure](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html).

**7. Even at 7:1, cogging can be half of what you feel.**†
- Value: 0.89 N·m to backdrive, of which 0.47 is cogging. The worst loop between loading and unloading was 2.6 N·m wide, for a joint driven by two motors.
- Conditions: 7.125:1 belt, custom drive with 12-bit current sensing.
- Source: [arXiv 1904.03815](https://ar5iv.labs.arxiv.org/html/1904.03815), section V-B, Figure 6c.
- Type: measured. Confidence: high.
- Affects: `topics/LEGRATIO.md`. A low ratio does not remove ripple.

**8. The x1's current zero can drift by about 20 mA per °C.**
- Value: 10 µV/°C typical, no maximum. On 0.5 mΩ that is 20 mA/°C per phase.
- One phase alone moves the torque axis by ⅔ of that. Equal drift in all three cancels. While turning, a mismatch becomes ripple, once per electrical cycle.
- Source: DRV8353 data sheet SLVSDY6A, page 14, "Drift offset" (`docs/datasheets/drv8353.pdf`); part number in `hw/x1/gate_driver.kicad_sch`; 0.5 mΩ in `fw/bldc_servo_structs.h:513-515`.
- Type: maker's specification, code reading, our sum. Confidence: medium. How well the phases match is unpublished.
- Affects: `topics/VIRTUALJOINT.md`.

**9. ODRI's leg felt the ground ten times later through its motors than through a foot contact sensor.**
- Value: about 31 ms from motor current, at most about 3 ms from the contact sensor.
- Conditions: 9:1 belts, current loop at 10 kHz. The current threshold was set high enough to give no false alarms. The authors also report ripple at very low speed, without a figure.
- Source: [arXiv 1910.00093](https://arxiv.org/pdf/1910.00093), contact sensor results (Figure 8) and discussion.
- Type: measured. Confidence: high.
- Affects: `topics/ROBOTSTOP.md`, for any stop that relies on feeling a touch.

**10. With a very high ratio, current stops following the load when the force falls.**
- Value: under 5 N average error while pushing up to about 40 N. After reversal the currents no longer matched the load. False readings in other directions reached 15 N. A wrist sensor was within 0.4 to 1.2 N RMS of a load cell.
- Conditions: five-joint arm, 5535:1, brushed-motor drivers.
- Source: [JPL comparison of force sensing](https://www-robotics.jpl.nasa.gov/media/documents/A%20Comparison%20of%20Force%20Sensing%20Techniques%20for%20Planetary%20Manipulation(ver.6).pdf), "Motor Current Sensors" and Table 1.
- Type: measured. Confidence: high for the effect, low for its size at 15:1.
- Affects: `topics/VIRTUALJOINT.md`.

**11. A wrist sensor's useful threshold is ten times its noise.**
- Value: 0.1 N signal noise, 1 N recommended contact threshold, ±300 N range, 100 readings a second.
- Source: [Robotiq FT 300 product sheet](https://blog.robotiq.com/hubfs/Product-sheets/Product-sheet-FT300-EN.pdf), August 2018, specifications. It calls its figures reference only and gives no drift.
- Type: maker's specification. Confidence: high.
- Affects: any wrist-sensor choice.

**12. A small shake helps a still, geared robot feel lighter pushes.**
- Value: smaller forces became detectable in all three directions, but only slightly in one. Results are plots, with no error figure in the parts we read.
- Conditions: industrial robot, square wave of 80 rad/s, about 50 pushes per direction. Shaking all joints together forced a smaller shake.
- Source: [force estimation using dithering](https://lup.lub.lu.se/search/files/21680538/5434005.pdf), 2015, sections III to V, Figure 6.
- Type: measured. Confidence: medium.
- Affects: `topics/FINGERS.md`. There, in simulation, a shake helped the servo and not the GL30.

## Published drive noise, side by side

Hand force is our sum, as if the drive ran the arm joint and all the noise reached the torque axis.

| Drive | Published | Bandwidth | At our hand | Evidence |
|---|---|---|---:|---|
| moteus x1 | 0.36 A per phase, derived from a three-phase sum | per reading | 0.16 N slow | Test-file constant |
| moteus c1 | none found | | | |
| ODrive S1 | about 100 mA at three sigma, so 33 mA RMS | not stated | 0.10 N | [Forum, staff](https://discourse.odriverobotics.com/t/torque-control-performance-tuning/13354)† |
| ODrive, older board | 0.25 A, or 3 mA/√Hz | 8 kHz readings | 0.16 N below 300 Hz | [Forum, ODrive's creator](https://discourse.odriverobotics.com/t/information-on-the-current-control-loop-structure/6778), from [noise](../sensing/noise.md) |
| SimpleFOC shield, ACS712 sensor | 50 to 100 mA | not stated | small motors only | [Forum, users and developer](https://community.simplefoc.com/t/calibrating-inline-current-sense-for-the-esp32s3/6910)† |
| INA240 amplifier, 10 mΩ, gain 50 | 0.3 mV peak to peak, so 30 mA | not stated | small motors only | Same thread, user† |
| VESC | none found | | | |
| ODRI | none found | | | |

**These rows cannot be ranked.** Bandwidths are missing and some figures are peaks. ODrive staff also say the S1's noise causes little real torque noise.

## What nobody has published

Searched on 2026-12-23: general web searches for each drive's name with *current noise*, *torque ripple*, *cogging*, *dynamometer* and *torque accuracy*; the makers' blog and forum pages found that way; arXiv papers; and the moteus source. "Not found" is not proof.

- **Current noise with bandwidth and raw data,** for any of these drives.
- **Cogging or ripple of the ODrive M8325s.** [The maker's page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html)† does not list it.
- **What ODrive's cogging correction achieves.** [Its guide](https://docs.odriverobotics.com/v/latest/guides/anticogging.html)† gives settings and warnings, no result.
- **Zero drift against temperature,** measured on any of these boards.
- **The same motor on several of these drives,** with a torque sensor.
- **Ripple of a planetary gear at robot-joint size.** We found strain-wave and cycloidal gears only. One cycloidal actuator had ±1.5 N·m ([arXiv 2410.16591](https://arxiv.org/html/2410.16591v2)†, Table I).

**Not read:** the MIT thesis on the Mini Cheetah actuator has a section on torque accuracy. The site refused automated access, so its values are unverified here.

## Rules worth adding to the guide

**F1. Turn every current error into force at the hand before you pay to reduce it.**
- Sum: amps × torque per amp × ratio ÷ reach. Ours: 3.1 N per amp at the arm, 7.5 N at the finger.
- Why: it puts noise, friction and ripple in one unit. Fails: ignores gear loss and arm inertia.
- Strength: strong (arithmetic). Source: sums above. Check: ten minutes on paper.

**F2. Without a sensor past the gear, never claim force finer than the friction band.**
- Why: a stuck joint gives the same current for a range of outside forces. Fails: while moving steadily with a fitted model, or with a shake.
- Strength: strong. Sources: findings 4, 5, 7, 10. Check: with power off and the arm supported, use a hand scale to find the force that just starts motion each way. Half the difference is the friction.

**F3. Fit friction before buying a quieter drive: a simple model removed about 80% of the error.**
- Why: friction repeats. Fails: near zero speed, at reversals, and when cold or worn.
- Strength: medium (one robot, no separate test data). Source: finding 5. Check: compare up and down currents in an existing slow log.

**F4. Measure torque per amp yourself; expect 10 to 20% below the data sheet.**
- Why: makers quote it in different ways, and it falls with heat and high current. Fails: some motors match closely, others miss by more.
- Strength: medium (finding 6 and [two finger motors](../sensing/fingers.md)). Check: known weight, known lever, average of up and down.

**F5. Multiply motor ripple by the gear ratio, and correct it when it matters: expect to remove 50 to 90%, not all.**
- Why: gearing multiplies ripple as well as torque. Fails: if the angle reading is late or shifted; at speed, inertia already smooths it.
- Strength: strong for the method, medium for our motors. Sources: findings 3, 7. Check: compare the torque of the turning motor, unpowered and at zero command. They should match (finding 1).

**F6. Never write down current noise without its bandwidth, gain, and whether it is RMS or peak.**
- Why: equal-strength noise grows with the square root of bandwidth. From 300 Hz to 10 kHz is a factor of 5.8. Fails: tones and low-frequency noise do not scale that way.
- Strength: strong (arithmetic; the table above shows the damage). Check: read your own note.

**F7. Set a touch threshold near ten times the sensor's RMS noise.**
- Why: leaves room for drift, motion and rare peaks. Fails: a drifting zero can still cross it; re-zero before contact.
- Strength: medium (one maker). Source: finding 11. Check: log the sensor untouched, moving, for ten minutes.

**F8. For touch in a few milliseconds, sense at the contact, not in the motor.**
- Value: 3 ms against 31 ms on a 9:1 leg. Fails: a contact sensor covers only its own spot.
- Strength: medium (one robot, clear cause). Source: finding 9. Check: compare both signals in one log.

**F9. Re-zero the current reading warm, not only at power-up.**
- Why: on 0.5 mΩ, 10 µV is 20 mA. Fails: if the zero is taken with current flowing; equal drift in all phases does no harm.
- Strength: medium (specification only). Source: finding 8. Check: note the zero cold and after 30 minutes.

## Experiment cards

**Card 1. What is the friction band of the real gear?**
- Matters: it decides every force claim here. Method: F2's scale test, unpowered and supported, eight angles, both directions.
- Expected by hand: 0.61 to 1.8 N·m, so 1.5 to 4.5 N at 0.4 m. Would change our minds: below 0.1 N·m (0.25 N), where noise becomes comparable.
- Load: hardware. Priority: high.

**Card 2. How much slow torque-axis noise and drift does an x1 have?**
- Matters: replaces the weakest input above. Method: record all three phases together at zero command, motor locked, cold and warm. Convert to the torque axis. Report 0.1 to 300 Hz.
- Expected by hand: 0.05 A RMS, plus up to 13 mA per °C if one phase drifts alone. Would change our minds: above 0.5 A, which is 1.5 N.
- Load: hardware. Priority: medium for arms. For fingers, the c1 test in [FIRSTJOINT](../../topics/FIRSTJOINT.md) comes first.

**Card 3. Does ripple cause false stops or spoil gentle contact in the virtual joint?**
- Matters: ripple is bigger than noise by hand. Method: add 0.026 and 0.060 N·m peak to peak at the motor, then the noise of Card 2. Repeat the healthy list.
- Expected by hand: 0.39 to 0.90 N·m peak to peak at the joint, 2 to 5% of the load, so no new stops. Would change our minds: any stop of a healthy joint.
- Load: heavy. Priority: medium.

## Confidence

- **High:** friction beats current noise on the arm. The gap is about ten times, and findings 4, 5 and 10 point the same way.
- **Medium:** the order of ripple, drift and torque-per-amp error. Each uses another motor or a typical figure.
- **Low:** any single newton value for our joint. Its gear friction and motor cogging are unpublished.
