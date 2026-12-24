# Motors and actuators, collector B: rules learned from failures and measurements

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Size a joint for the torque it must hold for minutes, then decide where braking energy goes, then protect the gear from shocks.** Those three gaps stopped or broke real machines in the sources below. Peak torque on a product page answers none of them.

Written 23 December 2026 from reading and hand arithmetic. We ran and measured nothing. Figures for "our joint" are estimates or simulation inputs. Web pages were read through a page reader. The PDFs marked † were read as extracted text.

## Words

- **Continuous torque:** torque a motor can give without ever getting too hot.
- **Winding:** the copper coils. They heat with current squared.
- **Regeneration:** a braking motor acts as a generator and pushes energy back into the supply.
- **Reflected inertia:** how heavy the spinning rotor feels at the joint. It is rotor inertia × gear ratio squared.
- **Saturation:** the iron is nearly full of magnetic field, so extra current adds less torque.
- **Static / dynamic brake torque:** what a closed brake holds at rest / what it gives while slipping.

## The rules, best first

| # | Rule | Strength |
|---:|---|---|
| 1 | Size for the hottest joint's continuous load, and run the real task for 30 minutes | strong physics; one group measured it |
| 2 | Give braking energy a named place to go before the first fast stop | strong |
| 3 | Treat a gear's still-load rating as void under shock; limit torque peaks | strong for shock, medium for the cure |
| 4 | Stop with the motor and hold with the brake | strong |
| 5 | Above 2 times continuous torque, do not trust a case sensor | medium to strong |
| 6 | Measure torque per ampere up to the highest current you will use | strong |
| 7 | Test a brake at 1.3 times the load, and check its stopping separately | strong for the first half |
| 8 | No set screw in the torque path | medium |
| 9 | For a joint that holds, choose the ratio from heat first, then check reflected inertia | strong physics, medium as a recipe |
| 10 | Treat the fan as part of the motor rating | strong |

### 1. Size for the hottest joint's continuous load, and run the real task for 30 minutes

- **Why it works:** holding still makes no useful power, so all the electrical power becomes heat. A robot stops when its worst motor is hot, not when its average motor is.
- **What failed:** a Unitree A1 carrying 3 kg at 1 m/s stopped after about 7 minutes. Its front-left knee motor was too hot. A control policy that knew the temperatures ran for more than 26 minutes, until the battery was empty.
- **Second report, same group:** an A1, also with 3 kg but outdoors, passed the 60 °C limit in a front-left leg motor in about 5 minutes. It covered less than half of a 650 m course.
- **When it fails:** a joint that moves briefly and rests is limited by its peaks. Thirty minutes is our choice. It is several times the failure times above, not a published standard. Heavy motors may need longer to settle.
- **Strength:** strong for the mechanism, medium for the times. Both studies come from one university group and one robot model, so they count as one source.
- **Sources:** [arXiv 2603.01631](https://arxiv.org/html/2603.01631v1), abstract and section IV-B; [arXiv 2605.27046](https://arxiv.org/html/2605.27046), sections III-C and IV-B. Measured.
- **Check in under an hour:** yes. Log every joint's temperature during the real task. Extrapolate if a curve is still rising.
- **Affects:** `topics/THERMAL.md`, `topics/VIRTUALJOINT.md`.

### 2. Give braking energy a named place to go before the first fast stop

- **The rule in numbers:** compare worst braking power with what the battery may accept, plus what a resistor or the windings can burn. Capacitors only buy milliseconds.
- **What failed:** an ODrive on a 24 V supply had a 4.7 Ω brake resistor. That burns only 24² ÷ 4.7 ≈ 122 W. The bus rose from 23.9 V to about 37 V and the supply tripped.
- **A worse report:** another ODrive died during hand-cranked braking tests at 48 V, although it had a 2 Ω resistor. The cause was never found, so this shows a risk, not a mechanism.
- **Maker's advice, moteus:** for a supply that cannot absorb energy, set `servo.max_regen_power_W` to about 10 or 0. For a battery, use bus voltage × allowed charging current. Motor heating is then 1.5 × current² × phase resistance.
- **Our joint, by hand:**
  - A 17.28 N·m load falling at 12 rad/s delivers 17.28 × 12 = 207 W, before gear friction.
  - At 40 A the M8325s windings burn 1.5 × 40² × 0.024 Ω = 58 W. At 60 A they burn 130 W.
  - So cold windings alone cannot absorb a fall held at that speed. Slower lowering, the battery or a resistor must take the rest.
  - 4000 µF rising from 37.8 to 43.8 V stores ½ × 0.004 × (43.8² − 37.8²) = 1.0 J. That is about 5 ms at 207 W.
- **When it fails:** slow, high-friction joints may return almost nothing. A battery also stops absorbing if its protection circuit disconnects it (our reasoning, no source opened).
- **Strength:** strong. Two drive makers give the same mechanism, and users report the failure.
- **Sources:** [ODrive forum 6638](https://discourse.odriverobotics.com/t/odrive-cuts-out-when-braking/6638) and [8564](https://discourse.odriverobotics.com/t/diagnosis-puzzle-odrive-dead-due-to-regen-current/8564), user reports; [moteus fault 34 page](https://mjbots.github.io/moteus/troubleshooting/overvoltage-fault-34/); [ODrive Regen Clamp datasheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html), sizing section. Motor values: [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html).
- **Check in under an hour:** do the sum on paper. On hardware, log bus voltage while raising the stopping speed in small steps.
- **Affects:** `topics/ROBOTSTOP.md`, the branch-cutting board, drive settings.

### 3. Treat a gear's still-load rating as void under shock; limit torque peaks

- **Why it works:** in an impact the rotor's stored energy must pass through the teeth. A current limit controls the motor's torque, not that shock.
- **What failed:** small soccer humanoids kept breaking knee gears under fast gaits and kicks. The team penalised knee torque peaks in training. Afterwards the gears rarely broke.
- **Maker's warning, REV MAXPlanetary:** the 5:1 stage fails at 240 N·m and the output socket at 250 N·m, both under still load. The page warns that shock can break the gearbox inside those limits. It also says sideways load lowers them.
- **User reports on the same gearbox:** a sheared output mount and a shattered output socket. Several users added a separate support for the output shaft. No loads were given.
- **When it fails:** the cure is proven only on small servo robots. We found no measured shock limit for the REV kit, so no safe percentage can be given.
- **Strength:** strong that shock breaks gears below their still rating. Medium that limiting commanded peaks is enough, because falls are not commanded.
- **Sources:** [arXiv 2304.13653](https://ar5iv.labs.arxiv.org/html/2304.13653), "Regularization for Safe Behaviors"; [REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings); [user thread](https://www.chiefdelphi.com/t/maxplanetary-durability/522225).
- **Check in under an hour:** on paper, compare the hardest stop with the *shock* figure. If the maker gives none, write "unknown", not "passes".
- **Affects:** `topics/LEGRATIO.md`, `joint/outside/PARTS.md`.

### 4. Stop with the motor and hold with the brake

- **Why it works:** small joint brakes are built to hold. Each stop from speed wears the lining and shocks the gear.
- **Maker's numbers, mayr 8981 size 80:** at most 200 J per stop, and 1,000 stops at that energy up to 2,500 rpm. From 4,000 to 5,500 rpm it is 500 stops, with 30% less braking torque. The manual rules out routine cyclic stopping.
- **Second maker:** Epson gives about 2 years of normal brake life at 100 uses a day. It warns that emergency stops in motion shorten it.
- **Safety body:** the German accident insurers prefer a controlled motor stop over a brake stop, where the risk assessment allows it.
- **Our joint, by hand:** 12 rad/s × 15 = 180 rad/s, or 1,719 rpm at the brake. That is inside the full-torque band.
- **When it fails:** if the drive, its power or its sensor has failed, the brake must stop the arm at once. Keep that path, count its uses and log them.
- **Strength:** strong. Three independent organisations agree.
- **Sources:** mayr B.8981.EN †, sections 5.2.3 and 6.1, pages 16 and 17 (`docs/datasheets/rev-e/mayr8981.pdf`); [Epson RC90 manual, page 34](https://www.manualslib.com/manual/1284827/Epson-Rc90.html?page=34); [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334) †, section 4 and annex item 1.6. Makers' specification and guidance.
- **Check in under an hour:** read the stop sequence in the code. Confirm that speed is near zero before a planned brake closes.
- **Affects:** `topics/ROBOTSTOP.md`, the joint stop board.

### 5. Above 2 times continuous torque, do not trust a case sensor

- **Why it works:** copper is light and heats in seconds. The case is heavy and lags behind.
- **Numbers, 60 mm servo motor in 25 °C air:** at 4 times continuous torque the winding reached 130 °C in about 25 s. The case was then near 30 °C.
- **At 2 times torque** the winding needed about 140 s. The common one-stage heat model predicted less than 80 °C at that moment.
- **A robot-size example:** the Open-Source Leg motor was predicted to last about 513 s at 10 A but only 17 s at 30 A, before 125 °C.
- **What to do:** use a two-stage heat model, winding and case, or an "ampere² × seconds" limit. Keep the sensor as a backup.
- **When it fails:** a sensor bonded to the winding does better, but can still miss the hottest spot. At or below continuous torque a case sensor is fine.
- **Strength:** medium to strong. The physics is standard and two groups agree. The times above come from fitted models, not from motors driven to failure.
- **Sources:** [Machine Design, 2010, part 2 of 3](https://www.machinedesign.com/sensors/recognizing-motor-temperature-sensor-limitations), written by a consultant for a motor maker; [Azocar and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510), thermal results.
- **Check in under an hour:** yes. Apply a short current pulse to a held motor. Work out copper temperature from the rise in resistance, about 0.4% per °C, and compare it with the sensor.
- **Affects:** `topics/THERMAL.md`, drive temperature limits. Where the M8325s thermistor sits is unverified.

### 6. Measure torque per ampere up to the highest current you will use

- **Why it works:** saturation bends the line at high current. A test at low current cannot show it.
- **Numbers:** one AK80-9 fell from 0.147 N·m/A near zero to 0.125 N·m/A at 20 A. That is 15% less.
- **Second group:** the StaccaToe team measured lower torque constants than the maker's figures on its CubeMars actuators. The text gives no percentage.
- **Third group:** mjbots found the straight line failing near the top of its qdd100 range and added a correction curve to its drive.
- **When it fails:** a motor used well below saturation stays straight. A U8 motor did, over the small range tested.
- **Trap:** makers count amperes differently, as peak or RMS. The two differ by √2 = 1.41. Check this before blaming the motor.
- **Strength:** strong. Three groups measured it.
- **Sources:** [arXiv 2110.01562](https://arxiv.org/abs/2110.01562) †, section III-C, equation 3; [arXiv 2404.05039](https://arxiv.org/html/2404.05039), section II-D; [mjbots post, copy](https://blog-575.pages.dev/2020/07/31/dealing-with-stator-magnetic-saturation); [Lee, Pan and Rouse](https://par.nsf.gov/servlets/purl/10297861) †, torque-constant results.
- **Check in under an hour:** yes, with a lever and a scale. Use short pulses at 25, 50, 75 and 100% of the current limit, with the joint mechanically blocked and people clear.
- **Affects:** `data.py` (torque lost at high current), `topics/REALITY.md`.

### 7. Test a brake at 1.3 times the load, and check its stopping separately

- **Why it works:** brake torque drifts with wear, heat and dirt. A brake can hold still and yet stop poorly.
- **Numbers:** the German guidance sets the test torque at 1.3 times the load torque, at least every 8 hours or once a shift.
- **Its warning:** passing the still test does not prove emergency stopping. The overrun may still grow.
- **Maker's warning, mayr:** torque is lost if oil, grease or water reaches the lining. Nominal torque is "very likely" but not guaranteed. The tolerance is +75%, so the gear must also survive the strongest brake.
- **Our joint, by hand:** 1.3 × 17.28 = 22.5 N·m at the joint, or 1.5 N·m at the motor. The brake is rated 4 N·m, or 3.6 N·m at 60 to 80 °C. The strongest brake gives 7 N·m, which is 105 N·m at the joint.
- **When it fails:** gear friction helps to hold the arm and can hide a weak brake. The 1.3 figure was written for vertical machine axes, not for legged robots.
- **Strength:** strong for the test. Medium for transfer to a robot joint.
- **Sources:** DGUV FBHM-005 † as in rule 4, section 4 and annex items 2.2 and 2.3; mayr B.8981.EN †, sections 5.1 and 5.2.1.
- **Check in under an hour:** yes. Close the brake, ramp the motor torque up and watch the angle. Keep the arm on its support.
- **Affects:** `topics/STOPBOARD.md`, the start-up test.

### 8. No set screw in the torque path

- **Why it works:** a set screw presses on one tiny spot. The spot deforms and the screw comes loose.
- **What failed:** a jumping robot with a 5:1 gear kept losing the gear on its 4 mm motor shaft at about 1 N·m. Thread lock did not help.
- **The builder's cure:** retaining compound. He estimated 5 MPa needed against about 25 MPa available.
- **Our joint, by hand:** holding alone is 17.28 ÷ 15 = 1.15 N·m at the motor. That already passes the torque of this failure. The shaft is thicker, 8 mm against 4 mm, so the surface force is about 290 N against 500 N. Brake stops are several times higher.
- **Extra reason:** if the brake sits on the motor side and this joint slips, the closed brake no longer holds the arm.
- **When it fails:** set screws are fine for encoder magnets and other parts that carry almost no torque.
- **Strength:** medium. It is one builder with repeated failures and a clear mechanism. The later life of the glued joint is not reported.
- **Source:** [mjbots, 11 January 2019](https://blog.mjbots.com/2019/01/11/pinions-set-screws-and-glue/). User report and estimate.
- **Check in under an hour:** yes. Paint a line across every shaft and hub, load the joint both ways, and look for a shift.
- **Affects:** the hand-made shaft in `joint/outside/PARTS.md`.

### 9. For a joint that holds, choose the ratio from heat first, then check reflected inertia

- **Why it works:** holding heat falls with the ratio squared. Reflected inertia rises with the ratio squared. The textbook "inertia match" ignores gravity.
- **Evidence on heat:** an article that adds gravity to the inertia match finds two different best ratios, one for least peak current and one for least heat. Both call for more reduction than the classic match.
- **Evidence on inertia:** two printed actuators with one motor type measured 0.64 g·m² at 7.5:1 and 2.2 g·m² at 15:1. That is 3.5 times for twice the ratio, against 4 in theory.
- **Our joint, by hand, without friction:**
  - At 15:1: 17.28 ÷ 15 ÷ 0.083 = 13.9 A, and 1.5 × 13.9² × 0.024 = 7 W.
  - At 9:1: 23.1 A and 19 W. That is 2.8 times the heat.
  - The brake's rotor alone adds 25.6 × 10⁻⁶ × 15² = 0.0058 kg·m² at the joint.
- **When it fails:** legs that land hard want the lowest ratio that still carries the torque. The MIT Cheetah used 5.8:1 for that reason, with a motor designed for it. Friction and a second gear stage also eat part of the gain.
- **Strength:** strong for both squares. Medium as a recipe, because the best ratio depends on the motion.
- **Sources:** [Mikroniek 2023-2, "Beyond inertial match"](https://www.dspe.nl/wp-content/uploads/2023/04/Mikroniek_2023-2_-_Inertial_match1.pdf) †; [arXiv 2202.12395](https://arxiv.org/abs/2202.12395) †, table 2 and section 4.2; [Wensing and others](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf) †, equation 43 and the Cheetah design section.
- **Check in under an hour:** yes, on paper. Tabulate amperes, watts and reflected inertia for three ratios. ODrive's motor page gives no rotor inertia for the M8325s, so measure that.
- **Affects:** `topics/LEGRATIO.md`, `topics/GEARING.md`.

### 10. Treat the fan as part of the motor rating

- **Why it works:** moving air cuts the resistance between motor and room. Current capacity rises with the square root of that gain.
- **Numbers:** fans cut one printed actuator's thermal resistance by about 3.5 times. √3.5 = 1.87, and the paper reports nearly double the continuous current.
- **Our motor:** ODrive rates the M8325s at 40 A in free air and 60 A with forced air. A stopped fan therefore removes a third of the current, and 1 − (40 ÷ 60)² = 56% of the allowed heat.
- **When it fails:** a motor bolted to a large metal frame gains less. One added metal plate improved a leg motor's thermal response by 16%.
- **What to do:** size holding for the fan-off figure, or detect a stopped fan and lower the limit.
- **Strength:** strong. One group measured it and a motor maker's ratings agree. ODrive does not state its test conditions.
- **Sources:** arXiv 2202.12395 †, section 4.3.2 and table 3; [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html); Azocar and others, as in rule 5.
- **Check in under an hour:** partly. Hold a fixed load with the fan on, then off, and compare how fast the temperature climbs.
- **Affects:** `topics/THERMAL.md`, `topics/PACKAGE.md`.

## Rules rejected, and why

| Candidate | Why it is out |
|---|---|
| "Match rotor and load inertia 1:1" | Best only for a load that is pure inertia. It is wrong for a joint that holds against gravity (rule 9). |
| "Printed gears fail quickly" | Contradicted. Two printed actuators ran 57 h without failure ([2202.12395](https://arxiv.org/abs/2202.12395), section 4.5), and another ran 60 h ([2504.17249](https://arxiv.org/html/2504.17249v1), section IV-C). Neither test had falls. Play grew in both. |
| "Always stay below 10:1" | Good for hard-landing legs. No source supports it for holding arms, where it costs heat. |
| "Peak torque is 3 times continuous" | No source opened supports one figure. It depends on time: one motor allowed 9.2 A for 20 s and 22 A for 2 s (2202.12395, figure 4). |
| "Add capacitors to absorb braking" | 4000 µF holds about 1 J for a 6 V rise (rule 2). It smooths a spike, not a falling arm. |
| "Drives with built-in motor braking need nothing else" | True only while the windings can burn the power. By hand, ours cannot at full speed. |
| "Printed or planetary gears are 90% efficient" | One printed design measured about 90% over most conditions, but efficiency falls with load and speed. Use a curve, not one number. |
| "Actuators cause 40% of humanoid service calls" | Seen only in a search summary of one blog. No original source found. |
| "Joint current equals joint torque" | Friction and saturation break it. It belongs with rule 6, not as its own rule. |

## What nobody seems to have published

These are results of about 15 web searches plus the pages above, so they are not proof of absence.

- A shock or fatigue limit for the REV MAXPlanetary.
- A failure rate for small metal planetary gears in robots.
- A clear account of a falling robot whose returned energy destroyed its drives. The chain is plausible, but we found no documented case.

## Experiment cards

**A. Does our joint overheat while holding?**
- *Why:* rule 1 is the most common stop in the reports.
- *Method:* hold 17.3 N·m for 30 minutes, fan on, then fan off. Log winding resistance and the sensor.
- *Expected by hand:* about 14 A and 7 W in cold copper, before friction. That is well under the 40 A free-air rating.
- *Would change our minds:* a winding still rising past 80 °C.
- *Load:* hardware. *Priority:* high.

**B. Where does the energy of a fast lowering go?**
- *Why:* 207 W exceeds what the windings can burn at 40 A.
- *Method:* in the existing joint model, lower the load at 3, 6 and 12 rad/s with a battery that refuses charge.
- *Expected by hand:* the bus stays in limits at 3 rad/s (52 W) and trips at 12 rad/s.
- *Would change our minds:* no trip at 12 rad/s.
- *Load:* light. *Priority:* high.

**C. How far does torque per ampere fall at 60 A on the M8325s?**
- *Why:* no published curve was found.
- *Method:* blocked joint, lever and scale, one-second pulses to 60 A.
- *Expected by hand:* 0.083 × 60 = 5.0 N·m if the line stays straight.
- *Would change our minds:* less than 4.2 N·m, a 15% loss like the AK80-9's.
- *Load:* hardware. *Priority:* medium.
