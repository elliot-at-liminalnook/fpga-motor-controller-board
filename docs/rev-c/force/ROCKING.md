# The finger hits its own support after it touches the object

**A pressure spike appeared 35 to 63 milliseconds after the first touch.** Six simulations overshot our 1.5 gram-force (gf) screen despite a gentle initial collision. In each, one support under the tilting pad began carrying load before the peak. Reducing the extra gain on slow force errors lowered all six peaks below 1.33 gf. Keep this case when evaluating faster control. Even a correct average pressure can conceal that second impact.

## The robot can read less than half the true pressure

Here is [device 14 in the combined challenge](../../../revc/force/evidence/rocking.csv). The target stayed at 1 gf. A 3 mm lever is the normal off-centre test. The combined test varies the point of contact and includes less predictable materials and assembly. Positive time starts at physical contact.

| What happened | Earlier controller | Lower gain |
|---|---:|---:|
| First support touches | 50.60 ms | 51.75 ms |
| Speed into that support | 10.28 mm/s | 8.74 mm/s |
| Highest force at the object | 1.502 gf | 1.322 gf |
| Time of that peak | 58.65 ms | 52.30 ms |
| Controller estimate at the peak | 0.671 gf | 0.519 gf |
| Time to stay within 0.25 gf | 84.3 ms | 91.2 ms |

In the worst seating error, device 23, lowering the gain slowed the first support impact from 8.75 to 4.20 mm/s. The actual peak fell from 1.605 to 1.153 gf. With the original controller, the filtered force estimate at that instant was 0.818 gf. A limit on the estimate alone would miss the peak. Replaying these six cases at one, two and four times the usual solver rate moved the peak at most 0.006 gf relative to the finest result. The first collision and subsequent rocking were separate events at all three time steps.

## Cushion the first hit and damp the later rocking

The [wider support calculation](GUIDANCE.md) suggested a 10.5 mm radius for eight compression posts. I included the mass and rotational inertia of the ribs, central lid, covering and part of the posts. The plate can translate and rotate in one plane. Each post engages and disengages independently. The contact remains 3 mm off centre in the standard test. If the plate tips by angle θ in radians, the contact point moves about 3 mm × θ relative to the centre. The moving beam senses the forces that the suspension transmits. It cannot report the point force instantaneously.

A 38 mg allowance for a facing brings the target moving mass to about 221 mg plus vent air. The [first 15 simulations](../../../revc/force/evidence/ring_changes.csv) isolate the effects of that mass, a 12.5 N/mm contact layer and 3.8 times the distributed damping of the previous film model. More damping represents a component test target. Its origin and temperature dependence need measurement. A simple hole into one chamber may resist vertical motion without damping tilt.

| Change | Passes | Highest force in first millisecond | Highest later force |
|---|---:|---:|---:|
| 183 mg, no added layer | 9/15 | 1.39 gf | 1.86 gf |
| 221 mg with no other change | 9/15 | 1.50 gf | 2.15 gf |
| Added mass, slower approach only | 9/15 | 1.38 gf | 1.99 gf |
| Added mass and more damping | 14/15 | 1.50 gf rounded | 1.42 gf |
| Added mass and compliant facing | 14/15 | 0.81 gf | 1.68 gf |
| Facing and damping at 6 mm/s | 15/15 | 0.82 gf | 1.35 gf |
| Facing and damping at 5.6 mm/s | 15/15 | 0.77 gf | 1.33 gf |

The facing model puts an elastic layer in series with each object. A 10.5 N press takes another 0.84 mm of travel. A 3 mm thick layer covering 12 mm² would weigh about 40 mg at 1,100 kg/m³ and would need an effective 3.1 MPa in compression. That is a scale estimate. Deformation at the edge, adhesion and changing area are unresolved.

## The controller needs time to unload its stored correction

The existing controller accumulates error to overcome friction and has an additional term for slow errors at light loads. A persistent error while the plate moves can drive the nearest support too hard. For the padded version I reduced the coefficient of that term from 7.569 to 4. I kept the same approach setting, limits, sensors and force schedule.

After diagnosing the earlier failures, I ran [48 fresh devices in five conditions](../../../revc/force/evidence/touch_gain.csv), seed 6824952. These are paired experiments on simulated specimens. The five rows share underlying devices.

| Setting | Earlier passes | Lower gain passes | Worst new peak | Largest final error with lower gain |
|---|---:|---:|---:|---:|
| Nominal material | 48 | 48 | 1.11 gf | 0.095 gf |
| Softer film | 48 | 48 | 1.25 gf | 0.218 gf |
| Reduced damping | 47 | 48 | 1.20 gf | 0.090 gf |
| Uneven backing height | 46 | 48 | 1.22 gf | 0.048 gf |
| Combined variation | 47 | 48 | 1.28 gf | **0.247 gf** |

Approach lasted 440 ms including settling. Each passing trace had to stay in contact over the last 50 ms and inside ±0.25 gf over the final 45 ms. The combined case varied normal lever from −3 to +3 mm, assembly mass scale ±30%, film modulus between the two literature values, cover stiffness and damping by a factor of two either way, and opposing post heights by up to 100 µm on top of the usual variations. A larger combined scatter or a shorter approach can reverse the result.

## Stroke and the range of the model still limit strong grips

The [complete cycle](../../../revc/force/evidence/touch_replay.csv) adds a 0.25 gf step and its reversal before and after squeezing. During the squeeze, the same drive must change by 1 gf and undo the change. It must then release. Each step has a paired no-change replay. For the twelve new devices from the same seed, the results were as follows.

| Backing and grip | Force and release passed | Also inside the model range | Also within 8 mm of travel | Most travel |
|---|---:|---:|---:|---:|
| Wider posts, 4 N | 12 | 12 | 12 | 5.47 mm |
| Add guided stage, 4 N | 12 | 12 | 12 | 6.58 mm |
| Wider posts, 10.5 N | 12 | 11 | 7 | 10.58 mm |
| Add guided stage, 10.5 N | 12 | 11 | 4 | 13.01 mm |

One of the original twelve 10.5 N cases with wider posts missed the paired step limit even after the gain change. Keep the [case list](../../../revc/force/evidence/touch_replay_cases.csv) and the [first comparison](../../../revc/force/evidence/offset_strong_cases.csv). The 5° and 1.6 mm cutoffs are limits on our angular approximation and membrane fit. The 8 mm comparison does not include an end-stop impact.

## What a future fixture would have to demonstrate

Measure both force and angle during the first 100 ms of contact, including post engagement. Measure the force outside the assembly with enough bandwidth to see the impact. Repeat under normal load, shear and changing contact position, with a blocked vent and aged covers. Check that return energy cannot trap fragile objects during a release or stop.

The [integrator](../../../revc/force/bench/rim.hpp) uses eight angular samples for the membrane. The post locations and clearances are hypotheses. [Regression tests](../../../revc/force/tests/test_offset.py) check angular and linear impulse, energy, symmetry and a separate equilibrium solve. They cannot validate the angular approximation, ribs or assembly. The beam uses static moment sensitivity at the prescribed location. We omit the change in bending response when the load is shared dynamically. We also omit tangential contact, motion of the contact point along the surface, transverse rocking and nonuniform local pressure. Impact accuracy, life, manufacturability and physical protection remain open.
