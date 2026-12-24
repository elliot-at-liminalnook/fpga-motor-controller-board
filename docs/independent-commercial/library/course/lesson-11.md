# Lesson 11. Gears: friction, play, reflected inertia

**A 15:1 gear multiplies the motor's torque by 15, and the effect of its rotor's inertia by 225. It also hides part of the load from the motor current, and lets the arm move where the motor cannot see it.**

Written 2026-12-23. Joint values are our estimates or simulation unless a maker is named. Nothing has been built or measured.

## What you can do afterwards

- Work out the motor current for lifting, lowering and accelerating a geared joint.
- Say what motor current hides about the load.
- Turn a play figure into millimetres at the hand.

## Words

- **Rotor:** the part of the motor that turns.
- **Output:** the slow side of the gear, where the arm is fixed. "At the joint" means the same place.
- **Stage:** one set of gears. Two stages in a row multiply: 5:1 and 3:1 make 15:1.
- **Peak phase current:** the height of the current wave in a motor wire. All currents here use it.
- **Inertia** (kg·m²): how hard something is to spin up or stop.
- **Friction:** torque lost to rubbing.
- **Play**, or backlash: free movement before the gear teeth touch.
- **Stiffness** (N·m/rad): the torque that twists a part by one radian (57.3°).

## The parts

| Item | Value | Kind of number |
|---|---|---|
| Motor, ODrive M8325s | 0.083 N·m per ampere; 40 A continuous in still air [1] | maker |
| Gear, REV MAXPlanetary | 15:1 from a 5:1 and a 3:1 stage [2] | maker |
| Load, arm level | 17.28 N·m, 0.18 kg·m², hand 0.4 m out [2] | example job |
| Rotor, brake rotor and gear input together | 5.69 × 10⁻⁴ kg·m² [2] | guess, except the brake [3] |
| Friction at the joint | 0.609 N·m + 11.9% of the torque carried [2] | estimate |
| Play | 10 mrad, tried from 2 to 30 [2] | estimate |

We found no published friction or stiffness for this gear, and only one user's report of play [4].

## Friction: always against the motion

When you lift, the motor must overcome friction as well as the weight. When you lower, friction carries part of the weight.

Our friction rule starts from one measured motor-and-gear unit, the 9:1 AK80-9. Its authors fitted 0.37 N·m plus 8.8% of the ideal torque, meaning the torque before losses [5]. We restated that per N·m at the output. For the second stage we then guessed half as much fixed friction again, and 2% more of the load.

A precision gear hints that our rule may be low at light load. Harmonic Drive lists the torque that starts its unloaded 15:1 gears turning from the output: 1.1 N·m (size 14) and 1.8 N·m (size 20) [6]. Our rule gives about 0.7. This is a hint, not proof, because those are different gears.

## Reflected inertia: the ratio counts twice

**Reflected inertia** is the rotor's inertia as felt at the joint.

The motor must speed up 15 times faster than the joint. The gear then multiplies the torque needed for that by 15 again. So the factor is 15 × 15 = 225:

5.69 × 10⁻⁴ kg·m² × 225 = **0.128 kg·m²**

The arm itself has 0.18. So the motor side is 0.128 ÷ 0.308 = 42% of the total.

**The brake sits on the motor side too.** Its nominal 4 N·m, which may be up to 75% higher [3], becomes 60 N·m at the joint. But it holds only the motor shaft. With the brake shut, the arm can still move through the play, and still springs as the gear twists.

## Play: movement the motor cannot see

One **mrad** is a thousandth of a radian, or 0.057°. Angle in radians times arm length gives the distance at the hand.

- 10 mrad, our model's middle: 0.010 × 400 mm = 4 mm
- 35 mrad (2.0°): 14 mm. One user reports this on new REV gears with two 5:1 stages, not our pair [7].

The sensor on the moteus board reads the motor. It can show a steady angle while the hand moves through the play. Only a sensor on the output sees that.

moteus accepts a second sensor there [8]. **Adding it is not enough.** Two settings decide its use:

- `output.source` picks the sensor that the position control follows.
- `output.reference_source` uses a sensor only at power-on, to find which turn the motor is on. In that setup the control still cannot see play.

**Twist adds to play.** Our model assumes 1,614 N·m/rad, a figure calculated for a different, cable-driven leg [4]. Then 17.28 N·m twists the gear by 10.7 mrad, or 4 mm. With the kit's aluminium shaft we estimate 640 to 700 N·m/rad for the whole joint [4]. That is 25 to 27 mrad, or 10 to 11 mm.

## Worked sum: one load, three currents

The arm is near level. Motor current = joint torque ÷ 15 ÷ 0.083 N·m/A.

Friction at this load: 0.609 + 0.119 × 17.28 = 2.66 N·m.

- **Lifting slowly:** 17.28 + 2.66 = 19.94 N·m. At the motor that is 1.33 N·m, or **16.0 A**.
- **Lowering slowly:** 17.28 − 2.66 = 14.62 N·m. At the motor that is 0.97 N·m, or **11.7 A**.
- **Lifting while speeding up at 36 rad/s².** This is the peak of our smooth "1 rad in 0.4 s" move: 5.77 × 1 ÷ 0.4² [11].
  - weight: 17.28 N·m
  - arm inertia: 0.18 × 36 = 6.48 N·m
  - friction: 0.609 + 0.119 × (17.28 + 6.48) = 3.44 N·m
  - motor-side inertia: 0.128 × 36 = 4.61 N·m
  - total: 31.8 N·m at the joint, or **25.5 A**

The motor-side inertia alone takes 3.7 A of that. The maker allows 40 A continuously, and this peak is short.

**The example arm is kind.** A 4.4 kg mass at the hand gives the same weight torque but has 0.70 kg·m², not 0.18 [11]. The same move then needs 17.28 + 25.2 + 5.66 + 4.61 = 52.8 N·m, or **42 A**.

**Left out of all these sums:**

- The motor's own drag. We estimate 0.8 to 2.5 N·m at the joint, or 0.6 to 2 A, scaled from other motors [11]. Confidence in the size is low.
- A warm motor gives less torque per ampere, so it needs a little more current.
- Friction may be smaller when lowering. The formula in [5] would give about 2.2 N·m instead of 2.66, so 12.1 A instead of 11.7.

## The common mistake

**Reading motor current as the load.** With the gear ratio set, moteus reports torque scaled to the output [9]. It does not subtract gear friction.

The same 17.28 N·m would read about 19.9 N·m going up slowly and 14.6 going down. Each is 2.7 N·m wrong, like a 7 N push at the hand. The two readings differ by 5.3 N·m, or 13 N.

At rest, friction can act either way. If it is as strong at rest as when moving, any current from 11.7 to 16.0 A holds this arm. **Always write down whether the arm arrived by lifting or lowering.** A better current sensor does not fix this. A torque sensor after the gear does.

**A related trap in moteus.** Its position gains set how much torque it applies per turn of error, and both are counted at the output. If you tune first and set the 15:1 ratio later, the joint becomes 225 times softer. The maker's advice is to retune, or to multiply the gains by the ratio squared [10].

## Three questions

**1. You swap 15:1 for 30:1 with the same motor. What happens to holding current and reflected inertia?**

Without friction, holding current halves: 13.9 A becomes 6.9 A. Reflected inertia grows four times, from 0.128 to 0.512 kg·m². The motor must also turn twice as fast for the same joint speed.

**2. The arm rests level, and the current reads 13 A. What is the load?**

You cannot say exactly. The motor gives 13 × 0.083 × 15 = 16.2 N·m at the joint, and friction may add or subtract. By our rule the load lies between (16.2 − 0.609) ÷ 1.119 = 13.9 and (16.2 + 0.609) ÷ 0.881 = 19.1 N·m.

**3. With the power off and the brake shut, the motor angle is steady, but the hand rocks by 14 mm. Is the motor sensor broken?**

Probably not. 14 mm ÷ 400 mm = 35 mrad, the play one user reported for new kit gears. That user blamed about half of it on the fit of the six-sided output shaft [7]. Bench test card A in [4], a proposal that is not approved, would separate the two: it reads the angle before and after that shaft, without motor power.

## Read next in the project

1. [Gears, final count](../gears/SECOND.md): what to change and measure first.
2. [Gear friction hides far more torque than the current sensor loses](../../EVIDENCE-MECHANICS.md): measurements on real gears.

## Sources

All opened 2026-12-23. REV's own pages were not reopened; its figures come through [2] and [4].

1. ODrive, [motor tables](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s 100KV. Currents are phase amplitude. States no rotor inertia.
2. Project model: [data.py](../../../../independent/commercial/joint/outside/data.py) and [PARTS](../../../../independent/commercial/joint/outside/PARTS.md).
3. mayr B.8981.EN, 23/11/2023, p. 15, size 80: 4 N·m nominal, +75% tolerance; 25.609 × 10⁻⁶ kg·m².
4. Project gear study: [report](../gears/REPORT.md), card A for the bench test; [final count](../gears/SECOND.md), change 2 for stiffness; [friction](../gears/friction.md).
5. [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), section III-C and equation 3. 95% of errors under 0.39 N·m. Measured on the motor and gear together.
6. Harmonic Drive, HPGP engineering data 1019652 (12/2014), p. 22, table 22.2. Precision gears.
7. [Forum post 154](https://www.chiefdelphi.com/raw/505971/154). One person, a couple of units, no method given.
8. moteus `docs/guides/dual-encoders.md`, and `docs/reference/configuration.md`, `motor_position.output.source` and `reference_source`.
9. moteus `docs/guides/configuration.md`, "Gearbox Scaling", and `fw/bldc_servo_control.h` lines 620–622: torque from current, divided by the ratio setting. Code reading.
10. moteus `docs/troubleshooting/limited-torque.md`, "Not stiff enough PID tuning".
11. Project [mechanics guesses](../guesses/mechanics.md), findings 1, 4 and 5. Hand sums.

**Checked by a second reader, 2026-12-23.** All sums were redone by hand; the original currents stand. Corrected: a second sensor shows play to the control only if `output.source` selects it; a shut brake leaves the gear springy, not free; the Harmonic Drive document is HPGP, not HPG; play does have one published user report. Added: twist with the kit's shaft (10 to 11 mm), the 42 A case for a real weight at the hand, the size of the motor drag left out, the smaller friction when lowering, and a word list ahead of first use. REV's pages were not reopened.
