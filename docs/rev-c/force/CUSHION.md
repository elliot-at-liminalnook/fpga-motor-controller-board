# A soft landing needs room before the hard support

**Keep the load-bearing support clear during delicate changes. Leave a way for air to escape.** The best centred version of a vented, guided face passed all 18 simulated grips at 4 N and all 18 at 10.5 N. Each included touching at one gram-force (gf), adding and removing 0.25 gf, squeezing, adding and removing 1 gf during that squeeze, returning to the delicate test and releasing. Only **10 of the 18** stronger grips fit the earlier 8 mm travel allowance. The extra compliance also permits tilt on one side. The [off-centre test](GUIDANCE.md) limits what the centred simulations establish.

## A fast disturbance favours a light, flexible face

I moved the object 25 micrometres into the finger and back while the controller held 4 N. The movement follows a sine raised to the fourth power. The controller receives sensor data, with no warning of the bump. The [earlier test](WALL.md) used a hard backing. Here the same electrical, drive, friction, force gauge and acceleration models operate with several fingertips. The independent object has stiffness of 2, 10 or 30 N/mm. The reference contact loss factor is 0.14 at 80 Hz and 4 N.

The table reports the largest **change from the force just before contact motion**, in either direction, including peaks inside a 50 microsecond control frame. Each value covers [nine matched finger simulations](../../../revc/force/evidence/pulse.csv) per duration. The column on the right counts physical accelerations that exceeded the modeled ±8 g sensor range during the shortest disturbance. A gf is 9.80665 millinewtons. Here g on an accelerometer means 9.80665 metres per second squared.

| What touches the object | 0.5 ms | 1 ms | 2 ms | Acceleration clipped |
|---|---:|---:|---:|---:|
| Previous hard backing | 97.55 gf | 69.44 gf | 55.55 gf | 9/9 |
| Long flexible strips and soft backing | 20.51 gf | 5.89 gf | 4.88 gf | 0/9 |
| Guided support with a thin massless skin | 110.16 gf | 26.30 gf | 8.89 gf | 6/9 |
| Suspended disk, no second stage | 23.06 gf | 14.39 gf | 16.62 gf | 7/9 |
| Same disk over a second spring stage | 22.93 gf | 11.75 gf | 8.04 gf | 0/9 |
| Second stage with a 50 mg disk target | 18.05 gf | 12.23 gf | 8.14 gf | 0/9 |

**The controller can miss the overload.** In those 54 half-millisecond runs, 22 clipped before filtering. Zero delivered an acceleration reading above the existing 96% threshold. The simulated sensor first clips the input, then filters it and samples at 8 kHz. I added an independent observer for the physical clip. The controller cannot read that observer. Check actual overload, recovery and sampling phase before allowing any acceleration estimate to override an independent limit.

At 10.5 N, in [15 separate runs](../../../revc/force/evidence/cushion_load.csv) with the earlier piecewise motion, longer flexible strips cut the worst 2 ms frame error from 65.3 to 8.24 gf. They needed up to 15.43 mm of drive travel. Increasing link stiffness reduced that to 12.71 mm, still above 8 mm. Modelled strip extension in [the grip](../../../revc/force/evidence/elastic_big.csv) reached 16.4%. The softest proposal needs a material and endurance test. The middle setting retained [80 Hz tracking](../../../revc/force/evidence/elastic_tone.csv) on all 15 simulated fingers. With a repeated ±2.04 gf pattern, the largest settled root mean square error was 0.079 gf. Initial error reached 3.24 gf.

## A numerical corner can look like an impact

The original script joined consecutive displacement samples by straight lines. Every change of speed instantaneously changed the force of the simulated damper. Taking smaller integration steps preserved these corners. I kept that case as a regression and supplied position, velocity and acceleration at both ends of each frame. A fifth-degree polynomial now joins them smoothly. The body that applies the disturbance exchanges work with the fingertip at each integration step.

Here is [one double suspension](../../../revc/force/evidence/pulse_refine.csv), device 2 with seed 960574 and the 0.5 ms bump. The difference between force averaged over a frame and peak force matters.

| Input between samples | Mechanical step | Largest frame average change | Largest change within frame |
|---|---:|---:|---:|
| Straight lines | 2.08 µs | 21.41 gf | 121.62 gf |
| Straight lines | 0.52 µs | 21.40 gf | 133.95 gf |
| Smooth | 2.08 µs | 21.01 gf | 21.88 gf |
| Smooth | 0.52 µs | 21.00 gf | 21.88 gf |
| Independent continuous, rotor fixed | Exact frame integral | See [test](../../../revc/force/tests/test_pulse.py) | 21.85 gf |

The [independent calculation](../../../revc/force/pulse.py) linearizes the springs and dampers at the hold force and locks the motor. Two coupled sine and cosine pairs plus a constant drive the motion exactly. A matrix exponential gives the integrated force each frame. I sample its peak 48 times per frame and check the integral against a separate adaptive differential equation solver. The smooth nonlinear simulation and linear model differ by 0.041 gf root mean square here. The original hard backing differs by up to 2.68 gf in this comparison. A moving motor and the nonlinear contact can matter. The check only covers this short, specified shape. Abrupt velocity changes remain credible for a collision with a hard edge.

## The first-contact test distinguishes equal-looking pads

A stiff lateral guide alone failed every [delicate cycle](../../../revc/force/evidence/skin_light.csv). A trial skin in series added travel x = bF + dF/(P+F) to a linear contact. I chose a limiting extra depth d of 0.4 mm, a half-depth force P of 10 mN and a high-load compliance b of 4 micrometres/N. Varying depth by ±25%, P and b from half to double and the support independently restored all 15 grips at 4 N. The 0.5 ms bump exposed its heavy moving support. This response curve was a design target.

I then solved for a **physical candidate**. A 7 mm diameter flat centre hangs inside a 12 mm diameter ring of stretched silicone. Air can escape behind it. The disk first travels on the film, then presses a separate backing. [Membrane equilibrium](../../../revc/force/annulus.py) assumes a thin incompressible rubber sheet. The model balances radial tension, circumferential tension and vertical force at each radius. An independent derivative of stored energy checks the force. A compact spring law for the controller trials differs from those equilibrium forces by less than 0.63% at 33 points from 10 µm through 1.6 mm for each of three initial stretches. The membrane calculation and [two published stiffness values](SOURCES.md) remain estimates for this application.

With a 50 µm sheet and a 0.44 mm gap, only [11 of 15](../../../revc/force/evidence/crown_light_cases.csv) passed at 4 N. The same four failures appeared with a second spring underneath. The backing came into play during the smallest commands. A fourfold increase in membrane stiffness recovered all 15. **Making the first layer too soft can make first contact harder.**

For a second comparison I used 185 µm, 1.2% initial stretch, a 0.60 mm gap and a 14.2 N/mm backing. I estimated the additional small-motion stiffness from clamping a tensioned plate. I varied initial stretch by ±50%, thickness by ±8%, initial modulus by ±23%, gap by ±65 µm, backing rate by ±15% and face mass by ±25%. These are exploratory variations. The planner uses a single nominal spring, including for the low modulus cases. The moving beam is 1 g plus the modeled attachments. The link stiffness and its nonlinear term are five times the earlier nominal values.

| Centred variant | Lowest force to reach backing | [4 N tasks](../../../revc/force/evidence/vent_light.csv) | [10.5 N tasks](../../../revc/force/evidence/vent_strong.csv) | Strong tasks within 8 mm |
|---|---:|---:|---:|---:|
| Earlier 50 µm design | 1.15 gf | 16/18 | 16/18 | 10/18 |
| 185 µm, 1.5 MPa | 9.86 gf | 18/18 | 17/18 | 11/18 |
| 185 µm, 0.4 MPa | 2.63 gf | 18/18 | 17/18 | 11/18 |
| 185 µm, 0.4 MPa, ignore edge bending | 2.21 gf | 18/18 | 17/18 | 11/18 |
| 185 µm, 1.5 MPa, second spring stage | 9.86 gf | 18/18 | 18/18 | 10/18 |

The 50 µm calculation extrapolates beyond 1.6 mm in 14 of 18 strong trials. The other variants stay within the displacement fit. The 10.5 N request represents about 1.07 kg-force per finger. The 8 mm allowance includes the starting gap and object indentation. A 2 N/mm object alone consumes 5.25 mm at that load. The allowance is a comparison choice, independent of the owner's requirements.

The second stage reduced the [worst 2 ms change](../../../revc/force/evidence/pulse_vent.csv) from 24.16 to 9.20 gf. At 0.5 ms it changed 31.47 to 30.71 gf. These 80 mg estimates do not include the wider rim proposed for offset contact. All tests here use the averaged electrical plant and the native controller. The cutoff for holding is ±0.25 gf during the last 45 ms of each level. A real device must also meet calibration, grip strength, protection and thermal requirements.

## A plugged vent is a new failure case

An isothermal 67.9 mm³ chamber at 101.3 kPa with an effective swept area of 69.2 mm² adds about 7,150 N/m at first touch. Four hypothetical 1 mm holes through 1 mm of material give only [0.00054 gf estimated steady drag](../../../revc/force/evidence/ports.csv) at 6 mm/s and 1.83 mg of air inertia. This short tube calculation neglects pressure losses at entrances, squeeze flow, leakage, partial obstruction and the shape of the cavity during large deformation.

With open holes the [nine initial touches](../../../revc/force/evidence/seals.csv) peaked at or below 1.24 gf rounded. A sealed chamber missed the 1.5 gf threshold on every attempt and reached 5.54 gf. Maximum travel with trapped air was under 7 µm. The sealed approximation only covers the beginning of contact. A future fixture should check vent obstruction and vent pressure, load versus displacement, creep and release on the same installed sample.
