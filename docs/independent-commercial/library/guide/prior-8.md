# Prior art 8: can a drive notice its own wrong current readings?

**Partly known, and enough to shrink the experiment. But first fix the filter in our patch.** Adding the three phase currents is an old check, and VESC ships it. It finds a dead or drifting sensor. It can never find three sensors that are wrong by the same share. Our earlier study ran the check at 6 A and stopped 29 of 30 dead sensors. **The firmware patch we would load uses a different filter, and by hand it misses a dead sensor on a joint turning faster than about 3 rad/s.** That is a small fix, found by reading.

*2026-12-23, corrected the same day by a challenger. Reading and hand sums only. Nothing was run or measured. Project numbers are simulation or estimates.*

## The question

From [the queue](../QUEUE.md), job 8: **"Can moteus notice wrong current readings well enough?"**

- **It decides:** "the strongest remaining case for Revision E's monitor".
- **The queue's own guess:** 26 bad runs of 40 with moteus alone, 8 to 12 with the sum check, about 2 with second sensors too. Revision E is unknown.
- **Load:** heavy.

**Words.** *Sum check:* a motor with three wires must have currents that add up to zero, so a large sum means a bad reading. *Bad run:* not stopped, strayed unnoticed, or over 25 mm of extra hand travel. *Gain:* the factor from real current to reading. *Offset:* the reading at zero current. *Electrical speed:* joint speed × gear × pole pairs; it is how fast the wire currents swing.

## What is already known

| Fault in our model | Can the sum see it? | Known? |
|---|---|---|
| One sensor reads zero | Yes, when that phase carries enough current and the filter is fast enough | Known |
| One sensor drifts, 20 to 100 A/s | Yes, after limit ÷ drift rate | Known, one division |
| One sensor stuck | Only once the real current has moved away | Known in principle; size for us is an estimate |
| All sensors read 0.3 to 0.7 of the truth | **Never** | Follows from the arithmetic |

Fault sizes: `independent/commercial/joint/cases/faults.py:53-57`.

### Findings

**1. Our patch and our study use two different sum checks.** This is the most useful thing on the page.
- *The study* trips when the size of the sum, sign ignored, is over the limit for 10 control steps in a row (`studies/guard/drivecheck.c:13-15`; 10 steps in `studies/guardpack/prepare.py:23`). On x1 that is 0.67 ms.
- *The patch* smooths the sum **with its sign**, over 3 ms by default, and then compares it (`firmware/patches/ext_supervisor.patch`, `filter_s`, lines 46, 131 and 138).
- *Why it matters:* on a turning joint a dead sensor makes the sum swing between plus and minus. Smoothing averages that towards zero. See sum F.
- *Type:* code reading, plus our hand sum. *Confidence:* high for the difference, medium for its size.
- *So:* the study's scores do not carry over to the patch.
- *Affects:* the patch, `topics/PATCHREVIEW.md`, `topics/GUARDPACK.md`.

**2. VESC ships the check with a very coarse limit, and smooths it the safe way.**
- *Value:* 512 counts, a quarter of half scale. VESC ignores the sign first. Then it averages how often the limit is passed, and trips above 30%. The task runs about every 1 ms with a weight of 1/1000, so a constant fault takes about −ln(0.7) × 1000 = 357 ms.
- It skips the check above 80% duty on boards without sensors in the phase wires, and in one sampling mode.
- *Source:* [VESC firmware](https://github.com/vedderb/bldc), local copy: `motor/mc_interface.c:2740-2763`, `motor/mcpwm_foc.c:3050`, `hwconf/hw.h:440-444`. One board sets 130 A; its comment says "likely a sensor disconnected" (`hwconf/other/hw_axiom.h:143`). The [author's log](https://hackaday.io/project/164932/log/162360-current-sensor-failure-detection) says the filter is there against noise trips.
- *Type:* code reading; the 357 ms is our sum. *Confidence:* high for the code, medium for the time.
- *For us:* 512 counts on a moteus with 0.5 mΩ and gain 20 would be 512 × 0.0806 = 41 A. That finds a broken wire, not a drift. So VESC's use says nothing about false stops at 6 A.

**3. ODrive describes the same check, but its open code does not carry it out.**
- *Value:* `I_leak_max` is only declared, with 0.1 A. We found no line that uses it.
- *Source:* [ODrive firmware](https://github.com/odriverobotics/ODrive), local copy: `Firmware/odrive-interface.yaml:926`, `MotorControl/motor.hpp:48`. The newer closed firmware was not checked.
- *Type:* code reading. *Confidence:* high for this copy.

**4. Benches have found sensor faults in 2 to 51 ms, but with more sensors than we have.**
- *Value:* on a 2.6 kW generator, dead sensors were found after 2 to 12 ms by one method and 11 to 51 ms by another. Offset errors took 5 ms and a gain error 6 ms. One interaction between faults raised a wrong alarm. The first test ran at 200 rpm (p. 5).
- *Limit:* finding **and locating** gain or offset faults took two sensors per phase, six in all, plus sensors in the neutral wire.
- *Source:* [EPE 2013 conference paper](https://dipot.ulb.ac.be/dspace/bitstream/2013/149104/1/0342-epe2013-full-16325528.pdf), pp. 2 to 9.
- *Type:* measured, faults planted. *Confidence:* medium: one bench, no counted false-alarm rate.

**5. A bench with three sensors needed a limit near 6% of rated current, and struggled at rest.**
- *Value:* limit 0.85 A on a 14.7 A motor, because healthy error stayed below 0.8 A. Gain faults of +35% and −40% were found. With all three sensors faulty, the fault flag swung between wrong values when speed and load fell to zero.
- *Method:* each reading is compared with a motor model, not with a sum. So this is no evidence for a sum limit.
- *Source:* [Machines 2023, 11(9), 873](https://www.mdpi.com/2075-1702/11/9/873), sections 3.2, 4.1 to 4.4, Appendix B.
- *Type:* measured, faults planted in software. *Confidence:* medium: one bench, no detection time given, read through a page summary.

**6. Finer methods exist, but they need a turning motor.**
- *Value:* single-sensor gains of 0.5 and 1.5 were estimated within about 4% at 1000 rpm. Near-zero gain was only simulated.
- *Source:* [IEEE Access 2022, vol. 10, pp. 80113-80115](https://iris.unicas.it/retrieve/c657b0fd-a211-4002-a224-0d70903d5f28/Modeling_and_Detection_of_Phase_Current_Sensor_Gain_Faults_in_PMSM_Drives.pdf). A [2023 follow-up](https://iris.unicas.it/retrieve/a184a2e5-870c-4196-9145-e2f265515ba2/Current%20Signature%20Modeling%20of%20Surface-Mounted%20PMSM%20Drives%20With%20Current%20Sensors%20Faults.pdf) models errors on all three sensors. The tests we found in it use different offsets, or one wrong gain, at 200 and 1000 rpm. None has three equal gains.
- *Confidence:* high for the numbers, low for use on a joint that mostly holds still.

**7. A driver chip reset does not cause our "all read too little" fault.** The first version of this page suggested it might.
- *Value:* the DRV8353 holds one gain setting for all three amplifiers. Its reset value is 20, the same as moteus uses. So a reset leaves the readings right.
- One flipped bit gives a gain of 5 or 40, so readings of 0.25 or 2 times the truth. Both lie outside our modelled 0.3 to 0.7. A gain of 10 needs two flipped bits.
- moteus writes the settings, reads them back at each enable, and then polls only the two fault registers. The maker left a note to re-check them later.
- *Source:* [DRV8353 data sheet](https://www.ti.com/lit/ds/symlink/drv8353.pdf), Table 18, bits 7-6; moteus `fw/drv8323.cc:195-198`, `:236-237`, `:426-441`; gain `fw/drv8323.h:328`.
- *Type:* maker's specification and code reading. *Confidence:* high.

**8. A drifting shared voltage reference is not a likely cause either.**
- *Value:* readings shrink as 1 ÷ reference. To read 0.7 of the truth, a 3.3 V reference would have to rise to 3.3 ÷ 0.7 = 4.7 V. For 0.3 it would be 11 V.
- *Type:* estimate, if only the converter's reference moves. *Confidence:* medium.
- **What is left is mostly a set-up mistake:** `current_sense_ohm` is a setting (`fw/bldc_servo_structs.h:513`), and twice the true value halves every reading (`fw/bldc_servo.cc:326-328`). That is present from the first start, so a start test can catch it.

**9. Comparing motor torque with gear twist is a known independent check.**
- *Value:* a vehicle study compares ordered torque with limits worked out from shaft twist. A mismatch over 50 ms is enough to switch off. It finds faults of about 200 N·m, 10 to 12.5% of the largest wheel torque.
- *Source:* [World Electric Vehicle Journal 2023, 14(6), 151](https://www.mdpi.com/2032-6653/14/6/151), sections 3, 4 and 6.
- *Type:* bench with real motors and shaft and a simulated vehicle, read through a page summary. *Confidence:* medium.
- *For us:* the same idea as the force-sensor warning in [WATCHMORE](../../topics/WATCHMORE.md). It can see three equal errors.

**Not found:** a counted false-alarm rate for a plain sum check, a published rate of real sensor failures, or a test of equal gain errors on all three sensors. Searched: about ten web searches on phase current sensor faults, sum of currents, common cause and safety standards. Paywalled papers and the text of IEC 61800-5-2 were not read.

## Our own project has already run most of this

[GUARDPACK](../../topics/GUARDPACK.md#what-the-checks-catch) put a 6 A sum check, with our other checks, on a simulated moteus and heavy joint. The queue does not mention it.

| One sensor | Stopped, of 30 | Missed while holding | Usual / worst time | Hand off its path, worst, stopped / missed |
|---|---:|---:|---:|---:|
| Reads zero | 29 | 1 of 6 | 3.4 / 45 ms | 9 / 3 mm |
| Stuck | 26 | 4 of 6 | 4.0 / 364 ms | 10 / 4 mm |
| Reads half | 23 | 4 of 6 (and 3 of 6 moving) | 3.6 / 73 ms | 9 / 4 mm |
| 3 A off | 0 | all | none | missed: 6 mm |
| 12 A off | 30 | none | 2.8 / 3.4 ms | 10 mm |

- **30 runs are only six machines,** so the shares are rough.
- **Missed cases moved the hand at most 3 to 6 mm.** The 25 mm mark for a bad run uses a different distance, so compare with care.
- **What it did not test:** the patch's own filter, drift, all three sensors low together, and the full virtual joint with its real brake.

**"Bad run" mostly means "nobody noticed", not "the hand went far".** In the virtual joint, 28 runs with a wrong current sensor had the hand 0.8 mm past the plan in the middle case and 24 mm at worst ([WATCHMORE](../../topics/WATCHMORE.md)). The angle loop still steers the arm. Those 28 were picked because a force sensor noticed them, so they are not a fair sample. Even so, 26 of 40 overstates the harm.

**Three equal errors were also tried with another check.** The [current check](../../topics/CURRENTCHECK.md), which looks for too much current, did not see readings at half on their own. With a wild output at the same moment it stopped them, late. At a tenth it never did.

*Type:* our simulation and emulator. *Confidence:* medium.

## Hand sums for our joint

**Inputs.** Motor 0.083 N·m/A, 24 mΩ, 9.9 µH, 20 pole pairs ([maker](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), copied in `joint/outside/data.py`). Gear 15:1. Holding current 17.3 ÷ (15 × 0.083) = **13.9 A**, without friction.

### A. How low can the limit go?

| Healthy error | Sum | Basis |
|---|---:|---|
| Gain ±3% on each phase, worst signs | 0.03 × (1 + ½ + ½) × I = 0.06 × I, so 3.6 A at 60 A | Data sheet limits, 19.4 to 20.6 |
| Sense resistors ±1% each, worst signs | 0.02 × I, so 1.2 A at 60 A | **Assumed tolerance, unverified** |
| Offset drift, 10 µV/°C over 50 °C, all the same way | 3 × 0.5 mV ÷ 0.5 mΩ = 3.0 A | Typical value; the sheet gives no maximum |
| **Together at 60 A** | **7.8 A** | |
| Together at 14 A | 4.1 A | |

- **6 A needs the sensors zeroed again when warm.** After that, 15 °C of drift is 0.9 A, and the total at 60 A is 5.7 A. That fits only just. moteus zeroes only when it starts from "stopped" ([FALSESTOP](../../topics/FALSESTOP.md)).
- **Do not write the limit as a share of peak current.** FALSESTOP already found this. The elbow drive peaks at 20 A, so 10% would be 2 A, while healthy errors there can reach 4.6 A.
- **A sloping limit fits the physics better:** a fixed part for offset plus a share for gain. With warm zeroing, 3 A plus 8% of the current gives 4.1 A while holding and 7.8 A at 60 A. This is a proposal, not tested.
- **Noise is no problem at low speed.** The maker measured about 0.62 A RMS in the sum (moteus `fw/test/simulation_fixture.h:195-200`).
- **Noise grows sharply near full output.** The maker's own model adds rare large jumps there (`fw/test/simulation_test.cc:1349-1352`). With its values on x1's 15 kHz, jumps past 6 A become possible above about 93% duty. So the check needs several steps in a row, or a pause near full output.

### B. One dead sensor while holding still

moteus works out its two control currents from all three readings (`fw/foc.h:78-87`). With phase A dead, the part along phase A reads one third of the truth. The loop then pushes the real current up to three times.

- Let c be the share of the holding current that falls along phase A, from 0 to 1.
- If the arm still holds the same torque, the sum settles at 13.9 × 3c ÷ (1 + 2c²).
- It stays under 6 A when c is below 0.150, which is 8.7 electrical degrees either side of zero. That is **about 10% of resting positions**. At 8 A it is about 13%.
- The torque error there is at most 2c² = 4.5%. The hidden band is 17.3 ÷ (20 × 15) = **0.06° at the joint**, so a small, slow movement exposes the fault.
- **Limit of this:** a joint carrying little load may never reach 6 A. There the check stays blind.

### C. One drifting sensor

- Time to 6 A: 6 ÷ 100 = 0.06 s to 6 ÷ 20 = 0.3 s.
- Torque error at that moment: ⅔ × 6 A × 0.083 × 15 = **5.0 N·m**, 29% of the load. The position loop can fight that.

### D. All three read too little

- The sum is zero at any limit.
- **At first** the real current jumps to 1.4 to 3.3 times the ordered one. Then the position loop orders less, and the arm holds with the right real current again.
- The lasting danger is the lost limit. A 60 A limit really allows 60 ÷ 0.7 = 86 A up to 60 ÷ 0.3 = 200 A. The maker allows the motor 80 A for 3 s.
- The winding voltage does not help at rest. At half gain the mismatch is 13.9 A × 24 mΩ = 0.33 V at first, and half that once the arm has settled.
- **The order itself gives a hint.** Holding the same load, the reported torque falls to 0.3 to 0.7 of what the load needs. A robot that knows its load can compare the two. Friction and an unknown load in the hand limit this. Untested.
- **A start test can find it.** With the brake closed, apply a small known voltage and compare the resistance with the stored value. It appears 1.4 to 3.3 times too high. Hot copper (+33%) and a 17% calibration error together give 1.56 times, so the test finds gains below about 0.64. With a winding thermometer the limit is about 1.2, and it finds gains below about 0.83. The stored value must come from another meter: moteus's own calibration would carry the same error.

### E. The score to expect

| Fault | Bad runs with moteus alone | With the study's check at 6 A, by hand |
|---|---:|---:|
| Dead | 8 | 0 to 1 |
| Drifts | 6 | 0 to 1 |
| Stuck | 4 | 1 to 3 |
| All read too little | 8 | 8 |
| **Total of 40** | **26** | **9 to 13** |

The first column is from the [first verdict](../debates/drive-bought-or-reve-VERDICT.md). The second is judgement from sums B to D. **It does not hold for the patch as written,** which would miss more dead and stuck sensors on moving joints.

### F. What the patch's 3 ms filter does to a dead sensor

- At 5 rad/s at the joint, the electrical speed is 5 × 15 × 20 = 1500 rad/s.
- A 3 ms filter passes 1 ÷ √(1 + (1500 × 0.003)²) = **0.22** of a swing that fast.
- With the holding torque, the sum swings by about 18 to 21 A. The low figure assumes the position loop keeps the torque steady; the high one that it only keeps the average. After the filter 3.8 to 4.5 A are left. **That is under 6 A, so no alarm.**
- The alarm fails above an electrical speed of about 920 to 1110 rad/s, which is **3.1 to 3.7 rad/s at the joint**.
- The study's version needs 10 steps in a row, 0.67 ms. With the same currents it works up to roughly 12 rad/s.
- *Limits:* smooth waves and a perfect current loop assumed. Start-up effects just after the fault may still trip it.
- **Fix:** ignore the sign before any smoothing, or count steps in a row as the study did.

## What an experiment would still add

1. **The repaired patch in the full virtual joint,** with its real brake time and with drift.
2. **What a hidden fault does later.** A stuck sensor at rest may only matter at the next move.
3. **Whether the patch fits the control step.** Only the emulator can answer that.

It would **not** tell us how often real sensors fail in each way. The 40 runs give every fault type equal weight. Findings 7 and 8 suggest that three equal errors are rare once set-up is right, so the score probably overstates Revision E's advantage.

## Recommendation: shrink

**Drop** the four-way heavy comparison for now. **Do these instead, in order:**

1. **Repair the filter** (sum F), and plant a dead sensor at 5 rad/s in the emulator as the test. It should fail before the repair and pass after it.
2. **Add the start test** for resistance against a value from another meter. It covers the most likely cause of three equal errors.
3. **A small confirming run in the virtual joint** (card below).
4. **Cheap extra:** read the gain setting again about ten times a second. It covers flipped bits only. Its timing cost is unverified.
5. **On paper:** list what could hit all three readings in Revision E as well.

**Bring the full job back only if** step 3 leaves over 4 bad runs of 16, or if a real cause of equal errors is found that neither the start test nor the register check can see.

### Experiment card

- **Question:** in the full virtual joint, how far does the hand go when one current sensor dies, sticks or drifts and the repaired sum check watches?
- **Why it matters:** the earlier study tested a different check from the one we would load.
- **Method:** repaired patch, 6 A, sensors zeroed warm. Stuck and drifting, 8 fresh machines each: strike at rest, then order a move 1 s later. Dead, 8 machines, struck while moving at 5 rad/s. Plus 8 healthy ones. Record the sum, the time of the alarm and the extra hand travel. Count "unnoticed" and "hand too far" separately.
- **Expected by hand:** 1 to 4 bad of the 16 stuck and drifting runs, nearly all stuck. 0 to 1 of 8 dead. No healthy stop.
- **Would change our minds:** over 4 bad of the 16, over 1 of the 8 dead, or any healthy machine stopped.
- **Load:** light to medium, 32 runs instead of several hundred. **Priority:** high for the repair, medium for the runs.

## The decision it can change

- **Whether Revision E's monitor still has a strong case.** Weaker. A repaired firmware check should cover dead and drifting sensors. Three equal errors look like a set-up mistake, which a start test can catch. Revision E keeps one real gain: its sensor chip drifts far less, so its limit can be 3 A ([FALSESTOP](../../topics/FALSESTOP.md)).
- **Whether to buy second current sensors for moteus.** Wait for the repair and the start test.
- **It does not change** the advice to buy moteus for the first joint.

## Rule for the guide

**"Measure all three phase currents and stop if the size of their sum stays above the worst healthy error, about 6 A on a 60 A moteus x1, for about 10 control steps; test the shared gain separately at every start."**

- **Work out the limit in amps:** 3 × offset drift + 2 × (gain error + resistor error) × current. Never use a bare share of peak current.
- **Why it works:** three wires leave the current nowhere else to go.
- **When it fails:** equal errors on all three, a stuck sensor at rest, a joint that carries little current, or a filter that keeps the sign on a turning motor. It also fails on boards with only two sensors, where the third value is calculated.
- **Strength:** strong for the principle (physics, and shipped in VESC). Medium for 6 A, which rests on data sheet values and our simulation, not on a measured drive.
- **Check in under an hour:** on recorded data from a healthy drive, plot the sum against the current. Its slope shows gain mismatch, and its value at zero current shows offset.

## Changed after challenge

- **New, and most important:** our patch and our study use different sum checks. By hand the patch misses a dead sensor above about 3 rad/s (finding 1, sum F).
- **Withdrawn:** the idea that a chip reset causes three equal errors. The reset gain equals the gain moteus uses. A single flipped bit cannot give a gain of 10 either. The register check drops from first place to a cheap extra.
- **Rule corrected:** "10% of the current limit" would stop healthy small joints. Our own FALSESTOP page already said to use amps. The bench at 6% used another method and no longer counts as support.
- **Limit sum corrected:** 6.6 A became 7.8 A with resistor tolerance, which is an assumption. The sloping proposal moved with it. Noise near full output was missing.
- **Sum D corrected:** three low readings do not keep the real current high while holding. The lost current limit is the lasting danger. The start test needs a reference from another meter.
- **"Nobody has measured a detection time" was too strong.** A 2013 bench gives 2 to 51 ms, with extra sensors (finding 4).
- **Vehicle study:** it ran on a bench with real motors and a simulated vehicle.
- **Harm put in proportion:** most "bad runs" are unnoticed faults, not large movements.
- **Checked and kept:** VESC and ODrive code, the 357 ms, 41 A, 10% of resting positions, 5.0 N·m, 0.64 and 0.83, the GUARDPACK table, and the advice to shrink.
