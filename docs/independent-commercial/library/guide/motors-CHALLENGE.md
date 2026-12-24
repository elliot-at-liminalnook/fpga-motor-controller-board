# Motors and actuators: challenge of collectors A and B

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Verdict: the physics in both lists holds at our size. None of the 20 rules is rejected outright, but 12 need a condition, and some "strong" labels rest on one author.**
The most useful corrections are these:

1. A brake with 1.6 times the load holds, but stops badly. Holding and stopping need separate numbers.
2. A 30-minute heat test can end too early. Run until the temperature is flat.
3. At standstill one phase can carry the full peak current. A drive maker does say so; collector A could not find one.
4. The x1 firmware does not limit by motor temperature until you switch that on, and its default over-voltage limit is above the board's documented range.

Written 2026-12-23 from reading and hand arithmetic. We ran and measured nothing.
"Our joint" figures are model inputs, estimates or our simulation, never measurements.
PDFs were read as extracted text. Pages marked † were read through a page reader that summarises.
Rule A3 means rule 3 in [motors-A.md](motors-A.md); B3 means rule 3 in [motors-B.md](motors-B.md).

## Verdicts

| Rule | Verdict | Condition or reason | Strength after challenge |
|---|---|---|---|
| A1 size by holding heat | keep | Add the one-phase case at standstill | strong |
| B1 run the real task 30 min | keep with condition | Run until flat, not for a fixed time | strong idea, weak number |
| A2 heat path before rating | keep | "Up to 80 %" is a best case for one resistance | strong |
| B10 fan is part of the rating | keep | The 3.5 times gain is for a plastic housing | strong |
| A3 brake at 1.6 times the load | keep with condition | Holding only; calculate the stop separately | strong for 1.3, medium for 1.25 |
| B7 test the brake at 1.3 times | keep with condition | Same guidance as A3, so not a second source | strong for vertical axes |
| A4 gear sized for strongest brake | keep with condition | Compare with the gear's emergency rating | medium |
| B3 still-load rating is void in shock | keep with condition | Say "not proven", not "void" | strong warning, medium cure |
| A5 lowest ratio that passes heat | keep with condition | Joints that move fast or get hit | strong square law |
| B9 ratio from heat first | keep; merge with A5 | Joints that hold | strong square law |
| A6 and B2 place for braking energy | keep; merge | Add firmware settings and the cut-branch case | strong |
| A7 and B5 no case sensor alone | keep; merge | Main numbers come from one author's model | strong effect, medium numbers |
| A8 compare J / Km² | keep with condition | Our figure is 2.8 ms, not 1.9 ms, by A's own heat formula | medium |
| A9 gear worse backwards | keep with condition | Our small example gives a second check | medium |
| A10 and B6 measure torque per ampere | keep with condition | Two motors stayed straight; loss is not universal | strong to measure, weak as "10 %" |
| B4 stop with motor, hold with brake | keep with condition | Needs a dead-drive path and planned lining care | strong |
| B8 no set screw in the torque path | keep with condition | One builder only | medium |

For a list of about 50 rules, these 20 merge into about 12.

## Are the sources independent?

- **Heat stops robots (A1, B1).** A and B share the same Unitree A1 paper. B already counts its two A1 papers as one source. Valkyrie and AthenaZero are separate teams, so three groups remain. That is still strong.
- **Case sensors lag (A7, B5).** The two Machine Design pages are one 2010 series by one consultant, Richard Welch. Count them once.
- **The 1.3 brake factor (A3, B7).** mayr's sheet cites the German accident insurers for it. That is one origin, not two.
- **The fan result (A2, B10).** Both use the same printed actuator. The ODrive rating is a second, unmeasured source.
- **J / Km² and the 12 % constant gap (A8, A10).** Both come from the same motor and the same team, which also built the printed actuator.
- **Braking energy (A6, B2).** moteus, ODrive, Novanta and RoboteQ are truly separate makers.

## Rule by rule

### A1 and B1: holding heat

**The sources say it.**
- AthenaZero names overheating under sustained static load as its foremost limit, with 5:1 at the shoulder. [Paper](https://arxiv.org/html/2609.19194)†. Authors' report.
- The A1 stopped after about 7 minutes with a 3 kg load. [Paper](https://arxiv.org/html/2603.01631v1)†, section IV-B. Measured on hardware.
- Valkyrie heated its stance leg in under two minutes. [Paper](https://arxiv.org/pdf/1902.00187), experiment section.

**Two corrections.**
- Valkyrie's 75 °C was a deliberately low warning level; the paper says its actuators can run to 90 °C. It shows fast heating, not failure.
- Valkyrie uses harmonic drives, a high-ratio gear type. So a high ratio does not by itself cure holding heat.

**B1's 30 minutes can be too short.** The international motor standard runs a continuous test until thermal equilibrium, defined as a change of no more than 2 K per hour. [IEC 60034-1:2010](https://law.resource.org/pub/us/cfr/ibr/inc/iec/iec.60034-1.2010.pdf), the definition before 3.26, and 8.7.1.
- *A case where 30 minutes fails, by hand:* the printed actuator without a fan has 6.68 °C/W and about 138 + 18 = 156 J/°C. Its time constant is 6.68 x 156 = 1,040 s, or 17 minutes. After 30 minutes it has reached only about 82 % of its final rise. Values: [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), table 3.
- *A case where it works:* another actuator was steady after 30 minutes, at about 80 °C on the stator. [Zhu and Gregg](https://locolab.robotics.umich.edu/documents/ZhuGregg-TMECH2021.pdf), "Continuous Operating".

**Better rule:** run until the hottest joint changes less than 1 K in 30 minutes, or extrapolate the curve.

**At our size.** 13.9 A against a 40 A free-air rating leaves room even with the one-phase penalty below. The heat path in our frame is still unknown.

### A2 and B10: heat path and fan

**Confirmed.** maxon's text says a metal-flanged motor's housing-to-air resistance can fall by up to 80 % on a metal mount. [maxon terminology](https://support.maxongroup.com/hc/de/article_attachments/360009568900), lines 17 and 18. It applies to that one resistance, not to the total.

**Small difference explained.** A says 3.4 times and B says 3.5 times. Table 3 gives 7.77 / 2.27 = 3.4; the paper's text rounds to 3.5.

**Where it fails.** The large fan gain comes from a plastic housing, where air is the only good path. A metal mounting plate gave the Open-Source Leg motor only 16 %. [Azocar and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510)†.
So do not expect 1.85 times the current from a fan on a metal frame.

**At our size.** ODrive lists 40 A free air and 60 A forced air, and says the figures are approximate and depend on cooling. [Motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html)†. No test mount is given.

### A3 and B7: brake margin

**The arithmetic is right:** 1.3 x 1.25 = 1.63. mayr's sheet writes the safety factor as 1 to 1.3, so 1.63 is the top of its range. [Static brake test](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), page 1.
The insurers' text does say 1.3 times the load, at the latest after 8 hours or a shift. [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), table 2, items 2.2 and 2.3.

**Where the rule misleads: stopping.** Gravity uses up brake torque, so only the surplus slows the arm. mayr warns of this too (B.8981.EN, section 6.5).
By hand, our joint starts at 3 rad/s and reaches 3 + 56 x 0.032 = 4.8 rad/s while the brake closes:

| Brake torque at the joint | Slowing | Extra angle after closing | At 0.4 m |
|---|---|---|---|
| 28 N·m (1.63 times load) | (28 - 17.3) / 0.308 = 35 rad/s² | 4.8² / (2 x 35) = 0.33 rad | 130 mm |
| 42 N·m (ours, hottest) | 80 rad/s² | 0.14 rad | 58 mm |
| 60 N·m (nominal) | 139 rad/s² | 0.083 rad | 33 mm |

Add about 50 mm for the closing delay in every row (rule A3). Gear loss and play are ignored.

**Better rule:** hold with 1.6 times the load, then calculate stopping distance with the weakest, hottest brake.

**Test detail both missed.** mayr allows 5° of rotor turn for friction to build up, plus play and flexing. At 15:1 that is 0.33° at the joint. A test that fails on the first movement gives false alarms.

**At our size.** The guidance covers vertical machine axes, not legged robots. Our brake passes on paper.

### A4 and B3: gear strength

**A4's 105 N·m is the slip limit, not the usual gear load.** Part of the brake torque stops the rotor and never crosses the teeth. A gear engineer's article makes the same point for motor torque. [Gear Solutions](https://gearsolutions.com/features/precision-planetary-servo-gearheads/)†.
- *By hand, rigid parts:* slowing is (105 - 17.3) / 0.308 = 285 rad/s². The gear carries 0.18 x 285 + 17.3 = 69 N·m.
- Our simulation, which includes play and flexing, gives 84 N·m ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)).
- Use 105 N·m for sizing. A blow from outside against a closed brake can reach it.

**B3's "void" is too strong.** REV says shock can break the gearbox within its still-load limits. [Load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings)†. The rating still gives an upper bound.
REV's figures are breaking loads, with no safety factor. The 5:1 stage broke at 240 N·m, so our 105 N·m leaves a factor of 2.3 before shock and wear.

**The soccer robot cure transfers poorly.** Its penalty started at 5 N·m, on small robots. [arXiv 2304.13653](https://ar5iv.labs.arxiv.org/html/2304.13653)†. It says "rarely broke", with no count.

**User reports.** The [thread](https://www.chiefdelphi.com/t/maxplanetary-durability/522225)† gives no ratio or torque. It supports adding an output support, nothing more.

### A5 and B9: gear ratio

**These two seem to disagree, but do not.** A5 is for joints that move fast or get hit. B9 is for joints that hold. Merge them:
"Raise the ratio until holding heat passes, then stop."

**Confirmed.** 160:1 gave 0.0852 kg·m² and 5.8:1 gave 0.0102 kg·m². [Wensing and others](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf). The first figure was calculated from an assumed rotor, and gear inertia was left out.
That paper also calls its result a guiding principle that breaks down for extreme shapes.

**Limit of B9's article.** [Mikroniek 2023-2](https://www.dspe.nl/wp-content/uploads/2023/04/Mikroniek_2023-2_-_Inertial_match1.pdf) treats the match as a guideline, not a fixed rule. For a constant load it suggests a counterweight or spring instead of only a ratio change.

**Counter-example to "just add ratio".** A single 10:1 planetary stage is weaker than a 5:1 stage of the same size (see missed rule 4).

**At our size.** 15:1 from two stages is sound. Rotor inertia is still an estimate, so the 42 % share is too.

### A6 and B2: braking energy

**Confirmed.** moteus advises at most 8 cells for sharp braking without a battery that is always attached. [Electrical setup](https://mjbots.github.io/moteus/guides/electrical-setup/)†.
The ODrive user's 4.7 Ω resistor and the rise to 37 V are as reported. [Thread 6638](https://discourse.odriverobotics.com/t/odrive-cuts-out-when-braking/6638)†. The second dead ODrive (thread 8564) has no known cause, so do not use it as evidence.

**Settings both collectors left out** (code reading, `bldc_servo_structs.h` and `moteus_hw.h` in our vendor copy):

| Setting on the x1 | Default | Consequence |
|---|---|---|
| `servo.max_voltage` | 56 V | Above the documented 10-54 V range |
| `servo.flux_brake_margin_voltage` | 3 V | Burning energy in the winding starts at 53 V |
| `servo.max_regen_power_W` | off | No limit on power sent back |

moteus advises `max_voltage` at least 5 V above the highest supply voltage. For 37.8 V that is 42.8 V or more.
A value between about 43 V and 54 V fits both limits. The exact choice needs a test.

**Where it fails.** mjbots says winding burn works only until a current or voltage limit is reached; the rest still goes to the bus. [Post](https://blog.mjbots.com/2026/06/11/limiting-the-maximum-regen-power-in-moteus/)†.

**B's 207 W is right as a sum** (17.28 x 12). It applies to a long fall at constant speed. A short stop is an energy question: about 15 J for our joint.

**At our size.** With 24 joints on one battery, other joints use some of the returned power. That help vanishes when the stop board cuts one branch. The cut branch is the design case.

### A7 and B5: case sensor

**Confirmed, with a caution.** Welch gives 25 s to 130 °C at 4 times torque, with the case near 30 °C. [Machine Design](https://www.machinedesign.com/sensors/recognizing-motor-temperature-sensor-limitations)†. These are model outputs; he says tests support the model.

**Independent support neither collector used.** REV held motors locked until they failed. A small NEO 550 survived 220 s at 20 A, but failed after about 27 s at 40 A and 5.5 s at 60 A. REV notes that its temperature reading lags the coil. [Locked-rotor test](https://docs.revrobotics.com/brushless/neo/locked-rotor-testing)†. Measured on a much smaller motor than ours.

**The limit "2 times" is Welch's.** It is a sensible trigger, not a constant of nature.

**At our size.** 13.9 A is about a third of the 40 A rating, so holding is slow heating. The rule matters at 80 A, which ODrive allows for only 3 s.
`servo.enable_motor_temperature` is off by default in moteus (code reading). The motor's sensor does nothing until it is wired, enabled and given a fault temperature.

### A8: inertia over Km²

**The source says it,** with 0.67 ms against 2.3 ms. [Urs and others](https://arxiv.org/pdf/2202.12365), table 1.

**Two limits.**
- The two values were not measured by one team on one rig. The second motor's data come from an earlier paper.
- One motor is frameless and the other includes bearings and housing, as the paper notes.

**A's number for our motor needs fixing.** Rule A1 uses heat = 1.5 x I² x R, with peak phase amps. Then Km² = Kt² / (1.5 R) = 0.083² / 0.036 = 0.191, and J / Km² = 5.33e-4 / 0.191 = **2.8 ms**, not 1.9 ms.
Fix one definition of Km before ranking motors. The inertia is still an estimate.

**At our size.** For a joint that mostly holds, Km per kilogram and price matter more than this number.

### A9: gear worse backwards

**The source says it:** backward efficiency is always the smaller one, and reaches zero near 50 % forward. [Sim and Ramos](https://arxiv.org/pdf/2011.02506), equation 15. Calculated.

**Check against published values.** A 1:102 gear reached 89.9 % forward and 89.2 % backward. [Review of robot gearboxes](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00103/pdf), "The Bilateral Drive". The rule predicts 2 - 1/0.899 = 88.8 %. That is close, but at such high efficiency almost any formula would fit.

**Where it fails.** At light load, fixed friction dominates. The same review says average strain-wave efficiency drops below 40-50 % in changing robot use.
One 9:1 actuator needed two friction terms: 0.37 N·m fixed plus 8.8 % of torque. [arXiv 2110.01562](https://arxiv.org/pdf/2110.01562), equation 3. That two-term form is the better model for a simulation.

### A10 and B6: torque per ampere

**Measured loss exists:** 0.147 falling to 0.125 N·m/A at 20 A on one actuator (same paper).

**Counter-examples.** Zhu and Gregg measured a straight line from 0 to 35 A. The U8 motor was also fitted with a straight line. [Lee, Pan and Rouse](https://par.nsf.gov/servlets/purl/10297861).

**Not every gap is saturation.** The 12 % gap between 0.105 and 0.094 was blamed by its authors on an imperfect voltage waveform. The StaccaToe paper gives no figure in its text and no cause. [Paper](https://arxiv.org/html/2404.05039)†. The mjbots post gives no numbers either.
So B6's "three groups measured it" means one with a clear published number.

**Better rule:** measure at 25, 50, 75 and 100 % of the current you will use. State whether amps are peak or RMS.

**At our size.** ODrive gives phase-amplitude (peak) amps for 0.083 N·m/A. No curve at high current is published there.

### B4: stop with the motor, hold with the brake

**Confirmed.** The insurers prefer a controlled stop where the risk assessment permits (table 2, item 1.6). mayr excludes cyclic stopping (section 6.1). Epson's page gives about 2 years at 100 uses a day. [Manual](https://www.manualslib.com/manual/1284827/Epson-Rc90.html?page=34)†.
A fourth maker agrees: Beckhoff calls its brake unsuitable for service braking and allows up to 2,000 emergency stops. [AM8100](https://infosys.beckhoff.com/content/1033/am8100/1333496971.html)†.

**The side effect.** A brake that never slips can lose its friction. INTORQ says a pure holding brake's lining must be reactivated regularly. [BFK458](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf), section 3.5. mayr lists braking in motion as a remedy after a failed test (static test sheet, page 2).
So plan rare, counted rubs. Ask the brake maker for the energy and interval; none is published in these sheets.

### B8: no set screw

**The source says it:** a 4 mm shaft, about 1 N·m, repeated loosening. [mjbots](https://blog.mjbots.com/2019/01/11/pinions-set-screws-and-glue/)†.

**The cure is unproven.** The post says jumping resumed after gluing, and gives no life. Glue also weakens with heat; the limit for the chosen product must be read from its datasheet.

**At our size.** 1.15 N·m of steady load on an 8 mm shaft is a smaller surface force than in the post (290 N against 500 N). The strongest brake adds 7 N·m, or 1,750 N, and that is the real case.
Our planned shaft is keyed. A key carries torque by shape, but play in the key can still hammer it loose.

## Strong rules both missed

### 1. At standstill, allow for one phase carrying the full peak current

- **Rule:** for long holds, keep current below about 0.7 times the continuous rating unless the maker states a locked-rotor value.
- **Why:** at the worst angle one phase carries I and the others I/2. That phase makes twice the average phase heat. Equal heat then needs 1 / √2 = 0.71 of the current.
- **Evidence:** SEW says a stationary field can put a direct current equal to the sine peak through the power stage, and singles out output below 3 Hz. [MOVI-ONE derating](https://download.sew-eurodrive.com/download/html/33348626/en-EN/55360635147.html)†. Maker's guidance, about drive transistors. The winding part is our arithmetic.
- **Fails when:** the joint sways enough to share the heat, or the iron spreads it.
- **Our joint:** 40 x 0.71 = 28 A, still twice the 13.9 A needed. The drive's transistors need the same check.
- **Strength:** strong for the drive, medium for the winding.
- **Check:** hold a small current at several rotor angles on an unloaded bench motor. Compare phase temperatures.

### 2. Keep the angle error under 10 electrical degrees

- **Rule:** electrical error = mechanical error x pole pairs. Ten electrical degrees costs 1.5 % of torque; 40 costs 23 %; 90 leaves none, and beyond that the torque reverses.
- **Why:** useful torque follows the cosine of the angle error.
- **Evidence:** on a 20-pole motor, 1° of mounting error costs 1.52 % and 3° costs 13.4 %. [KEB](https://www.kebamerica.com/blog/encoder-position-for-permanent-magnet-motors-in-elevator-applications/)†. These match cos 10° and cos 30°.
- **Our joint:** 20 pole pairs, so 1° of slip is 20 electrical degrees (6 % loss). 4.5° leaves no torque.
- **What follows:** glue or clamp the magnet, mark it, and compare the angle offset at each start.
- **Fails when:** the drive finds the angle without a sensor.
- **Strength:** strong. The cosine law is basic physics; one maker's figures agree.
- **Check:** compare the stored offset before and after a loaded run.

### 3. Rate a gear with three numbers, not one

- **Rule:** compare steady load with the nominal rating, repeated peaks with the acceleration rating, and rare brake stops with the emergency rating.
- **Evidence:** one 5:1 servo gear size lists 50, 70 and 170 N·m for the three. GAM gear catalogue, local copy `docs/datasheets/library/gam-gear-catalog.pdf`, first planetary table. maxon likewise separates continuous, intermittent (1 s, 10 % of the cycle) and overload torque.
- **Fails when:** the maker publishes only a breaking load, as REV does. Then the life at our load is unknown.
- **Our joint:** 17.3 N·m steady and up to 105 N·m in a brake stop. The brake stop sizes the gear.
- **Strength:** strong; two makers.
- **Check:** write three loads and three ratings per joint. Leave blanks visible.

### 4. Avoid a single 10:1 planetary stage

- **Rule:** use 4:1 to 7:1 per stage, and two stages for more.
- **Why:** at 10:1 the centre gear becomes very small.
- **Evidence:** in four of five sizes of the same GAM table, 10:1 gears are rated 25 to 240 N·m where 5:1 gears are rated 50 to 400 N·m. In the largest size both are 600 N·m. REV's 9:1 stage broke at 180 N·m against 240 N·m for 5:1. Gear Solutions† gives the reason and advises against 10:1.
- **Fails when:** torque is low, or the added play and friction of a second stage hurt more.
- **Our joint:** 3:1 with 5:1 follows this rule.
- **Strength:** strong; three separate sources.
- **Check:** read one catalogue table.

### 5. Design the load path for twice the static load

- **Rule:** the parts that carry a hanging load should survive static and dynamic stress at double the load.
- **Evidence:** DGUV FBHM-005, table 2, item 1.1. Both collectors cite this document but not this item.
- **Fails when:** the brake load is higher. Ours is: 2 x 17.3 = 35 N·m against 105 N·m.
- **Strength:** medium. One body, written for vertical machine axes.
- **Check:** one spreadsheet column per joint.

## What was not checked

- Not read in full: Machine Design's brake article (page reader only), RoboteQ's regeneration note beyond a keyword search, and the Kollmorgen pages (access refused).
- Kollmorgen appears in search results as advising 30 % brake surplus for vertical axes. We could not open the page, so it is **unverified**.
- A's "7.2:1" peak ratio was not checked. The Oriental Motor and AMC inertia figures are as A reports.
- No source gave a forward and backward efficiency for a REV gearbox, or a shock limit for it.

## Experiment cards

**Card 1. Which over-voltage setting protects the x1 when a branch is cut?**
- *Why:* the default 56 V is above the documented 54 V.
- *Method:* in the existing joint model, cut the branch at 3 and 10 rad/s with `max_voltage` at 44, 48 and 56 V.
- *Expected by hand:* 1,000 µF takes 0.5 x 0.001 x (54² - 37.8²) = 0.74 J, far below 15 J. The peak follows the setting unless the clamp acts.
- *Would change our minds:* a peak below 45 V at every setting.
- *Load:* heavy. *Priority:* high.

**Card 2. How far does the arm move with the weakest hot brake?**
- *Why:* the 1.6 rule says nothing about distance.
- *Method:* joint model, 42 N·m at the joint, start at 3 rad/s downward.
- *Expected by hand:* 50 mm during the delay plus 58 mm while braking, about 108 mm at the hand.
- *Would change our minds:* under 60 mm or over 160 mm.
- *Load:* light. *Priority:* high. First check whether an existing hot-brake test already answers it.

**Card 3. How long until our motor's temperature is flat?**
- *Why:* it sets the length of every heat test.
- *Method:* small known current in an unloaded, mounted motor; temperature from winding resistance.
- *Expected by hand:* no value; the motor's heat capacity is unpublished.
- *Would change our minds:* flat within 30 minutes, which would support B1's number.
- *Load:* hardware. *Priority:* medium.

## Project files affected

- `independent/commercial/joint/outside/PARTS.md` and `data.py`: Km definition, three gear loads, angle error.
- `docs/independent-commercial/topics/THERMAL.md`: one-phase hold, flat-temperature test, motor sensor setting.
- `docs/independent-commercial/topics/ROBOTSTOP.md` and `STOPBOARD.md`: stopping distance, voltage settings, lining care.
- `docs/independent-commercial/topics/LEGRATIO.md`: merged ratio rule and stage limit.
