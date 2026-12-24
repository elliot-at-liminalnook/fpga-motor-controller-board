# Review: true angle at start

*2026-12-23. Attack on [practice](practice.md), [sensors](sensors.md) and [procedure](procedure.md) by a reader who did not write them. Reading and hand sums only. Nothing was run, built or measured. Joint figures are simulation inputs or estimates.*

## Verdict

**The main advice survives: before the brake opens, compare the two sensors, then compare the joint angle with the one stored at switch-off.** We found no error that lets a plain 24° slip through this pair of checks when the record is good. The maker documents cited for it say what the files claim.

**Seven things need correcting before anybody builds from these pages:**

1. **The stored check has a silent hole, and practice.md denies it.** If the sensor slips one turn and the arm moves one turn the other way, both checks pass. procedure.md says so. practice.md says "Refuses".
2. **The fit limit is too tight for a joint whose load changes direction.** The healthy worst case is then about 78 mrad, above the 65 mrad limit. The 42 mrad in procedure.md holds only while gravity pulls the same way as at set-up.
3. **"Save one number" is not enough for the procedure's own rule.** One step compares the motor sensor with its old value, so that value must be saved too. Even then it cannot see a whole motor turn.
4. **The stop touch works out the expected torque from the angle it is testing.** With a sensor one turn wrong, that error (5.3 to 6.8 N·m) is larger than the 5 N·m contact signal. The final refusal still works, but "the arm is already down" is then not proven.
5. **An obstacle can pass as the stop over a zone 80 mm wide,** not only at one exact place.
6. **The stray field that silently picks the wrong turn is about twice what sensors.md says,** once the fit check runs before the brake opens. The smaller fields give a refused start.
7. **A stored angle did not protect a real robot.** In the forum case the robot reported movement, the user confirmed, and the stored turn count was wrong. practice.md says a stored angle "should have refused" a similar start.

**Do not repeat "29% of slips pass" as a finding.** The sum is right, but it assumes that every slip angle is equally likely. Nobody has shown that.

## Claims checked

"Opened" means that we read the page or file for this review. Web pages came through a text extractor.

### practice.md

| Claim | Verdict | Evidence |
|---|---|---|
| 1. Yaskawa compares the turn count at power-on, alarm 4107, playback blocked | **Upheld** | [MH24, page 70](https://www.manualslib.com/manual/2308564/Yaskawa-Mh24.html?page=70), opened. No tolerance is given. We did not open the NX100 and DX100 copies |
| 2. The follow-up check allows one motor turn | **Upheld** | [Page 71](https://www.manualslib.com/manual/2308564/Yaskawa-Mh24.html?page=71): the range is the pulses of one motor rotation |
| 3. Siemens needs a stored stop position or a person. Tolerance is set by the builder | **Upheld** for the method. Who sets the tolerance is not stated | Pages [91](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=91), [92](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=92), [366](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=366). Alarm 27001, code 1003 confirmed. Corrected later: the default is 0.01, in mm or degrees ([09/2011 edition, p. 8-391](https://cache.industry.siemens.com/dl/files/559/57024559/att_103854/v1/FBSIsl_0911_en.pdf)) |
| 4. Universal Robots codes C161, C160, C263A21 | **Upheld** | [C161](https://www.universal-robots.com/manuals/EN/HTML/SW10_8/Content/prod-err-codes/topics/CODE_161.html), [C160](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-err-codes/topics/CODE_160.html), [C263](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_263.html). A21 is raised when the joint sensor's estimate is *invalid*. It is not a plain "they disagree" alarm |
| 5. Solo robots can start exactly 40° wrong | **Upheld** | [Solo homing page](https://open-dynamic-robot-initiative.github.io/robot_interfaces_solo/doc/homing.html): 9:1 gear, same cause. It is a wrong index choice, not a slipped sensor, so "our exact fault" is too strong. The *size* is the same kind |
| 7. The moteus maker lists four choices | **Upheld** | [Mirror of the article](https://blog-575.pages.dev/2021/04/26/auxiliary-encoders-for-moteus) |
| 8. moteus takes the nearest turn, reports "output", and does not check the home state in position mode | **Upheld** | `motor_position.h:1501-1583`: no limit, no stored remainder. `bldc_servo_control.h`, near 1332: only a valid relative position and no sensor error are asked for |
| 9. A 3.45° limit "should therefore have refused all 16" other slips | **Corrected** | The smallest slip is 100 mrad (`faults.py:94`). A healthy offset of 42 mrad the other way leaves 58 mrad = 3.3°, which passes. Refusal is very likely, not certain |
| Limit of 3.45° for the remainder | **Corrected** | It equals the file's own healthy worst case, so it has no margin. See correction 2 |
| 29% of slips missed at 3.45° | **Corrected** | 2 × 3.45 / 24 = 28.8% includes the harmless window around zero. Harmful share: 28.8 × 14/15 = **26.8%**. The other files reach 29% with a wider limit |
| Table: "sensor slipped 24° *and* the arm was moved: Refuses" | **Refuted** as a general rule | Slip +24°, arm −24°: the reading equals the stored one, and the remainder is zero. Both checks pass. procedure.md, section 2, is right |
| 10. Battery-backed counters fail in known ways | **Upheld**, partly checked | [Yaskawa](https://knowledge.motoman.com/hc/en-us/articles/29186923868946-HC-Series-Encoder-Battery-Failure), [Toshiba, page 35](https://www.manualslib.com/manual/2369805/Toshiba-Th180.html?page=35), [Brooks](https://www2.brooksautomation.com/Controller_Software/Software_Setup/Selected_Setup_Procedures/Abs_Encoders/ae_pan_a4_ref.htm). 3.1 V is the early warning. Below about 2.5 V the count is probably lost. Robotis not opened |
| 11. ABB warns about wrong turn counters | **Upheld** | [Page 396](https://www.manualslib.com/manual/2072466/Abb-Irb-6640.html?page=396) |
| 12. Uneven index marks: 0.010° | **Upheld** as a number | [Paper](https://vbn.aau.dk/ws/files/475859017/A_New_Position_Detection_and_Status_Monitoring_System_for_Joint_of_SCARA.pdf), text searched. ANYdrive's 17 bit and 0.025° are also on its [sheet](https://echord.eu/public/wp-content/uploads/2018/01/D3.3-Integrated-Electronics-MODUL.pdf) |
| 13. Universal Robots does not name a slipped ring | **Upheld** | [C75](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_75.html) and [C265](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-err-codes/topics/CODE_265.html): misalignment and damage only |
| 14. Two users saw a 360° error. A stored angle "should have refused this start" | First half **upheld**, second half **refuted** as evidence | [Thread 14410](https://forum.universal-robots.com/t/power-loss-safe-shutdown/14410) supports the reports. In [thread 18694](https://forum.universal-robots.com/t/axis-3-absolute-position-offset-by-360deg-after-power-loss/18694) the controller kept a file of last seen positions, warned about movement, and the user confirmed. The file itself then held −1 turn |
| 15. A servo unwound about ten turns | **Upheld** | [Thread](https://discourse.openrobotics.org/t/dynamixel-servo-for-schottel-type-marine-thruster/22112). The user says "disconnect and reconnect", not clearly a power cut |
| 16. Spot has `ERROR_ENCODER_SHIFTED` | **Upheld** | [spot_check.proto](https://github.com/boston-dynamics/spot-sdk/blob/master/protos/bosdyn/api/spot/spot_check.proto): offset, old offset, health above 0.8 |

### sensors.md

| Claim | Verdict | Evidence |
|---|---|---|
| Every listed sensor is far better than 24° | **Upheld** | MA600 p. 7: 0.2° typical, 0.6° max. AS5047P p. 9: ±0.8° and ±1.2°. AS5600 p. 10: ±1°. AksIM-2 p. 21, AMT22 p. 1, RAIK060 p. 1 agree |
| IPS2550: ±0.1% | **Corrected** | p. 11: ±0.1% at normal supply, **±0.2% near the supply alarm levels**. That is up to 0.72° for a full-turn coil. Still small here |
| RAIK060 does not warn below ±90° | **Upheld** | p. 14 |
| 1. moteus gives no warning on a poor match | **Upheld** | Same code as above |
| 2. Two heads on one ring do not catch a slipped ring | **Upheld** | [RLS](https://www.rls.si/eng/aksim-2-redundant-encoder) calls it "fully redundant" with a single ring. That covers the electronics, not the ring's fixing |
| 3. Pulse rate of the MA600 and its successor (first version) | **Withdrawn** | It used a sheet marked confidential. MA600 Rev. 1.0, p. 25, 34, 36: rate bit delivered as 1 kHz, but no pin carries the pulses in the delivered state. MA600A: unverified |
| 4. The MA600 sheet does not mention stray field | **Corrected** | The word is absent, but MA600 p. 13 tells the designer to keep high-current paths away from the chip because of possible interference |
| 4. 2.8 to 6.3 mT can pick the wrong turn | **Corrected** | Right with no fit check. With one, see correction 6 |
| 5. AksIM-2: trouble above 20 mT, damage above 50 mT, brakes named | **Upheld** | p. 26 |
| 6. ADMT4000 counts 0 to 46 turns with no supply | **Upheld** | p. 3, 4, 16, 18: 16 to 31 mT at 25 °C, reset by 46 clockwise turns or over 60 mT. [Price](https://www.digikey.fi/en/products/detail/analog-devices-inc/ADMT4000BRUZAB/25673872) €21.18, 238 in stock |
| 8. MA600 has no "magnet gone" flag | **Upheld** for the status register | p. 24: busy bit and three error bits. We did not read all pages. The AS5600 does pull its output low (p. 33) |
| 10. The patent relies on one encoder | **Upheld** | [US 8,760,100 B2](https://patents.google.com/patent/US8760100B2/en). It even says the true position is reported after a slip while off. That is true for its clutch, not for a slipped encoder |
| 11. Gravity sensor, ±20 mg | **Upheld** | LSM6DSO p. 9, typical only. asin(0.020 / 0.174) = 6.6° is right |
| 12. A slipped magnet in a hobby build | **Upheld**, very weak | [Thread](https://discourse.odriverobotics.com/t/spinout-mechanical-power-issue/11666): a guess, made before asking how the magnet was held |
| Board price $24 | **Weak** | `prices.csv` marks it "search index only". Nobody saw the seller's page |
| A second hub allows an alarm at 3° | **Not proven** | 0.6 + 0.27 + 1.2 = 2.07° covers the chips only. A ring beside the shaft is no longer linear without correction (MA600 p. 13). Hub run-out and bending are left out |

### procedure.md

| Claim | Verdict | Evidence |
|---|---|---|
| 1. Boards round to the nearest turn, limit 65 mrad | **Upheld** | `boards.py:112` and `:26` |
| Largest healthy reading 42 mrad | **Upheld** for 40 simulated machines | `PARTS.md:38` |
| Hand sum of 42 mrad for any healthy joint | **Corrected** | See correction 2 |
| 31% of evenly spread slips fit, 29% harmful | **Upheld** as arithmetic | 130 / 419 = 31.0%, less 1/15 of it. The even spread is a guess |
| Memory limit: anything from 36 to 276 mrad works | **Upheld**, with a smaller top | With load reversal the top falls to about 240 mrad. 100 mrad still sits well inside |
| 3 and 4. moteus registers | **Upheld** | `registers.md`: 0x050 to 0x058, 0x130. 0x020: not-a-number means "stay", left out means 0.0. Register 0x058 shows angle and speed validity, not "true absolute" |
| Sag 17 mm, handover error 7 mm, energy 6 mJ, fall 14 mm | **Upheld** as arithmetic | Friction left out, which makes the first two pessimistic |
| Contact when torque is 5 N·m below expected | **Corrected** | See correction 4 |
| Obstacle passes only "exactly" at one place | **Corrected** | See correction 5 |
| Gravity table and 31° limit | **Upheld** as arithmetic | Rechecked at 0, 30, 45, 60 and 75°. The 1.2 N·m sensor error was not checked |
| Two poses need 31° | **Upheld** | tan(D/2) = 0.138, D = 15.7° with no margin |
| 6 and 7. C161 and the lost turn count | **Upheld** | Pages opened. The poster found the way out, and no maker answered |
| 8. Gravity calibration, 134.2° against 135.0° | **Upheld** | [Paper](https://users.cs.utah.edu/~jmh/Papers/Ma_ICRA94.pdf), Tables 1 and 4. The authors also found that sensor gains and offsets had moved by about 5% |
| 10. Up-and-down averaging fails with unequal friction | **Upheld** | [US 11,161,242 B2](https://patents.google.com/patent/US11161242B2/en), background |
| 11. End-stop homing, position varies a little | **Upheld** | [Page](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/homing.html). It also says an index search after the stop repeats best |

## The corrections, with sums

**1. The cancelling pair.** Sensor slip +419 mrad, arm move −419 mrad. The change in the reading is 0, and the remainder is 0. Only a mark, a stop, a second hub or a motor turn counter sees it. How likely it is, nobody knows. It needs the brake opened by hand, or a slipped gear, together with a slipped sensor.

**2. Load reversal.** Suppose the offset is stored with the arm level, as `COMMISSIONING.md:129` allows. The soft gear is then twisted by 21 mrad and the play lies on one side. If gravity later pulls the other way:

- twist changes by 2 × 21 = 42 mrad;
- play adds up to 30 mrad;
- the sensor adds 5.5 mrad.

Sum: **77.5 mrad, above 65.** A healthy joint could be refused. A hip, or a shoulder that passes the vertical, can do this. For a middle gear it is 2 × 10.7 + 10 + 5.5 = 37 mrad, so it is a worst case and not the rule. **Fix, corrected by the [second reviews](SECOND.md):** set the zero midway between readings with the load both ways. Subtracting the expected twist, our first idea, was dropped. Raising the limit is the poorer fix, because it widens the blind windows.

**3. What to store.** Save joint angle, motor angle, a counter, and the "clean" mark. The motor angle within one turn still cannot tell "did not move" from "moved exactly one turn". So "the motor sensor shows the same angle" does not prove that the brake held.

**4. Stop touch with a wrong sensor.** Stop at 60° below level, true load 8.64 N·m.

| Sensor reads | Load it expects | Error |
|---|---:|---:|
| 36° below level | 17.28 × cos 36° = 13.98 | +5.34 |
| 84° below level | 17.28 × cos 84° = 1.81 | −6.83 |

- **First row:** expected motor torque going down is 0.881 × 13.98 − 0.609 = 11.7 N·m. The contact line lies 5 lower, at 6.7. The healthy motor torque is 7.0. Only 0.3 N·m is left, less than the file's own 1.6 N·m error budget. Any pause then counts as contact.
- **Second row:** the motor must drop by 11 N·m before contact is called. That takes 11 / 400 / 0.2 = 0.14 s, not 0.063 s, and pushes harder on the stop.
- **What still holds:** the reading is about a turn wrong, so the start is refused. **What fails:** the arm may not be on its stop. Do not write "the arm is already down" without a second sign. **Fix:** watch the *change* in torque over the last few hundred milliseconds instead of a figure worked out from the angle.

**5. The obstacle zone.** The limit is ±100 mrad, so the zone is 0.2 rad × 0.4 m = **80 mm** wide. It lies one motor turn, about 168 mm, from the true stop, on the side that matches the slip.

**6. Stray field.** To pass the fit check on the wrong turn, the total error must come within 65 mrad of a whole turn. With 42 mrad of healthy offset helping, the field must add 419 − 107 = 312 mrad = 17.9°. sin 17.9° = 0.307.

| Sensor's own field | sensors.md: wrong turn picked | Wrong turn *and* passes the fit check |
|---:|---:|---:|
| 45 mT | 6.3 mT | 13.8 mT |
| 20 mT | 2.8 mT | 6.1 mT |

Between the two columns a healthy joint is refused. That is a nuisance, not a danger. The brake test in sensors.md card B is still worth doing.

## Where the files disagree with each other

| Point | practice | sensors | procedure | Use |
|---|---|---|---|---|
| Remainder limit | 60 mrad (3.45°) | 65 mrad | 65 mrad | 65 with a midway zero |
| Stored-angle limit | 87 mrad (5°) | none given | 100 mrad | Either. Pick one |
| What is stored | joint and motor | joint | "one number" | Joint **and** motor |
| Slip plus arm move | refuses | "looks the same" | can pass silently | procedure |
| Does a stored angle fix the 360° case? | should | not discussed | the store was the thing that was wrong | procedure |

## Are the claimed contradictions with our pages real?

- **Real:** VIRTUALJOINT line 118 suggests a stop or mark "at every start". Yaskawa and Siemens compare first and move only on failure.
- **Real:** STOPBOARD line 241 sets the turn from the output angle, and that line names no check of the angle first.
- **Real, but only a gap:** COMMISSIONING line 106 lists ways to find the turn. It never claims to detect a slipped output sensor.
- **Overstated:** practice.md calls VIRTUALJOINT "true only because nothing is stored". That page already names the stored angle as an untried idea.
- **Conditional:** STOPBOARD lines 71 and 328 (1 kHz) are right for an MA600 that has been set up. In its delivered state no pin carries the pulses (Rev. 1.0, p. 25 and 36).

## A trap in the experiment cards

**The simulation places the arm so that the slipped sensor reads the planned start angle** (`cases/play.py`, `stand`, for cases marked `before`). If a test stores the *planned* angle as "last angle", the slip will pass and the check will look useless. Store the angle that a healthy sensor would have read at the arm's true position. Add the cancelling pair and a load reversal to the same run.

- **Expected by hand:** all single 24° slips refused, all cancelling pairs passed, and some soft, loose joints refused after a load reversal.
- **Would change our minds:** a single 24° slip that passes with a good record.
- **Load:** light. **Priority:** high.

## Contrary evidence the files missed

- **People press "confirm".** Thread 18694 shows a warning that was given and accepted. practice.md warns about such a button, but does not cite this case. It is the best evidence for that warning.
- **A mechanical fix may beat all checks.** A holder that fits one way only removes most of the fault. sensors.md and procedure.md mention it late. It belongs first, because it needs no limit and causes no false refusal.
- **We found no published slip rate.** Our own searches could not run: the shared search allowance was used up. This is weaker than "nobody has published it".

## Not checked

- NX100, DX100 and Robotis manuals, and forum thread 38250.
- The Yaskawa advice on alignment marks.
- The AMT21 price and the RAIK060 price.
- The 1.2 N·m torque sensor error, the brake manual, and the LEGRATIO servo logs.
- Whether a ready-made MA600 board brings out the pulse pin.
- Whether a stop board can finish saving during a sudden power loss.
- FANUC, KUKA, Franka and Kollmorgen practice. No search was possible.
