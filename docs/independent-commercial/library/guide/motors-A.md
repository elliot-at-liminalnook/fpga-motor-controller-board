# Motors and actuators: ten rules from outside sources (collector A)

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Conclusion: size a robot joint by the heat of standing still, then check the brake, then the gear ratio, then where braking energy goes.**
Peak torque and top speed come last. Teams that built robots report heat under steady load as the limit they hit.

Written 2026-12-23. Nothing here was run or measured by us.
"Our joint" means the project's virtual joint. Its numbers are model inputs or hand arithmetic, never measurements.
Datasheets and papers were read as text. Web articles marked † were read through a page-reading tool that summarises, so check their wording before quoting.

## The rules in one line each

| # | Rule | Strength |
|---|---|---|
| 1 | Size the motor by holding heat. Half the gear ratio means four times the heat. | strong |
| 2 | A free-air current rating is not yours. Design the heat path first; cooling can nearly double the torque. | strong |
| 3 | A holding brake needs at least 1.6 times the load torque at its worst, not at its nominal value. | strong |
| 4 | Size gear and flange for the strongest brake (here +75 %), not the nominal one. | medium |
| 5 | Reflected rotor inertia grows with the ratio squared. Use the lowest ratio that passes rule 1. | strong |
| 6 | Give braking energy a place to go before the first fast stop. A full battery is not one. | strong |
| 7 | A case sensor does not protect a winding at high current. Limit by a heat model. | medium to strong |
| 8 | Compare motors by rotor inertia divided by Km squared, not by diameter alone. | medium |
| 9 | A gear is worse backwards than forwards. Never use one efficiency number for both. | medium |
| 10 | Current times the listed torque constant can be off by about 10 %. Measure it. | medium |

## 1. Size the motor by holding heat

**Rule.** Find the current that holds the worst steady load. Compute `heat = 1.5 x I^2 x R` with a hot winding. If the motor cannot shed that forever, change the motor, the ratio or the posture. For moving work, use the RMS torque (the square root of the time-averaged torque squared).

**Why it works.** A motor holding still delivers no mechanical power, so all of its winding power becomes heat. Motor torque falls as 1/ratio, and heat follows torque squared. Doubling the ratio therefore cuts holding heat to a quarter. Copper resistance also rises about 0.39 % per °C, so a winding 100 °C hotter makes about 39 % more heat at the same current.

**Our joint, by hand.** 17.3 N·m / (15 x 0.083 N·m/A) = 13.9 A, ignoring gear loss.
Cold heat is 1.5 x 13.9² x 0.024 Ω = 7.0 W. At 110 °C it is about 7.0 x (1 + 0.0039 x 85) = 9.3 W.
With a 10:1 gear the same load needs 20.8 A and 15.6 W cold.
This assumes 24 mΩ is one phase's resistance and amps are peak phase amps.

**When it fails.** Short moves: there the winding's stored heat matters, not the steady state. Very high ratios: gear friction and rotor inertia then dominate. The formula also spreads heat evenly. At standstill one phase can carry the full peak current, and `I^2 R` is then twice the average phase's heat. That is our arithmetic; we found no maker's page that states it.

**Strength: strong.** Physics, plus independent robots:
- A low-ratio arm (5:1 shoulder and elbow) lists overheating under sustained static load as a remaining limit. It does not support static holds above 2 kg at full reach. [AthenaZero](https://arxiv.org/html/2609.19194)†, "Limitations". Authors' report.
- A walking quadruped with a 3 kg payload overheated a knee motor in about 7 minutes. [arXiv 2603.01631](https://arxiv.org/html/2603.01631v1)†, section IV-B. Measured.
- A humanoid standing on one leg reached its 75 °C warning level in under two minutes. [arXiv 1902.00187](https://arxiv.org/pdf/1902.00187), balancing experiment. Measured.
- RMS sizing: [ADVANCED Motion Controls](https://www.a-m-c.com/servo-drive-and-motor-overheating/)†. Copper figure: [Allient](https://allient.com/blogs/selecting-motors-for-robots-with-tight-thermal-constraints/)†. Makers' guidance.

**Check in an hour.** Do the three lines above for every joint in its worst resting posture. Mark every joint above half of its proven continuous heat.

## 2. Design the heat path before trusting a current rating

**Rule.** Treat a current rating as valid only for the mounting and air it was tested in. Bolt the stator to metal, and never let plastic be the only path out.

**Why it works.** Steady temperature rise is heat times thermal resistance (°C per watt). Allowed current goes as the square root of 1/thermal resistance.

**Evidence.**
- maxon says housing-to-air resistance can fall by up to 80 % when a metal-flanged motor sits on a good conductor instead of plastic. [maxon DC motor terminology](https://support.maxongroup.com/hc/de/article_attachments/360009568900), lines 17 and 18. Maker's specification.
- A plastic-housed robot actuator had 1.09 + 6.68 = 7.77 °C/W without a fan and 0.83 + 1.44 = 2.27 °C/W with one. That is 3.4 times better, so the current gain is √3.4 = 1.85. [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), table 3 and section 4.3.2. Measured.
- The same team found passive heatsinks bonded to plastic insufficient (section 2.3).
- Potting the winding in heat-conducting resin lowered stator temperature by 15 % at 10.5 W and 38 % at 20 W. [Zhu and Gregg](https://locolab.robotics.umich.edu/documents/ZhuGregg-TMECH2021.pdf), section III-B. Measured.

**When it fails.** If the bottleneck is winding to stator, a better heatsink helps little. The frame may also be warm already: a neighbour motor, drive or brake on the same plate shares the path.

**Strength: strong.** One maker and two measured actuators agree.

**Our joint.** The motor's 40 A figure is for still air. Its heat path in our frame is unknown, and [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) says so.

**Check in an hour (hardware, unloaded bench motor).** Pass a small known DC current through two phases until steady. Compute the temperature from the change in resistance. Repeat on the real mounting plate.

## 3. A holding brake needs 1.6 times the load at its worst

**Rule.** Worst-case brake torque >= 1.25 x test torque, and test torque >= 1.3 x load torque. Together: 1.3 x 1.25 = 1.63 times the load. Worst case means after the tolerance and the heat reduction.

**Why it works.** Friction varies with temperature, wear, moisture and running-in. A brake that cannot pass a test above the load cannot be shown to hold the load.

**Evidence.**
- mayr gives test torque above load x safety factor (1 to 1.3), and minimum brake torque above 1.25 x test torque. [Static brake test](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), page 1.
- The German accident insurers ask for a test at 1.3 times the load, at the latest after about 8 hours or one shift. [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), table 2, items 2.2 and 2.3 (numbers read in the German original; the link gives the English translation). This is industrial guidance for gravity-loaded axes; it does not certify our robot.
- mayr takes off 10 % above 60 °C, 20 % above 80 °C and 30 % above 100 °C. It calls nominal torque very likely but not guaranteed. [B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf), page 15.
- A US trade guide independently suggests about 50 % above the worst holding torque. [Machine Design](https://www.machinedesign.com/technologies/choosing-servomotor-brakes)†.

**Our joint, by hand.** Needed: 17.3 x 1.63 = 28 N·m at the joint. Available, if gear loss is ignored: 4 x 15 = 60 N·m nominal and 42 N·m above 100 °C. It passes on paper.

**When it fails.** Oil, grease or water on the lining: the maker says the torque is then lost (page 13). A brake on the motor side also holds nothing if the gear breaks. A passed static test does not prove stopping distance (DGUV, section 4).

**Strength: strong for the need, medium for the exact factor.** The 1.25 comes from one brake maker, which takes its 1.3 from the insurers.

**Add the fall during the delay.** While the brake closes, the load accelerates. Our joint: 17.3 N·m / 0.308 kg·m² = 56 rad/s². In 32 ms from 3 rad/s it moves 3 x 0.032 + 0.5 x 56 x 0.032² = 0.125 rad, or 50 mm at 0.4 m, before full braking.

**Check in an hour.** Put load, hot brake torque and 1.63 in one table row per joint.

## 4. Size gear and flange for the strongest brake

**Rule.** Use the brake's upper torque, times the ratio, as a load on the gear, shaft and flange. For this brake family the upper limit is nominal + 75 %.

**Why it works.** Brake makers guard the lower limit, because that is what holds. The upper limit lands on your gear teeth. A bigger brake "for safety" can therefore break the drivetrain.

**Evidence.** Tolerance of +75 %: mayr B.8981.EN, page 15, note 1. Maker's specification. maxon separates continuous, intermittent and overload gear torque; intermittent means up to 1 second and 10 % of the cycle. [maxon gear terminology](https://support.maxongroup.com/hc/de/article_attachments/360009582419), items 5, 6 and 15.

**Our joint, by hand.** 4 x 1.75 x 15 = 105 N·m at the output, against 17.3 N·m of load. PARTS already rejects a flange that fails at 75 N·m.

**When it fails.** It overstates the load when rotor inertia sits on the brake side of the gear, since the brake then stops the rotor without the teeth. It understates it if play lets the parts hit, or if an outside blow arrives while the brake is closed.

**Strength: medium.** The tolerance is solid. The design rule is our direct inference.

**Check in an hour.** Multiply three numbers and compare with the gear's short-time rating.

**Also check the stop itself.** Size 80 allows 200 J per stop, up to 10 in a row. Its dynamic torque is 15 % lower from 2,500 to 4,000 rpm, and 30 % lower up to 5,500 rpm (page 16). Our joint at 10 rad/s stores 0.5 x 0.308 x 10² = 15 J, plus what gravity adds.

## 5. Use the lowest ratio that passes the heat check

**Rule.** Rotor inertia felt at the joint is rotor inertia x ratio². Compute it for every joint, and stop raising the ratio once rule 1 passes.

**Why it works.** This inertia resists fast moves and hits hard in a collision, even with the drive off. A robot with a light rotor and a 160:1 gear had 0.085 kg·m² per joint. The MIT Cheetah had 0.010 kg·m² with a rotor 91 times heavier in inertia and 5.8:1.

**Evidence.**
- [Wensing and others, 2017](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf), section III-C and the leg comparison. Their advice: the largest gap radius that fits, and the smallest ratio that meets the torque. Calculated from models; the robot itself was built.
- [Modern Robotics, 8.9](https://modernrobotics.northwestern.edu/nu-gm-book-resource/8-9-actuation-gearing-and-friction/)†. Textbook.
- Pendulum impact: a 5:1 arm gave 124 N peak and a commercial cobot 208 N. AthenaZero, "Effective Mass Analysis"†. Measured.

**Our joint, by hand.** 5.69e-4 x 15² = 0.128 kg·m², next to 0.18 for the link. The rotor side is 42 % of the total. Rotor inertia is an estimate in our model.
For pure acceleration the best ratio is √(0.18 / 5.69e-4) = 17.8. The peak is flat: a ratio wrong by a factor of 2 still gives 80 % of the best acceleration. So 15:1 needs no fine tuning, and impact or heat should decide.

**When it fails.** Joints that mostly hold: there heat favours a higher ratio. Slow arms that never touch anything lose little from high inertia.

**Strength: strong** for the square law, **medium** for "lowest ratio", which depends on the task.

**Check in an hour.** One spreadsheet column: rotor share of total joint inertia.

## 6. Give braking energy a place to go

**Rule.** Before any fast stop, compare the moving energy with what the bus capacitors can take: `0.5 x C x (Vmax² - Vnow²)`. The rest needs a battery with room, a resistor, or the motor winding.

**Why it works.** A braking motor is a generator. With no path out, the energy raises the bus voltage.

**Evidence.**
- mjbots warns that voltage can rise without bound and destroy transceivers or power transistors. It counts a battery as protection only below about 75 to 80 % charge. For sharp regeneration without such a battery it advises at most 8 cells. [moteus electrical setup](https://mjbots.github.io/moteus/guides/electrical-setup/), "Regenerative braking safety", read in our vendor copy. Maker's guidance.
- Low-voltage drive capacitors are usually sized for noise, not energy storage. [Novanta](https://novanta.com/robotics-automation/?p=4129)†. Maker's guidance.
- RoboteQ describes the same reversal of current. Application note AN70614, pages 1 to 6 (local copy, not published here).

**Our joint, by hand.** From 37.8 V to the x1's 54 V limit, each 1,000 µF takes 0.5 x 0.001 x (54² - 37.8²) = 0.74 J. The 15 J of rule 4 would need about 21,000 µF.
Our pack has 9 cells, one more than the maker's advice for the case without a battery that can take charge.
Opening the supply branch creates exactly that case. The stop board's clamp must take the energy, or the brake must.

**When it fails.** At low speed the winding burns all of it. Our joint lowering 17.3 N·m makes less than its 7 W of copper heat below 7.0 / 17.3 = 0.40 rad/s. The energy check is also silent about speed: a slow clamp can be too late even if it is big enough.

**Strength: strong.** Physics and three makers.

**Check in an hour.** Add the energy of all joints that can stop together. Then read `servo.max_voltage`, `servo.flux_brake_margin_voltage` and `servo.max_regen_power_W` from the drive's configuration.

## 7. Limit current by a heat model, not by a case sensor

**Rule.** Above continuous current, estimate winding temperature from I²R with at least two time constants (winding and body). Use the sensor to correct the model, not to replace it.

**Why it works.** The winding is light and heats in seconds. The body is heavy and follows minutes later.

**Evidence.**
- In a modelled 60 mm motor at 4 times torque, the winding reaches 130 °C in about 25 s while the case is near 30 °C. [Machine Design](https://www.machinedesign.com/archive/why-servomotor-temperature-sensors-can-give-misleading-readings)†. Model, which its author says fits experiments.
- Even at steady rated power the case was 30 °C cooler than the winding. Same page.
- maxon lists separate winding and motor time constants, and says the motor reacts far more slowly. DC motor terminology, lines 19 and 20.
- The 3D-printed actuator had 15.9 J/°C in the winding and 146 J/°C in the body. Its model allows 22 A for 2 s, but 9.2 A for 20 s. arXiv 2202.12395, table 3 and figure 4. Model fitted to measurements.

**When it fails.** A model does not know about a blocked fan or a hot neighbour. After a power cut it also forgets that the motor was hot, unless it restarts from a sensor or a pessimistic value.

**Strength: medium to strong.** Three sources agree on the effect; the numbers are for other motors.

**Check in an hour.** Find where the motor's sensor sits. Compute the winding's heating rate: watts divided by J/°C.

## 8. Compare motors by inertia over Km squared

**Rule.** Km is torque per square root of heat: `Kt / √R`. For a geared joint compare `J / Km²`. Lower is better, and the gear ratio cancels out.

**Why it works.** A ratio N raises Km by N and inertia by N², so the quotient belongs to the motor alone. Winding a motor for a different voltage changes Kt and R together, so Kt alone says little about heat.

**Evidence.** Two popular robot motors measured 0.67 ms and 2.3 ms, a factor of 3.4. The better one had the much smaller gap radius (14.6 against 40.8 mm). [Urs and others](https://arxiv.org/pdf/2202.12365), table 1 and equation 10. Measured.

**Our motor, by hand.** 5.33e-4 x 0.024 / 0.083² = 1.9 ms. The inertia is an estimate, and makers define R and Kt differently, so do not rank it against the two above yet.

**When it fails.** It ignores mass, cooling, gear loss and price. A motor that wins may need a second gear stage, which costs play and friction. The authors tested one motor, not a family.

**Strength: medium.** Sound algebra and one measured comparison. It corrects the popular "largest diameter wins" of rule 5's source.

**Check in an hour.** Compute it for each shortlisted motor from four datasheet values.

## 9. A gear is worse backwards than forwards

**Rule.** For a simple gear-friction model, backward efficiency is about `2 - 1/forward`. So 80 % forward gives 75 % backward, 70 % gives 57 %, and 50 % gives a gear that cannot be back-driven.

**Why it works.** Say friction costs a torque L at a load T. Lifting needs T + L, so forward efficiency is T / (T + L). Driven backwards, only T - L comes through, so backward efficiency is (T - L) / T. Eliminating L gives the rule.

**Evidence.** [Sim and Ramos](https://arxiv.org/pdf/2011.02506), equation 15 and figure 5. The short form is our simplification for large ratios. Calculated. maxon adds that catalogue efficiency is a maximum at full continuous torque, and is much lower at small loads. Gear terminology, item 7.

**What it changes.** Friction helps the motor hold a load and hurts it when lifting. It also hides outside force from the motor current. A model with one efficiency gets lifting, holding and falling wrong in different directions.

**When it fails.** At light load, seals and grease dominate and no fixed percentage works. Friction at rest also differs from friction in motion. Never count on friction as a brake.

**Strength: medium.** Clear theory and a maker's note; no measured pair of efficiencies was opened here.

**Check in an hour (hardware, light test weight, no one near).** Record the current while slowly lifting and then slowly lowering. Half the difference is friction; the mean is the load.

## 10. Measure the torque constant

**Rule.** Treat `torque = Kt x current` as good to about 10 % until you have measured it. Keep "estimated torque" and "sensed torque" as separate words.

**Why it works.** Magnets weaken as they warm, iron saturates at high current, and makers define Kt in different ways.

**Evidence.**
- One motor gave 0.105 N·m/A from torque and 0.094 V·s/rad from voltage, which should be equal: 12 % apart. Urs and others, section 5.2. Measured.
- A 7:1 actuator's constant varied by up to 11 % with test conditions. Zhu and Gregg, torque constant test. Measured.
- Past saturation the torque per amp falls, and further up the magnets are damaged. Wensing and others, figure 7.
- Magnets lose 1 to 10 % per 100 °C reversibly, and motor ratings can vary by 20 %. Allient†. Maker's guidance.

**When it fails.** With a torque sensor at the output the rule is not needed. At low torque, gear friction is the larger error (rule 9).

**Strength: medium.** Two measured motors and two supporting sources.

**Check in an hour (hardware, bare motor).** Spin it with a drill, and record line voltage and speed on an oscilloscope. Convert with the maker's own definition. This gives the voltage constant only, not saturation.

## Rules we rejected

| Rule heard | Why not |
|---|---|
| "Match load and rotor inertia 1:1." | The peak is flat (rule 5), and 1:1 ignores gravity, heat and impact. We could not open the main paper against it (Kollmorgen timed out). |
| "Keep the inertia ratio under 10:1." | Makers disagree by ten times: AMC says 10:1†, [Oriental Motor](https://blog.orientalmotor.com/motor-sizing-basics-part-2-load-inertia)† allows 50:1 with automatic and 100:1 with manual tuning. Stiffness and play decide. Folklore as a number. |
| "The largest diameter always wins." | A good first guess, but one measured small motor beat the usual large one (rule 8). In Wensing's ideal case, equal mass and torque give equal reflected inertia at any radius. |
| "Continuous torque is 25 to 30 % of peak." | Only secondary pages. Machine Design† gives peak-to-continuous of 2:1 to 5:1, and one of 7.2:1. Use the motor's own numbers. |
| "Insulation life halves per 10 °C." | Widely repeated, and AMC† repeats it. We opened no original test. It also predicts life, not a safe limit. |
| "Regeneration will extend battery life usefully." | Not tested here. For design, treat braking energy as a voltage problem first (rule 6). |
| "Stopping with a holding brake is always wrong." | Too broad. The mayr sheet permits a limited number of emergency stops (page 19) and gives joules and counts (page 16). As a routine stop it is wrong. |
| "Friction in a high-ratio gear can replace a brake." | High loss does help hold a load (Sim and Ramos), but it changes with load, wear and temperature. No source guarantees it. |

## What we could not find or open

- **Heat in one phase at standstill.** Three searches (stall torque derating, locked rotor with field-oriented control, one phase carrying the peak) found no maker's page with the factor of 2. The arithmetic: at the worst angle the phases carry I, -I/2 and -I/2. Phase heat is then I²R against an average of I²R/2.
- **Two MIT papers** (the 2015 efficiency paper and the 2018 low-cost actuator thesis): the library site refused automated reading, so nothing here rests on them.
- **Three saved files are not PDFs:** `motor_maxon_p329.pdf`, `motor_maxon_dt85m.pdf` and `SEW_19290411_brakes.pdf` in `docs/datasheets/library/` could not be read as PDF. Pages that cite the local copies should be checked.
- **How often to rub a brake that only holds.** One maker says such a lining must be reactivated regularly. [INTORQ BFK458](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf), section 3.5. That section gives no interval.

## Experiment cards

**Card 1. Does a static hold overheat one phase?**
Why: rule 1 may be up to 2 times too kind to a joint parked at a bad angle.
Method: split the existing heat model into three phase windings with shared iron. Hold 13.9 A at the worst and best rotor angle.
Expected by hand, cold: 13.9² x 0.024 = 4.6 W in the worst phase, against 7.0 / 3 = 2.3 W average.
Would change our minds: less than 5 °C between phases, which would mean the iron evens it out.
Load: light. Priority: high.

**Card 2. What is the real heat path?**
Why: every continuous-torque claim rests on it.
Method: known DC current into the mounted, unloaded motor; temperature from resistance.
Expected by hand: with R_th unknown, only a relation: 9.3 W at 5 °C/W would give 46 °C of rise. The 5 is an example, not an estimate.
Would change our minds: above about 8 °C/W, where 9.3 W already gives 75 °C of rise.
Load: hardware. Priority: high.

**Card 3. How much energy returns when a branch is cut in motion?**
Why: rule 6 says the capacitors cannot take it.
Method: use the existing joint model at 10 rad/s, cut the branch, and log the bus voltage and clamp energy.
Expected by hand: at most 15 J plus gravity's work, less copper and gear losses.
Would change our minds: a bus peak under 45 V with the clamp removed.
Load: heavy. Priority: medium. First check whether an existing study already answers it.

## Project files these rules touch

- `independent/commercial/joint/outside/PARTS.md`: rules 1, 2, 4 and 5 (heat path, rotor inertia, flange).
- `docs/independent-commercial/topics/VIRTUALJOINT.md`: rules 1, 3, 7 and 9.
- `docs/independent-commercial/topics/REGEN.md` and `ROBOTSTOP.md`: rule 6.
- `docs/independent-commercial/topics/LEGRATIO.md` and `GEARING.md`: rules 1, 5 and 8.
