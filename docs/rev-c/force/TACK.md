# A dry surface can pull and push at the same time

**A smaller rounded tip helps release a sticky part, but raises pressure at the centre.** In one simulation, reducing curvature radius from 8 to 0.5 mm cut the median force in the compressed area from 0.127 to 0.034 gram-force (gf). At a fixed net load of 0.025 gf, centre pressure climbed from 9.5 to 25.9 kilopascals (kPa). A single sensor behind the finger cannot tell us where the pressure acts.

## The edge pulls while the middle presses

Adhesion is the tendency of two surfaces to stay together. Even dry materials can adhere. A spring sensor sees the sum of all the local forces. Positive pressure in the centre pushes. A ring in tension pulls back. An object on a scale can show the requested force while its skin experiences a much larger local load.

We set the net load to 0.025 gf on a 0.20 mm thick layer. We assumed 20 millijoules per square metre (mJ/m²) to separate the surfaces. We varied only curvature until the final row, where the layer also had to stiffen to keep the deformation small.

| Curvature radius | Elastic modulus | Compression at net 0.025 gf | Tension in the ring | Centre pressure | Maximum net pull during withdrawal |
|---|---:|---:|---:|---:|---:|
| 8 mm | 200 kPa | 0.1267 gf | 0.1017 gf | 9.5 kPa | 0.0960 gf |
| 2 mm | 200 kPa | 0.0557 gf | 0.0307 gf | 12.7 kPa | 0.0205 gf |
| 1 mm | 200 kPa | 0.0421 gf | 0.0171 gf | 17.6 kPa | 0.00982 gf |
| 0.5 mm | 200 kPa | 0.0346 gf | 0.0096 gf | 25.9 kPa | 0.00484 gf |
| 0.25 mm | 700 kPa | 0.0305 gf | 0.0055 gf | 90.0 kPa | 0.00240 gf |

These are [static equilibria at 1,024 rings](../../../revc/force/evidence/tack_mesh.csv). The tension column is the integral of inward traction at the loaded position. The last column is the greatest pull the whole tip can exert as the surfaces part. A light loose part could follow the finger before separation. We used a fixed object.

## A closed loop can correct the average while missing the initial hit

**All 528 primary simulations held the net force within ±25% for the final 80 ms.** The first touch and separation tell a different story. The [controller](SPAN.md) regulates net load from the sensors. It sees no adhesion parameter. The [558 moving tests](../../../revc/force/evidence/tack.csv) include 30 finer repeats. They use 24 even-numbered devices from the same 48, aligned on centre with the compact paired winding. We varied the bonded thickness over 150–250 µm. The net test includes the full approach, hold, peak and release screens. We also require a connected contact throughout the final hold and geometric validity.

| Radius | Work of adhesion | Median compressed force in hold | Worst net peak | Net test | Also limit compression and pull |
|---|---:|---:|---:|---:|---:|
| 8 mm | 0 mJ/m² | 0.0249 gf | 0.0297 gf | 24/24 | 24/24 |
| 8 mm | 1 mJ/m² | 0.0316 gf | 0.0297 gf | 24/24 | 5/24 |
| 8 mm | 5 mJ/m² | 0.0528 gf | 0.0549 gf | 0/24 | 0/24 |
| 8 mm | 20 mJ/m² | 0.1267 gf | 0.2003 gf | 0/24 | 0/24 |
| 1 mm | 20 mJ/m² | 0.0417 gf | 0.0296 gf | 24/24 | 0/24 |
| 0.5 mm | 5 mJ/m² | 0.0279 gf | 0.0295 gf | 24/24 | 22/24 |
| 0.5 mm | 20 mJ/m² | 0.0343 gf | 0.0295 gf | 24/24 | 0/24 |
| 0.25 mm, stiffer | 20 mJ/m² | 0.0304 gf | 0.0296 gf | 24/24 | 15/24 |

The extra screen requires mean compressive force in each final 50 µs frame within ±25%, peak compressive force no more than 1.5 times the request and net pull no more than one quarter of the request. These are comparison thresholds. We have no universal damage limit. All runs eventually separated in the model. Even cases that clear the final release test could lift, mark or deform an object.

[Published dry tests](SOURCES.md#early-waves-and-dry-adhesion) report apparent energies from about 4 to 60 mJ/m² on approach and 17 to 153 mJ/m² inferred from pull-off. Those material pairs, speed and force history differ substantially. A value as low as 1 mJ/m² is an optimistic target to test. The [other trials](../../../revc/force/evidence/tack_summary.csv) include 40 and 120 mJ/m² to expose extrapolation. We flag the model outside its range when the patch radius exceeds 20% of curvature radius, or either the non-adhesive indentation or the adhesive extension exceeds 10% of thickness.

## Check the pressure and the energy separately

The [equilibrium solver](../../../revc/force/adhesion.py) uses the Johnson–Kendall–Roberts model for adhesive contact. Each circular ring contributes to displacement through the elastic layer. For contact radius a, the force at indentation d has the form K(a)d − L(a). K is flat punch stiffness and L accounts for the spherical shape. Both come from the [ring solver](LAYER.md). Without adhesion the equilibrium edge gives d = L′/K′. Adhesion lowers that indentation by the square root of 4πaW/K′ for separation work W.

We follow the stable larger-area solution. At first touch the contact jumps to a finite area. On withdrawal it separates at the minimum indentation on that branch. The lost energy at both events follows from the change of elastic energy minus W times contact area. The [moving model](../../../revc/force/wrist/bond.hpp) loads a table of signed force, integrated positive pressure and energy. The object moves against its own spring and damper.

- In the thick-material limit the calculated maximum pull agrees with 1.5πRW for sphere radius R. With zero adhesion the separate free-edge solve recovered 0.025 gf within 0.0000006 gf.
- A [deliberate mesh mismatch](../../../revc/force/evidence/tack_static.csv) kept a contact radius computed at 256 rings while integrating stresses with 768 rings. The largest signed load mismatch was 0.00312 gf. The traction near the ideal edge is singular. Compare **integrated** loads after solving for the contact radius on each grid.
- [Re-solving at 128, 256, 512 and 1,024 rings](../../../revc/force/tack_mesh.py) restored the target on each grid. From 256 to 1,024 rings the maximum change in compression was 0.00057 gf across all 30 cases. At 512 it fell below 0.00019 gf. The moving model uses 256 rings. Quadrupling the time resolution and doubling the table density together changed net and compressive peaks by less than 0.000115 gf across 30 repeats. No classification changed.

Real slip, surface texture, material history, speed-dependent adhesion, air, residue, electrostatic effects and deformation of the object can change the answer. The elastic model uses one value of W throughout a cycle. It omits the measured difference between sticking and peeling. Measure force on the part and image contact area during both loading and unloading before trusting a particular covering. Keep [wet contact](WET.md) and [flat impact](FILM.md) as separate challenges.
