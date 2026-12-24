# Prior art 14: is the M8325s good enough?

**Still open, and only a bench test can close it.** Resistance and drag have one published reading each, and both may read high. Heating has none. Keep the test but shorten it: resistance and drag first, then one full heat run, then the fan run straight after it without cooling down.

**Three things to use now:**

- **Put 0.10 N·m of drag in our sums.** One M8325s was measured at 0.102 N·m.
- **Do not say 15:1 fails a bad day, or passes it.** With that drag our sum lands between 3% short and 2% spare. The sign depends on whether the gear's friction figure already contains motor drag.
- **Do not judge the winding by a drive's own reading.** Use a supply and a voltmeter at the motor's leads.

*2026-12-23, corrected after a challenge the same day. Reading and hand sums only. We measured nothing. The project's loads and limits are estimates.*

## The question

From the [queue](../QUEUE.md), number 14, a hardware test:

> **Is the M8325s good enough?** Method: unpowered, four-wire resistance and drag. Then clamped at 20 A for 90 minutes. By hand: 48 mΩ between leads, 0.06 to 0.17 N·m of drag, 43 °C rise. Changes our mind: over 62 mΩ, redo job 3. Over 4.2 K/W of heating, reject the motor. First: second safety review of the powered part.

## Words

- **K/W:** degrees of rise for each watt of heat. Lower is better.
- **Four-wire reading:** two wires carry current and two others read the voltage, so cable loss does not count.
- **Drag:** the twist needed to keep the bare, unpowered motor turning.
- **Cogging:** the magnets' pull towards certain angles. It averages to zero over a turn. Drag does not.
- **Outrunner:** a motor whose outside turns.
- **Bad day:** our harsh case. Motor 10% weak, 30% more resistance, twice the gear friction.
- **Easing:** a tiny slow motion that lets gear friction help carry the load.
- **Time constant:** the time to finish 63% of a temperature change.

## What is known

| Part | Status | Best answer now | Range |
|---|---|---|---|
| Resistance between two leads | Partly | 48 mΩ from the maker | 48 to 64 mΩ |
| Drag | Partly | 0.10 N·m, one motor | 0.06 to 0.17 N·m |
| Heating, hottest winding held still | **Not known** | 2.55 K/W, our estimate | 1.3 to 5.7 K/W |
| Rise at 20 A in 25 °C air | **Not known** | 43 °C, our estimate | 20 °C to a safety stop |

### Resistance

**1. The maker says 24 mΩ per phase, so 48 mΩ between leads.**
- *Conditions:* one phase to the star point. The page calls its figures approximate and gives no tolerance or temperature.
- *Source:* [ODrive Motors](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV table.
- *Type:* maker's specification. *Confidence:* high that the maker says it, medium for any one motor.
- *Older conflict:* a 2023 paper prints 44 mΩ as "phase resistance" and cites the maker's shop page (finding 4's source, Table 4.1, printed page 30). It may mean between leads. That is our guess.
- *Affects:* `independent/commercial/joint/outside/data.py`.

**2. One user's drive stored 32.0 mΩ per phase, so 64 mΩ between leads.**
- *Conditions:* ODrive S1, 10 A calibration current. Motor temperature is not given.
- *Source:* [forum thread, pasted configuration](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819).
- *Type:* user report. *Confidence:* low that the winding alone is 32 mΩ.
- *Why low:* the maker warns that a low calibration current makes the reading inaccurate, above all on low-resistance motors ([motor parameters](https://docs.odriverobotics.com/v/latest/articles/motor-parameters.html)).
- *Affects:* `topics/LEGRATIO.md`, `topics/PACKAGE.md`.

**3. A drive's own reading cannot settle this.**
- *Value A:* the moteus maker compared his improved tool with a lab supply and a voltage reading. The average error was 2%, the spread 18% and the worst 53%, on five other motors. That table leaves out his worst pair, a small drive with a 15 mΩ motor, at about 55%.
- *Value B:* the same maker lists one motor, the MAD 8318, at 15 mΩ in that article and at 20.8 mΩ in his calculator. That is 1.39 times. Our 32 against 24 is 1.33 times. The calculator does not say how its value was found.
- *Sources:* [moteus author, April 2025](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus); `independent/commercial/vendor/moteus/docs/mpat.html`, class `MAD8318`.
- *Type:* A measured by a maker, B code reading. *Confidence:* medium. It covers moteus, not the S1. We read the article through a page summariser.
- *Affects:* the [winding procedure](../procedures/winding-and-kt.md), which already uses the supply and voltmeter.

**Connectors can spoil even a careful reading.** One ODrive user's three lead pairs read 54, 61 and 85 mΩ with a constant-current supply and a meter. The reply suspected the bullet connectors ([thread](https://discourse.odriverobotics.com/t/unbalanced-phases-error-with-odrive-s1-and-d6374-motor/13262), another motor). So put the voltage wires on the motor side of any connector, and compare all three pairs.

**Normal spread between motors is unverified.** We found no published tolerance for this motor. A ±10% figure seen in a search extract could not be opened, so we do not use it.

### Drag

**4. One M8325s was measured at 0.102 N·m. Read it as "0.10 or a little less".**
- *Conditions:* −10 to 10 rad/s with an ODrive Pro. Torque was worked out from current, not sensed. A speed term of 0.000475 is printed in N·m; we read it as per rad/s.
- *Source:* [Budapest University of Technology and Economics, 2023](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf), section 4.4.2 and Table 4.3, printed pages 34 and 35.
- *Type:* measured, indirectly. *Confidence:* medium to low, one motor.
- *Two reasons it may be high:* the paper does not state that the belt was off. The method raises the current until the motor moves, so cogging can be counted as drag.
- *Affects:* `independent/commercial/studies/gearing/catalog.py`, which scales to 0.165 N·m.

**5. Weight alone predicts drag badly.**

| Motor | Mass | Drag near zero speed | Scaled by mass to 840 g |
|---|---:|---:|---:|
| MAD 8318 | 646 g | 0.127 N·m | 0.165 N·m |
| be8108 | 230 g | 0.030 N·m | 0.110 N·m |
| mj5208 | 192 g | 0.0129 N·m | 0.056 N·m |
| T-Motor U8 | 240 g | 0.0091 N·m | 0.032 N·m |

- *Sources:* first three, `mpat.html` as above, the `d0` values, marked as measured in July 2025. U8: [Lee, Pan and Rouse](https://par.nsf.gov/servlets/purl/10297861), section IV-B, "Viscous Loss".
- *Type:* measured, then our scaling. *Confidence:* high for the values, low for the scaling: it spans five times.
- *Meaning:* one direct reading beats all four scaled guesses.

### Heating

**6. The maker gives currents, but no K/W and no figure for holding still.**
- *Value:* 40 A in free air, 60 A in forced air, 80 A for 3 s. Air temperature, winding temperature and speed are not stated.
- *Conflict:* the maker's derating table gives a factor of 0.3 for no airflow. If it applies to the 60 A figure, that is 18 A. The table does not say what the factor multiplies, and it has no row for zero speed.
- *Sources:* the page in finding 1; [ODrive motor guide](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y), "Torque derating" tab.
- *Type:* maker's specification, then our sum. *Confidence:* high that both are published, low that either fits a held joint.
- *Affects:* `topics/LEGRATIO.md`, `topics/PACKAGE.md`.

**7. A metal mount can halve the heating, or change it by a tenth. For an outrunner, the smaller figure has the better evidence.**

| Motor | Change | Effect | Type |
|---|---|---|---|
| maxon motors with metal flanges | Plastic test plate to a good metal holder | Housing-to-air part falls by up to 50% | Maker's statement |
| maxon 85 mm frameless | Flange only, to aluminium housing on a 210 mm plate | 2.4 to 1.1 K/W, housing to air | Maker's specification |
| T-Motor U8, outrunner | Bare, to a thin aluminium housing | 4.7 to 4.6 K/W in total, 2% | Measured |
| T-Motor U8-16, outrunner in a knee | Electronics plate added as a heat sink | Winding 92 to 83 °C in 25 °C air: rise 67 to 58, 13% less | Measured |

- *Sources:* [maxon key information](https://people.ece.ubc.ca/leos/pdf/datasheets/Maxon/MaxonSpecs.pdf), "Thermal behavior", printed page 40; [EC frameless DT 85 M, 2026](https://www.maxongroup.com/medias/sys_master/root/9569224228894/Catalog-Page-EC-Frameless-DT-85-M-2026-EN.pdf), line 17 and its comments; the U8 paper in finding 5, Table I; [Azocar and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510/), thermal test.
- *Confidence:* high for those motors, medium to low for ours. Neither U8 test is a clean "plastic against metal" comparison.
- *Affects:* the [heat procedure](../procedures/motor-heat.md). A bare motor on spacers is the harsh case, but do not count on a bracket to rescue it.

**8. Other outrunners give the shape of the curve, not our number.**
- *Value:* still-air totals of 1.5 K/W (646 g), 2.7 (230 g), 4.6 (192 g) and 4.7 (U8, 240 g). Motor time constants are 9 to 19 minutes.
- *Sources:* as in finding 5; for the U8, Table I.
- *Type:* measured. *Confidence:* medium. These are averages, not the hottest winding.
- *Our scaling:* the [heat report](../heat/REPORT.md) turns such tests into 1.3 to 2.7 K/W for our motor, or 5.7 from one maxon rating.

**9. Do not trust the built-in sensor to follow a stalled winding.** REV Robotics says its NEO motor sensor lags the coils because of where it sits. *Source:* [locked-rotor tests](https://docs.revrobotics.com/brushless/neo/locked-rotor-testing). *Type:* maker's statement, on another motor. *Confidence:* medium for ours. *Affects:* the [heat procedure](../procedures/motor-heat.md), which already adds its own sensors.

**How we searched.** Four searches for the motor's name with test, thesis, stall, temperature, friction and configuration words, plus one for outrunner mounting tests. An earlier page, [M8325s](../heat/m8325s.md), opened 20 forum topics. None gave a heat test of this motor. A paper that names it only in its body could be missed. The maker's shop page refused us.

## Hand sums for our sizes

**Resistance.** 5 A through two leads gives 5 × 0.048 = 240 mV. At 62 mΩ it gives 310 mV, and at 64 mΩ 320 mV. A 1% meter separates these. A motor 10 °C warmer reads 3.9% higher, so write down its temperature.

**A 64 mΩ winding would not reject the motor.** Allowed current falls to 24 × √(24 ÷ 32) = 20.8 A. Expected need is 17.3 A.

**Drag, as a pull on a cord round the 92 mm shell** (radius 0.046 m):

| Drag | Pull | On a scale |
|---:|---:|---:|
| 0.052 N·m, fits a bad day if gear friction is counted in full | 1.13 N | 115 g |
| 0.102 N·m, the published motor | 2.22 N | 226 g |
| 0.133 N·m, fits if the gear's fixed friction was really the motor's | 2.89 N | 295 g |
| 0.165 N·m, our model | 3.59 N | 366 g |

**A hand pull on a scale reads too high.** The cord goes tight before each cogging step and slack after it, so the scale shows the peaks. Hang small weights instead. The smallest one that keeps the shell turning steadily after a nudge is close to the true drag.

**Bad-day hold at 15:1.** Heat allows 1.559 N·m at the motor ([review](../code-studies/legratio-REVIEW.md)).

| How gear friction is counted | Motor needs | With 0.102 N·m of drag | Result |
|---|---:|---:|---|
| In full | 1.507 N·m | 1.609 | 1.559 ÷ 1.609 = 0.97, **3% short** |
| Fixed part dropped, as already motor drag | 17.28 × 1.2377 ÷ 15 = 1.426 | 1.528 | 1.559 ÷ 1.528 = 1.02, **2% spare** |

- The gear's 0.37 N·m was measured on a whole actuator, motor included. So the truth is probably between the two rows.
- On expected values: 16.1 A + 0.102 ÷ 0.083 = 17.3 A, against about 24 A allowed. It passes.
- *Limit:* both rows charge the motor for all friction. With easing or a closed brake they do not apply.

**Rise at 20 A.** Cold heat is 1.5 × 0.024 Ω × (20 A)² = 14.4 W. Hot copper makes more, so rise = 14.4 × K/W ÷ (1 − 0.00385 × 14.4 × K/W).

| Hottest winding | Rise at 20 A | Rise at 15 A |
|---:|---:|---:|
| 1.3 K/W | 20 °C | 11 °C |
| 2.55 K/W | 43 °C | 22 °C |
| 4.2 K/W, the reject line | **79 °C** | 39 °C |

**A motor at the reject line cannot finish the 20 A run, and which stop acts first matters.**
- The coil thermostat acts at 95 °C. In 25 °C air that means at least 70 ÷ (14.4 × 1.27) = 3.8 K/W in the hottest winding.
- The procedure also stops when the shell reaches 60 °C. That is only 35 ÷ about 16.5 W = 2.1 K/W from case to air.
- In published outrunners most of the resistance is from case to air. So the shell stop will probably come first.
- **A shell stop is not a reject.** With 0.3 K/W inside, the hottest winding could be only 2.1 + 2 × 0.3 = 2.7 K/W. Repeat at 15 A, as the procedure says.

**Is 4.2 K/W the right reject line?** Yes, but for a new reason. The heat procedure calls 4.2 to 5.0 "holds on expected values only" and rejects above 5.0. That 5.0 leaves out motor drag. With drag, 17.3 A makes 1.5 × 0.024 × 17.3² = 10.8 W, and the limit is 60 ÷ (10.8 × 1.29) = 4.3 K/W. The procedure's table should be corrected.

**How long is long enough?** The test standard's note asks for a slope under 2 K per hour in **two successive intervals** ([IEC 60034-1, amendment 2, 1999](https://cdn.standards.iteh.ai/samples/271/75330e95d56c45a18839f63e8ab16320/IEC-60034-1-1996-AMD2-1999.pdf), note to 2.25; an old edition).
- With a 43 °C rise, the slope drops under 2 K per hour after about 79 minutes at a 19-minute time constant. At 10 minutes it takes 49, at 23 minutes 93.
- Our motor is heavier than the one with 19 minutes. So **90 minutes is a guess, not an end.** Stop on the slope.

**Can three readings replace the wait? Only roughly.** With equal steps, steps d1 then d2: final = last reading + d2² ÷ (d1 − d2).
- *Check at 15, 30 and 45 minutes:* rises of 23.8, 34.4 and 39.2 °C give 39.2 + 4.8² ÷ (10.6 − 4.8) = 43.2 °C. The true value in this example is 43.
- *But it magnifies errors.* The three readings count 0.7, −3.0 and 3.3 times. A random 0.5 °C on each becomes about 2.3 °C. With 0.2 °C it is 0.9 °C.
- So a pass within 2 °C can be luck. Fit the whole log, less the air temperature, instead of three points.

**Cooling down costs as much as heating.** From 43 to 0.5 °C above the air takes 4.45 time constants, about 85 minutes.
- Five full runs with four coolings: 450 + 340 = 790 minutes.
- Later runs cut to 45 minutes: about 270 + 330 = 600 minutes. The saving is a quarter, not 40%.
- **Better: switch the fan on at the end of the still-air run.** The final temperature does not depend on where a run starts. That saves one cooling, and the same log gives both K/W values. It works only if feed and current stay the same, so the cold resistance reading still holds.

## What the experiment would still add

- **K/W of this motor.** This is the real gap. We found nobody who has published it.
- **A resistance without cable, connector or transistors in it.**
- **Drag of our own motor, bare.**
- **Not covered:** torque lost at high current, life, magnets, and cooling inside the real joint. One motor is one motor.

## Recommendation: shrink

1. **Do now, without parts:** run job 3 with 0.10 N·m of drag as the middle value and 0.05 to 0.17 as the range. Run it with and without the gear's fixed friction.
2. **Gate A, unpowered or at 5 A, about an hour.** Four-wire resistance on all three pairs, then drag by hanging weights, both ways round. Nothing else connected.
3. **If resistance is over 62 mΩ** after the set-up is checked, rerun job 3 before the heat test. It is not a reject.
4. **Gate B, one full heat run at 20 A,** ended by the slope and not by the clock. Then switch the fan on and wait again.
5. **Shorten later runs only if a fit to the first 45 minutes of that log** lands within 1 °C of its true end.
6. **Repeat one run on the real metal bracket** before rejecting the motor.

The heat procedure would need steps 4 and 5 added and reviewed first. Gate B still waits for its second safety review. Nobody is within reach of a powered motor. Buying needs the owner's yes.

### Experiment card

- **Question:** what are this motor's resistance, drag and K/W?
- **Why it matters:** it decides whether a second motor is ordered.
- **Method:** gates A and B above, following the [winding](../procedures/winding-and-kt.md) and [heat](../procedures/motor-heat.md) procedures. Neither is approved for use yet.
- **Expected by hand:** about 48 mΩ; about 0.10 N·m, or 226 g on the cord; a 43 °C rise at 20 A.
- **Would change our minds:** over 62 mΩ; drag below 0.05 or above 0.13 N·m; over 4.2 K/W on the real bracket.
- **Load:** hardware. **Priority:** high for gate A, medium for gate B.

## The decision it can change

| Result | Decision |
|---|---|
| Resistance over 62 mΩ | Gear ratio and motor are studied again before any set is bought |
| Drag under 0.05 N·m | 15:1 keeps its thin bad-day pass, however friction is counted |
| Drag 0.05 to 0.13 N·m, as published | Cannot tell. Measure the gear and motor together, or design in easing or the brake |
| Drag over 0.13 N·m | 15:1 fails a bad day either way. Easing, or holding on the brake, is needed |
| Under 2.4 K/W | The bad day holds on motor heat, once drag is dealt with |
| 2.4 to 4.2 K/W | Keep the motor. Add easing, airflow or a metal mount, airflow first |
| Over 4.2 K/W, also on the bracket | Reject the motor for legs |

It does not decide between a bought drive and Revision E. Both would use this motor.

## Rule for the guide

**Measure a motor's K/W on its real mount; scaling from weight can be 1.6 times out.**
- *Why it works:* most of the resistance is from case to air, and shape, openings and mount set that. In the U8 it is 4.2 of 4.7 K/W.
- *When it fails:* for bursts of a few seconds, where the winding's own mass decides.
- *Strength:* strong that weight fails: two measured sets, where motors of 230 and 240 g differ by 1.7 times. Medium that the mount matters much: a maker says up to 50%, but two outrunner tests show 2% and 13%.
- *Source:* findings 7 and 8.
- *Check in an hour:* not fully. A 45-minute run with a fitted curve gives a first figure, once the powered procedure is approved.

## Changed after challenge

- **Bad-day claim softened.** The page said 3% short. It left out the double counting that our own review had raised. The answer is now 3% short to 2% spare.
- **Mounting claim weakened.** "About twofold" came from one maker, on other motor types. Two measured outrunner cases show 2% and 13%.
- **A safety stop no longer means "at least 3.8 K/W".** The 60 °C shell stop can act first, at about 2.7.
- **The three-reading shortcut was oversold.** It magnifies reading errors 3 to 5 times, and cooling time was missing from the saving. Running the fan straight after the still run is better.
- **The 4.2 K/W line was checked.** It disagrees with the procedure's 5.0. Adding drag gives 4.3, so 4.2 stays.
- **Drag figure marked as possibly high,** and the cord method changed from a hand pull to hanging weights.
- **Drive readings:** added the maker's 2% average error, which the page had left out, and the 15 against 20.8 mΩ example.
- **Corrected details:** the standard asks for two successive intervals; the U8 drag is in section IV-B; the ±10% resistance spread was removed as unopened.
- **Rechecked and unchanged:** the drag scaling, cord forces, 20 A and 15 A rises, voltages at 5 A, and the maker's figures.
- **Not rechecked:** the 1.3 to 5.7 K/W range from the heat report, and the 24 A allowance.
