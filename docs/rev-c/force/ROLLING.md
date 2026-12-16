# A moving contact can fool a perfectly calibrated edge sensor

**Guide the face against tipping. Measure the total load across it.** We tested 53 simulated instruments on surfaces that develop resistance gradually. All 53 passed a centred touch with one optical sensor on one side. None passed when the contact moved across the surface during the change. A strain gauge under both sides passed 46. Reducing rotation about sixfold at the guide restored all 53 passes with the gauge or with optical readings on opposite sides.

These are new closed-loop trials of the [calibrated pressure tool](GUIDE_FIT.md). They assume an upright, fixed housing. The second optical reading is a second package on the opposite side. Each package divides two light readings internally. A single edge can reject changing brightness and still be wrong about the force.

## The object can move closer to one edge

A light, round face translates and tips on two springs. Each spring carries half the axial stiffness and damping. Their centres are about 3 mm from the middle. The model uses the mass of a uniform disk 3.9–4.8 mm in radius. At 50 mg and 4.5 mm radius this gives about 2.5 × 10⁻¹⁰ kg·m² of inertia about a diameter.

The [normal reaction](../../../revc/force/wrist/pitch.hpp) acts at a point 1.5–2.9 mm off centre. At a 2 mm offset a 1 gf load applies about 20 µN·m. With 0.66 mN·m/rad of guide stiffness and about 0.54 mN·m/rad from two springs, the equilibrium tilt is about 0.94°. This displaces one edge by about 49 µm. A centred calibration could interpret that displacement as **0.30 gf**. Closing the loop on the wrong edge can then drive the backing into contact.

In the moving test the support point traverses the face to an equal and opposite offset over 18–62 ms. It begins at 512–543 ms. The 1 to 1.25 gf command occurs at 530 ms. During migration the object can add or remove energy. The model includes that work and ignores shear, adhesion and friction at the moving contact. This is a prescribed change in where a narrow object presses. Free rolling or slipping of a real object needs its own dynamics.

## A second sensor works best with a stiffer guide

Each cell gives full passes out of 53 on [identical assemblies](../../../revc/force/evidence/roll_panel_summary.csv). Keep the 30 ms hold tests, change accuracy, early contact, peak and release requirements from the [axial stand](STYLUS.md). Also reject optical runs where either used channel exceeds the upper 1.6 gf calibration point during contact. The test does not certify calibration below zero. A small negative estimate during motion is possible.

| Contact motion | Gauge behind the retainer | One optical site | Two opposite sites |
|---|---:|---:|---:|
| Centre, stationary | 53 | 53 | 53 |
| Near one side, stationary | 53 | 8 | 13 |
| Cross the face | 46 | 0 | 11 |
| Cross with six times the guide stiffness | 53 | 0 | 53 |
| Same stiffer guide, cross in 3 ms | 37 | 0 | 42 |

- **Check each reading.** With two sites near a stationary side load, actual pressure passed on 52 assemblies. Forty had a reading above 1.6 gf, leaving 13 fully in range. A good average can hide extrapolation.
- **Check the real pressure.** With one site and the stiffer guide, all 53 estimated holds and changes looked good during the slower crossing. All 53 physically missed a requirement. With the softer guide and a stationary offset the worst actual peak reached 27.04 gf.
- **Check motion speed.** The 95th percentile of peak tilt for two sites fell from 1.99° to 0.54° when the additional guide stiffness increased from 0.40–0.85 to 2.4–5.1 mN·m/rad. Crossing in 3 ms then increased the 95th percentile of the largest hold error from 0.090 to 0.456 gf. That crossing averages 1–1.93 m/s. It is a stress case.
- **Keep calibration failures and abrupt impacts.** Six of the 53 did not meet the original raw conversion rule. Among the other 47, the stiff guide with two sites passed 47 slower and 36 faster crossings. None of the eleven additional abrupt surfaces passed with any arrangement. Those impacts reached 11.50 gf.

## The equations reproduce the centred stand

A [separate solver](../../../revc/force/roll_check.py) integrates translation, rotation and coil current with SciPy DOP853 under the same recorded voltage. It starts two frames before the selected event and follows the first 1.1 ms around contact or 4.6 ms around the rapid crossing. It combines the two linear springs analytically. Its comparison excludes slider friction, backing and stop contact. It verifies the mechanical response over these intervals, leaving control decisions and long-term drift to other checks.

In [eight comparisons](../../../revc/force/evidence/roll_check.csv), at 48 steps per 50 µs frame the largest difference between corresponding frame peaks was 0.0101 gf. At 192 steps this fell to 0.0026 gf or less. Relative integrated-force differences stayed below 0.075%. The calculated work of the moving support differed by less than 6 pJ. Six selected devices repeated both crossings at 24, 96 and 192 steps. The pass decisions held. Peak differences were below 0.006 gf and step error differences below 0.0001 gf. [Details](../../../revc/force/evidence/roll_panel.csv) and [rebuild](../../../revc/force/README.md#let-the-contact-point-move).

A stiffer guide adds no axial stiffness, mass or friction in this comparison. That makes it an engineering target. Establish the achievable combination of axial and rotational stiffness, available space, physical readout range and effect of the extra mass before selecting a mechanism.
