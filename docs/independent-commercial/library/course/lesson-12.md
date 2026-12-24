# Lesson 12. Motor heat: why standing still is hard

**A motor that holds an arm still does no useful work, so all the power it takes becomes heat. Up to twice the usual share lands in one winding.** On expected values our joint can probably hold its load for ever. With an unlucky motor and gear it may not. Nobody has published this motor's cooling, so both answers are estimates.

*2026-12-23. Hand arithmetic, maker's data and our own simulations. Nothing was built or measured.*

## After this lesson you can

- work out the current and heat needed to hold a load;
- explain why a held motor gets hotter than a turning one at the same current;
- read a "continuous current" rating with the right doubt;
- say why a resting robot should use its brake.

## Words you need

- **Phase:** one of the motor's three windings, the copper coils that make the pull.
- **Peak current:** the top of the current wave in one phase. All motor amps here are peak amps.
- **Thermal resistance, K/W:** how many degrees a part warms for each watt. Lower is better.
- **Expected:** our best guess for every unknown.
- **Bad day:** 10% less torque per amp, 30% more winding resistance and twice the gear friction.

## Three ideas

**1. Torque follows current. Heat follows current squared.** Our motor, the ODrive M8325s, gives 0.083 N·m per amp [1]. Its copper heat is 1.5 × R × I². R is the resistance of one phase, and I is the peak current. Twice the load means four times the heat.

**2. Standing still puts the heat in one place.** While the motor turns, the three phases take turns at the peak. Each averages half of R × I². Stop at the worst angle and one phase carries the full R × I² all the time. That is **twice** its turning share. At the kindest angle the two busiest phases still carry 1.5 times theirs. Total heat stays the same.

**3. Hot copper makes more heat.** Our model adds 0.393% resistance per °C above 25 °C [2]. At 110 °C, the winding limit we chose, the same current makes a third more heat. The maker publishes no winding limit.

## Worked sum: holding the arm

The example load is 17.28 N·m at the joint, with the hand 0.4 m out [2]. The gear is 15:1.

**Current**
- Torque at the motor: 17.28 N·m / 15 = 1.152 N·m.
- Current without friction: 1.152 / 0.083 = **13.9 A**.
- If the motor must also overcome gear friction, our model says **16.1 A** [3]. We use 16 A.

**Heat, with a cold winding (24 mΩ [1])**
- Total: 1.5 × 0.024 Ω × (16 A)² = **9.2 W**.
- Hottest phase, held at the worst angle: 0.024 × 16² = 6.1 W.
- The same phase while turning: 3.1 W.

**Temperature.** The maker does not publish the thermal resistance. We scaled 1.27 K/W by weight from another motor [4]. That figure is for heat spread evenly over the motor.

For a held motor we double it: 2 × 1.27 = 2.54 K/W. This is a cautious limit, because it assumes the hot phase shares no heat with its neighbours. Real phases share the motor's case. Sums from published motors give a factor of 1.1 to 1.6 [5].

- First guess: 9.2 W × 2.54 K/W = 23 °C of rise.
- Warm copper adds a little, so the rise settles near 27 °C.
- In 40 °C air the hottest phase reaches about **67 °C**. Our limit is 110 °C.

**Now the bad day.** The current rises to 20.3 A [3] and the cold resistance to 31.2 mΩ.

- Heat: 1.5 × 0.0312 × 20.3² = 19.3 W.
- The same sum ends near **104 °C**.
- That is under 110 °C, but it still fails. With the settings we planned and a correct sensor, the drive starts to cut current at 90 °C. By 100 °C it allows less than 20.3 A [5].

**Now doubt the cooling.** Another maker's rating, scaled to this motor's weight, gives about 5.7 K/W for the hottest phase [5]. It replaces our 2.54, so do not double it again. Even the expected load then ends at about **110 °C**, with nothing left. So the first test is one motor and its hottest winding.

**What the gear does.** Without it the motor would need 17.28 / 0.083 = 208 A. The maker allows 80 A, for 3 seconds [1].

## The drive gets hot too

The drive is a moteus x1. Its six transistors, the switches that feed the phases, share the heat while the motor turns. Held still, one can take about 40%. Our simulation gives these endless holds at 37.8 V, 40 °C air and 15 kHz switching (15,000 on-off cycles a second) [6]:

| Cooling | Expected | Pessimistic: 1.42 times the drive heat |
|---|---:|---:|
| Maker's 12 V fan | 42 A | 34 A |
| Bare board, still air | 21 A | **16 A** |

- **The bare board is not enough.** A pessimistic board holds 16 A, just the expected need. The bad day needs 20.3 A.
- **With the fan there is room.** We plan 20 kHz, which heats the drive more, so expect less than the table shows.
- **Do not count on this fan to cool the motor.** It blows on the drive.

## Let the brake do the resting

Our brake, a mayr size 80, is pressed shut by springs and held open by a coil. It closes when its power is removed. Its nominal 4 N·m is 4 × 15 = 60 N·m at the joint, before friction. Once it holds, the motor needs no current.

- **Open, the brake makes heat too:** 6.7 W at its 8 V holding voltage [7].
- **A hot brake is weaker:** 10% less above 60 °C, 20% less above 80 °C and 30% less from 100 to 120 °C [7]. With 30% off, 4 N·m still gives 42 N·m at the joint. The load is 17.28 N·m.
- **The 4 N·m is likely, not guaranteed.** The maker says so itself [7].
- **Check that it grips before the drive lets go.** We simulated 20 joints with slightly different parts and a brake that did not grip. When the drive simply let go, 18 arms fell. When the drive kept holding until the brake had been tested, 5 fell [8].
- **It sits before the gear.** If the gear breaks, the brake holds nothing. Stay out from under the arm.

## One common mistake

**Reading "40 A continuous" as "40 A held still".** The maker prints 40 A in free air and 60 A in forced air [1]. It does not say whether the motor was turning, or how hot it became. Our model allows about 24 A held still in 40 °C air.

The maker's motor guide is less generous. Its general rule cuts torque to 30% without airflow. Applied to 60 A, that is 0.3 × 60 = 18 A [9]. This is our multiplication, not a published rating for this motor. The rule names no air temperature. If it means 25 °C air, 40 °C air lowers it to about 16.3 A [11]. That leaves nothing beyond the expected 16.1 A, and the bad day fails.

## Do not trust the temperature reading yet

- **It reads low.** The motor's sensor is a resistor that changes with heat. A constant of 3435 describes how fast [1], but moteus assumes 4050 [10]. By our sum, a real 110 °C reads as about 95 °C.
- **It is off when delivered.** Set `servo.enable_motor_temperature` to turn on the reading, and `servo.motor_fault_temperature` to set the stop [10].
- **It cuts before it stops.** The current limit starts to fall 20 °C below the stop, unless you change that margin [10]. An arm can sag before any fault appears.
- **At the stop, the drive lets go.** The brake must catch the arm.
- **It may sit beside a cooler phase.** The maker does not publish where the sensor is.

## Three questions

**1. You fold the arm and the load torque halves. What happens to the holding heat?**
It falls to a quarter. Without friction, 13.9 A becomes 6.9 A, and 6.9 W becomes 1.7 W.

**2. The motor takes only about 0.3 A from the battery. Is it resting?**
No. At 67 °C the winding makes about 10.7 W, and 10.7 W / 37.8 V = 0.28 A. Yet the winding carries 16 A. The drive's own losses come on top. Watch phase current, not battery current.

**3. You change the gear from 15:1 to 12:1. How much more holding heat?**
(15 / 12)² = 1.56 times, before friction and before the copper warms.

## Read next

1. [Motor heat report](../heat/REPORT.md).
2. [HOLDARM](../../topics/HOLDARM.md): handing the load to the brake.

## Sources

1. ODrive, [motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV table. Approximate, says the maker.
2. `independent/commercial/joint/outside/data.py`. The load is an example job, not a product.
3. `independent/commercial/studies/legratio/points.csv`, 15:1, 9 cells, 20 kHz, "motor pays all", expected and bad day. Our simulation.
4. `independent/commercial/studies/gearing/catalog.py` (`rth_rule`) and `front.py` (the factor of 2 and the bad-day values). Our estimate, low confidence.
5. [Heat report](../heat/REPORT.md), findings 2 and 4; [similar motors](../heat/similar.md), the standstill factors. The 5.7 K/W is a maxon rating, scaled by us, with a standstill factor of 1.58 already inside ([review](../heat/REVIEW.md), objection 2). Low confidence. Maxon sheet not reopened.
6. [THERMAL](../../topics/THERMAL.md), "Terms" and "Cooling choices". Our simulation.
7. mayr, B.8981.EN, 23/11/2023, p. 15. Maker's specification.
8. [HOLDARM](../../topics/HOLDARM.md). Our simulation.
9. ODrive, [motor guide](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y), first and "Torque derating" tabs. A general rule, not a test of this motor. The second reader reopened only the first tab.
10. moteus source, `fw/thermistor.h:58`, `fw/bldc_servo_structs.h:569-572`, `fw/bldc_servo_control.h:1007-1031` and `:1798`. Code reading. The 95 °C is worked out in [M8325s](../heat/m8325s.md), finding 5.
11. [Second heat review](../heat/SECOND-2.md), "The 18 A and 30 A are our sums". Our sum: 18 × √(70 / 85), for a 110 °C winding.

**Checked by a second reader, 2026-12-23.** Added the bad day, which the first version left out. Corrected the doubling: it is a cautious limit, not a law. Made clear that 5.7 K/W is not doubled again. Corrected the bare-board verdict, the brake's 100 to 120 °C range and the 18 A, which is our sum. Added that the motor temperature reading is off when delivered and cuts current before it stops. Explained terms before their first use.
