# A wider suspension avoids a hidden impact

**Move the flexible film away from the centre and leave more space before the hard supports.** This combination kept all 24 new contacts closed without striking a backing post in the fast light-touch test. It still missed the tracking screen in 13 cases. Use this passive option as a comparison for active control. Keep the original failure in the regression suite.

## A gentle landing can hide a hard hit later

In the [first contact study](ROCKING.md) an actuator approached a surface and held 1 gram-force (gf). Here it changes its mind after the grip has settled. The [new command](../../../revc/force/flick.py) includes a move from 0.75 to 1.25 gf in 4 ms. Contact is 3 mm from the centre of a 7 mm cap. On simulated device 2 the cap rocked onto its stiff backing posts about 2 ms after the ramp. The object received 6.38 gf. At the peak the controller's filtered estimate was 1.65 gf.

I [replayed this command](../../../revc/force/evidence/toe_refine.csv) with the same sensors at three integration rates. The largest shift from the finest result below was 0.009 gf. Peak times agreed to the same 50 microsecond frame.

| Suspension on this device | 120 kHz peak | 240 kHz peak | 480 kHz peak |
|---|---:|---:|---:|
| Original | 6.377 gf | 6.367 gf | 6.368 gf |
| Four springs, one ineffective | 6.914 gf | 6.916 gf | 6.913 gf |
| All four working | 1.346 gf | 1.346 gf | 1.346 gf |
| Eight working | 1.299 gf | 1.299 gf | 1.299 gf |
| Wider film and deeper supports | 1.578 gf | 1.577 gf | 1.578 gf |

## Four small springs work until one stops pushing

Each [N-17CS spring](SOURCES.md#moving-force-through-more-than-one-path) adds approximately 5.25 N/m before the posts engage. I modelled four or eight springs at 10.5 mm radius, between the existing posts. Each can lose contact independently. A typical spring starts compressed by 160 µm with ±50 µm placement error. Spring rate varies by up to 15% with a shared and an individual contribution. I preserved the dead spring's mass in the fault case.

On the [first nine fingers](../../../revc/force/evidence/skirt.csv), four guides prevented every post impact. The largest peak fell from 6.38 to 1.41 gf. Losing one spring brought back five post impacts with a worst peak of 7.54 gf. One proposed fix doubles the number of springs. It doubles the list price from $12.08 to $24.16 in unit quantities, before retaining features or labour. [Nine more comparisons](../../../revc/force/evidence/flange.csv) at the softer 0.4 MPa film modulus exposed two post hits even with four intact guides. Eight guides kept the posts clear in those trials.

The [simulation](../../../revc/force/bench/rim.hpp) integrates each compression spring only while it touches. I checked peak spring deflection and force separately against 2.54 mm and 13.34 mN. The wire geometry and assumed density of 8,000 kg/m³ give about 6.5 mg per spring. A third moves with the plate, the rest with the hub. Each moving seat adds 3 mg. Axial vibration of the springs, contact bounce of the wire ends, pocket drag and the load from retaining the springs need testing. The test includes an open spring. It does not include a jam.

## A wider ring can resist tilt with similar vertical stiffness

Use the same 7 mm contact cap on the ribs. Bond the flexible film farther out. Moving the support away from the centre increases its ability to resist tipping. Altering thickness holds the vertical spring rate nearly constant.

| Bond radius | Film thickness | Vertical rate | Moment to tilt by one radian, initial slope |
|---|---:|---:|---:|
| 3.5 mm | 185 µm | 110 N/m | 0.925 mN m/rad |
| 7 mm | 125 µm | 113 N/m | 3.091 mN m/rad |
| 9.5 mm | 100 µm | 112 N/m | 5.392 mN m/rad |

The [calculation](../../../revc/force/evidence/pretension.csv) uses 1.5 MPa silicone at 1.2% initial stretch, a 2.5 mm annular span and a rigid inner bond. It estimates **small** motions. Two separate calculations of vertical stiffness agreed within one part in a hundred million. For tilt I minimized [plate bending energy](SOURCES.md#changing-the-radius-of-a-flexible-support) and the work against radial tension, allowing the inner slope to follow the tilting cap. Adding radial basis functions from 18 to 32 changed the results by less than one part in a hundred million. The earlier tension-only multiplier gives a softer angular spring. On the original geometry, changing just that assumption increased the worst peak from 6.38 to 7.99 gf. More stiffness can move a resonant impact to another time.

The [flange model](../../../revc/force/flange.py) adds a 0.7 × 0.2 mm aluminium ring, adhesive allowance, film mass and an air path equivalent to eight 3 mm holes. The moving ring must clear all eight posts and avoid trapping air. I fitted the nonlinear force curve separately for each radius from [axisymmetric membrane equilibrium](../../../revc/force/annulus.py). I used eight sectors and the linear correction above for tilt. Large-amplitude twisting, deformation between ribs and wrinkling still need independent checks. The 5° and 1.6 mm cutoffs remain in force.

Simply moving the support to 7 mm still produced **8.64 gf** with a softer film. The candidate labelled `tall` also increases the nominal post gap from 0.60 to 0.84 mm. It raises backing stiffness by 60% to preserve travel under load. It uses a more conservative initial motion estimate of 220 N/m in the controller to limit acceleration. That setting is a control choice. The actual spring rates vary separately.

## Twenty-four different contacts challenge the alternatives

Each device received the same unknown command stream across the six alternatives. I changed the stream between devices. The hand asked for 32 changes within 0.75–1.25 gf with 1 to 12 ms ramps before returning to 1 gf. The [new trials](../../../revc/force/evidence/toe_mixed.csv) vary contact offset through ±3 mm, material modulus, mass, damping, surface stiffness and seating. See the [individual results](../../../revc/force/evidence/toe_mixed_cases.csv) for failures.

| Model | Hit a post | Lost contact | Largest actual force | Passed tracking |
|---|---:|---:|---:|---:|
| Original | 13 | 3 | 6.26 gf | 5 |
| Four guides | 0 | 1 | 2.85 gf | 12 |
| Eight guides | 0 | 1 | 2.79 gf | 15 |
| One of eight failed | 0 | 1 | 2.66 gf | 16 |
| 7 mm bond and deeper supports | 0 | 0 | 1.71 gf | 11 |
| 9.5 mm bond and deeper supports | 0 | 0 | 1.71 gf | 10 |

Tracking requires at most 0.10 gf root mean square error and 0.50 gf maximum error, plus sustained contact, initial touch, travel, sensor overload, drive, geometry and return-to-baseline checks. These are proposed comparisons. Product ratings remain open. The maximum error compares each substep extreme with its frame's held command. A stationary 1 gf grip would fail the RMS comparison on the development stream. Device 15 reopened with four guides and with eight without hitting a post. That failure calls for gentler pressure control. Doubling the number of guides again would not address it.

Both deeper variants still need to survive a complete squeeze, slip and unloading cycle. The results here apply to light, normal contact at a fixed point. The force at that point and the tendency to tip can change substantially under side load.
