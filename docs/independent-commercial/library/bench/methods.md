# Cheap bench methods repeat well, but two good methods on one motor disagree by 3 to 67 %

> **Corrected on 2026-12-23; the [report](REPORT.md) and [SECOND](SECOND.md) win where they differ.** Overruled here: the cooling guess is 1.27 K/W, not about 3. A patent, US7047797, does describe reading a closing from coil current, without times. The routine brake test is limited to 3.2 N·m, not 4. The 3 % and 12 % gaps ask for a second method, not a new limit. BENCHDAY line numbers and marks are older than its 17:13 version.

**Measure each important number in two ways that share no instrument.** Published low-cost tests repeat well. Their hidden, constant errors are much larger than their stated ranges.

| What | Best published low-cost result | How far two methods disagreed on one motor | Trust one method to about |
|---|---|---|---|
| Torque per ampere | ±1 to 2 % stated | 3 % and 12 % | 10 % |
| Winding resistance | ±0.4 % with a precision meter | Drive's own set-up tool: spread 18 %, worst 53 % | A few % with a separate current source and meter, 20 % with the drive alone |
| Speed-proportional friction | 3 to 6 % | 16 times | Only the method that matches your use |
| Rotor inertia | about 1 % rotor out, 4 to 5 % rotor in | 67 % | 20 % |
| Play | ±19 % of a small value | not found | One figure for each of several angles |
| Gear stiffness | Forward and backward differ by 4 to 9 % | not found | Read finding 9 first |
| Heat path to air | Tracks temperature to about 5 K | Winding time constant 13 s or 65 s | Total path only |
| Brake closing time | **No low-cost published accuracy found** | not found | Unknown |
| Reset to motor off | **No published measurement found** | not found | Unknown |

The last column is our judgement, not a published figure.

**Nothing here was measured by us.** Project figures below are simulation or estimates. Written 2026-12-23. The shared web-search allowance ran out during this work, so "not found" means a handful of searches, not a full review.

**This page is about instruments and arithmetic, not a permit to run a test.** The safety rules in [MEASURE](../../MEASURE.md) come first.

## Words

- **Torque per ampere (Kt):** how much the motor turns for each ampere. Here amperes are the peak of one phase.
- **Back-EMF:** the voltage a turning motor makes by itself. In an ideal motor it gives the same constant as Kt.
- **Repeatability:** how close repeated readings are. **Accuracy:** how close they are to the truth. A wrong scale repeats perfectly.
- **Thermal resistance:** degrees of warming for each watt, in K/W.
- **Time constant:** the time to finish 63 % of a change.

## What this would change in our design

Nothing here argues for a custom drive. It changes how far to trust the first bench day.

1. **Add a second, independent reading of torque per ampere and resistance** before the kit may say "advice overturned". The published gaps are as large as the kit's 7 % limit. (Findings 1 to 3)
2. **Close the brake at least ten times, cold and warm, not twice.** (Finding 13)
3. **Treat BENCHDAY's error table as a best case,** as that page already says. Its 0.6 % for torque per ampere is five times better than the smallest gap found on hardware. (Finding 1)
4. **Keep the torque flange.** One published stiffness test used commanded motor torque, which hides gear loss, and a second may have. Ours measures torque after the gear and is better. (Finding 9)
5. **Decide how to heat the motor.** The drive maker's method uses a mode that our safety rule 8 forbids, and a 5 A supply alone cannot warm the large motor enough. (Finding 12)
6. **Do not time anything with a slow load-cell chip.** (Finding 15)

## Findings

### Torque per ampere

**1. Pulling and spinning give different constants, by more than either stated range.**

- Values: T-Motor U8, 0.141 N·m/A by torque (95 % range 0.140 to 0.142) and 0.137 V·s/rad by voltage (0.135 to 0.138). That is 3 %. T-Motor RI50, 0.105 ± 0.002 and 0.094 ± 0.002. That is (0.105 − 0.094) ÷ 0.094 = 12 %.
- Conditions: U8 held still, −5 to 5 A, five repeats, then spun freely. RI50 held still, −8 to 8 A, then spun by a cordless drill with an oscilloscope on two leads.
- Source: [Lee and others, 2019](https://par.nsf.gov/servlets/purl/10297861), sections II-B, III-B and IV-B. [Urs and others, 2022](https://arxiv.org/abs/2202.12365), sections 4.2 and 5.2.
- Type: measured. The authors blame voltage waves that are not perfect sines. Neither paper checks the drive's current reading against a separate meter, so a current-scale error is also possible. That last point is our reading.
- Confidence: high that the gap exists. Low on its cause.
- Affects: `topics/BENCHDAY.md`, `CALIBRATION.md`.

**2. The drive maker's set-up tool is not good enough to judge a motor.**

- Values: Kv error averaged 7 %, with a spread (standard deviation) of 10 % and a worst case of 40 %. The post sums this up as nearly always within 25 % and often within 5 %.
- Conditions: new firmware and tools of 2025-03-27, 24 V, five motors, several moteus boards, four runs each. The reference was an oscilloscope.
- Source: [moteus author's blog, 2025-04-24](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus). We read it through a page summariser, so check the figures before quoting them.
- Type: measured by the vendor. Confidence: medium.
- Why it matters: our pass band of 0.0755 to 0.0865 N·m/A is ±6.8 %. That is only 0.68 of the tool's spread. By hand, with a bell curve and no average error, about half of good motors would fall outside **if the tool's number were used**. Our kit uses the power reading instead, so this is a warning, not a fault in the kit.
- Affects: `topics/BENCHDAY.md`, `COMMISSIONING.md`.

**3. Mixing up voltage definitions costs 29 to 42 %.**

- moteus turns Kv into Kt with 1.5 × (1 ÷ √3) × (60 ÷ 2π) = 8.27. For our motor, 8.27 ÷ 100 = 0.0827 N·m/A. ODrive lists 0.083.
- Kv here means speed divided by the **peak** voltage between two leads. A meter shows RMS, which is 0.707 of the peak. At 1,000 rpm our motor gives 10 V peak but 7.07 V RMS.
- Taking 7.07 V as the peak gives a Kv of 141 and a Kt of 0.0585, which is 29 % low. The opposite mistake gives 41 % high.
- Source: `independent/commercial/vendor/moteus/fw/bldc_servo.cc:317-325` and `lib/python/moteus/moteus_tool.py:2667-2670`, pinned at `dfd74db`. [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), footnotes.
- Type: code reading, maker's specification and hand arithmetic. Confidence: high.
- Affects: `topics/BENCHDAY.md`.

**4. Torque per ampere must be allowed to fall with current, or the loss turns up as friction.**

- Value: an AK80-9 went from 0.147 N·m/A near zero to 0.125 at 20 A, a loss of 15 %. With that term in the fit, 95 % of errors were under 0.39 N·m, up to 30 N·m.
- Conditions: load cell, constant torque and speed, a 2 Hz filter applied to all data.
- Source: [Nesler and others, 2021](https://arxiv.org/abs/2110.01562), section on system identification.
- Type: measured, one unit. Confidence: medium. No separate test data is named.
- The moteus author asks for at least 40 evenly spaced samples, pulses of a few hundred milliseconds and currents beyond the largest you will use ([2025-12-04](https://blog-575.pages.dev/2025/12/04/fitting-moteus-motor-saturation-models)). A lever on a scale also works, with lower accuracy.
- Affects: `MEASURE.md` test 8, `EVIDENCE-MOTORS.md`.

### Winding resistance

**5. Resistance read by the drive is worst on motors like ours.**

- Values: average error 2 %, spread 18 %, worst 53 %. These leave out one pair: a moteus c1 with the low-resistance MAD 8318, which was about 55 % out.
- Cause: near zero, the drive's output voltage is not proportional to its command. Another builder found only about 0.5 V for each volt asked there, and resistance that read high at low current.
- Source: the 2025-04-24 post above. [Katz, 2019](https://build-its-inprogress.blogspot.com/2019/10/motor-temperature-estimation-without.html).
- Type: measured by a vendor and by a builder. Confidence: medium.
- Our motor is 24 mΩ per phase, which is low. We found no figure for a moteus x1 with it.
- **Cheap check:** pass a known steady current through two leads from a bench supply and read the voltage at the motor's own terminals. The moteus author used this as his reference. By hand, 5 A × 2 × 24 mΩ = 0.24 V. Copper adds 0.39 % per kelvin, so 10 K of warming already adds 3.9 %. Note the temperature.
- Affects: `topics/BENCHDAY.md`.

### Friction

**6. Shaking a motor and spinning it steadily gave friction figures 16 times apart.**

- Values: 2.6 mN·m per rad/s from random shaking up to 40 Hz. 0.16 from steady speeds up to 160 rad/s, plus a fixed 9.1 mN·m.
- Cause, by the authors: friction was only about 19 % of the torque while shaking. Inertia was the rest. Fixed friction also does not fit a purely speed-proportional model.
- Source: Lee and others, sections III-B and IV-B. Type: measured. Confidence: high.
- Lesson: measure friction at steady speed, in both directions. Our kit's slow strokes do this.
- Affects: `topics/BENCHDAY.md` step 3.

**7. A simple friction model reads about half the true friction near standstill.**

- Value: on an iCub knee, the fixed-plus-speed model gave about 1 N·m. The torque measured near zero speed was about 2 N·m. A better model gave 1.27 one way and 1.95 the other.
- Conditions: motor unpowered, joint moved by hand, force-torque sensor in the robot, 100 readings a second, harmonic gear.
- Source: [Guedelha and others, 2019](https://arxiv.org/abs/1906.05070), section 4.1. Type: measured. Confidence: medium, another gear type.
- Lesson: record the breakaway torque separately, each way.
- **Cogging hides in it too.** Cogging is the pull between magnets and iron. One belt drive needed 0.89 N·m to turn from outside, and 0.47 of that was cogging ([Gealy and others, 2019](https://arxiv.org/abs/1904.03815), static torque section).
- **Friction moves with age.** Printed gears lost 3.5 % efficiency in the first 8 to 10 hours, then recovered ([Urs and others, actuators](https://arxiv.org/abs/2202.12395), section 4.5). We found no figure for our steel gear.
- Affects: `topics/FIRSTJOINT.md`, `CALIBRATION.md`.

### Rotor inertia

**8. A small rotor measured in two ways differed by 67 %.**

- Values: (9.01 ± 1.8) × 10⁻⁶ kg·m² by shaking, (5.4 ± 0.5) × 10⁻⁶ from mass and radius. By hand, (9.01 − 5.4) ÷ 5.4 = 67 %. The authors suspect bearing parts missing from the second figure.
- Source: Urs and others (motors), section 5.3. Type: measured. Confidence: high for this motor.
- A 2024 review gives about 1 % for a three-wire hanging pendulum, but the rotor must come out, which can damage the motor. It gives at least 2.5 % for a plain pendulum and 4 to 5 % with the rotor in place and a known added inertia. Friction from the same test was good to 3 to 6 %, between 30 and 120 rad/s. Below 30 rad/s it was clearly worse ([Sziki and others](https://acta.uni-obuda.hu/Sziki_Szanto_Adamko_144.pdf), sections 2.2, 2.3 and conclusions). Type: a review that includes the authors' own method. Confidence: medium.
- Constant-speed data cannot give inertia at all. The AK80-9 authors needed a separate shaking test.
- Affects: `topics/BENCHDAY.md` step 5, `topics/FIRSTJOINT.md`.

### Play and stiffness

**9. A published stiffness figure can have gear loss hidden inside it.**

- Values: 243 and 202 N·m/rad for printed gears of 7.2:1 and 14:1. Forward and backward differed by 4 % and 9 %. A cycloidal printed gear gave 319.
- Method: output clamped, motor torque raised slowly and lowered, straight line fitted to the twist.
- Source: [COMPAct](https://arxiv.org/abs/2510.07197), hardware results and Table II. [Humanoid Lite](https://arxiv.org/html/2504.17249), section IV-B.
- Type: measured twist. COMPAct plots it against **commanded** torque. The Humanoid Lite text we read says only that motor torque was ramped, although that rig also has load cells. Confidence: medium.
- **Our estimate:** the first gear was only 60 to 80 % efficient. If that loss also applies while the output is clamped, its stiffness is overstated by 1 ÷ 0.8 to 1 ÷ 0.6, or 25 to 67 %.
- The clamp and frame also twist. None of the texts we read reports subtracting that. Put the second angle sensor on the gear's output, not on the clamp.
- Affects: `EVIDENCE-MECHANICS.md`, which uses the 243 figure.

**10. Play changes with angle, so one reading is not enough.**

- Value: 7.0 ± 1.3 arcminutes, or 2.0 ± 0.4 mrad, over six output positions, pushed from both sides. That is ±19 %. Source: [cycloidal drive, 2024](https://arxiv.org/abs/2410.16591), backlash section. Type: measured. Confidence: medium.
- Between units: six printed drives had a largest play of 22.9 mrad and a spread of 4.2 mrad (Humanoid Lite, section IV-E).
- **Cheapest method:** two angle sensors and a slow, small movement with no load. Play is the largest difference minus the smallest. It found 10 and 46 mrad (COMPAct). It also counts sensor error as play.
- With load, twist and play mix. In a 57-hour test the two ends differed by 56 mrad at first and 82 at the end, for two printed drives together (Urs and others, actuators, section 4.5).
- Affects: `topics/BENCHDAY.md` step 3.

### Heat

**11. The total path to air is measurable. The split between winding and housing is weak.**

- Values: U8 in its own housing: 0.5 K/W winding to housing, 4.2 K/W housing to air, time constants 12.9 s and 548.5 s. The same motor type in another housing: 1.1, 3.5, 65.0 s and 670.6 s.
- Conditions: 8 A direct current through two leads for 65 minutes.
- **Why we doubt the short time constant:** the fit used camera readings taken once a minute. A 12.9 s change is over between two readings. This objection is ours.
- Source: Lee and others, section II-C and Table I. Type: measured and fitted. Confidence: high for the total, low for the split.
- **The winding can be its own thermometer, with care.** One calibration gave 0.51 % per kelvin instead of the 0.43 % the authors quote for copper, partly because unheated coils were in the average (Urs and others, actuators, section 4.3.1). Katz tracked a glued-in thermocouple to about 5 K, trusting resistance only near 10 A or more and at low speed.
- Affects: `topics/FIRSTJOINT.md` step 15, `EVIDENCE-MOTORS.md`.

**12. How the motor is heated decides what the sensor sees.**

- The moteus author uses current that makes no torque, on the "D axis", and turns its angle slowly so that all coils warm alike. He needs a sensor in the winding, a full settling at two power levels, and the drive's own loss subtracted ([2025-06-26](https://blog-575.pages.dev/2025/06/26/measuring-thermal-parameters-empirically)). He gives no accuracy. Type: vendor's method. Confidence: medium.
- **A motor held still is not heated evenly.** By hand, at the worst angle the three phases carry I, I/2 and I/2. Their heats are 1, ¼ and ¼. The average is ½, so one phase makes twice the average. A sensor on another phase reads low.
- **A 5 A bench supply cannot do this test alone on our motor.** By hand, 5² × 2 × 24 mΩ = 1.2 W. With the project's estimate of about 3 K/W that is a rise of only 4 K. The drive must turn low supply current into high motor current.
- **A fixed 45 minutes may be too short.** With the 749 s listed for the mj5208, 45 minutes reaches 97 % of the final rise. With 4,500 s, the low end seen in a robot, it reaches only 45 %. Fit the time constant, or wait four of them.
- Affects: `MEASURE.md` test 9 and safety rule 8, `topics/FIRSTJOINT.md`.

### Brake time

**13. "Brake time" has three common meanings, and we found no published accuracy for a cheap test.**

| Who | Start | End |
|---|---|---|
| mayr, t11 | Coil switched off | 10 % of rated torque |
| mayr, t1 | Coil switched off | 90 % of rated torque |
| [Robot test patent](https://patents.google.com/patent/US10016895B2/en) | Switching signal, or coil supply cut | Speed down by about 1, 5 or 10 %, or motor torque up by about 1 % |

- mayr's size 80 values are 15 ms and 20 ms, with the supply cut on the direct-current side. They are averages for a cold brake with a nominal gap. The manual says that temperature and wear change them. Source: B.8981.EN pages 3, 18 and 20. Type: maker's specification. Confidence: high for the definitions, low for any one brake.
- **Speed drops later than torque rises.** By hand, our arm and rotor together are about 0.0038 kg·m² at the motor. This takes 17.3 N·m ÷ (9.81 × 0.4 m) = 4.4 kg, so 0.71 kg·m² at the joint, divided by 15², plus 0.00065. At 4 N·m the speed falls 1,050 rad/s each second. Losing 10 % of 45 rad/s then takes 4.3 ms more. Gear play separates the two masses and changes this.
- **Two repeats say little.** If single closings scatter by 1 ms, two readings give an average good to ±9 ms at 95 % confidence (12.7 ÷ √2). Ten give ±0.7 ms (2.26 ÷ √10).
- **Coil current shows metal moving, not torque.** A [brake monitoring patent](https://patents.google.com/patent/US11869713B2/en) finds the start of movement from a dip in coil current. It shows this only for switching on. It says that similar effects occur on closing, but gives no procedure for that.
- The manual asks that a holding test raise torque slowly, and only to the **lower** limit of the brake's torque. If the brake is dragged through, the linings need treatment afterwards (page 25).
- Affects: `topics/BENCHDAY.md` steps 4 and 6.

### Reset to motor off

**14. Drive makers state this time but their acceptance test does not measure it.**

- Value: one ABB drive lists 2 ms typical and 5 ms at most for its torque-off input ([manual, page 207](https://www.manualslib.com/manual/1261097/Abb-Acs580-01.html?page=207)). Its [acceptance test, page 203](https://www.manualslib.com/manual/1261097/Abb-Acs580-01.html?page=203), checks that the motor stops and will not restart. It times nothing. Type: maker's specification. Confidence: medium, read through a summariser.
- We found no published reset-pin measurement on a moteus. Our 15 µs is simulation.
- **Watch the gate or phase voltage, not only current.** By hand, after switch-off, 10 A in 2 × 9.9 µH against 24 V needs 19.8 µH × 10 A ÷ 24 V = 8 µs to die away. At 12 V it needs 17 µs. So current alone cannot confirm a 15 µs switch-off. It can easily confirm our 1 ms limit.
- A common small current-sensor board responds in about 4 µs with about 90 kHz ([product page](https://www.pololu.com/product/4045)). That suits the 1 ms limit.
- Affects: `MEASURE.md` test 3, `topics/RESETSTOP.md`.

### Instruments

**15. The usual cheap load-cell chip is accurate but slow.**

- The HX711 gives 10 or 80 readings a second. Its settling time is 400 ms or 50 ms. The data sheet defines that time after power-up, reset or a channel change ([copy](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/73/HX711.pdf), Table 2). It does not state the delay after a step in load. Type: maker's specification. Confidence: high.
- It suits weights and slow friction. It cannot time a 20 ms brake.

**16. An oversized torque sensor spoils small readings, and so does a poor recorder.**

- The moteus author's first sensor was too large, with errors worse than 0.2 N·m. He replaced it with one of about $100. The converter in his small processor board gave only about 8 useful bits ([2025-06-03](https://blog-575.pages.dev/2025/06/03/improved-dynamometer)). Type: vendor's report. Confidence: medium.
- By hand, 0.2 N·m is 24 % of the 0.83 N·m that our bare motor makes at 10 A.

## A cheap torque check that shares nothing with the drive

*An error estimate by hand, for the bare motor on a lever pressing a scale.*

At 10 A the motor should make 0.83 N·m. On a 0.2 m lever that is 4.15 N, or 423 g.

| Source of error | Size | Share |
|---|---:|---:|
| Scale, 1 g | 1 of 423 | 0.2 % |
| Lever length, 1 mm | 1 of 200 | 0.5 % |
| Magnets 20 K warmer, at 0.107 %/K | | 2.1 % |
| Cogging, ±17 mN·m if like the U8Lite | 17 of 830 | 2.1 % |

Cogging averages out over many angles and both directions. Temperature must be written down. After that, about 1 % is plausible for the **torque** half. The **ampere** half still comes from the drive, unless a separate sensor reads the phase current.

## Contradictions with our pages

| File and line | It says | The sources say |
|---|---|---|
| `topics/BENCHDAY.md:147` | Torque per ampere: middle error 0.6 %, stated range ±2.2 % | Two methods on real motors differed by 3 % and 12 %. Line 216 already calls the errors a best case. The **stated range** needs the same warning |
| `topics/BENCHDAY.md:51` | One power reading gives both resistance and torque per ampere | Then both share one current scale and one voltage error. That error is largest at low voltage and low resistance (finding 5). The flange catches a torque error, but nothing independent checks resistance |
| `topics/BENCHDAY.md:62` | 5 % allowed for the resistance method | The maker's own tool spreads by 18 %. Ours is another method, so this is a doubt, not a disproof |
| `topics/BENCHDAY.md:69` and `:148` | Inertia within ±10 % | 4 to 5 % is published with care, 67 % between two methods without it |
| `topics/BENCHDAY.md:33` | Brake delay from two closings | Two cannot show scatter. mayr's own times are for a cold brake only |
| `topics/BENCHDAY.md:72` | Passes up to 33 ms **until 2 N·m**, from maker's times of 24.3 to 31.9 ms **to 90 %** | Different end points. At mayr's rate of 80 % of 4 N·m in 5 ms, 2 to 3.6 N·m takes 2.5 ms more. So 33 ms means about 35.5 ms to 90 %, which is 3.6 ms looser than the source. Estimate |
| `topics/BENCHDAY.md:31` | Brake loaded up to about 4 N·m. The program asks for 4.3 (`studies/benchday/steps.py:77`) in a 0.28 s rise | mayr says to rise slowly and stop at the lower torque limit, which is 4 N·m cold and 3.6 warm. The program's comment says that warm magnets make 5 % less. A cold motor would exceed the limit |
| `MEASURE.md:151` | Torque: 5 sweeps of 7 levels, 35 points | The drive's author suggests at least 40 evenly spaced points. Five sweeps repeat the same seven levels, which leaves the curve thin |
| `MEASURE.md:152` | Heat: about 45 minutes | Enough for a bare motor at 749 s, not for one bolted into a joint (finding 12) |
| `MEASURE.md:72` | Never use raw or direct-current mode with a motor attached | The drive's author uses exactly such modes for heat and for torque at high current. **We would keep our rule.** Those published methods then need another way to apply current |
| `MEASURE.md:96` | One reading at 80 a second takes 12.5 ms | True for the interval. The chip's settling time is 50 ms after a restart. The advice to use 1,000 a second stands |

**Where our plan is better than the published work:** torque measured after the gear, two angle sensors, a weighed arm as the referee, and friction taken at steady speed both ways.

## What remains unknown

- Torque per ampere, inertia, friction and heat path of the M8325s with our gear, measured by any method on this page.
- How well a moteus x1 reads a 24 mΩ winding.
- Whether a brake's closing time can be read from its coil well enough to replace a torque reading.
- How much one mayr size 80 brake scatters, cold and warm.
- Any published reset-pin timing on a moteus.
- How much of the 12 % gap on the RI50 was wave shape and how much was current scale.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Would the kit survive errors of the published size?**
- Question: with a healthy joint, does the kit still pass if the drive's voltage is wrong near zero and torque and voltage constants differ by 3 to 12 %?
- Why: this is the cheapest way to learn whether a real first day ends in a false alarm.
- Method: add both errors to the hidden machines of the bench-day rehearsal. Keep the frozen rules.
- Expected by hand: a 12 % gap exceeds the 7 % limit for drive against flange if it is a current-scale error, so the kit says "overturned". A 3 % gap passes.
- Would change our minds: healthy machines stopped at a 3 % gap.
- Load: heavy, one job at a time. Priority: high, no hardware needed.

**B. Torque per ampere in three ways**
- Question: do voltage, lever and flange agree on our motor?
- Why: every torque figure of the project rests on it.
- Method: spin the unpowered motor with a drill and read peak voltage between leads. Then lever and scale at 5 to 20 A, both ways, eight angles. Then the flange in the joint.
- Expected by hand: 10.0 V peak at 1,000 rpm. 423 g on a 0.2 m lever at 10 A.
- Would change our minds: more than 5 % between voltage and lever after temperature is corrected.
- Load: hardware. Priority: high.

**C. Resistance without the drive**
- Question: is the kit's resistance right?
- Method: 5 A through two leads from the bench supply, drive disconnected, voltage read at the motor terminals, all three pairs, winding temperature noted.
- Expected by hand: 0.24 V at 25 °C, less than 0.25 V after 10 K of warming.
- Would change our minds: more than 10 % between this and the kit, after subtracting 3.1 mΩ for transistors and leads.
- Why: resistance sets the heat estimate. Load: hardware, light. Priority: high.

**D. Brake time, ten cold and ten warm**
- Question: what is the longest closing time, and does coil current predict it?
- Why: it decides how far an arm falls.
- Method: arm hanging, as in step 6. Record coil voltage, coil current and motor angle on one clock, at 10,000 readings a second or more. Report 10 % torque, 50 % torque and first loss of speed separately.
- Expected by hand: 24 to 32 ms to 90 % torque with the planned 68 V clamp (project simulation). Warm: direction unknown.
- Would change our minds: any closing over 36 ms, or scatter over 3 ms.
- Load: hardware. Priority: high.

**E. Stiffness with the clamp's own twist removed**
- Question: how much of the measured twist is the frame?
- Method: load the joint against a stop, with one angle sensor on the gear output and a dial gauge on the clamp. Use flange torque.
- Expected by hand: at 17.3 N·m and 1,614 N·m/rad the gear twists 10.7 mrad. A gauge 0.2 m out moves 0.2 mm for each 1 mrad of frame twist.
- Would change our minds: frame twist over 1 mrad.
- Why: a soft frame looks like a soft gear. Load: hardware. Priority: medium.

**F. Reset to off**
- Question: is 15 µs right, and is 1 ms safe?
- Method: MEASURE test 3 with its helper and rules. Record reset pin, one gate and phase current together.
- Expected by hand: gate low in 15 to 61 µs (project simulation), then 17 µs or less for 10 A to die away at 12 V.
- Would change our minds: any run over 100 µs.
- Why: the stop board relies on it. Load: hardware. Priority: medium.

**G. Heat path with an even and an uneven winding**
- Question: does a held joint overheat one phase while its sensor stays cool?
- Method: one sensor on each phase, motor held still at the worst angle, then the same loss at another angle. Fit the time constant instead of stopping at 45 minutes.
- Expected by hand: the hottest phase makes twice the average heat.
- Would change our minds: less than 1.2 times the average rise between phases.
- Why: it sets the safe holding current. Load: hardware, slow. Priority: medium.

## Sources opened

| Source | What we read |
|---|---|
| [Lee, Pan, Rouse 2019, U8 motor](https://par.nsf.gov/servlets/purl/10297861) | Methods, results, Table I and discussion, from the PDF text |
| [Urs and others 2022, motor choice](https://arxiv.org/abs/2202.12365) | Sections 1 to 6, from the PDF text |
| [Urs and others 2022, printed actuators](https://arxiv.org/abs/2202.12395) | Sections 2 to 5, from the PDF text |
| [Nesler and others 2021, AK80-9](https://arxiv.org/abs/2110.01562) | Bench and fitting passages, from the PDF text |
| [Sziki and others 2024, inertia and friction review](https://acta.uni-obuda.hu/Sziki_Szanto_Adamko_144.pdf) | Passages on accuracy and the conclusions |
| [Guedelha and others 2019, iCub](https://arxiv.org/abs/1906.05070) | Abstract, results, conclusions |
| [COMPAct 2025](https://arxiv.org/abs/2510.07197) | Efficiency, play and stiffness passages |
| [Humanoid Lite 2025](https://arxiv.org/html/2504.17249) | Section IV, through a page summariser |
| [Cycloidal drive 2024](https://arxiv.org/abs/2410.16591) | Play and back-driving passages |
| [Gealy and others 2019](https://arxiv.org/abs/1904.03815) | Static torque and heat passages |
| [Exoskeleton friction 2026](https://arxiv.org/html/2606.15997) | Summary only. Not used: its reference is calculated gravity, not a sensor |
| moteus author's blog: [sensor rig](https://blog-575.pages.dev/2025/06/03/improved-dynamometer), [calibration](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus), [Kv](https://blog-575.pages.dev/2025/04/17/representing-torque-constant-as-kv-in-moteus), [torque at high current](https://blog-575.pages.dev/2025/12/04/fitting-moteus-motor-saturation-models), [heat model](https://blog-575.pages.dev/2025/06/19/thermal-modeling-for-moteus-and-motors-a-beginning), [heat test](https://blog-575.pages.dev/2025/06/26/measuring-thermal-parameters-empirically), [design tool](https://blog-575.pages.dev/2025/07/03/moteus-performance-analysis-tool) | All seven, through a page summariser, on a mirror address |
| [Katz 2019, temperature without a sensor](https://build-its-inprogress.blogspot.com/2019/10/motor-temperature-estimation-without.html) | Whole post, through a page summariser |
| mayr B.8981.EN, `docs/datasheets/rev-e/mayr8981.pdf` | Pages 3, 15, 18 to 22 and 25 |
| Patents [US10016895](https://patents.google.com/patent/US10016895B2/en), [US11869713](https://patents.google.com/patent/US11869713B2/en) | Method passages, through a page summariser |
| [ABB ACS580 manual](https://www.manualslib.com/manual/1261097/Abb-Acs580-01.html?page=203) | Pages 203 and 207, through a page summariser |
| [HX711 data sheet](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/73/HX711.pdf), [current sensor board](https://www.pololu.com/product/4045), [ODrive motors](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) | Characteristics tables |
| moteus source at `dfd74db` | Kv calibration and torque constant |

**Opened, nothing useful for this question:** [core-temperature learning](https://arxiv.org/abs/2407.08055), [industrial joint with two encoders](https://arxiv.org/abs/2101.04992) (its gear definitions only), [low-cost belt rig for drone motors](https://espace2.etsmtl.ca/32363/1/433%20-%20Development%20of%20a%20low%20cost%20characte.pdf) (efficiency to ±1.6 %, by its own error sum), [actuator benchmark 2026](https://doi.org/10.3390/act15060301), [student rig guide](https://evt.mit.edu/textbooks/Dynos_for_Dummies.pdf), [TI torque-off article](https://ti.com/lit/SLYT780) (no timing), [permanent-magnet brake paper](https://ms.copernicus.org/articles/13/687/2022/) (torque, no timing), [U8Lite efficiency](https://www.mdpi.com/2076-0825/12/8/318).

**Could not open:** Katz's 2018 thesis on the Mini Cheetah actuator (server refused), Corke's 1996 paper on measuring motor constants inside a robot (abstract only: it says real values can differ considerably from the maker's), Gautier and Briot on calibrating with a known weight (refused), Kollmorgen's pages on torque constant (refused), Allegro's ACS724 data sheet (no connection), SEW brake and torque-off pages (no connection). The first three would help most.
