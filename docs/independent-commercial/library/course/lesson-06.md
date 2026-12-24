# Lesson 6. Field-oriented control without the mathematics fear

**The whole idea: ride on the rotor, and three changing currents become two steady ones.** One makes torque. The other should normally be zero.

*Nothing here has been built or measured. Motor and drive numbers are makers' specifications. The arm load is this project's example job.*

## What you can do afterwards

- Read `q_A` and `d_A`, two current readings of the moteus drive, and say what each means.
- Work out the current, voltage and heat our example motor needs to hold our arm.
- Explain how a drive can report perfect torque while the arm falls.

**The parts:** moteus x1 is the open motor drive we advise buying. ODrive M8325s is the motor. A 15:1 gear sits between motor and joint.

## The picture

The motor has three windings, and magnets on the rotor, the part that turns. Current in the windings makes a magnetic pull. A pull **across** the magnets turns the rotor. A pull **along** them gives no turning force, but still heats the windings.

So we name two directions that turn with the rotor:

- **q current:** the part across the magnets. It makes torque.
- **d current:** the part along them. Normally the drive asks for zero. moteus can ask for some on purpose, for example to burn braking energy as heat in the windings [3].

**Field-oriented control (FOC)** keeps the pull across the magnets while the rotor turns.

**Electrical angle** counts magnet pairs, not shaft turns. The M8325s has 20 pairs [1], so one electrical turn is 360 / 20 = 18 degrees at the motor. After our 15:1 gear that is 1.2 degrees at the joint.

## The loop, in five steps

The drive repeats these steps many thousand times a second [2, 3]. Our model runs the x1 at 20,000 [4].

1. Measure the three winding currents and the rotor angle.
2. Use the angle to turn three currents into d and q.
3. Compare them with the order: d = 0, q = wanted torque / torque per ampere.
4. Correct with two voltages, one for d and one for q.
5. Use the angle to turn the two voltages back into three, and switch the transistors to match.

Steps 2 and 5 are the feared mathematics. They are only a change of viewpoint, there and back. Everything between is ordinary "too low, push harder".

## Worked sum: hold the arm level

**Torque at the motor.** The load is 17.28 N·m [4]. Ignore gear friction.

17.28 N·m / 15 = 1.152 N·m

**q current.** The motor gives 0.083 N·m per *peak* ampere, the top of the wave in one winding [1].

1.152 N·m / 0.083 N·m/A = **13.9 A**

**What the three wires carry.** Put q = 13.9 A and d = 0 into the formulas in `foc.h` [2]:

| Electrical angle | Wire A | Wire B | Wire C | q |
|---|---:|---:|---:|---:|
| 0° | 0 | +12.0 A | −12.0 A | 13.9 A |
| 90° | −13.9 A | +6.9 A | +6.9 A | 13.9 A |

The three always add up to zero, apart from rounding here. What flows in must flow out.

Between the rows the joint moved only 0.3 degrees. All three wires changed, but q did not. So the drive controls q, not the wires.

**Voltage at standstill.** One winding has 24 mΩ [1].

13.9 A × 0.024 Ω = **0.33 V**

**Heat in the three windings,** with peak amperes [3]:

1.5 × (13.9 A)² × 0.024 Ω = **7 W**

This is for cool copper. At 125 °C the resistance is about 33 mΩ ([motor study](../blind/m8325s.md)), so the heat is nearly 10 W. A still motor also heats unevenly. In the 90° row, wire A's winding makes 4.6 W of the 7 W.

**Now lift at 2 rad/s,** about 115 degrees a second. The motor turns 2 × 15 = 30 rad/s, or 4.77 turns a second. A turning motor makes its own voltage, which the drive must overcome. The motor is rated 100 rpm per volt, measured between two wires [1]. For one winding, the moteus formula [3] makes that 0.346 V for each turn per second.

4.77 × 0.346 = 1.65 V, plus 0.33 V = **about 2 V**

The full battery, 37.8 V, allows at most 37.8 × 1.1547 / 2 = 21.8 V per winding, slightly less in practice [3]. The factor 1.1547 is 2/√3, a gain from shifting all three wires together. Speed uses voltage. Torque uses current.

**How sure is 13.9 A?** It is a hand estimate for a level arm. [Our simulation](../../topics/VIRTUALJOINT.md) predicts 10.8 to 12.9 A for holding 0.3 rad (17 degrees) above level. There the load is 4 % smaller, which alone gives 13.3 A. Gear friction, which helps to hold, can explain the rest.

## The common mistake: "q is right, so the torque is right"

The drive does not measure torque. It works it out from q and a torque constant [3]. That constant comes from calibration, a setup run described in question 3. It does not follow later changes, such as warmer, weaker magnets. And q itself depends on the angle reading.

Suppose the angle sensor's magnet slips on the shaft. The drive still sees the q it ordered, because it uses the same wrong angle in both directions. True torque shrinks with the cosine of the electrical error. For the same ordered q:

| Slip at the motor shaft | Electrical error | True torque | Torque reported |
|---:|---:|---:|---:|
| 0° | 0° | 100 % | 100 % |
| 2.3° | 46° | 69 % | 100 % |
| 4.5° | 90° | 0 | 100 % |
| 9° | 180° | 100 %, **backwards** | 100 % |

**A small slip need not drop the arm.** At 46 degrees, position control simply orders more: 13.9 A / 0.69 = 20 A. The arm holds, with twice the winding heat. From 90 degrees on, more current cannot help, and the arm falls.

We wrote extra checks for the drive's program. They catch only some slips. In [our simulation](../../topics/GUARDPACK.md), a 46-degree slip was stopped in 92 of 92 runs when it struck above 2.8 rad/s at the joint, but in 24 of 263 below 2 rad/s.

So our planned stop board, a separate small safety board, has **its own angle sensor after the gears** and does not trust q. It cannot see the slip itself: 2.3° at the motor is only 0.15° at the joint. It can only see the arm leave its path afterwards, if it does.

The board then closes a brake, which needs no FOC: springs close it when its current stops. It is rated 4 N·m at the motor [5], or 4 × 15 = 60 N·m at the joint without gear losses. Hot, it is weaker.

## Three questions

**1. The drive holds still at q = 13.9 A. Does the battery supply 13.9 A?**
No. Holding does no mechanical work, so the battery supplies only losses. For the windings that is 7 W / 37.8 V = 0.18 A. The drive's own losses come on top.

**2. The arm is still, q is 5 A and d is 12 A. What do you suspect?**
Heat without torque. Heat follows 5² + 12² = 169, against 25 for q alone: nearly 7 times as much. Check whether the drive was set to ask for d. If not, suspect the current control or its settings. A slipped angle would *not* show here: the drive would still read d near zero.

**3. Why calibrate again after moving the motor or its sensor magnet?**
**Calibration** is a run in which the drive turns the motor and learns its values. One of them is how the sensor lines up with the rotor magnets [6]. Move either, and the old value is wrong. The maker requires a free, unloaded motor for this, so never do it with the arm attached.

## Read next

1. [GUARDPACK](../../topics/GUARDPACK.md): which wrong angles and currents a drive can notice by itself.
2. [TORQUECELL](../../topics/TORQUECELL.md): how far motor current is from true joint torque.

## Sources

Read 2026-12-23. moteus files were read at commit (fixed version) `dfd74db`; links go to the current version.

1. [ODrive motor table](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV. Maker's specification: volts between wires, amperes at the peak, resistance of one winding. Its torque constant is the 100 rpm/V figure restated, not a second measurement ([motor study](../blind/m8325s.md)).
2. moteus [`fw/foc.h`](https://github.com/mjbots/moteus/blob/main/fw/foc.h), `DqTransform`, `InverseDqTransform`. Code reading.
3. moteus [`fw/bldc_servo_control.h`](https://github.com/mjbots/moteus/blob/main/fw/bldc_servo_control.h): `ISR_CalculateDerivedQuantities` (torque), `UpdateDerivedMotorConstants` (voltages), `preemptive_d_A` (d current on purpose, and the heat rule). Torque constant: `kTorqueFactor` in `fw/bldc_servo.cc`, from the speed constant that `moteus_tool.py` measures. At high current, `fw/torque_model.h` adds a correction. Code reading.
4. Project [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) and `data.py` beside it. The step rate is our setting; the x1's default is 15,000 ([hardware page](https://github.com/mjbots/moteus/blob/main/docs/reference/hardware.md)).
5. mayr manual B.8981.EN, page 15, size 80. Maker's specification: a lower limit that is very likely but not guaranteed; tolerance +75 %; 10 to 30 % less from 60 to 120 °C.
6. moteus [calibration guide](https://github.com/mjbots/moteus/blob/main/docs/guides/calibration.md).

The cosine rule follows from the formulas in [2] for an ideal motor. It was not measured on the M8325s.

*Checked by a second reader, 2026-12-23. All sums and sources were checked again, and no result changed. Corrected: a small slip costs current and heat before it drops the arm; the stop board's sensor sees the arm move, not the slip; the extra checks are ours, not the maker's; the torque constant comes from calibration. Added: hot and uneven winding heat, the 13.3 A cross-check, and explanations of terms used too early.*
