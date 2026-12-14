# The six copper layers change how the switches draw current

**The latest [independent comparison](../independent/LOOP.md) gives 6.488 nH here and 6.486 nH with PyPEEC** for the full A-U loop at 10 MHz on PCB `e631886711e3`. The earlier `bffa57f7` calculation gave the same rounded values. Resistance with induced currents differs by 11.13%. Keep that spread in the loss review. The single-capacitor matrix entry is 7.515 nH. The main comparison below records the earlier board.

## Earlier 10 MHz comparison on the board at `a9c3e2b`

**Use both return-current models for switching tests.** At 10 MHz the motor A, phase U power loop looks like 13.27 nH if each layer keeps its direct-current pattern. Allowing circulating currents in the six foils gives 6.45 nH. Treating each capacitor as an independent path gives only 1.20 nH in that second model. The shared return explains why adding four capacitors cannot divide the entire inductance by four.

I used the filled [Revision B board](../kicad/RevB-H.kicad_pcb) at `a9c3e2b`, SHA-256 `b85b2ac658eec771278500666536790e98eea450fa42649df61ae4aea01d24d3`. These are model results. They do not set a safe current, voltage or switching speed.

## The path back matters as much as the path out

A motor phase has two switches. When current moves from one switch to the other it changes quickly around a small loop. That loop includes both switches, a local capacitor and all the connections between them. The motor current itself changes much more slowly. A change of 1 A in 1 ns across 10 nH produces 10 V. Extra voltage can stress a switch or disturb its control terminal, called the gate.

The [current model](loop_basis.py) builds one complete path for each capacitor, each resistor-capacitor damper and each driver output. A gate clamp holds the idle switch off. The driver uses different conductors to turn on, turn off and clamp the gate. All diagrams and calculations include the return. The [source notes](../datasheet-log.md#switching-on-the-routed-board) identify the pins and capacitors.

| Path at fixed current shape | Copper resistance at 100 °C | Inductance including estimated package paths |
|---|---:|---:|
| Nearest motor capacitor | 0.495 mΩ | 14.23 nH |
| Fourth motor capacitor | 0.857 mΩ | 17.61 nH |
| Upper clamp | 12.99 mΩ | 10.33 nH |
| Lower clamp | 11.73 mΩ | 13.70 nH |
| First brake, 2.2 µF capacitor | 0.487 mΩ | 13.97 nH |

These values use a 0.10 mm target near contacts, up to 0.80 mm away from them, and a 0.125 mm magnetic grid. All six phases round to 14.23 nH for the nearest capacitor. Each phase uses nine power paths and six gate paths. Each brake uses three power and two gate paths. The [thermal and DC assumptions](README.md) apply to the copper. The resistance column excludes the components.

## Voltage reduces the useful capacitance

At 50.4 V the 1.5 µF part contributes about 0.507 µF for small, fast changes. The [graph reader](link_caps.py) reproduces the order-specific manufacturer curves. These are simulated typical curves. The estimates of equivalent series resistance describe the energy lost as current passes through a capacitor.

| Part function | Nameplate | At 50.4 V | At 60.3 V | Estimated series resistance near 10 MHz |
|---|---:|---:|---:|---:|
| Four local ceramics per phase, each | 1,500 nF | 507 nF | 422 nF | 5 mΩ |
| Brake ceramic | 2,200 nF | 816 nF | 647 nF | 11 mΩ |
| Small brake or motor damping capacitor | 100 nF | 35 nF | 29 nF | 22 mΩ |

The 60.3 V case tests elevated bus stress. The motor damping branch includes 0.33 Ω. The 100 µF reservoirs use 22 mΩ as a provisional constant across frequency. The [current split](division.py) sweeps 24, 50.4 and 60.3 V, 65–120% of the biased ceramic capacitance, half to double its series resistance, 80–120% of the bulk capacitance and 10–44 mΩ per bulk capacitor. These are 72 sensitivities for each layout.

## Circulating currents move the peaks

A nearby conductor can carry a circulating current even when it has no new connection to the load. The changing magnetic field drives this current. The circulation takes energy from the circuit and partly cancels the original magnetic field. I compared the two [frequency responses](eddy_review.py) at 50.4 V. Each test injects 1 A into the local power loop. It leaves the gate, external supply and switch damping paths open. The equivalent inductance is the reactive part of the input impedance divided by angular frequency. It includes the capacitors. Each component can carry more than 1 A near resonance because capacitors exchange current.

| Result at 10 MHz | Fixed shapes | With circulating currents |
|---|---:|---:|
| A-U equivalent inductance | 13.27 nH | 6.45 nH |
| A-U effective resistance including capacitor losses | 3.00 mΩ | 11.40 mΩ |
| A-U nearest capacitor | 0.668 A | 0.314 A |
| A-U upper clamp alone | 10.33 nH | 6.21 nH |
| A-U lower clamp alone | 13.70 nH | 7.29 nH |
| Brake 1 equivalent inductance | 13.42 nH | 7.03 nH |
| Brake 1 effective resistance | 10.27 mΩ | 18.01 mΩ |

The fixed-shape model put 2.96 A through the farthest A-U ceramic at 3.61 MHz. In the second model, the largest individual amplitude anywhere in that phase from 2 to 40 MHz fell to 1.15 A. The brake went the other way. Its 100 nF branch reached 3.18 A near 21.66 MHz. These frequencies describe components of fast edges. They do not describe how often the controller commands a switch.

The two plots in `out/fields/maps` show the comparison. `loop-current.png` uses fixed shapes. `induced.png` includes circulating currents and shows their effect on both peaks. The streaks inside large solder pads come from spreading an ideal point connection across the pad. They cannot establish local heating.

## Independent checks separate numerical error from uncertain geometry

**The fixed-shape calculation is repeatable to about 1% on the tested power loops.** The [magnetic calculation](magnetics.py) adds the contributions of every pair of current elements, including their directions. It uses a padded fast Fourier transform for flat conductors and integrates vertical segments analytically. Conductors on perpendicular axes have zero dot product. [Direct summation and line integrals](tests_magnetics.py) check both parts. A 9 × 1 mm loop with 0.30 mm effective radius gives 4.65 nH by line integration. The 0.125 mm grid gives 4.63 nH within the 2.5% limit. The separate 17 × 13 mm flat loop must agree within 0.2% at 0.0625 mm.

The [resolution check](loop_limits.py) normalizes each change by the geometric mean of the two diagonal terms. This avoids dividing by a small mutual coupling. Across six phases and two brakes, moving from 0.10/0.125 to 0.07/0.10 mm changed fixed-shape resistance by at most 1.28% and inductance by 0.70%. A further 0.05/0.0625 mm check on A-U and brake 1 gave 0.81% and 0.93%. Limits were 2% for resistance and 1.5% for inductance. Including the driver paths on those two sections gave 1.29% and 1.37% on the first refinement, within separate 2% checks.

**Location and package assumptions matter more.** The standard window extends at least 10 mm beyond the contacted pads. Increasing the margin to 18 mm moved individual fixed-shape inductances by up to 1.06 nH. In a separate 0.20 mm grid check, 30 to 42 mm changed the loaded equivalent by under 0.003 nH at 10 MHz. This tests cropping of the selected nets, excluding the remaining capacitors and the harness.

I modeled a 1 mm path height and 0.6 mm effective conductor radius for most components. The taller bulk capacitors use 4 and 1.2 mm. The source and gate ends use at most 0.33 and 0.22 mm. Moving the normal path height from 0.48 to 1.65 mm while changing the radius from 0.82 to 0.34 mm and bulk height from 2 to 7 mm moved the fixed A-U equivalent from 12.30 to 15.21 nH. Changing the assumed driver bypass and gate path moved one gate loop by 5.76 nH. These alternatives test sensitivity. They cannot bound real parasitics.

## The circulating-current calculation has larger uncertainty

The [sheet model](shield.py) adds closed current paths to the direct flow. Each path follows a contour of a scalar field on a triangle mesh. The field stays constant along each boundary, including enclosed holes. That keeps the extra current inside the copper. Each foil can respond to the fields of the other five and the packages. The solver holds the individual currents through each pad and plated hole fixed for a given set of loop currents.

For [one shorted turn](tests_shield.py) with 5 mΩ, 3 nH and 2 nH mutual coupling, the high-frequency increase in resistance is 5 × (2/3)² = 2.222 mΩ. The decrease in inductance is 2²/3 = 1.333 nH. The test checks both within 0.000001 in the stated units. A two-layer plate test checks the magnetic integral directly. A dense reference solution tests the remaining error after reducing the system to fewer equations. At 72 reduction steps the largest relative residual in the retained A-U and brake 1 cases through 40 MHz was 0.00074 or less.

The field mesh still matters. Moving from 0.125/0.20 mm to 0.10/0.125 mm at 10 MHz changed the loaded A-U result by 0.039 nH and 0.95 mΩ. Brake 1 changed by 0.095 nH and 0.24 mΩ. At 40 MHz one resistance term still moved by 29.45% on the normalized scale. The current response at the brake resonance is particularly sensitive. Keep this uncertainty in the switching and loss assessment.

Only A-U and brake 1 have the detailed induced-current calculation. It omits redistribution between vias, current variation through the thickness of the copper, induced currents in unrelated nets, electric-field coupling, radiation, frequency-dependent component losses and any magnetic chassis. Measuring loop impedance and switching waveforms on a representative assembly remains a release gate.

**Brake 1 merited another refinement.** A 0.08/0.10 mm check changed the loaded 10 MHz result from 7.032 to 7.036 nH. The 100 nF peak moved from 21.66 to 21.57 MHz and from 3.18 to 3.17 A. Across the 72 combinations of component values it reached 8.09 A per test ampere on the 0.10/0.125 mm grid. The maximum for A-U was 2.90. With induced current, the low and tall package assumptions gave 4.80–8.82 nH for the A-U loaded equivalent and 5.05–10.23 nH for the brake on the coarser mesh.

## The SPICE circuit preserves magnetic coupling

The [circuit exporter](winding_spice.py) uses 90 shorted loops per motor phase tested in detail and 30 per brake. They reproduce the effect of the circulating currents in the foil. Each mode has a positive resistance. The mutual inductances include their signs. The energy check requires positive stored energy for every combination of port and mode currents. A warning about omitted couplings between independent modes is expected. The omitted terms are zero by construction.

I projected the induced currents at 0.4, 4 and 45 MHz onto a smaller basis. The full and reduced models agreed within 0.63% for resistance and 0.07% for inductance on the normalized scale at 251 frequencies between 0.25 and 80 MHz. Acceptance limits are 1% and 0.1%. A separate ngspice 47 test injected one current per port, then a combination with different phases. It checked every port voltage against the complex impedance matrix to a relative tolerance of 0.0000001 plus 0.0000001 mΩ per test ampere. This comparison tests the numerical translation. It cannot resolve uncertainty about the actual geometry or material properties.

## Rebuild the evidence in order

1. Use the [field setup](README.md#how-to-rebuild-and-check-the-field-calculation) in `board/rev-b`. Refresh the saved metal cache if the PCB changed.
2. Source `geometry_env.sh` in that directory. Run `bash fields/loop_sequence.sh` on its own. The [sequence](loop_sequence.sh) includes all meshes, sensitivity checks and maps. The graph check also needs the local order sheets from [the register](../passives.md).
3. Read `out/fields/loops`. Each subdirectory carries the PCB hash, full resistance and inductance matrices, path definitions and residuals. Compare `convergence.csv`, `ac-convergence.csv`, `division.csv`, `ac-division.csv`, `ac-loops.csv` and `equivalent.csv`. The detailed maps are in `out/fields/maps`.
