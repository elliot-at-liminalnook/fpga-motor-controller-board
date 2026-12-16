# A quarter gram-force is easier to change than a gram-force is to land

**A simulated moving-coil tool made both 0.25 gram-force (gf) adjustments around 1 gf on 72 new fixtures.** At 4 mm/s, 12 first contacts broke the peak limit. Slowing to 0.4 mm/s passed all 72 and stretched median entry into a steady hold from 227 ms to 1.91 s. The earlier [coated fingertip](LAYER.md) was much faster on its own contact model. Neither result qualifies a real surface.

## The sensor can report contact while the tip is in the air

A moving coil slides a small carriage. A soft spring connects a light disk to the carriage. The disk meets the object first. A force gauge behind the spring also has to accelerate its retainer. A 0.75 g retainer accelerating at just 3 m/s² adds **0.23 gf** to the reading. That can trigger pressure control before the disk touches anything.

The [development comparison](../../../revc/force/evidence/stylus_rank.csv) tested 17 controllers on the same 36 virtual tools. One controller made every requested step and still reached **54.72 gf**. It mistook acceleration for touch in 15 trials. Ramping the search velocity over 30 ms removed all 15 false detections. The number passing every screen rose from 12 to 25. The remaining peaks reached 11.09 gf.

[Fixture 3](../../../revc/force/evidence/stylus_refine.csv) isolates the effect. A sudden 7 mm/s request tripped the detector 26.35 ms early. Pressure feedback then accelerated the tip to 38.39 mm/s at contact. Removing the retainer's inertia in software reduced that to 6.93 mm/s. Keeping the retainer and ramping the speed gave 6.99 mm/s. The peak fell from 8.60 to 1.59 gf, still above our proposed 1.5 gf limit for this experiment.

## Measure a real force change at both speeds

[Separate speed and gain trials](../../../revc/force/evidence/stylus_speeds.csv) used the original 36 tools. The [next 72](../../../revc/force/evidence/stylus_fresh.csv) came from seed 288974. Each faced the same 1 → 1.25 → 1 gf pattern and an opening request at both speeds. The controller never receives the gap, surface parameters or simulator's contact force.

| Result on the same 72 | 4 mm/s | 0.4 mm/s |
|---|---:|---:|
| Actual hold, both changes and clear release | 72 | 72 |
| Also passes detection and peak tests | 60 | 72 |
| Largest peak before the increase | 11.92 gf | 1.325 gf |
| Worst absolute error in the scored holds | 0.089 gf | 0.143 gf |
| Worst error in the size of a 0.25 gf step | 0.0424 gf | 0.0490 gf |
| Median delay from first touch to detection | 10.75 ms | 98.03 ms |
| Slowest entry into a 20 ms hold | 343 ms | 3.06 s |
| Highest simulated coil current | 90.6 mA | 89.5 mA |

Each hold test uses the last 30 ms of its segment. Every 50 µs mean reaction must be within 0.25 gf of the target. Each change between consecutive **actual** means must be within 0.0625 gf of the intended change in that direction. We require clearance and zero force throughout the last 30 ms of release, no veto, sensor overrange or mechanical stop. Full credit also needs detection after physical contact, a peak through first hold of at most 1.5 gf and a whole-trial peak of at most 1.75 gf. The search allowance scales with speed. The next two holds last 80 ms each. These are study criteria. A living subject, fragile part or slip risk can impose very different limits.

## The first micrometre can decide the result

The [same 72 models](../../../revc/force/evidence/stylus_depth.csv) gave radically different peaks when I changed how quickly resistance to motion begins. The wall force during contact is spring force plus damping on approach. Turning on all damping immediately creates a step of force equal to damping coefficient times speed. At 30 N·s/m and 4 mm/s that step alone is 12.24 gf. [Related impact models](SOURCES.md#separate-the-moving-surface-from-the-arm) explain the discontinuity. We have no measurement that selects this model or its alternatives.

| Distance for damping to reach full value | Pass at 4 mm/s | Worst peak before the increase |
|---|---:|---:|
| Immediate | 5/72 | 11.92 gf |
| 1 µm | 72/72 | 1.134 gf |
| 10 µm | 72/72 | 1.134 gf |
| 100 µm | 72/72 | 1.134 gf |

A force sensor with millisecond delay can miss that peak entirely. The decisive measurement would record the first micrometres on representative objects with an independent high-bandwidth force reference. Check sensitivity to rise time, contact area and sample alignment before choosing a speed.

## Choose feedback from mass and spring stiffness

The [controller](../../../revc/force/wrist/direction.hpp) estimates speed from relative position, cancels the estimated guide spring and damps motion. It uses proportional and accumulated pressure error after touch. A separate weight on the requested pressure lets us tune the command response without weakening the correction for disturbances.

For sustained contact on a hard surface, approximate the disk and electronics as fast. Let m be moving mass, k the spring stiffness behind the disk and d the combined mechanical, electrical and commanded damping. In the frequency variable s the characteristic polynomial is

`m s³ + d s² + k(1 + Kp) s + k Ki`.

[Matching coefficients](../../../revc/force/stylus_tune.py) to `m (s + λ)³` gives three equal rates of decay. Set the target weight to `m λ²/k`. The predicted force response is `λ²/(s + λ)²`. Allocate the slowly increasing planned effort separately so it uses less of the limited feedback range. In the absence of saturation this leaves the same command.

At λ = 155 per second the calculation predicts a 21.66 ms rise from 10% to 90% of the change. The [noise-free electromechanical model](../../../revc/force/evidence/stylus_response.csv) takes 22.8 ms. It retains two masses, sampled control, gauge delay and winding dynamics. This agreement applies only before the backing engages.

## What the simulated head needs

- The [moving-coil reference](SOURCES.md#short-stroke-actuator-options) is the Moticont LVCM-013-025-03M. We use its 9 g coil, 2.22 N/A centre force constant, 4.6 Ω and 0.5 mH as starting points. The off-centre curve estimates magnetic sensitivity from the continuous force graph. It is also used for the voltage induced by motion. A voltage update arrives one 50 µs frame late. We model a 5 V driver with finite resolution, a 0.72 A command limit and independent winding state. Its switching, heating and supply protection are unverified.
- The [parameter draw](../../../revc/force/stylus_panel.py) varies carriage mass from 14 to 22 g including 0.25–1.8 g of retainer. The disk weighs 40–90 mg. Its spring spans 38–86 N/m. Backing engages after 0.35–0.48 mm. A guide spring, viscous drag and a friction element that sticks before sliding resist the carriage. It has 4 mm each way and a 3.2 mm measured travel veto. Gaps range from 0.15 to 1.15 mm. Contact stiffness spans 2.5–100 N/mm. The first studies balance weight and start from rest.
- The [gauge and conversion assumptions](SOURCES.md#force-sensors-and-conversion) use a 500 g bridge scale at 5 V and a 7,200 sample/s converter model. Five 64-sample moving averages at 921.6 kHz precede a second averaging stage, transport and a control filter. We vary offset, gain, drift, noise, sample phase and delivery time. The commercial gauge supplies a sensitivity range. Its dimensions do not establish that it fits this moving mass. A compact gauge and retainer still need a design. Long-term creep and temperature remain open.
- The [physical model](../../../revc/force/wrist/stylus.hpp) records independent contact, the force transmitted to the gauge and the force estimate used by the controller. It integrates impulse and work. All results here are simulations with assigned variation, without calibrated probabilities.

## Independent integration caught a false vibration

The [24 cross-checks](../../../revc/force/evidence/stylus_oracle.csv) use a separate adaptive differential-equation solver around 12 first impacts. They replay applied voltage from a known state without guide friction or contact with the backing. Increasing mechanical updates per control period from 48 to 192 reduced the largest peak difference from 1.043% to 0.266% and the impulse difference from 0.343% to 0.086%. This checks numerical agreement on a specified wall law.

The [earlier integration rule](../../../revc/force/evidence/stylus_refine.csv) evaluated spring force at the old position but moved using the mean of old and new speeds. It added energy. At 32 updates per frame, tool 25 reached 3.32 gf. At 384 it reached 1.212 gf. Using the new speed for displacement agreed within 0.0001 gf across 24–384 updates. Preserve this failed case alongside the [moving arm test](FLIGHT.md).

[Replay the pressure tool](../../../revc/force/README.md#replay-the-moving-coil-tool).
