# The hand can feel a slope, but a tiny wrist motion can fool it

**Use load changes to test a hypothesis about surface direction. [Measuring width at different heights](CALIPER.md) supplies a separate check.** On 18 simulated one-degree tapers, estimating each angle by touch brought completed lifts with accurate average squeeze from 5 to 16. Supplying the correct angles reached 17. In a second test, just one micrometre of unexpected height change made five of six heavy cases miss the target. All six estimates looked usable to the controller.

## Two load changes reveal how the surface bends

A sloping surface can bend differently when pressed perpendicular to it or pulled along it. That difference lets a horizontal squeeze generate a vertical reaction. We measure the reaction while the object sits on a table. A second motion measures how hard it is to move vertically.

1. Start with [the same two actuators](INCLINE.md) and contact sensors. After the light touch, squeeze at 1.45 N per side and lower the wrist 32 micrometres to keep the object seated.
2. Hold the wrist still and raise the commanded squeeze to 4 N. Lower the wrist another 64 micrometres. Use the last 48 ms of each 80 ms hold. The probe adds 585 ms before lifting.
3. Estimate each angle using motor position and measured horizontal and vertical forces. Return to the original height and lift. Use the angles only after the last reading and 4 ms of processing allowance. Check every preceding sample against an uncorrected run.
4. Repeat each loaded adjustment with that change omitted. Score the external request, the simulated reading and the delivered pressure separately. The [same criteria](INCLINE.md) apply throughout.

The calibration uses a separate 1 kg flat article with 10 N/mm normal stiffness, different instrument noise and centred gaps of 0.65 mm. It learns the cross-axis motion of each sensor and internal travel between the two forces. It assumes those properties remain unchanged. The procedure requires permission to touch and push against a known support. A fragile article with a low force limit cannot use this 4 N test. The [independent test](../../../revc/force/tests/test_probe_plane.py) constructs the compliance matrix separately and adds known shifts in lateral position. It exposed a small missing correction in the flat reference. The estimator now also removes the change in horizontal position caused by vertical load on that reference.

## Equal stiffness leaves the angle invisible

Compliance means displacement per unit force. Write U and V for horizontal and vertical compliance and H for the cross term. A small change in closing force C and vertical load S gives changes in position along two axes.

```text
Δx = U ΔC + H ΔS
Δz = H ΔC + V ΔS
```

Solve the second equation using two different load changes. The flat reference removes the instrument's contribution to H. Sum the motor travel from both fingers, subtract internal travel and the estimated cross term, and divide by the sum of force changes to estimate U. Any common translation of the object cancels. This assumes both contacts have the same horizontal compliance.

If the contact stays stuck and has two elastic axes, rotating its compliance matrix gives tan(2θ) = 2H / (U − V). The small-angle branch gives the proposed tilt. Equal principal compliances erase all information about θ. We also assume vertical sensor compliance is small compared with the pad. At a 100 micrometre per newton difference in compliance, an unnoticed 1 micrometre motion during the 2.55 N squeeze adds about 0.225° of angle error. The static equations cannot distinguish this motion from a real slope.

## Good calibration solves one problem at a time

The [simulation table](../../../revc/force/evidence/probe_plane.csv) includes the same probe motion even for the comparisons with horizontal readings and with perfect angle input. For the two 18-case groups we use new instruments and openings with seed 5883155. We repeat six of those cases, three each at 230 g and 360 g, under individual disturbances. These are designed counterexamples.

| Grip and change from baseline | Angles accepted | Physical task passed | Average squeeze and change passed with task | 95th percentile worst angle error |
|---|---:|---:|---:|---:|
| One-degree taper | 18/18 | 17 | 16 | 0.091° |
| One-degree parallel tilt | 18/18 | 18 | 18 | 0.091° |
| Taper, 1 µm height error during squeeze | 6/6 | 6 | 1 | 0.265° |
| Vertical motion 3% larger | 6/6 | 6 | 4 | 0.059° |
| Vertical force gain 8% higher | 6/6 | 6 | 2 | 0.171° |
| Normal compliance ±20%, shear stiffness ±30% | 4/6 | 6 | 2 | 0.485° |
| Equal stiffness in both directions | 0/6 | 6 | 0 | 18.82° |
| Elastic sphere slip model | 5/6 | 4 | 3 | 0.189° |
| Human fingertip slip pattern | 2/6 | 5 | 0 | 11.77° |
| Vertical reading frozen before the probe completes | 0/6 | 6 | 0 | No fit |
| Vertical sign reversed | 0/6 | 6 | 0 | 1.738° |

The angle column includes rejected finite estimates. The simulation continues with horizontal control after rejection to expose the consequences. A real system would need to decide whether to attempt the lift at all. The thresholds in the [estimator](../../../revc/force/probe_plane.py) are experimental. They reject stale packets, poor excitation, negative or very small compliance, principal compliance differences under 55 µm/N, tilts above 6° and a vertical displacement check that misses by over 0.8 µm. These checks still admit the hidden wrist motion. A freeze *after* this test remains dangerous.

The one-degree taper saw support force up to 4.55 N including object weight. Relative to horizontal control, fitting reduced the 95th percentile average squeeze error from 3.207 to 0.233 gf over all 18 cases. With perfect angles it was 0.157 gf. Each method still changed the physical average by 1 gf within tolerance in every case. This is further evidence that changing pressure accurately and knowing its value require different tests.
