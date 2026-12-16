# A small rounded contact protects the first touch

**Keep a compliant, rounded contact for the precision tip.** At 0.05 gram-force (gf) a thin soft layer let 48 of 48 simulated approaches pass at the faster setting. Direct contact with the same objects passed 30. The layer alone cannot protect against [flat contact](#the-first-fraction-of-a-millisecond-matters), [zero drift](DRIFT.md), [adhesion](TACK.md) or [water](WET.md).

## A small patch grows as the finger presses

A fingertip may have the same mass and the same average pressure reading with two different contact shapes. When a rounded surface meets an object, a tiny patch yields at first. As more material comes into contact it takes more force to press farther. A broad flat face can apply a sharp blow through nearly all of its area at once.

We gave the layer already counted in the [moving mass](PIVOT.md) its own deformation. We put the [elastic layer](LAYER.md) and the object in series. The object has a spring and a damper in parallel. A damper resists motion. In this model it cannot pass the full velocity of the incoming fingertip directly to the object. The layer must compress first.

The [686 tests](../../../revc/force/evidence/gel.csv) use 48 devices, seed 2893333. The position of contact on each tip is fixed, up to 2.9 mm from centre. Initial clearance is 42–158 µm. The effective radius of the rounded contact spans 4–16 mm, coating thickness 150–250 µm and Young’s modulus 60–420 kPa. These are trial properties. The controller sees none of them. The 60 N/m nominal suspension still uses two optical sensors with an assumed −0.95 drift correlation.

| Requested | Approach cap and response per second | Direct contact complete | With layer complete | Worst direct peak | Worst layer peak | Median time with layer |
|---|---|---:|---:|---:|---:|---:|
| 0.05 gf | 0.4 mm/s and 42 | 39/48 | 48/48 | 0.812 gf | 0.0622 gf | 384 ms |
| 0.05 gf | 0.8 mm/s and 72 | 30/48 | **48/48** | 1.318 gf | 0.0624 gf | 228 ms |
| 0.05 gf | 2.0 mm/s and 100 | 21/48 | 47/48 | 1.955 gf | 0.0626 gf | 168 ms |
| 0.10 gf | 0.8 mm/s and 72 | 37/48 | 48/48 | 1.791 gf | 0.1158 gf | 182 ms |
| 0.10 gf | 2.0 mm/s and 100 | 21/48 | 48/48 | 3.719 gf | 0.1181 gf | 97 ms |

The times measure entry into the ±25% band from the request, including travel. Speed can be below its cap because [the pressure error sets the speed](FEATHER.md). Each complete touch includes the earlier peak, an 80 ms hold at the end of 750 ms of pressing, and clearance. All layers stayed within the geometric screens. With independent drift the slowest setting still failed 18 of 48 at 0.05 gf despite all 48 indicating an acceptable hold.

The [288 direct comparisons](../../../revc/force/evidence/gel_summary.csv) retain the previous abrupt or gradual onset of damping against an undeformable covering. That label sorts the results in both columns. In the new model all damping acts through the layer. Object displacement can decay after contact ends. The change tests the physical interface including the way damping enters. It cannot isolate the effect of material stiffness alone.

## The first fraction of a millisecond matters

**Even a flat 1 mm diameter contact failed on every bonded layer.** We switched to the [longer spring and compact coil](SPAN.md), kept the same 48 devices across this second comparison, aligned the contact at the centre and asked for 0.025 gf. Actual closing speed was 1.56–1.64 mm/s. The peak limit was 0.0375 gf.

| Centre contact | Median peak | Worst peak | Final hold | Complete |
|---|---:|---:|---:|---:|
| Rounded, varying radius | 0.0265 gf | 0.0335 gf | 48/48 | 48/48 |
| Rounded, fixed 8 mm radius | 0.0263 gf | 0.0297 gf | 48/48 | 48/48 |
| Flat 1 mm diameter, simple compression | 0.0334 gf | 0.0593 gf | 48/48 | 28/48 |
| Flat 1 mm diameter, bonded | 0.0675 gf | 0.1171 gf | 48/48 | **0/48** |
| Flat 2 mm diameter, bonded | 0.1485 gf | 0.2794 gf | 48/48 | 0/48 |
| Flat 8.5 mm diameter, bonded | 0.7492 gf | 1.3505 gf | 48/48 | 0/48 |

These [408 simulations](../../../revc/force/evidence/facearea.csv) include repeats at finer time steps. The full-width bonded peaks occurred within the first two 50 µs frames. The optical estimate took milliseconds. Changing processor speed alone cannot soften a blow that precedes the measurement.

The flat model uses a fixed circular area. The simple case divides modulus times area by thickness. The bonded case solves a cylindrical punch on a laterally extended layer bonded to a rigid base with Poisson ratio 0.49. A finger of the same diameter as the punch lacks material outside its rim. The full-width result is a stress case for confinement. Even the simple model failed all 48 full-width and 2 mm contacts. Real tilt, roughness, bulging and incomplete engagement alter those peaks. A crown must also avoid touching the surrounding shoulders.

## What the time step can miss

**A separate wave calculation favours the rounded geometry.** It does not prove the instantaneous load. A plane longitudinal wave resists sudden contact with a rigid wall at a pressure of density times sound speed times closing speed. Before the first reflection returns across thickness h, the wave travels 2h. We used 1,100 kg/m³ and [957–1,007 m/s](SOURCES.md#early-waves-and-dry-adhesion). This takes less than a microsecond. The surface moves less than 1 nm in that time.

For a sphere of radius R moving at v, the approximate intersected area at time t is 2πRvt. At one round trip, the force scale is 4πρRhv². It stayed below 0.000014 gf. An ideal flat 1 mm disk engaging everywhere at once gives 0.138–0.145 gf at 1,007 m/s, or up to 0.139 gf if we allow the object to move against its assumed damper. Sub-nanometre flatness, lossless plane waves and extrapolation of the damper to this frequency are unrealistic. These separate estimates show why using the entire area at once is consequential. We did not add them to the slower simulation peaks.

## Two numerical checks agree on the rounded impact

1. The [native layer](../../../revc/force/wrist/gel.hpp) uses a 256-ring elastic solution. It integrates the object exactly for constant force over a substep. On compression it adds the elastic force times the relative speed times 2 s/m. We also ran the zero-rate term, an incompressible material and a sliding base. The [primary rounded comparison](../../../revc/force/evidence/gel_summary.csv) used 48 integration steps per 50 µs. Seven repeats at 96 and 192 steps changed peaks by less than 0.000060 gf. Eight full-width bonded flat repeats at a quarter step changed the peak by up to 0.0121 gf. All still failed.
2. A [separate integrator](../../../revc/force/replay_film.py) took only the moving carriage trajectory and starting state. It rebuilt pressure with 512 rings and a different interpolation. It solved the face translation, rotation, object movement and force integral by adaptive Runge–Kutta integration from 2 ms before touch through the following 26 ms. In [48 comparisons](../../../revc/force/evidence/replay_film.csv), the largest difference in a 50 µs average was 0.000021 gf. Face motion differed by at most 0.54 nm. This tests the numerical treatment of contact. It shares the elasticity equations and prescribed carriage motion.

The contact model concentrates the entire mass on the plate. It omits internal wave motion, shear, tilt across a finite patch, adhesion, air drainage and local surface texture. These checks cannot establish an object damage threshold.
