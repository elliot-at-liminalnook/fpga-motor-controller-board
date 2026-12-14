# The hottest switch still needs a better thermal path

**The comparison on PCB `e6318867` still shows a local hot spot at the high-side switch Q401.** At the same 10.035 W, the primary and Elmer calculations predict a peak rise of 76.33 and 75.32 K with 1,500 W/(m²·K) of contact conductance. Doubling that conductance gives 68.37 and 67.28 K. The primary and independent Q401 pad averages rise 66.19 and 65.02 K in the first case, and 58.21 and 56.95 K in the second. The analytical control matches all 580 nodes within 0.00001 K. A fixed local mount omits the complete frame. Use the [full board comparison](THERMAL.md) for that boundary.

## Earlier 3D comparison on PCB `8cd909eb`

**A simulated 10.04 W in the two B-U transistors heats the local board by about 75 K above a fixed mount.** Doubling the assumed heat transfer through the contact cuts the peak rise by about 8 K. The copper and the distance to the thermal vias still matter. Check the heat path through the board, including the insulated interface, before spending more on a larger heatsink alone.

This local simulation uses Revision B H `8cd909eb5f3f70a49ae0ca0cb769965c49bf2984f35f1e670bc4be1efccf9e63`. B-U is the U phase of motor B. The high-side switch Q401 is the hotter part in this case. A temperature **rise** of 1 kelvin (K) equals a change of 1 °C. The reservoir is held at zero rise. The calculation excludes the rise inside the transistor and the warming of the frame or heatsink.

## Two thermal methods agree on the local rise

Each cell gives the primary layered model followed by the independent 3D finite element result. Both calculate the steady surface temperatures from the same copper, heat inputs and mounting contact.

| Contact conductance per area | Q401 pad average, K | Q402 pad average, K | Maximum, K |
|---|---:|---:|---:|
| 1,500 W/(m²·K) | 66.20 / 65.04 | 58.12 / 57.44 | 76.34 / 75.34 |
| 3,000 W/(m²·K) | 58.22 / 56.96 | 49.32 / 48.58 | 68.38 / 67.30 |

The hottest 3D surface point lies at X = 245.91 mm, Y = 202.72 mm over Q401. Both solutions omit heat spreading beyond the cut edges and heat arriving from nearby components. These errors can act in opposite directions. The [full-board study](THERMAL.md) covers both axes and the frame versus a separate sink. This local comparison cannot resolve that study’s transient discrepancy.

## Conditions isolate the part of the heat path inside the board

- Use the filled six-layer metal in X = 236–264 mm, Y = 194–212 mm. The 1.6 mm stack has 35 µm copper foil and 76 through vias. The adapter restores the hole before PCB Thermal Lab removes the finished bore and adds 25 µm plating. A 0.30 mm drilled via thus has a 0.25 mm bore. Each material interface follows the original layer heights. Copper conductivity is 390 W/(m·K), laminate 0.30 W/(m·K).
- The [normal loss model](../fields/heat_load.py) with a stationary 30 A case supplies 6.2474 W to Q401 and 3.7879 W to Q402. Apply uniform heat at each 80.8 mm² top drain pad. Cut sides and bore walls are insulated. No solder, junction, mask thickness or connector body is included. Coupling losses from the two transistors enter as assumed heat at the pads.
- Only the underside with Y below 210 mm touches the mount. Apply 7 W/(m²·K) to the top and the uncovered underside. Air and mount references are equal. A higher interface coefficient represents better local contact. It does not imply any particular heatsink construction.
- The [primary calculation](volume_primary.py) reruns the existing plate equations at 1, 0.5 and 0.25 mm. The [independent adapter](volume_lab.py) uses PCB Thermal Lab’s solid mesh generator, conversion audit and solver-log checks. It maps the two loads and contact boundary into the mesh, then replaces the upstream resistor example with two specified heat fluxes. It uses the Elmer conjugate-gradient solver with incomplete factorization because this distribution lacks the optional Hypre backend. No upstream file was edited.

## Mesh refinement and negative controls bound the comparison

The 3D calculation increased from 162,552 to 274,550 nodes. The target in-plane step fell from 1 to 0.60 mm. Polygon precision tightened from 5 to 2 µm, simplification distance from 12 to 6 µm and each dielectric was split into two elements through its thickness. The finest mesh had 477,088 prisms. The power imbalance was below 0.001% in both 3D calculations.

The largest change in either pad mean or peak was 3.64% over the last two primary grids and 1.19% between 3D meshes. The largest difference between methods was 2.16%. Before comparison we required less than or equal to 5% within each method and 10% between them. The second tolerance budgets one mesh increment per method. This detects a change of several kelvin at the hotspot. It cannot qualify a junction near a limit. The energy check requires all but 0.1% of applied power to reach air or the mount.

For a 10 × 10 × 1.6 mm uniform laminate slab carrying 1 W, the exact thermal resistance through the board is 53.333 K/W. The 1,500 W/(m²·K) bottom film adds 6.667 K/W. All 580 nodes matched the analytical profile to 0.00001 K. This control caught an early error decoding the order of Elmer field values. [Regression tests](tests_volume.py) also challenge swapped heat sources, omitted layers or cooling options, wrong mesh, power loss and mismatched geometry.

## Rebuild and inspect

After [the primary extraction and A-U loop calculations](LOOP.md), run `board/rev-b/independent/run.sh volume` from the repository root. Read `board/rev-b/out/independent/results/volume.json` and the matching run’s `BU-local.png`. The [map generator](volume_view.py) uses one scale for all four surfaces. The white outline marks each drain pad. Empty circles in the 3D plots are bore openings. Raw temperatures, mesh, conversion audit, solver input, log and checksums remain local.

[PCB Thermal Lab](https://github.com/gerhardmalberg/pcb-thermal-lab/tree/df0f63b753a11d865cbe7128c5cdfece37c38258) by Gerhard Malberg, version 0.1.0, Apache-2.0. Retain LICENSE and NOTICE, including its PCB EM Lab credit. [Gmsh](https://gmsh.info/) 4.15.2 by Christophe Geuzaine and Jean-François Remacle uses [GPL terms with exceptions](https://gmsh.info/LICENSE.txt). [Elmer](https://github.com/ElmerCSC/elmerfem/tree/2f7360ddf491c34f19fea9a723f340cca0fbe1d4) from CSC and contributors uses GPL/LGPL terms. The runtime includes Elmer 9.0 at the 2025-05-25 snapshot. The [signed Nix closure](volume-runtime.json) and [source record](sources.json) pin the binaries and source. Third-party packages stay in the local tool cache.
