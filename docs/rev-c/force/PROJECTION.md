# Gravity can make equal fingertip pressures impossible

**Specify average squeeze and the allowed force on each side.** Hold a 230 g block between two parallel faces tilted 1° from vertical. Even perfect sensors and motors cannot hold both perpendicular forces within one gram-force (gf) of the same target. The best solution misses by at least 2.01 gf per side. Supporting the block and adjusting the squeeze are different jobs.

## Weight determines the difference

The surface normal is the direction perpendicular to the object at a contact. Start with vertical parallel faces. Each finger presses sideways, while friction holds the weight. Now tilt both faces together. Part of gravity acts along the common normal.

Project the forces onto that direction. The two perpendicular forces point opposite ways. Both friction forces lie along the faces, so their projections vanish. With two contacts and no other support, the **difference** between perpendicular forces must equal the weight times the sine of the tilt. This holds through any contact-force allocation that preserves equilibrium. The best shared target splits that difference in half if enough friction and motor force remain.

| Mass | Minimum individual error at 1° | Largest tilt compatible with ±0.25 gf from gravity alone |
|---|---:|---:|
| 10 g | 0.087 gf | 2.87° |
| 30 g | 0.262 gf | 0.955° |
| 70 g | 0.611 gf | 0.409° |
| 230 g | 2.007 gf | 0.125° |
| 360 g | 3.141 gf | 0.080° |

The [equilibrium program](../../../revc/force/projection.py) uses planar point contacts. It satisfies horizontal, vertical and turning balance, then minimizes the larger of the two normal-force errors. We also solved the problem with [different variables and an independent search](../../../revc/force/tests/test_projection.py) over 24 asymmetric cases. Both agreed on feasibility and minimum error.

For the [table of cases](../../../revc/force/evidence/projection.csv), the contacts are 40 mm apart, at the same height, with the centre of mass midway between them. Both fingers target 4 N and can apply up to 8 N horizontally. The assumed friction coefficient is 0.55. At 15° the 230 g block needs 0.583 to achieve the gravity bound. The best feasible result then misses by 73.75 gf per side, well above the 29.76 gf gravity bound.

The [moving contact experiment](INCLINE.md) checks this allocation during a lift and measures what happens when the assumed angles are wrong.

## A small change can still work

With equal shares of the 230 g weight, a 1° tilt puts the two perpendicular loads **1.945 gf above and 2.069 gf below** a horizontal 4 N command. Adding 1 gf of horizontal squeeze on each side increases both perpendicular loads by 0.99985 gf if the angle and weight distribution stay constant. A controller can be extremely repeatable and miss the absolute target simultaneously.

There are three practical choices.

1. Request a mean grip and give each finger a different gravity-adjusted target. Confirm both are still below the object's crushing limit and above the force needed for traction.
2. Rotate the object until the common normal lies horizontally. Rotating only the sensor changes how the instrument reports the force.
3. Let a palm or another finger bear weight or apply a balancing sideways force. At 1°, carrying at least 201.35 g of the 230 g load vertically would reduce this contribution to 0.25 gf or less per finger. A lateral guide could instead cancel the entire projected weight with 4.015 gf through the centre of mass. Check the resulting moments and friction before using these estimates.

## A force vector alone cannot identify the surface

Exactly the same two world forces can support a block tilted +1° or −1°. Both cases are inside the assumed friction bounds. Flipping the tilt changes each normal force by 4.014 gf. An estimator that only receives the two net forces cannot tell these states apart. Shape information, motion or a mechanical constraint can resolve the ambiguity.

The [angle sweep](../../../revc/force/evidence/direction.csv) considers uncertainty in converting from an instrument's axes to an object's. With 4 N squeeze and a 2.2 N vertical component, a 0.1° error alone can change the inferred normal load by 0.39 gf. The published [optical examples](SOURCES.md#estimating-the-surface-direction) show why this angle needs a measurement under load. Distortion, contact position and extrapolation matter. Calibrating away [bending error](TRAVERSE.md) leaves the directional ambiguity intact.

These are static limits. Vibration and impact require the weight term to include inertia. Curved objects with a broad contact patch can have a range of surface normals within one fingertip. Neither a net force nor a mean pressure bounds the largest local pressure.
