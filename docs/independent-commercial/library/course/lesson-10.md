# Lesson 10. Spring brakes and stopping a falling arm: the sums

**In short:** our brake can hold 3.5 times the load. Yet by our hand sum a falling arm's hand travels about 12 cm before it stops, or 16 cm if all the weight sits in the hand. A brake that can *hold* the load does not stop it at once.

2026-12-23. Nothing was built or measured. The sums are hand estimates. "Simulated" means our own model.

## What you can do afterwards

- Work out how far a falling arm moves before a brake stops it.
- Compare a faster brake with a stronger one.
- Check that the brake survives.

## The words

- **Torque** (N·m) is turning force: force times distance from the axis.
- **Radian** (rad) measures angle: 1 rad is about 57°. Angle in radians times arm length gives the distance the hand travels along its arc.
- **Inertia** (kg·m²) is resistance to a change of turning speed. Torque divided by inertia gives acceleration, in rad/s².
- A **spring brake** is pressed shut by springs. A powered coil holds it open, so losing power means braking.
- **Grip time** runs from coil off to 90 % of the braking torque.

## The idea

Our brake sits on the motor shaft, before the 15:1 gear. The gear multiplies its torque by 15.

A stop has two parts:

1. **Waiting.** The drive has let go and the brake has not gripped yet. The arm keeps its speed, and gravity adds more.
2. **Braking.** Only the torque left over after carrying the load slows the arm.

**Why the grip takes time.** The coil lets go of the springs only when its current has fallen far enough. A higher voltage across the coil makes the current fall faster. The maker gives a mean of 20 ms with fast switching, on a cold brake. Our planned stop board limits the coil voltage with a clamp diode, a part that starts to conduct at 64.4 to 71.2 V (SMCJ58A). That protects the switch but slows the brake. Our estimate is 24 to 32 ms, not a guaranteed limit.

## The numbers

| Quantity | Value | Kind |
|---|---:|---|
| Load torque, arm level | 17.28 N·m | our example job |
| Arm's inertia | 0.18 kg·m² | our example job, **too low for a load in the hand**, see below |
| Motor rotor's inertia | 5.33 × 10⁻⁴ kg·m² | **estimate**: ODrive's page gives none |
| Brake rotor's inertia | 0.256 × 10⁻⁴ kg·m² | maker |
| Gear input's inertia | 0.1 × 10⁻⁴ kg·m² | **estimate** |
| Brake torque | 4 N·m, up to 75 % more | maker: "very likely", not guaranteed |
| Grip time | 28 ms, middle of 24 to 32 | our estimate |
| Speed when the drive lets go | 4.7 rad/s, downwards | our example move |

The example move lowers the arm by 1 rad in 0.4 s. Its average speed is 2.5 rad/s. It starts and ends gently, so it peaks at 4.7 rad/s halfway, with the arm level. We let the drive fail there.

Seen from the joint, the inertia of parts on the motor shaft counts 15² = 225 times:

(5.33 + 0.256 + 0.1) × 10⁻⁴ × 225 = 0.128 kg·m²

Total: 0.18 + 0.128 = **0.308 kg·m²**.

## Worked sum: the drive freezes while lowering

Assumptions:

- The drive lets go at once, and the brake coil is switched off at the same moment. In our model that takes about 0.2 ms.
- The brake does nothing for 28 ms and then grips fully.
- The gear is rigid and frictionless.
- Gravity's torque stays at its level value.

**Waiting**

- Gravity's acceleration: 17.28 N·m / 0.308 kg·m² = 56.1 rad/s²
- Speed at grip: 4.7 + 56.1 × 0.028 = 6.27 rad/s
- Angle: 4.7 × 0.028 + ½ × 56.1 × 0.028² = 0.132 + 0.022 = 0.154 rad

Most of this angle comes from the speed the arm already had, not from gravity.

**Braking**

- Brake torque at the joint: 4 × 15 = 60 N·m
- Left over: 60 − 17.28 = 42.7 N·m
- Slowing: 42.7 / 0.308 = 138.7 rad/s²
- Angle, speed² / (2 × slowing): 6.27² / (2 × 138.7) = 0.142 rad

**Result**

- Whole angle: 0.154 + 0.142 = 0.296 rad
- At the hand, 0.4 m out: 0.296 × 0.4 m = **0.118 m, or 118 mm**
- Time: 28 ms + 6.27 / 138.7 s = 28 + 45 = 73 ms

**Does the brake survive?** Its friction turns 60 N·m × 0.142 rad = 8.5 J into heat. The maker allows 200 J per stop, about 1000 times. The motor shaft turns at 6.27 × 15 = 94 rad/s, about 900 rpm. The maker promises full torque up to 2500 rpm. One stop is no problem, but the brake is not made for routine stopping.

**Does the simulation agree?** It gives 98 mm in the middle, and 81 to 114 mm for nine machines in ten. The hand sum is higher for three known reasons:

- The simulated gear has friction, about 2.7 N·m at this load (estimate).
- The simulated brakes range from 4 to 7 N·m, less 10 % on hot machines. We used the weakest cool one.
- The simulated torque builds up over the last few milliseconds. Ours arrives in one step at the end.

With 2.7 N·m of friction and a 5.5 N·m brake, the same sum gives 93 mm. The simulated figure is the furthest point the hand reaches, so it also includes gear twist, which our sum leaves out. Both share the same guesses, so agreement proves little.

## The example arm is too easy to stop

**Takeaway: check that weight and inertia belong to the same arm.**

A load of 4.4 kg in the hand gives our torque: 4.4 kg × 9.81 m/s² × 0.4 m = 17.3 N·m. Its inertia is mass times distance squared: 4.4 × 0.4² = 0.70 kg·m², not 0.18. The value 0.18 fits only an arm of 17 kg or more with its balance point within 10 cm of the joint.

The same sum with 0.70 + 0.128 = 0.832 kg·m²:

- Waiting: 20.8 rad/s², ending at 5.28 rad/s. Angle 0.140 rad.
- Braking: 42.7 / 0.832 = 51.3 rad/s². Angle 0.272 rad.
- Together 0.411 rad, or **165 mm**. The brake turns 16 J into heat.

The heavier-to-turn arm gains less speed while waiting, but is much harder to slow down. A real arm probably lies between the two cases. Our simulation has only used the light one.

## What each improvement buys

| Change | Hand travel, 0.18 kg·m² | Hand travel, 0.70 kg·m² |
|---|---:|---:|
| As above | 118 mm | 165 mm |
| Grip in 24 ms instead of 28 | 104 mm | 153 mm |
| Grip in 32 ms | 132 mm | 177 mm |
| Strongest brake within tolerance, 7 N·m | 89 mm | 109 mm |

Each millisecond costs 3 to 3.5 mm. Time to notice the fault adds to the waiting time. Torque matters more when the arm has more inertia.

A stronger brake also loads the gear harder. While braking, the gear carries the load and slows the arm. For the light arm that is 17.28 + 0.18 × 138.7 = 42 N·m with the 4 N·m brake, and 69 N·m with 7 N·m. Twist and play add to that. The gear's maker warns that shocks can break it below its steady limits.

## A common mistake

**"60 N·m beats 17 N·m, so the arm stops at once."** That only shows that the brake can *hold*. In our first sum 61 mm of the 118 mm pass before the brake does anything.

## Three questions

All use the light arm, 0.18 kg·m².

**1. The brake is above 100 °C and grips in 32 ms. How far does the hand move?**
From 100 to 120 °C, its upper limit, the maker takes off 30 %: 4 × 0.7 × 15 = 42 N·m. Waiting: 0.179 rad, ending at 6.50 rad/s. Slowing: (42 − 17.28) / 0.308 = 80.3 rad/s². Braking: 6.50² / (2 × 80.3) = 0.263 rad. Together 0.442 rad, or **177 mm**.

**2. You change the gear to 9:1 and keep motor and brake. Does it still hold, and how far does the hand fall in the first sum's case, with 28 ms?**
It holds: 4 × 9 = 36 N·m against 17.28. The inertia drops to 0.18 + 5.69 × 10⁻⁴ × 9² = 0.226 kg·m². Waiting: 0.162 rad, ending at 6.84 rad/s. Slowing: (36 − 17.28) / 0.226 = 82.8 rad/s². Braking: 0.283 rad. Together 0.444 rad, or **178 mm**.

**3. Someone replaces the clamp with a plain diode. The coil current now dies slowly, and the brake needs 90 ms. What happens?**
Waiting: 0.650 rad, ending at 9.75 rad/s. Braking: 0.343 rad. Together 0.99 rad, or about **0.4 m**. That is somewhat too high: the load's torque shrinks as the arm sinks below level. The 90 ms is the maker's mean for slow switching. Our estimate for a plain diode is 90 to 108 ms.

## What these sums leave out

- Gear play, twist and swing after the stop.
- A drive that pushes the wrong way before it lets go.
- Oil, grease or water, which the maker says takes the torque away.
- A slipping gear or broken coupling: a brake on the motor side then holds nothing.

These figures are no permission to stand under the arm.

## Read next

1. [Brakes report](../brakes/REPORT.md): how to test a brake, and why its speed is not guaranteed.
2. [HOLDARM](../../topics/HOLDARM.md): what a second brake after the gears saves.
3. [Ranked guesses](../guesses/rank.md): why the example arm is not a real arm.

## Sources

- mayr ROBA-servostop 8981, B.8981.EN, issue 2022-11, project copy `docs/datasheets/rev-e/mayr8981.pdf`: p. 3 meaning of grip time (the maker's "connection time"); p. 13 oil and temperature limit; p. 15 torque, heat, inertia; p. 16 friction work and speed; p. 18 times; p. 19 permitted use; pp. 21-22 diode and fast switching.
- [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s: gives no rotor inertia. Read 2026-12-23.
- [REV load ratings](https://docs.revrobotics.com/ion-build-system/motion/maxplanetary-system/load-ratings): shock warning. We found no rating there for a 3:1 plus 5:1 stack; its charts are pictures we could not read. Read 2026-12-23.
- Vishay SMCJ sheet, project copy `docs/datasheets/library/smcj_vishay.pdf`: SMCJ58A breakdown voltage.
- Load, estimates and ranges: [data.py](../../../../independent/commercial/joint/outside/data.py). Move: [work.py](../../../../independent/commercial/joint/cases/work.py), `lower`. Grip time: [STOPBOARD](../../topics/STOPBOARD.md), brake drive.
- Simulated travel: [locked prediction](../../../../independent/commercial/joint/predictions/first-heavy-joint.json), `frozen_mm` and `frozen_noticed_ms`; furthest point: [review](../code-joint/predict-REVIEW.md).
- Arm's inertia: [load study](../code-joint/load.md). Its 146 mm for the 0.70 arm includes gear friction; our 165 mm does not.

Checked by a second reader, 2026-12-23. Every sum was redone by hand and the original results stand. Changed: a sum for a 4.4 kg load in the hand (165 mm) and a warning that 0.18 kg·m² is too low for it; the opening claim that grip time matters as much as torque, which fails for that arm; terms explained before use; where the 4.7 rad/s comes from; a third reason why the simulation is lower; the gear's load while braking; the 90 ms labelled as the maker's slow-switching figure.
