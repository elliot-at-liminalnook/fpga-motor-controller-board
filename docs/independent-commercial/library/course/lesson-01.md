# Lesson 1. What a motor drive does: from battery to turning force

*Written 2026-12-23. Nothing here was built or measured. Letters such as [A] point to the sources.*

**After this lesson you can** estimate a joint's motor current and battery current by hand, and say why they differ.

**In short:** a drive turns battery voltage into a controlled current in the motor's windings (its coils of copper wire). Current makes turning force, and the gear multiplies it. Holding a load takes much motor current but little battery power.

**Units used:** volts (V) push, amps (A) flow, ohms (Ω) resist, watts (W) are energy per second. 1 mΩ is 0.001 Ω. A newton (N) is a force, about the weight of 0.1 kg.

## The chain

| Step | Our part | Number |
|---|---|---|
| Battery | 9 lithium cells in a row | 4.2 V each when full: 37.8 V [A] |
| Drive | moteus x1 | 10 to 54 V in. Motor current: 25 A without cooling, 62 A cooled, 120 A peak [B] |
| Motor | ODrive M8325s | 0.083 N·m per amp, 24 mΩ per winding [C] |
| Gear | 3:1 stage and 5:1 stage | 3 × 5 = 15:1 [D] |
| Load | Example arm | 17.28 N·m when level, hand 0.4 m out [E] |

**Torque** is turning force: force times distance from the axis, in newton-metres (N·m). Here 17.28 N·m / 0.4 m = 43 N. That is like hanging about 4.4 kg at the hand of a weightless arm.

**A 15:1 gear** turns the motor 15 times for each turn of the joint. In return the joint gets 15 times the motor's torque, minus friction.

**Do not plan on 25 and 62 A.** The drive's table gives no test conditions. Our [heat page](../heat/drive.md) found 24 V in the maker's blog, and deduces 25 °C air and a turning motor. For our 37.8 V and 40 °C air that page estimates about 17 A without a fan and 40 A with one.

## Inside the drive

1. **It switches.** Six transistors (electronic switches) connect the three motor wires to battery plus or minus. We plan 20,000 cycles a second [F].
2. **The winding smooths.** It resists sudden changes of current, so the current follows the average voltage. Changing how long each switch stays on changes that average. This is **pulse-width modulation**.
3. **It measures** the winding currents and the angle of the rotor, the motor's turning part [G].
4. **It corrects** the voltage until measured current matches wanted current [G].
5. **It steers** the current through the three windings so that the magnetic pull stays at the best angle. This is **field-oriented control** [G].

**The drive does not measure torque.** It estimates torque from current. That estimate cannot see gear friction or a slipped gear.

## Worked sum: hold the arm level

Ignore friction and take windings at room temperature. As the motor turns, the current in each winding rises and falls as a wave. "Amps" here means the **peak** of that wave, as ODrive defines it [C].

- **Motor torque:** 17.28 N·m / 15 = 1.152 N·m
- **Motor current:** 1.152 N·m / 0.083 N·m/A = **13.9 A**
- **Winding heat:** 1.5 × (13.9 A)² × 0.024 Ω = **6.9 W**. Heat in a wire is current squared times resistance. The 1.5 adds up the three windings at any angle. The moteus program uses the same 1.5 for motor power [H].
- **Drive heat:** 1.468 + 0.136 × 13.9 + 0.011 × 13.9² = **5.5 W**, from the maker's table for 36 V and 20 kHz (20,000 cycles a second) [I]. It has no row for standing still, so this is rough.
- **Mechanical power:** zero, because nothing moves.
- **Battery current:** (6.9 + 5.5) W / 37.8 V = **0.33 A**, without fan and brake coil.

**How can 0.33 A become 13.9 A?** Pushing 13.9 A through 0.024 Ω needs only 0.33 V on average. (That this is also 0.33 is chance.) So the drive connects the battery for a tiny part of each cycle. For the rest, the current circulates through transistors and windings, not through the battery.

**Now lift at 3 rad/s**, about half a turn a second. (A radian, rad, is 57 degrees.) This time we count gear friction. Our estimate is 0.61 + 0.119 × 17.28 = 2.66 N·m [E], so the motor must supply 17.28 + 2.66 = 19.94 N·m at the joint.

- Motor current: 19.94 N·m / 15 / 0.083 = **16.0 A**.
- Mechanical power is torque times speed: 19.94 N·m × 3 rad/s = 59.8 W. Of that, 51.8 W lifts the arm and 8.0 W warms the gear.
- Heat: 1.5 × 16.0² × 0.024 = 9.2 W in the windings. The table gives 6.5 W in the drive.
- Battery: (59.8 + 9.2 + 6.5) W / 37.8 V = **2.0 A**.

Motor current rose 15 %, and only because we added friction. Battery current rose sixfold, mostly because the arm moves. **Torque sets motor current. Power sets battery current.**

These sums leave out the motor's own drag and magnetic losses, which ODrive's table does not give.

## What limits it

- **Heat limits torque.** Twice the torque needs twice the current and makes four times the winding heat. Hot copper also resists more: about 31 mΩ at 100 °C instead of 24, by [our estimate](../blind/m8325s.md).
- **Standing still is harder than turning.** A turning motor shares the heat among three windings. A stopped one can put two thirds of it in a single winding.
- **Voltage limits speed.** A turning motor makes its own opposing voltage. At 100 rpm (turns a minute) per volt [C], 37.8 V allows about 3,780 rpm with no load, or 252 rpm after the gear. Under load, or with a lower battery, it is less.

**The motor's still-air limit is uncertain.** ODrive lists 40 A in free air and 60 A in forced air, without test conditions [C]. A rule of thumb on its forum is to stay near 30 % of the fan-cooled rating when there is no airflow [L], which gives 18 A. For standing still, [our estimate](../blind/m8325s.md) is about 28 A, with low confidence. Our 13.9 A is below all three.

## What the drive cannot do

**If the drive lets go, the arm falls until something else holds it.**

- **The brake** is held open by current in a coil. A spring closes it when that current stops.
- **Its strength:** it sits on the motor side, so 4 N·m × 15 = 60 N·m at the joint. The maker calls 4 N·m very likely, not guaranteed. Above 100 °C it takes off 30 % [J], which leaves 42 N·m.
- **It works through the gear.** If the gear breaks, the brake holds nothing.
- **It is not instant.** The maker lists 20 ms (thousandths of a second), an average with ±20 % typical spread [J]. We calculate 24 to 32 ms, because the part that protects our circuit from the coil's voltage spike also slows the brake [E].
- **Our two stop boards** are paper designs. One watches the joint, closes the brake and resets the drive. The other cuts the battery feed to a group of joints.

## One common mistake

**Reading the battery current as the motor current.** A supply showing 0.33 A does not mean little torque: the motor wires carry up to 13.9 A and must be sized for it. To estimate torque, use the winding current the drive reports.

## Three questions

**1. With a 9:1 gear, what are the holding current and winding heat?**
17.28 / 9 / 0.083 = 23.1 A, and 1.5 × 23.1² × 0.024 = 19.2 W. Current rose 1.67 times, heat 2.8 times.

**2. Our simulation predicts about 11.7 A for holding 0.3 rad (17 degrees) above level [K]. Why not 13.9 A?**
The arm's weight then acts closer to the axis: 17.28 × cos(0.3) = 16.5 N·m, or 13.3 A. We put the rest down mainly to modelled friction, which helps hold a still arm. The gap of 1.6 A is 2.0 N·m at the joint, and our friction estimate allows up to 2.6 N·m there. A real gear may differ.

**3. The arm is lowered at 3 rad/s. Where does the energy go?**
Friction now helps, so (17.28 − 2.66) N·m × 3 rad/s = 44 W reaches the motor, which acts as a generator. That torque needs 11.7 A, which makes 5.0 W in the windings and 4.6 W in the drive. Roughly 34 W, or 0.9 A, flows **back** to the battery. If the battery cannot take it, the voltage rises. Our planned **clamp**, a resistor switched on when the voltage gets too high, burns that energy.

## Read next

1. [One complete virtual joint](../../topics/VIRTUALJOINT.md): this joint with its faults.
2. [Drive heat](../../topics/THERMAL.md): why holding still is hard on a drive.

## Sources

- **[A]** [Molicel P45B public sheet 1.2](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.2_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf), p. 1. Example cell.
- **[B]** [moteus README](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/README.md), x1 column.
- **[C]** [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s table and footnotes.
- **[D]** REV product pages, "exact gear ratio": [3:1](https://www.revrobotics.com/rev-21-2101/), [5:1](https://www.revrobotics.com/rev-21-2103).
- **[E]** `independent/commercial/joint/outside/data.py`: example load, estimated friction, calculated brake time.
- **[F]** [PACKAGE](../../topics/PACKAGE.md), settings table. The x1 is delivered at 15,000.
- **[G]** moteus `docs/reference/theory.md`, version as in B.
- **[H]** moteus `fw/bldc_servo_control.h`, lines 1108 to 1109.
- **[I]** moteus `docs/mpat.html`, x1 table, from line 3108.
- **[J]** mayr manual B.8981.EN, 2023-11, pp. 15 and 18.
- **[K]** [Virtual joint](../../topics/VIRTUALJOINT.md), prediction table: 10.8 to 12.9 A for the middle 90 % of 40 simulated machines.
- **[L]** [ODrive forum topic 6219](https://discourse.odriverobotics.com/t/tip-importance-of-motor-torque-current-derating-to-avoid-overheating/6219), a rule of thumb.

A to D, I and J are makers' figures. L is forum advice. Confidence: high for the method, medium for holding current, low for friction and drive heat.

*Checked by a second reader, 2026-12-23. Every sum was redone by hand, and sources A to L were opened (B, G, H and I in our saved copy of the moteus code). No main result changed. Added: units and plain meanings for terms used too early, realistic drive currents for our voltage, the maker's stricter still-air advice, uneven heat at standstill, hot copper, the split between lifting and gear heat, and the brake's reliance on the gear. Corrected: the 15 % rise in motor current comes from friction, not motion; the gear source now states exact ratios; the brake's 30 % loss applies above 100 °C.*
