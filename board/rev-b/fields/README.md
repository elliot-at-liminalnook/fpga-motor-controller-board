# Current distribution in the Revision B copper

[The cooling comparison](COOLING.md) uses the six copper layers and all 1,131 component locations. It compares additional contact strips, forced airflow and fewer switching events in a hold.

**Move all six motor wires closer to their current-sensing resistors.** In the single-phase trial this saved 0.67 W on each wire path carrying 60 A. A second change to the copper on the switch side reduced the hottest square there by 26% or more. Both changes keep the number of plated holes constant. This is an electrical model of the board at a uniform 100 °C. No temperature or operating-time rating follows from it.

See [the switching loops](LOOPS.md) for fast current changes, capacitor sharing and the circuit model for voltage spikes.

## The first complete route concentrated current beside the shunts

The reference board here is Git revision `283beb2`, PCB SHA-256 `ed0cd9a339d829f5acd6b665b0c9a481c27599be0ca3305c7bef5a6ab6fdcfce`. A shunt is the low-value resistor used to measure current. Small sensing connections pick up the voltage at its terminals. A narrow entry to the power pad forces a lot of current through a small area just before it reaches the resistor.

| Path on that board | Current | Total copper loss | Highest current in one via | Highest loss in one 1 mm square of one layer |
|---|---:|---:|---:|---:|
| Battery leads to branch shunt | 60 A | 0.675 W | 3.03 A | 40.9 mW |
| Branch shunt to two far upper switches | 30 A each | 6.735 W | 4.96 A | 39.1 mW |
| Return from the other two phases | 30 A each | 2.325 W | 2.72 A | 4.5 mW |
| Upper switch to phase shunt, A-U | 60 A | 0.973 W | 3.87 A | 76.9 mW |
| Lower switch to phase shunt, A-U | 60 A | 1.190 W | 4.33 A | 76.4 mW |
| Phase shunt to motor wire, A-U | 60 A | 1.629 W | 6.21 A | 131.3 mW |

A-U means phase U of motor A. The three branch rows form one steady stress case, with 60 A total going to A-W and B-U and returning from A-V and B-V. The three A-U rows are separate 60 A snapshots. They exclude the shunt, transistor, connector and external lead losses. Never add together mutually exclusive switching states.

## A width measurement understated the loss

[The cut calculation](compare.py) applies [Revision A's layoutcheck.link method](../../dual/layoutcheck.py) to this board's filled layers. Every 0.1 mm it sums the metal widths across the path, subtracts holes and uses the resistance of that uniform cross section. It repeats at 0.025 mm. [The field calculation](sheets.py) integrates heating in exactly the same interval, including transverse current and hole walls. It removes unused islands and allows current to choose a path. The first estimate implicitly lets current occupy every piece of the cross section equally.

| First route, 60 A | Band in board coordinates | Width estimate | Field result | Ratio |
|---|---|---:|---:|---:|
| Input | x 21.50–24.00 mm | 0.0256 mΩ | 0.0874 mΩ | 3.41 |
| Link to far upper switches | x 54–80 mm | 0.1250 mΩ | 0.1582 mΩ | 1.27 |
| Upper switch to shunt | y 26.20–30.35 mm | 0.0469 mΩ | 0.1773 mΩ | 3.78 |
| Lower switch to shunt | y 26.20–30.35 mm | 0.0469 mΩ | 0.1932 mΩ | 4.12 |
| Shunt to motor lead | x 86.80–93.00 mm | 0.1681 mΩ | 0.3638 mΩ | 2.16 |

The table covers each slice only. The mean horizontal or vertical current in the sheets ranged from 55.2 to 60.0 A in those slices. The short distance across each idealized hole circumference bypasses some foil. The model counts axial heat but ignores resistance around the circumference. The initial comparison failed if the mean sheet flow missed the terminal current by over 15%. The hole and floating pad correction below supersedes that test.

## A current check must include conductors inside the slice

The [revised motor outlet](FEED.md) exposed a gap in the original cross-section check. On PCB `e60d0e810d64` the coarsest A-U motor slice counted only 50.801 A of 60 A in the foil. The 15% sheet-only comparison stopped the regression. The solver treats a hole perimeter as a perfect conductor at each layer. Some current enters at one side and leaves at the other. The old check omitted that travel.

[The corrected check](compare.py) recovers the current entering each sheet at each boundary point. It multiplies that current by the fraction of slice length spanned from the center of a hole to that point. It also accounts for travel across a floating pad. Each floating terminal has zero net current, so its common origin cancels. The resistance integral has not changed. These ideal conductors still add no horizontal resistance, a limitation of the model.

| A-U motor slice, x 89.95–93 mm | Sheet alone | Around the holes | Combined | Difference from 60 A |
|---|---:|---:|---:|---:|
| 0.28 mm mesh | 50.801 A | 9.152 A | 59.953 A | 0.047 A |
| 0.14 mm mesh | 51.913 A | 8.063 A | 59.976 A | 0.024 A |
| 0.07 mm mesh | 52.553 A | 7.442 A | 59.995 A | 0.005 A |

The new comparison rejects a powered terminal in the slice. It requires geometric flow within 3% of the injected current. A second calculation interpolates both slice boundaries at the mesh points. It must agree within 20 µA or 0.00002%, whichever is larger. The maximum geometric difference across 31 cuts on the fine mesh was under 0.06%.

The [small tests](tests_field.py) include four plated holes across a 10 A strip. A separate example puts a 1 mm floating pad across a 4 mm slice of a uniform conductor. Current bypasses the foil for exactly a quarter of the distance. This must give 7.5 A in the foil and 2.5 A on the pad when averaged over the slice.

## Two changes keep the hole count and reduce the heating

Each [trial board](exit_trial.py) includes one complete switching section, its regular signal routing and temporary edge contacts. KiCad checks the filled board for opens and rule violations. A second check measures the distance from holes to solder openings. The trial puts the wire contact on the front, then repeats on the back to bound sensitivity to the solder joint.

| Motor lead pattern | Vias | Drop at 60 A, front | Highest via current, front | Hottest 1 mm square, front |
|---|---:|---:|---:|---:|
| First | 19 | 27.15 mV | 6.22 A | 131.3 mW |
| Middle | 12 | 17.28 mV | 4.19 A | 74.6 mW |
| Short | 7 | 17.55 mV | 4.71 A | 70.6 mW |
| Spread | 20 | 15.27 mV | 3.95 A | 60.9 mW |
| **Fan** | **19** | **16.00 mV** | **3.87 A** | **65.2 mW** |

The [fan pattern](../outlet.py) moves the post 3.15 mm right and 3.15 mm down in the local phase coordinates. It shifts the nearby temperature sensor 0.75 mm left and 0.55 mm down. The other row rotates this layout 180°. The spread option saves another 0.044 W but a hole comes within 0.175 mm of the exposed resistor pad. The fan option leaves about 0.305 mm there. Rear contact gives a 15.90 mV drop and a 4.14 A worst via. Earlier attempts caused a short to the sensing circuit, merged solder openings or crossed assembly boundaries. The [regression](../tests_routing.py) repeats those failures on copies.

On the [other end of the shunt](../shunt_entry.py), widen the feed under the lower edge of the resistor and shift the via rows by the upper switch. This leaves the small voltage-sensing contacts in place. The [offset pattern](entry_trial.py) keeps 84 vias on the complete switch node. In the fine mesh the upper path dropped from 0.973 W to 0.842 W and the lower path from 1.190 W to 0.999 W. The busiest via over those two cases went from 4.32 A to 3.13 A. The hottest square dropped from 76.9 to 54.6 mW on the upper path and from 76.5 to 56.8 mW on the lower path. Moving the holes without offsetting the rows saves a further 0.002 W but raises the load on the busiest upper switch lead.

## Treat individual lead currents as uncertain

The [sharing study](sharing.py) solves a separate contact for each of seven source pins. First it connects them to an ideal common point, then it adds the same assumed resistance to each connection. For the first A-U switch, 60 A through the upper path puts 21.55 A in one pin with ideal connections. A resistance of 0.25 mΩ per lead reduces that to 12.64 A. In the brake recirculation case the equivalent peak changed from about 36.6 to 16.5 A. The assumptions do not establish actual resistance, current limits or bond temperatures. Obtain a package model or measure sharing and temperature before release.

## How to rebuild and check the field calculation

Run these commands one at a time in `board/rev-b`. [The loader](../geometry_env.sh) checks the local Arch Linux x86-64 packages for GEOS 3.15.1 and Shapely 2.2.0. It verifies the SHA-256 hashes and the Arch signature including the signing and primary keys. It extracts just the geometry libraries and Python binding to a private directory. It runs no package installer or package scripts. I checked the installed runtime libraries and tested the geometry library interface and clipping on Python 3.14. Other systems can use a compatible, independently verified Shapely installation. The commands use KiCad 10.0.9, NumPy 2.5.5 and SciPy 1.18.1. No geometry library files accompany the design.

~~~sh
(
  set -e
  source geometry_env.sh
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B fields/tests_field.py -v
  python3 -B fields/metal.py
  python3 -B fields/dc_study.py
  python3 -B fields/windows.py
  python3 -B fields/convergence.py
  python3 -B fields/sharing.py
  python3 -B fields/exit_trial.py --strict --h .14 .07
  python3 -B fields/entry_trial.py --strict
)
~~~

[Metal extraction](metal.py) records the file hash, stack, filled polygons, pad flashes, tracks and drill voids. Each [triangle mesh](mesh.py) uses the nominal board dimensions. It must preserve each simplified boundary, drilled contact, area and number of holes. A patch touching just one contact cannot carry steady current in this model. The output tables under `out/fields` give one row per loss case, contact, plated hole or comparison interval. The 0.07 mm folder holds the finest of the three initial resolutions. Interior spacing can grow to eight times the stated value away from the contacts.

I used copper resistivity 0.0172 mΩ·mm at 20 °C with a temperature coefficient of 0.0039 per °C, the same values as the A calculation. At 100 °C this gives 0.0225664 mΩ·mm. Each layer is 35 µm thick. The baseline assumes a 25 µm hole wall and uses the nominal hole diameter as its outside diameter. Solder, component terminations and copper roughness remain outside the resistance model. Each electrode holds its solder pad at a common voltage. The solver balances current at the vertices and checks volume loss against terminal power. [Each current case](loads.py) is a snapshot. In particular the paired 60 A return to both brake loads is a stress case.

### Numerical checks limit what the results can support

- [Analytical tests](tests_field.py) cover a 20 × 4 mm strip, a 3-to-1 current divider, two unequal plated holes, a radial contact and a true open gap. The strip, divider and axial cases must agree within 10⁻⁷ in their stated units. The radial contact has an exact resistance of 0.213384 mΩ. Refining the mesh reduced error from 1.01% through 0.287% to 0.078%, within the 0.3% final limit.
- The [refinement check](convergence.py) compares 0.28, 0.14 and 0.07 mm settings. On the first route the last refinement changed total losses by at most 1.50%, highest via current by 2.01% and highest switch contact current by 0.65% across 53 cases. Limits are 3%, 5% and 5%. The numerical residual at each vertex must stay below 0.1 mA. The power discrepancy must stay below 10 µW.
- The largest single-triangle density changed by up to 39.1%. It is sensitive to an ideal sharp corner. Use [loss per square](windows.py) to compare pad designs. It integrates each triangle over 1 mm squares on 0.25 mm centers and searches all candidates that could exceed the current maximum. The last refinement changed that loss by at most 7.05% across 18 cases, below the 10% comparison limit. This is a spatial average over one foil with no credit for heat spreading. Temperature, pulse duration and failure limits need separate evidence.

## A spare input can distinguish braking current from battery current

**Keep the zero measurement on A5 and use the [2.5 V standard](METER.md) on B6.** The following comparison documents the first change at `2bc40a7`. At 60 A into both motors the simulated error fell from 0.76 A to 0.17 A. When both motors fed the brake resistors with the battery disconnected, a false 1.83 A fell below 0.01 A. This calculation isolates the voltage difference between ground points. It assumes one common positive supply potential and ideal components unless specified.

[The revised board](../kicad/RevB-H.kicad_pcb) uses two 300 Ω resistors near the current amplifier. They divide its supply in half. They draw 5.5 mA at 3.3 V and add 18.2 mW. One spare copy of the voltage measurement now carries that midpoint to the analog-to-digital converter (ADC) for motor A. The new route crosses the two gate and protection supplies on the back. The [regression](../tests_controls.py) reproduces the two cuts in the power planes caused by crossing them on the third inner layer.

The earlier [offline calculation](../meter.py) used A5, A6, B5 and B6 for the midpoint, branch current, link voltage and a second copy of branch current. Subtracting A5 from A6 removes their common ground shift. The two copies estimated the relative converter spans. That left the absolute scale unknown. The separate hardware trip still uses the amplifier output directly.

| Ground-only case on PCB `97265967aa03` | A6 current error | Corrected error | B5 voltage error | Corrected error |
|---|---:|---:|---:|---:|
| 60 A input to two far phases | −0.761 A | −0.166 A | −179 mV | −54 mV |
| 80 A stress, same paths | −0.938 A | −0.294 A | −239 mV | −72 mV |
| 120 A to two brakes, no battery, reversed paths | +1.829 A | <0.001 A | +324 mV | +59 mV |

The [ground calculation](ground.py) uses the return paths at 100 °C on both sides of the board. It sets the link measurement point to 48 V. Motor current changes the ground at each converter relative to the zero measurement. The [error study](meter_study.py) uses 11 loads and repeats at 0.14 and 0.07 mm. In the 60 A example, rounding each sample to 12 bits and applying opposite 0.1% errors to the two resistors gave a worst error of 0.255 A. Calibrating their ratio reduced this to 0.156 A. The [decoder test](../tests_meter.py) also reproduces a false 1.976 A with a known 40 mV shift. These estimates do not cover supply variation, calibration drift, real offsets, switching noise or samples taken at different loads.

**Sample the midpoint slowly.** A 47 nF filter on A5 reduces the disturbance when the ADC connects its sampling capacitor. For a previous channel 1.65 V away, simple charge sharing gives 1.65 V × 12 pF / (47 nF + 12 pF). Including recovery through 197 Ω gives 0.40960 mV after a 0.3 µs acquisition every 50 µs. The two-capacitor model gives 0.40975 mV, within the 0.1% check. With 1 Ω added for the trace, 50–110% effective capacitance and sampling every 50–100 µs, the worst disturbance reached 0.791 mV or 0.080 A equivalent. Allow up to 47.2 µs for a 1% recovery in that model. Neither the circuit nor this software calculation replaces the fast protection path.

## Separate phase taps keep local sensor supply current out of the measurement

**Keep the split connection at the switch-side shunt pad.** In the [six-phase model](sense.py) the largest current error from the local sense copper at zero signal was 0.031 mA. The actual sensor offsets and the voltage distribution inside the solder joint can be much larger.

Each phase routes a lightly loaded trace to the negative input resistor and a separate plated hole to the sensor return. The worst modeled return shift at the trip comparator was 0.060 mV. The nominal trip points moved from ±68 A to +67.87 A and −68.11 A for positive current out of the bridge. The last mesh refinement changed either limit by less than 0.004 A. The hand check raises the reference return and comparator return by 0.25 mV together. Both thresholds shift by −0.50 A across a 0.50 mΩ shunt. A second check moves the reference alone and requires the thresholds to move in opposite directions.

The model places 7.2 or 9.8 mA at the modulator, 3.2 or 4.3 mA at the comparator and 2 or 5 mA at the local regulator ground. It uses matched input bias at zero, 36 or 48.5 µA out per terminal. It omits bias mismatch, input offset, inductive pickup, real shunt contact error and heating. The nominal calculation uses 30 mV reference and 4 mV hysteresis. Do not use its result as an absolute trip limit.

Run these after extracting the matching metal. The commands use the environment above.

~~~sh
python3 -B tests_meter.py
python3 -B fields/ground.py
python3 -B fields/meter_study.py
python3 -B fields/sense.py
~~~
