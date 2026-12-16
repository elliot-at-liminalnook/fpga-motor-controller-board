# A one-degree taper can hide a three-gram error

**Project both force readings perpendicular to the surface when the direction is known.** The simulated fingers changed average squeeze by one gram-force (gf) accurately on all 18 one-degree tapers. They also held the requested average within 0.25 gf in just five complete grasps. Supplying the correct angles brought that to 17. This result concerns a steady grasp after lifting. It does not establish force accuracy during the lift.

## The same tiny change can sit on the wrong force

Each finger aims for 4 N. While holding a block above a table, the hand increases the command by 1 gf for 200 ms, then returns. Every 50 microseconds during the final 45 ms of each plateau must be within 0.25 gf of the target. We also test the change in each direction against an identical replay that omits the command. [The scoring code](../../../revc/force/delicate.py) checks contact, overload, ADC range and the direction and size of the changes. ADC means analog-to-digital converter.

The [paired lift](HOIST.md) also checks a gentle first touch, travel, sustained contact, at least 18 mm of lift with limited late motion, return to the table and release. The table counts complete grasps including failures of those checks. Error percentiles use the grasps that passed the physical task. The light adjustments before and after the lift still run. Only the loaded adjustment earns precision credit here.

| Surface and angle input | Average correct | Both at equal target | Both at allocated targets | 95th percentile average error | 95th percentile change error |
|---|---:|---:|---:|---:|---:|
| Parallel 1°, horizontal estimate only | 14/18 | 2/18 | 14/18 | 0.291 gf | 0.061 gf |
| Parallel 1°, exact angles | 18/18 | 4/18 | 18/18 | 0.107 gf | 0.055 gf |
| Taper 1°, horizontal estimate only | 5/18 | 5/18 | 5/18 | 3.240 gf | 0.060 gf |
| Taper 1°, exact angles | 17/18 | 17/18 | 17/18 | 0.156 gf | 0.055 gf |
| Taper 1°, each off by 0.02° | 17/18 | 17/18 | 17/18 | 0.188 gf | 0.052 gf |
| Taper 1°, each off by 0.10° | 14/18 | 13/18 | 13/18 | 0.364 gf | 0.044 gf |
| Mixed 2–5°, horizontal estimate only | 7/20 | 3/20 | 6/20 | 11.987 gf | 0.034 gf |
| Mixed 2–5°, exact angles | 17/20 | 7/20 | 16/20 | 0.322 gf | 0.069 gf |

The [full comparison](../../../revc/force/evidence/incline.csv) uses masses of 10, 30, 70, 230 and 360 g and contact stiffnesses of 2, 10 and 30 N/mm. The two slope signs vary. Angular errors have independently chosen signs and can cancel. These are repeated, matched engineering cases. The fractions cannot predict a success rate in use.

## A taper changes the average while parallel faces split the weight

The normal force is the part perpendicular to the surface. For horizontal closing force C, upward force S and inward normal tilted upward by angle θ, it equals C cos θ + S sin θ. On a symmetric taper, both contacts gain or lose perpendicular pressure when they take up the weight. On parallel faces the gains go in opposite directions. At 230 g and 1°, [gravity requires a difference of 4.014 gf](PROJECTION.md). The allocated targets allow half that difference in either direction for parallel faces. Tapers still use equal targets. The allocation calculation uses the test mass for scoring alone.

The [controller](../../../revc/force/bench/normal.hpp) uses the two angle inputs and delayed vertical force readings to solve for the horizontal squeeze that gives the requested average. It filters the extra command with a 9 ms time constant, limits it to 0.18 N and 8% of the request, and suppresses it at light touch. The unmodified low-force commands start the approach. Exact angle input is a diagnostic advantage. The controller never receives the simulated contact force or mass. The [active probe](PROBE.md) estimates the angles before liftoff.

## Three failures matter even when the display looks good

- With the 360 g taper in case 4, a frozen vertical reading still arrived in fresh packets. The displayed average missed by 0.007 gf before the step. Actual squeeze missed by 3.04 gf. A reversed sign missed by 6.02 gf and failed the task. A packet age check alone cannot establish measurement validity.
- With the 10 g taper in case 15, squeezing raised the object 11.5 micrometres before the commanded lift. It failed the return-to-table check before pressure fell. The guide allows vertical and horizontal translation and prevents rotation.
- With 360 g and a downward 3° tilt on each side, case 9 in the wider sweep lost the lift despite accurate squeeze. The pads slid about 19.7 mm. Perpendicular force and weight support need separate evidence.

## The moving model checks both directions of force

The [plant](../../../revc/force/bench/object.hpp) rotates two displacement components into each local frame. A linear normal spring and two independent regions of the pad generate contact forces. Rotation back into the drive frame gives the horizontal and vertical impulses. The model assumes constant contact angles, a rigid support, friction coefficient 0.55 and a constant contact point on each sensing beam. It omits free rotation, rolling and curvature changes.

The [tests](../../../revc/force/tests/test_incline.py) invert the rotation, check traction, verify delayed feedback and reject unsupported geometry. Momentum closes to within 0.1 piconewton in the main sweep. This arithmetic check cannot validate a contact law. Subdividing the axis and vertical integration eight ways changes mean plateau pressure by less than 0.005 gf in three successful [refinement cases](../../../revc/force/evidence/incline_stress.csv). Their largest change in the worst plateau error is below 0.008 gf. The difficult slipping case 14 changes by 0.038 gf and still fails. The horizontal exchange and delayed shear coupling run at 20 kHz throughout. The largest horizontal work mismatch reaches about 2 microjoules in that sliding test. Do not extrapolate those time traces to exact slip onset or detailed impact forces.
