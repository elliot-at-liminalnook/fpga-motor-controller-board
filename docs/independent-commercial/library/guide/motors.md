# Motors and actuators: seven rules, checked against our project

**We follow three rules, break one for a stated reason and miss three. The misses are cheap to fix.** Most urgent: with our settings the motor's temperature sensor would read about 15 °C too low.

Written 2026-12-23. Nothing was run or measured. Our joint figures are estimates or simulation. † means read through a summarising page reader.

## 1. Size for the worst steady hold, with your own cooling

- **Rule:** hold at no more than 0.7 times the continuous current. Test until warming is under 2 °C per hour.
- **Why:** holding does no useful work, so winding power becomes heat. At the worst angle one phase makes twice the average heat, and 1/√2 = 0.71.
- **Fails when:** the joint only moves briefly, or the maker gives a locked-rotor rating.
- **Strength:** strong for heat; medium for 0.7, our arithmetic.
- **Sources:** a robot carrying 3 kg overheated a knee in 7 minutes ([paper](https://arxiv.org/html/2603.01631v1)†, IV-B, measured). At standstill, direct current can equal the sine peak ([SEW](https://download.sew-eurodrive.com/download/html/33348626/en-EN/55360635147.html)†, about drives). Our motor: 40 A, free air ([ODrive](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html)†). Steady means 2 K per hour ([IEC 60034-1](https://law.resource.org/pub/us/cfr/ibr/inc/iec/iec.60034-1.2010.pdf), "thermal equilibrium").
- **Check:** 17.3 / (15 × 0.083) = 13.9 A, against 40 × 0.71 = 28 A.
- **OUR STATUS: followed on paper.** `topics/GEARING.md:76` uses the factor 2. The motor's cooling is scaled from another motor (`library/heat/m8325s.md:120`). A 90-minute test is planned (`library/heat/REPORT.md`, card A).

## 2. In bursts, do not trust the case sensor alone

- **Rule:** above twice the continuous current, limit by time or a winding heat model. Check what the sensor really reads.
- **Why:** copper heats in seconds, the case in minutes.
- **Fails when:** current stays below continuous; a correct sensor is then enough.
- **Strength:** strong for the lag, medium for "twice".
- **Sources:** at 4 times torque a winding reached 130 °C in 25 s with the case near 30 °C ([Machine Design](https://www.machinedesign.com/sensors/recognizing-motor-temperature-sensor-limitations)†, model). A small locked motor died in 5.5 s at 60 A ([REV](https://docs.revrobotics.com/brushless/neo/locked-rotor-testing)†, measured).
- **Check:** put known resistors on the sensor input and read the drive.
- **OUR STATUS: missed.** The sensor is enabled (`topics/PACKAGE.md:152-153`), but a real 110 °C reads about 95 °C (`library/heat/REPORT.md`, finding 1).
- **Smallest fix:** set `servo.motor_thermistor_ohm` to about 15,800 and prove it with three resistors. Cost: resistors, not priced. Effort: about an hour (estimate).

## 3. Give braking energy a place to go before the first fast stop

- **Rule:** assume the battery is disconnected. Capacitors take only ½C(V₂² − V₁²).
- **Why:** a braking motor is a generator, so the supply voltage climbs.
- **Fails when:** motion is slow enough for the windings to burn the energy.
- **Strength:** strong.
- **Sources:** moteus advises at most 8 cells for sharp braking, unless a battery that can charge is always attached (`vendor/moteus/docs/guides/electrical-setup.md:104-108`). A 24 V supply rose to 37 V and tripped ([user report](https://discourse.odriverobotics.com/t/odrive-cuts-out-when-braking/6638)†).
- **Check:** 1,000 µF from 37.8 to 54 V takes 0.74 J. Our arm at 10 rad/s holds about 15 J.
- **OUR STATUS: broken for a good reason.** Nine cells give speed on an empty battery (`topics/REGEN.md`). A 1.0 Ω clamp, diodes and a 47.8 V limit compensate (`topics/PACKAGE.md:26,138`). These are untested, so do not buy the pack yet.

## 4. Hold with 1.6 times the load, and calculate the stop separately

- **Rule:** weakest hot brake ≥ 1.25 × 1.3 × load. Test at 1.3 times the load. Stop with the motor when it works.
- **Why:** gravity uses up brake torque; only the surplus slows the arm.
- **Fails when:** the gear breaks and the brake sits on the motor side, or grease reaches the lining.
- **Strength:** strong for 1.3 on vertical machine axes; medium for 1.25, from one maker.
- **Sources:** mayr brake test sheet, page 1, and B.8981.EN, pages 15-16 (`docs/datasheets/`); [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), table 2, items 1.6, 2.2, 2.3 (local copy read).
- **Check:** needed 28 N·m; ours gives 4 × 0.7 × 15 = 42 N·m above 100 °C. From 3 rad/s downwards the hand still travels about 108 mm, by hand.
- **OUR STATUS: missed in the start test.** The brake is strong enough, but `topics/STOPBOARD.md:255` asks for only 1.0 times the load.
- **Smallest fix:** write 1.5 N·m net at the brake (22.5 N·m at the joint), arm hanging, held 1 to 5 s (`library/brakes/SECOND.md`). Cost: none. Effort: minutes, plus code.

## 5. Rate a gear with three loads, including the strongest brake

- **Rule:** compare steady, repeated and emergency torque separately. For the last, use the brake's upper limit, here nominal + 75%.
- **Why:** a stronger brake loads the teeth harder.
- **Fails when:** most brake torque only stops the rotor; it is then cautious.
- **Strength:** strong for three ratings; medium for the brake rule, our inference.
- **Sources:** one 5:1 gear lists 50, 70 and 170 N·m (`docs/datasheets/library/gam-gear-catalog.pdf`, PDF page 5). [REV](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings)† gives still-load limits only and warns that shock can break a gear within them.
- **Check:** 4 × 1.75 × 15 = 105 N·m; REV's output socket failed at 250.
- **OUR STATUS: missed.** The brake load is counted (`joint/outside/PARTS.md`), but `topics/LEGRATIO.md:199-202` sets REV's breaking loads beside another maker's permitted loads.
- **Smallest fix:** a three-load table with "unknown" for REV, plus the steel shaft in `library/gears/SECOND.md`. Cost: shaft not priced. Effort: under an hour for the table (estimate).

## 6. Raise the ratio until holding heat passes, then stop

- **Rule:** doubling the ratio quarters holding heat but makes the rotor feel four times heavier.
- **Why:** both follow the ratio squared.
- **Fails when:** an extra gear stage adds friction and play.
- **Strength:** strong for the squares, medium as a recipe.
- **Source:** the MIT Cheetah authors advise the smallest ratio that meets the torque ([paper](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf), III-C, calculated).
- **Check:** tabulate amperes, watts and inertia for three ratios.
- **OUR STATUS: followed.** 15:1 passes the bad day by 1%, treated as zero; 12:1 waits for measurements (`topics/LEGRATIO.md`).

## 7. Measure torque per ampere up to the current you will use

- **Rule:** test at 25, 50, 75 and 100% of the limit. State peak or RMS amperes; they differ by 1.41.
- **Why:** iron fills with magnetic field, so extra current can add less torque.
- **Fails when:** the motor stays far below that point.
- **Strength:** strong to measure; the loss varies by motor.
- **Source:** one actuator fell 15%, from 0.147 to 0.125 N·m/A at 20 A ([paper](https://arxiv.org/pdf/2110.01562), III-C, fitted to measurements).
- **Check:** blocked joint, torque sensor, short pulses, nobody near.
- **OUR STATUS: followed as a plan.** `topics/LEGRATIO.md:79` demands it before 12:1; heat card F goes to 60 A.

## Rejected

- *Match inertia 1:1:* ignores gravity.
- *Inertia ratio under 10:1:* makers disagree tenfold.
- *Largest diameter wins:* one counterexample.
- *Peak is triple continuous:* time decides.
- *Always gear below 10:1:* suits landing legs only.
- *Capacitors absorb braking:* only about a joule.
- *Gear friction replaces a brake:* it varies.
- *Test for 30 minutes:* may end too early.
- *Compare inertia over Km²:* our inertia is guessed.
- *No set screws:* one builder.
