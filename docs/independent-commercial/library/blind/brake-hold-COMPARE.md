# Compared: how far the arm falls before the motor brake holds it, blind value against ours

Written 2026-12-23. Reading and hand sums only. Nothing was built, simulated for this page, or measured.

**The two agree when they describe the same joint. Keep our simulated distances for the joint as modelled. Two things should change: the 32 mm (4.6°) in NEEDS belongs to an older joint, and our modelled arm is lighter than a real one.**

- **At rest:** blind 8.5 mm (1.2°), ours 14.3 mm (2.0°). With our inertia the blind method gives 10 to 12 mm.
- **At top speed:** ours is 98 mm. The blind method with our inputs gives 95 mm.
- **At 2 rad/s:** blind 51 mm (7.4°). We publish no value there. With our inputs the blind method gives 45 to 50 mm.
- **The agreement is weaker than it looks.** The blind task was handed our load, brake, gear ratio and roughly our grip time. Both sides use the same mechanics. It checks our sums, not the real joint.

"Blind" means [brake-hold](brake-hold.md). "Ours" means [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), its model ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md), [SPEC](../../../../independent/commercial/joint/SPEC.md)) and [NEEDS](../../topics/NEEDS.md).

## Terms

- **Inertia:** resistance to speeding up, here always seen at the joint, in kg·m². The spinning motor part counts 15 x 15 = 225 times.
- **Grip time:** from coil switch-off until the brake reaches 90 % of its torque.

## Both values side by side

| | Blind | Ours, 15:1 joint | Ours, older joint in NEEDS |
|---|---|---|---|
| Load | 17 N·m | 17.28 N·m | 17.28 N·m |
| Inertia, motor included | 0.5 (0.3 to 0.7) | 0.308 = 0.18 + 5.69e-4 x 225 | 0.2 |
| Brake, at the joint | 4 x 15 = 60 N·m | 60 N·m nominal, up to 105 | 30 N·m |
| Grip time | 30 ms, sudden | 28 ms (24.3 to 31.9), rising gradually | 28 ms, sudden |
| Gear friction | none | about 2.66 N·m at full load | none |
| **Fall from rest** | **1.2°, 8.5 mm** (likely 0.6 to 2.3°) | **14.3 mm, 2.0°**, one nominal machine | **4.6°, 32 mm** |
| **From 2 rad/s down** | **7.4°, 51 mm** (likely 5 to 9°) | not published | not published |
| **From 4.7 rad/s down** | not given | **98 mm**, 81 to 114 (middle 90 % of 40 machines). Nominal machine 102.9 mm | not published |
| Type | estimate, by hand | our simulation | our calculation |

Millimetres are at the hand, 0.4 m out. Sources for ours:

- VIRTUALJOINT, "A prediction, locked", row "Program frozen: hand moves".
- SPEC, "First result, one nominal machine". Its 14.3 mm is a program frozen while holding, so the drive has let go.
- NEEDS, "0 mm does not mean the arm stays still", and requirement R03. The formula is `power_off_drop` in `studies/needs/physics.py`.

## The blind method with our inputs

Load 17.28 N·m, inertia 0.308 kg·m², grip 28 ms, brake 60 N·m unless stated.

| Start | No friction | With 2.66 N·m of friction | Our simulation |
|---|---:|---:|---:|
| At rest | 1.77°, 12.4 mm | 1.41°, 9.8 mm | 14.3 mm |
| 2 rad/s | 7.1°, 50 mm | 6.4°, 45 mm | none |
| 4.7 rad/s, nominal 60 N·m | 118 mm | 109 mm | 102.9 mm |
| 4.7 rad/s, middle machine, about 78 N·m | - | 95 mm | 98 mm |

**Working, at rest without friction.** 17.28 / 0.308 = 56.1 rad/s². In 28 ms the arm turns 0.0220 rad and reaches 1.57 rad/s. The brake slows it at (60 - 17.28) / 0.308 = 138.7 rad/s², which adds 0.0089 rad. Sum 0.0309 rad x 0.4 m = 12.4 mm.

**Working, middle machine at 4.7 rad/s.** Falling at (17.28 - 2.66) / 0.308 = 47.5 rad/s² for 28 ms: 0.1502 rad, speed 6.03 rad/s. Slowing at (78 + 2.66 - 17.28) / 0.308 = 206 rad/s²: 0.0883 rad. Sum 0.2385 rad = 95 mm. The 78 N·m is our estimate of the middle brake among our machines (4 to 7 N·m, 10 % less on warm ones).

**What is left over:**

- **At top speed the nominal sum is 6 mm too long.** Our brake starts pulling before 28 ms and the hand sum's does not. An earlier sum with that rise gives 98 mm ([guesses/rank](../guesses/rank.md)).
- **At rest the simulation goes 2 to 4.5 mm further than the sum.** The likely cause is the springy gear, which the blind page leaves out and names as a gap. Nobody has checked this in the stored motion, and it is one machine.

**The old 4.6° checks out for its own joint.** 17.28 / 0.2 = 86.4 rad/s² gives 0.0339 rad and 2.42 rad/s. Slowing at (30 - 17.28) / 0.2 = 63.6 rad/s² adds 0.0460 rad. Sum 0.0799 rad = 4.6°. It falls 2.6 times further than the 1.77° above, because its brake is half as strong at the joint and its inertia is lower.

## Which is better supported

| Question | Better | Why |
|---|---|---|
| Fall of the joint **as modelled** | Ours | It has friction, a gradual brake, a springy gear and 40 different machines. Confidence: medium, since friction and stiffness are estimates |
| Fall of a **real arm** from rest | Blind | Its inertia range of 0.3 to 0.7 reaches real arms. Ours has one arm. Confidence: medium |
| Fall of this joint in NEEDS | Neither page as printed | 4.6° is right for a 30 N·m brake, which is not the one we chose. Confidence: high |
| Brake data | Equal | Both read mayr B.8981.EN, pages 15 to 18 |

**Our arm is the weak input.** 17.28 N·m with only 0.18 kg·m² needs a body of at least 17 kg, centred within 0.10 m of the joint. The [guesses review](../guesses/rank.md) found this first. The blind page reached the same point from the other side: a point load at 0.4 m has about 0.69 kg·m².

| Arm giving 17.28 N·m | Inertia with our motor | From rest, no friction | From 4.7 rad/s, 60 N·m (guesses/rank) |
|---|---:|---:|---:|
| As modelled | 0.308 | 12.4 mm | 98 mm |
| Even bar, 0.4 m, 8.8 kg | 0.598 | 6.4 mm | 123 mm |
| 4.4 kg at the hand | 0.833 | 4.6 mm | 145 mm |

**So a real arm falls less from rest and runs further from speed.** The blind page says inertia barely matters when lowering. That holds at 2 rad/s, not at 4.7.

## Should our value change?

1. **VIRTUALJOINT: keep 98 mm and the locked file.** Add that it holds for the modelled arm, and that a real 0.4 m arm would go to roughly 123 to 145 mm by hand. Make the second prediction with a real arm's weight and inertia.
2. **NEEDS: keep 4.6° for its own joint, and add the 15:1 joint.** Suggested words: "about 2° (14 mm) in our simulation with the 4 N·m motor brake at 15:1". R03 is a proposal. If it is meant for the 15:1 joint, 4.6° is about twice the expected fall and would let a weak brake pass.
3. **VIRTUALJOINT: add a fall from rest.** The page has none, and a reader who looks for one finds the 32 mm in NEEDS.
4. **Do not copy the blind 1.2° into our pages.** It is for 0.5 kg·m² and 30 ms, which is no joint of ours.

**What that would move:**

- **End stops and distances to people** in VIRTUALJOINT: up to about 47 mm more for a freeze at top speed.
- **The acceptance test for a held load:** tighter, by about half.
- **The choice of brake, gear and drive: nothing.** 60 N·m against 17.3 N·m is 3.5 times the load, and 42 N·m with a brake above 100 °C is still 2.4 times.
- **RESETSTOP's 2.3 to 4.0° from rest** also belongs to a different brake (37.8 N·m). It needs the same label.

## What this does not show

- **No measured fall exists on either side.** The blind page searched and found none for a comparable joint.
- **Late switch-off.** Every value starts when the coil is switched off. With the brake's minus switch stuck on, grip takes about 100 ms, and both sides then give much longer falls.
- **A slipping gear or broken coupling.** The brake is on the motor side and then holds nothing.

## Experiment cards

**Card 1: the same falls with real arms**
- Question: how far does the hand go from rest, 2 and 4.7 rad/s with arm inertias of 0.18, 0.47 and 0.70 kg·m² at 17.28 N·m?
- Why it matters: the modelled arm is the least real input, and every stop distance uses it.
- Method: virtual joint, drive program frozen, 8 development machines. Tell the robot computer the right load.
- Expected by hand, nominal machine: from rest about 12, 6 and 5 mm, a little more with the gear spring. From 4.7 rad/s about 98, 123 and 145 mm.
- Would change our minds: more than 160 mm at 4.7 rad/s, or a fall from rest that grows with inertia.
- Load: heavy. Priority: high, before the second prediction. The guesses review proposes nearly the same run, so do it once.

**Card 2: why the simulation falls further from rest than the sum**
- Question: is the extra 2 to 4.5 mm the gear's spring?
- Why it matters: it is up to a third of the fall from rest.
- Method: repeat the 0.30 s freeze with the gear ten times stiffer. Compare hand and motor angle.
- Expected by hand: 10 to 12 mm.
- Would change our minds: still 14 mm. Then play or the brake model is the cause.
- Load: light. Priority: medium.
