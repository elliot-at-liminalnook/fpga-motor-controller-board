# Use a light face and spread out the moment when the backing takes the load

**A 60 mg face on a soft suspension cut the first strike. A firm backing then took most of the squeeze.** Varying the backing height reduced the error as the finger crossed from delicate to strong contact. A simpler shape won more of the steady 10.5 N holds. Both shapes tipped too far near an edge. These are competing concepts for a controlled experiment.

## Let the support take over gradually

The [first backing](STRENGTH.md) uses a uniform distribution of clearances. Halfway through the engagement stroke, half the available area supports load. The graded alternative engages just one eighth at halfway. That keeps the transition gentle when the pressure is still low. All three versions assume independent elastic supports on a rigid plate and [stretching strips](PLATE.md).

For displacement beyond the first clearance, call the fraction of the stroke used so far `t`. Within the stroke the engaged area fraction is `t³` and the backing force is `K × stroke × t⁴ / 4`. After full engagement the slope stays at K. The actuator estimates travel from a separate cubic strip approximation and a six-step numerical inversion. The simulated mechanism sees uncertain dimensions and the full stretch law.

| Backing | First clearance | Stroke | Final slope K | Fraction engaged |
|---|---:|---:|---:|---|
| Earlier | 280 µm | 220 µm | 155 N/mm | t |
| Same size as graded | 230 µm | 250 µm | 210 N/mm | t |
| Graded | 230 µm | 250 µm | 210 N/mm | t³ |

The [development sweep](../../../revc/force/evidence/profiles.csv) used 12 cases per force and seed 1125411. I kept the graded shape called `shield` for its entry margin at light contact, practical compression in the centred model and smooth rising force. The [independent seed](../../../revc/force/evidence/face_trial.csv) used 36 cases per force, seed 3610423. Each group uses the same 8:1 reduction, 35 mm arm, calibrated 29.42 N sensor model, pressure controller and 2, 10 and 30 N/mm fixtures. The 4 and 10.5 N ramps take 150 and 320 ms. Each strong hold lasts 300 ms.

| Grip | Backing | Worst first touch | Rising error below 0.25 N | Rising error overall | All force checks | Also within 8 mm |
|---|---|---:|---:|---:|---:|---:|
| 4 N | Earlier | 1.18 gf | 8.72 gf | 8.72 gf | 35 | 35 |
| 4 N | Same size | 1.47 gf | 5.93 gf | 6.53 gf | 35 | 35 |
| 4 N | Graded | 1.18 gf | 4.16 gf | 6.13 gf | 36 | 36 |
| 10.5 N | Earlier | 1.18 gf | 5.60 gf | 5.60 gf | 32 | 20 |
| 10.5 N | Same size | 1.47 gf | 3.91 gf | 4.32 gf | 35 | 23 |
| 10.5 N | Graded | 1.18 gf | 2.37 gf | 3.94 gf | 32 | 20 |

Rising errors are the 95th percentile of the worst absolute error per trial. One gram-force (gf) equals 9.80665 mN. The [cycle checks](GRIP.md) require ±0.25 gf throughout the final 45 ms at each level, limited first impact, no overload, continuous contact through unloading and a clean release. The 10.5 N run needed as much as 12.05 mm including closure of the original gap. Sensor calibration, orientation, offset contact and a hard travel stop need separate tests.

## Keep the mass on the object side small

At 120, 240 and 480 mg nominal moving face mass, the worst first touch rose to 1.25, 1.76 and 2.48 gf. Only 36, 25 and 24 of 36 respectively passed the entry screen. This comparison keeps the controller and damping fixed. The moving mass includes any skin, face-mounted sensor and moving part of its wiring. A sensor behind the light suspension avoids that mass penalty. It must see all the paths to the object.

## Centre motion would be a misleading force reading

The [512-interval strip calculation](../../../revc/force/evidence/grade_static.csv) predicts 466 µm motion at 10.5 N for the graded backing. Strip strain reaches 4.12% and peak compression reaches 11.79% of the assumed 2 mm depth. A 3.3 mm radius gives a nominal 12.28 MPa modulus. At 31.4 N, motion reaches 566 µm and strain and compression reach 5.84% and 16.80%. These are model demands. The elastomer, wear, bonding, coupled deformation and fatigue remain unqualified.

- With [32 equal supports](../../../revc/force/evidence/grade_rows.csv), a controller holding the theoretical displacement at 10.5 N misses by −2.95 gf even with perfect heights. Across 64 hypothetical sets with a common ±20 µm offset and an independent ±20 µm per support, the largest miss was 459 gf. Feedback would change the displacement. This is an open-loop error.
- The [360 off-centre cases](../../../revc/force/evidence/grade_tilt.csv) include 4 failed solves. Only 313 gave positive local stiffness with no force outside the plate. Even those can tip. At 10.5 N applied 3 mm off centre with no shear, the centre-first graded example tilted 16.9°, unloaded two strips and reached 22% strain. Centre displacement alone implied 0.005 N. Seek a guided, low-friction face, constrain the contact point or divide the contact into smaller cells before relying on this design.

## Keep borderline failures visible

The [solver tests](../../../revc/force/tests/test_graded.py) compare the support with numerical quadrature, an independent root solver and mechanical energy. The original average force near final engagement divided two differences evaluated at different floating-point precision. A crossing in the 10.5 N development trial failed even with eight times more steps. Using the represented endpoints consistently now keeps the energy discrepancy below 10 nJ on that case.

The [hold sensitivity tests](../../../revc/force/evidence/sensitivity_hold.csv) revisit three earlier failures. On 10.5 N fixture 11 the peak late error was 0.837, 0.831, 0.149, 0.373 and 0.253 gf as the integration rate increased by factors of 1, 2, 4, 8 and 16. All six alternate noise seeds at four times the rate failed, as did all three switched-drive replays. Static friction, switching phase and noise make a single near-threshold classification fragile. Keep the original failures and rerun with perturbations.
