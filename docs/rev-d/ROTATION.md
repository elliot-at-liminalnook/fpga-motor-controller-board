# The best-looking guide advantage vanished when the load could turn

**Do not rely on opposing guide curves to rescue a slipping object.** They appeared to nearly triple successful recoveries when the simulator prevented the object from rolling. On an otherwise identical cylinder free to turn, they lost the gain. A second sample confirmed the result. Avoid inferring useful work from an artificial constraint.

[Guide model](../../revd/guides.py) · [Rolling comparison](../../revd/roll.py) · [Momentum tests](../../revd/tests/test_roll.py) · [2,880 initial trials](../../revd/evidence/guides.jsonl.gz) · [2,752 follow-ups](../../revd/evidence/roll.jsonl.gz)

## Guide geometry acts on the object and the motor

A flexing strip gets shorter as it bends. A lever swings in an arc. Both can move the finger vertically during a horizontal squeeze. For a 40 mm strip, use 1.2 / 40 mm as the curvature in a shallow quadratic approximation. For a 35 mm pivot, use the actual circle. In each case the derivative of height with closing distance multiplies the contact shear to give a reaction on the motor. Omitting it creates free work. The fixture records the residual from applying the previous step's reaction. The 95th percentile peak residual for the opposed strip in the initial study was 0.39 µJ.

Place the strip's zero slope halfway through the 8 mm stroke for the centered version. Compare opposite curvatures about the origin, a common rising motion, an ideal straight guide, shifts of the center and an out-of-square installation. The assembly trial adds 0.12 mm center scatter, 0.005 radians common tilt scatter and 0.004 radians per finger. All of these are modeling assumptions. When a constrained object cannot turn, differential motion of its two sides loads one surface against the other. With rotation it can unwind that stored energy.

## Separate real rescues from rotation

The alternatives use the [medium material model](RECOVERY.md), four times the original vertical object stiffness, 35 µm weakening and 30 ms recovery. Use the same 1 kHz sensor, 94% single-sample threshold, 1 ms effective delay and 440 N/s rise. Test the 55% remaining friction and the diagnostic 4.7–5.9 N requirement. Count only detected recoveries after actual movement above 20 µm. These are design challenges on normally assembled units without the full startup selection. They do not enter the [matched score](PANELS.md).

| Strip, 96 pairs per row | Fixed shock | Diagnostic rescue | Carry |
|---|---:|---:|---:|
| First, centered, locked rotation | 7 | 47 | 92 |
| First, opposed, locked rotation | 20 | 46 | 88 |
| First, centered, solid cylinder | 7 | 44 | 91 |
| First, opposed, solid cylinder | 6 | 44 | 91 |
| New, centered, locked rotation | 11 | 51 | 88 |
| New, opposed, locked rotation | 18 | 51 | 86 |
| New, centered, solid cylinder | 11 | 47 | 87 |
| New, opposed, solid cylinder | 11 | 46 | 87 |

Seeds 372613821 and 83561931. The rigid pivot shows the same reversal on the original population, with a 21-to-8 reduction for the opposed guide. Of the six actual rescues with the first opposed strip, five meet an additional 2° orientation and 5°/s settled velocity screen. On the fresh population all eleven rescues in both configurations meet it. Relative motion that helps one task may be commanded explicitly if the application calls for it. [Yuan and colleagues](https://arxiv.org/abs/2306.09946) explore active tactile rollers, a different, instrumented mechanism.

## Verify torque and conserve energy separately

A cylinder of radius 22 mm experiences the difference of the two vertical forces times the radius. Give a solid cylinder half the inertia of a thin hoop with the same mass and radius. Reintegrate angular momentum from recorded forces. Halve the radius with the same dimensionless inertia and verify twice the angle and identical shear. Compare vertical and rotational energy against work input and the losses. The largest recorded balance error over the control and two recovery trajectories was 0.321 nJ rounded upward. Increasing the vertical substeps from two to eight on the first 32 fresh pairs for both mountings left all carry and rescue flags unchanged. The largest diagnostic slide difference there was 0.0204 mm rounded upward. Neither check verifies normal contact discretization or physical friction.

With a centered guide the fresh cylinder rotates less than 0.13° through the unchanged trial among successful carries. The failures rotate about 50° at the median. The 95th percentile across all attempts is therefore misleading for a successful grasp. The study assumes a circular body, centered mass, vertical shear at opposite sides and an ideal table without a horizontal or angular restraint. It cannot establish the final orientation after landing. Test rolling friction, asymmetric loads and floor coupling independently.
