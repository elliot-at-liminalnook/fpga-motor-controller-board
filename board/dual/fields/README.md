# Filled copper checks

Start from a freshly filled board with passing KiCad checks. From
`board/dual`, run these serially. Save the exact geometry file alongside
the results. The cache records the board SHA-256. The comparison needs
the log from the same board.

```sh
mkdir -p out/dc
python3 layoutcheck.py >out/cuts.txt
python3 fields/test_dc.py
python3 fields/extract.py kicad/dual.kicad_pcb out/filled.json.gz
nice -n 16 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 fields/sweep.py out/filled.json.gz out/cuts.txt out/dc
```

## What the numbers mean

A steady current enters a solder land or a set of post holes, spreads in
four thin sheets and passes through plated hole walls. The voltage is the
solution of Kirchhoff's current balance at each cell. For more than two
terminals the reported drop is total dissipation divided by total input
current, a current-weighted mean. It can hide an overloaded branch.
Check the separate pin and hole currents. The 60 A cases are snapshots.
The two 60 A regeneration paths deliberately stress the brake distribution.
They do not establish operating limits or the duration of a pulse.

* Use the actual filled polygons and flashes from KiCad, including voids.
  Use the foil thicknesses from the board, uniform copper at 100 °C and
  25 µm plating extending inward from the nominal drill. Confirm finished
  holes and stack with the shop. Model each circumferential ring as one
  potential. Only the wall between foil centres dissipates power axially.
  The plated terminal model ties each group of holes together at the front.
  It omits pin, solder, wire and module resistances. Actual solder wetting,
  hole tolerances and fastener/contact resistance can change current sharing.
* Constant voltage across each active surface pad approximates a perfect
  termination. Mask, paste coverage, lead geometry and internal package
  spreading need a separate model. Inactive pads remain copper.
* The last three columns of the comparison integrate loss on the back
  over the same longitudinal interval as the cuts and report how much
  current actually passes through it. Compare those resistances only with
  similar through-current. Complete path loss includes the ends and vias.
* Report separate mesh results. A change over 5% on the last resistance
  refinement is a hold. The cell grid can omit thin traces and bridge tiny
  gaps. Check disconnected pieces and current paths against KiCad. A
  sub-cell hole uses the nearest metal cell at its centre. Local maxima
  at sharp corners depend strongly on grid spacing. Use them to locate
  crowding, never as a converged material stress or an ampacity rating.
* Check total loss independently against terminal power, terminal currents
  against the sum at the post holes and relative residual below 1e-7.
  The unit cases cover a straight sheet, unequal parallel holes and
  removal of both conductors. Neither current balance nor mesh refinement
  proves that a boundary condition represents the physical assembly.

## Numerical environment and source review

The December 12 study used system KiCad 10, CPython 3.14, NumPy 2.5.5
and SciPy 1.18.1. Small checks use SciPy directly. Larger systems use
[PyAMG](https://pyamg.readthedocs.io/en/latest/) as a preconditioner for
conjugate gradients. The only added software was the Linux x86-64 wheel
from the [5.4.1 release](https://pypi.org/project/pyamg/5.4.1/).
Use a compatible environment and repeat verification for other builds.

```
pyamg-5.4.1-cp314-cp314-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl
SHA256 2b56a96bc7f492ec49377ef537bd74f6ef7e53d8c39222dd8464f000f89d8441
```

Checked project links against [upstream](https://github.com/pyamg/pyamg),
the download against the PyPI release digest and the subject digest and
publisher in PyPI's provenance record (pyamg/pyamg, wheels.yml,
publish_pypi). No independent signature-chain validation. Checked archive
paths and all recorded payload hashes and sizes, looked for startup hooks
and symlinks, reviewed imports and inspected native library dependencies.
The native extensions still carry execution risk. Used a private extracted
directory on the solver process's PYTHONPATH with existing dependencies.
No system install, build scripts, additional dependencies or changes to
the project's usual KiCad environment. A 3000-resistor smoke test gave
3000.0000000005 Ω.

## Maps

`python3 fields/maps.py out/maps out/dc` makes the phase and rail maps.
For a direct comparison, insert prior result folders in order before
`out/dc`. Each row on the phase map gives the first ten digits of the
board digest. White regions have no sampled metal on that net. The
dashed rectangle marks the transistor source pad, viewed through the
board from above. The via labels are absolute amperes in the first barrel
segment. Cells show the square root of average squared X-face current
density plus average squared Y-face current density. The table instead
gives the largest individual face density. Layer totals include metal
outside the crop and exclude the barrel walls. The total includes walls.
Each saved map rechecks the sum of local losses against input power.

## Local return-via refinement

After the whole-board sweep run
`python3 fields/refine.py out/filled.json.gz out/dc`.
This repeats the return path at Q4 and Q10 with their original
−60 A pad current and voltages transferred to the perimeter of an
18 mm square from the 0.175 mm full-plane solution. Each new boundary
cell uses inverse square distance weights from up to four same-layer
copper cells within 1.6 coarse pitches. An edge with no matching metal
is insulated and reported. Ports and vias inside the cropped area retain
their physical locations. A partial via crossing the outer edge can be
omitted or identified with the boundary, so inspect only holes within
the central 12 mm square. Verify the result against the 22 mm crop
and shifted cell centres. The crop's total loss includes an artificial
boundary and is never added to whole-board loss. The analytical checks
include a centre-fed strip with two fixed-voltage return boundaries.

This estimates local mesh sensitivity conditional on the coarse boundary
field. It cannot quantify errors in the solder contact model, barrel
plating or the coarse-plane field itself. Check for disconnected regions,
unequal branch currents and loss concentration even if the 5% numerical
spread test passes.

## Commutation loops

From this folder, use an output directory in the same Python environment
as the DC tests. The path to the compressed board is an example.

```sh
python3 test_magnetic.py
python3 loops.py Q.json.gz loops.csv --sensitivity
python3 loops.py Q.json.gz whole-plane.csv --loops M1B --board --grid .25,.2,.16
python3 ../../../sim/02_gate_drive/extracted.py switching loops.csv whole-plane.csv
python3 ../../../sim/25_brake_clamp/edge.py loops.csv switching
```

The two simulation commands check the board digest and exit nonzero for
a voltage violation. Keep the failing reports. Never treat the original
10 nH test in lesson 02 as evidence for the real board.

For each phase impose 1 A from a nearby 1210 capacitor to the upper
drain, upper source to lower drain and lower source back to the
capacitor. For equal sharing, use all three adjacent capacitors at
1/3 A each. The external motor current is constant during commutation.
For each brake, use its bypass, diode and switch. The external lead
current is constant. These are incremental closed circuits. Each sheet
solve minimizes DC dissipation with the prescribed pad currents.

The magnetic calculation uses the Neumann double integral in free
space. See [NBS Circular 544](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular544.pdf#page=18).
With mm and 1 A, sum 0.1 times the dot product of each pair of current
moments divided by their separation for nH. Include self terms. The
regularized distance uses mean squared radii added to squared distance.
For a foil cell use the pitch divided by 2.9732 in quadrature with a
third of foil thickness. The in-plane term approximates the integral of
1/r over two unit squares. Integrate parallel vertical paths analytically
and sum planar interactions by zero-padded FFT. The two directions are
orthogonal. A plated hole is a line at its drill centre with the bore
radius. Radial spokes carry pad current to the contact centre. Join
device terminals by two uprights and a horizontal path over the board.
Vary this path's height and equivalent radius together to expose
sensitivity. They are assumptions, including for the capacitors.

The rectangular test evaluates each straight side and its opposite by
closed form. For length x and effective separation d, the double
integral is 2 × [x asinh(x/d) − hypot(x,d) + d]. Check flat and upright
orientations within 0.2%, a missing return and complete cancellation.
Check both total current moment and terminal power. A zero moment by
itself cannot establish continuity.

**Limit of this estimate.** The current distribution is a DC solution.
Switching current may take different paths due to coupling, proximity,
skin effect and the actual impedances of the capacitors and packages.
Changing the return extent materially changes the prediction. Neither
the cropped nor whole-plane result bounds the installed inductance.
Verify with an impedance measurement and staged double-pulse testing.
The test decks do not predict avalanche current or validate survival.

### Frequency dependence of the ground return

Run these on the same geometry after the DC solve. The window is the
distance from the outermost terminal in each direction, in millimetres.
A margin of zero uses the whole board for the incident currents.

```sh
python3 test_eddy.py
python3 eddy.py filled.json.gz eddy-local.csv --grid .25,.2,.16
python3 eddy.py filled.json.gz eddy-board.csv --grid .25,.2,.16 --margin 0 --window 18
python3 eddy.py filled.json.gz eddy-window.csv --grid .2 --margin 0 --window 28
python3 eddy.py filled.json.gz eddy-split.csv --grid .2 --margin 0 --window 18 --split
```

The DC current pattern extends into the ground plane, even far from
the switches. At higher frequencies a shorter return near the outgoing
path can store less magnetic energy. To study that sensitivity, add
circulating currents around adjacent groups of four cells on the first
inner ground layer. All four must be ordinary copper. A current flowing
around such a square has zero net flow at each node and does no work
against the DC potential gradient. Thus no terminal or barrel current
changes and the added dissipation is nonnegative.

For each frequency solve `(R + jωL)i = -jωm` where m couples the original
one-ampere path to the squares. Each common edge contributes a negative
off-diagonal sheet resistance. The magnetic kernel is the one in
[magnetic.py](magnetic.py). The Fourier transforms apply these matrices
with zero padding. The impedance change is `jω mᵀi`. Check its real part
against added sheet dissipation and its imaginary part against the
magnetic energy of the induced currents. Compare an isolated square with
its analytical reflected impedance, then a group with a direct dense sum.
Store the residual, grid, frequency, mode count and geometry digest.

This is a restricted sensitivity calculation. It cannot capture modes
circulating around holes, redistribution across vias, skin effect through
the copper thickness, other planes' induced currents, or the actual
switch and capacitor connections. A single-frequency R and L pair does
not reproduce a broadband transient. Retain the DC-distribution tests
and charge the outstanding uncertainty against hardware qualification.

## Board and cooler temperatures

Use the retained DC fields from the same PCB digest. For example, with
the isolated solver packages visible to Python, run in this directory

```
python3 test_spatial.py
python3 spatial.py filled.json.gz cache heat --sub 20 --step .125 --plots
python3 spatial.py filled.json.gz cache heat1 --pitch 1 --sub 10 --step .125 --sink .1 --plots
python3 spatial.py filled.json.gz cache halfstep --pitch 1 --step .0625 --sink .1 --quick
```

Each front, inner and back layer has its own temperature field.
The solver averages copper coverage within each cell after subtracting
plated holes. Adjacent cells exchange heat through the harmonic mean
sheet conductance. FR4 connects adjacent foils vertically. Plated
barrels conduct directly between outer foils. The model omits internal
barrel taps, lead spreading, hole fill and heat carried off by wiring.
Averaging can give separated traces an artificial lateral path. Check
grid sensitivity before interpreting a local temperature.

A 5 mm aluminum plate covers the outline, with contact only in 12 × 13.5
mm rectangles under each power tab. The interface, assumed 0.5 mm at
3 W/(m K), includes no additional contact resistance. The plate loses
heat uniformly to 40 °C surroundings at the specified total thermal
resistance. Top convection is 6 W/(m² K). Plate, FR4 and copper
conductivities are 175, 0.3 and 390 W/(m K). Volumetric heat capacities
are 2.43, 1.6 and 3.45 J/(cm³ K). The package volume is assigned the FR4
heat capacity at the tab. Junction temperature adds an instantaneous
0.6 K/W times package loss to the area-weighted tab temperature.
Other components report the hottest board cell under a land. A sensor
reading on real hardware has additional lag.

The input combines phase and bus I²R maps, both drivers, gate and
switching losses, diode conduction, shunts, capacitor ESR, selected
analog neighbors and supply converters. The electronics loads are
allowances. Each solved conduction mode contributes its own loss map.
Cross terms between modes on common copper, temperature feedback and
actual current sharing between capacitors are unresolved. Sector 0
puts full positive current on A and half negative current on B and C.
Sectors 1 and 2 rotate the phases. Sectors 3–5 reverse polarity. The
brake case superimposes a 130 ms dump on two rotating drives with
60 A phase peaks. Its external load resistors are assumed remote.

For boost, begin at the steady average loss for one burst per minute
and apply full loss for the requested duration with backward Euler.
This approximates residual heat and does not prove a periodic bound.
Intermediate rows share the initial condition of the full burst.
Do not infer automatic boost eligibility from a simulated command.
No temperature foldback is credited. Reject a cooling configuration
if the junction estimate exceeds 125 °C. See [cooling](../COOLING.md)
for controller thresholds, interface risks and qualification work.

The analytical checks cover a uniformly heated slab with and without
plated holes, an isolated plate cooling with one time constant, and a
fin with an insulated end. Check energy balance within 0.1 mW at every
solve. Passing these checks establishes consistency of the calculation.
Installed performance still requires physical measurement.

## Alternative copper builds

Run `python3 process.py --cache cache --out process.csv` on the finest
saved fields. These are resistance bounds on the original grid. For
each sheet and each barrel compute the resistance ratio k with the
proposed thickness. Call the original loss of each element P. Keeping
the original currents is feasible and gives the upper bound Σ(kP).
Keeping the original voltage pattern and optimizing one scale factor
gives the lower bound (ΣP)²/Σ(P/k) by the resistor network energy
principle. The tests include series and parallel circuits which attain
opposite bounds. Hold layer heights, temperature, etched geometry,
terminal currents and hole diameters fixed. Neither bound constrains
a particular via current or pad temperature. A proposed 18 µm wall
is modeled uniformly. Specifying an average cannot guarantee this.

## Magnetic pickup

Run `python3 test_coupling.py`, then
`python3 coupling.py filled.json.gz coupling.csv`. The study uses the
same power and return circuits as the switching tests. Repeat with
`--split` and `--margin 0` for capacitor sharing and full plane sensitivity.
Drive a mathematical unit test current through the two Kelvin sense
traces, two encoder conductors or both CAN traces. The positive path
runs from shunt or connector to receiver, then returns along the
negative conductor. Close each end 0.5 mm above the board. These are
open-circuit pickup estimates by reciprocity. No ampere actually
flows into the receiver in this calculation.

Solve the signal traces at 0.05 mm, then interpolate their signed
current moments onto the power mesh. Correlate the planes using a
zero-padded Fourier transform, weight each displacement by inverse
distance, and integrate vertical conductors analytically. Compare with
two congruent parallel rectangular loops, check reciprocity and
polarity, and recover self inductance by substituting the same source.
One nH produces 100 mV at 100 A/µs. This normalization allows comparison
without asserting a measured slew rate. The model omits electric field
coupling, eddy redistribution, common impedance, termination networks,
cable loops, analog bandwidth, switching blanking and sampling.
Check both polarities at the amplifier and receiver pins on hardware.

### Delayed thermal protection

From this directory, pass the same geometry and DC field cache as for
spatial.py to `python3 guard.py filled.json.gz cache guard.csv`.
Repeat with `--bus 60.3 --off .08` and halve the time step. The model
superposes the responses to a 30 A stall and the increase to 60 A in
both bridges. Check against a direct 60 A solve and the exact first-order
response to a ramp. It searches boost starts every 250 ms during 80 s
of preheating from uniform 40 °C, assuming both are initially eligible.
Use `--preheat 36 --cutoffs 57` to reproduce the original search horizon.
Each tile uses the average of its thermistor lands. To bound the thermal
benefit of the FPGA cutback conservatively, both continue until the
*last* sensor indicates the modeled cutoff (48 °C as an upper estimate
for code 1280, 50 and 53 °C for comparison, 57 °C for the old design),
rounded up to the next time step, or
the selected duration expires. Report the largest junction estimate
up to cutoff. No credit for motor thermistors or pack throttling.

The [TDK sheet](https://www.tdk-electronics.tdk.com/inf/50/db/ntc/NTC_SMD_Standard_series_0603.pdf)
lists approximately four seconds for cooling on a PCB. Use that as
a heating hypothesis, compare ideal tracking and eight seconds, and
include a hypothetical 3 °C under-read. The actual mounting time
constant, die-to-land response, contact pressure, fan faults, starts
after arbitrary motion and cooling, and actuation delays need tests.
If search_ends_hot is false, the preheat interval ends before both
readings cross the threshold. Extend the horizon for that case.

### Magnetic pickup with a conducting return

Use coupling.py with `--grid .2 --mhz .02 .2 2 10 --window 20`.
Add `--margin 0 --loops M1B M2A` to keep the full return for those
two forcing loops, while still limiting the eddy modes to a 20 mm
margin. For each receiver, evaluate the flux through each elementary
ground loop by reciprocity. Multiply by its complex current per amp
of source current. Add the signed sum to the original transfer. Test
orientation, window origin and units by summing all elementary fluxes
inside a rectangle and comparing with a separate boundary-only solution.
The scaled voltage uses the magnitude at the specified frequency.
Do not interpret it as the filtered peak or add magnitudes across
frequency. The differential inputs and filters, trace capacitance,
common-mode paths, and leads beyond their pad closures are omitted.

Run `python3 pickup_report.py /path/to/studies/geometry/R` against the
three transfer tables named transfer.csv, transfer-full.csv and
transfer-check.csv. The last uses the two full-board sources at 0.16 mm
with a 12 mm source margin and 30 mm window. Include the static tables
coupling.csv and coupling-full.csv for the signed cross-check.

On revision R refining the local mesh changed the response by at most
0.042 mV per 100 A/µs. Extending the source path to the whole board
changed it by up to 4.906 mV at the same normalization. Preserve the
whole return when comparing layout changes. Check M2A coupling to its
own current sense input and the opposite encoder index in particular.

### Current sharing at the three local bypass capacitors

Run `python3 test_sharing.py` and
`python3 sharing.py filled.json.gz sharing.csv`. The default is M2B,
the highest single-return inductance in the 0.20 mm whole-board trials.
Keep the same three equipotential pad pairs in every solve. A zero
current specifies a floating electrode. This boundary differs slightly
from extracting one capacitor with the other two lands treated as foil.

Compute the complex impedance in the eddy model for unit current from
each capacitor alone and for half current from each pair. Recover each
mutual impedance by subtracting half the two diagonal terms from twice
the pair result. Require positive resistance and inductance matrices,
then check the equal split with a separate seventh solve. Add a series
capacitor and resistance to each diagonal. Solve for equal terminal
voltages and one ampere of net current. Compare complex input power to
the sum of capacitor and copper contributions. Branch magnitudes can
exceed the total because the branch phases differ. The analytical test
includes this condition and deliberately corrupts three measurements.

The scenario capacitances of 0.30, 0.75 and 1.50 µF and resistances
of 1 and 5 mΩ are sensitivities. They do not describe a measured
voltage-dependent model. Retain the same package paths, 18 mm return
window and exclusions as in the ground return study. Only three local
bypasses participate. The finite frequency list cannot resolve narrow
resonances. Copper L is the reactive power in the geometric model divided
by angular frequency at 1 A. The port reactance includes the capacitors
and can be negative. Do not substitute it as a lumped inductor in an
edge test or infer a safe ripple rating from the unit-current excitation.

### Transfer to the driver supply and drain reference

From this directory with the same environment as the loop extraction,
set `R` to the folder containing `filled.json.gz` and the [150 V device
comparison](../../../sim/02_gate_drive/MITIGATION.md) in
`150V/comparison.csv`. Keep the two steps serial.

```sh
python3 test_driver_port.py
python3 driver_port.py "$R/filled.json.gz" "$R/driver-port.csv" --grid .20,.16
python3 port_transient.py "$R"
```

[driver_port.py](driver_port.py) uses the same M2B power loop and C63
return as the single-capacitor study. Four additional paths go from
C63 through C72, C73, U22 pin 5 or U22 pin 6. Both driver measurements
return through U22 pad 49. The two driver ports draw no current in the
loaded solution. Keep all contacts in every excitation, even at zero
current. Check current balance at each pad and net. Use 5 unit drives,
10 half-and-half drives and one equal split to recover and cross-check
the reciprocal five-port impedance. Require positive dissipation and
magnetic energy for every linear combination. Test the reduction against
a shared series impedance feeding five independent branches.

The frequency table compares open, nominal, derated and low ESR cases.
Use 5 mΩ at C63 and C72 and 25 mΩ at C73 except for the 5 mΩ low ESR
trial. Nominal C63/C72/C73 are 1.5/0.1/100 µF and derated values are
0.75/0.05/80 µF. The open case omits the latter two branches and uses
0.75 µF. Report capacitor current magnitudes for one ampere sinusoidal
bridge current. Scale voltage separately to a sinusoidal peak slope of
100 A/µs. The two normalizations differ. A frequency response by itself
cannot establish a transient peak.

[port_transient.py](port_transient.py) repeats the 60.3 V, 2 µH short
with a 1.4 µs detection path delay and 120 mA gate discharge. Check the
ngspice peak against the archived run before replaying the series
current into the derated three-capacitor network. Use the full resistance
and inductance matrices frozen at DC, 2 and 10 MHz in separate trials.
Solve the two free bypass currents and three capacitor voltages together
by implicit trapezoidal integration. Check equation residuals, branch
voltages and a sinusoidal case with a known phasor solution. Compare
0.2 ns and 0.1 ns sampling of the same source. Report both extrema
and maximum absolute changes over 10, 100 and 1000 ns divided by the
interval in `driver-transient.csv`.

This is a one-way sensitivity test. The driver voltages cannot change
the imposed commutation current. Excluding the rest of the capacitor
bank and supply can exaggerate sag. The geometric lead approximation
cannot represent voltage at the die. Driver loading, clamp action,
nonlinear component behavior, the other phases and broadband return
redistribution remain unresolved. Compare both the voltage and slew
with [TI DRV8353, SLVSDY6A p10](https://www.ti.com/lit/ds/symlink/drv8353.pdf)
and retain a hold pending measurement at the driver pins.

### Clock branches and source damping

[Serial timing](../../../fpga/dual/DRV8353.md#timing-on-the-routed-rev-a-candidate)
leaves input threshold crossings and the installed loads open. To screen
those effects on SCLK, run the following from `board/dual/fields`.

```sh
python3 test_clock_edge.py
python3 clock_net.py ../kicad/dual.kicad_pcb clock-tree.json
python3 clock_edge.py clock-tree.json clock-results
```

[clock_net.py](clock_net.py) splits the routed clock at junctions, treats
contacts within one land as equipotential and keeps the two ends of a
via separate. Check every pin, junction, length and via, including the
tree topology. R has one exact T projection, no offset joins, and 0.44
and 0.58 mm of track collapsed inside contacts for M1 and M2 respectively.
Both clocks reach two converter inputs and one driver. The source starts
at the socket. The harness, module and FPGA package are outside this tree.

[clock_edge.py](clock_edge.py) divides every track into symmetric π
sections. For a section delay τ and line impedance Z use L = Zτ and
C = τ/Z. Series resistance uses 22 nΩ m, nominal 70 µm foil and the
actual segment widths. Assign each through via 1 nH, 0.3 pF and 1 mΩ,
and the socket 3 pF. These are allowances. Apply a 3.3 V trapezoid with
a 55.56 ns half period. An ideal 0, 22, 39, 43, 47, 51, 56 or 68 Ω addition in series
with the assumed output resistance tests possible damping at the source.
Only the 0 Ω addition represents the design connection. Keep the three
sets of assumptions together when comparing results.

| Z | Delay | Source resistance | Rise and fall | Each load |
|---:|---:|---:|---:|---:|
| 65 Ω | 6.5 ps/mm | 25 Ω | 2 ns | 5 pF |
| 85 Ω | 7.5 ps/mm | 15 Ω | 0.8 ns | 3 pF |
| 45 Ω | 5.5 ps/mm | 40 Ω | 5 ns | 10 pF |

Use implicit midpoint integration and check energy conservation to
10⁻⁸ nJ. For the analytic matched 1 ns lossless line, the output is half
the source amplitude delayed by 1 ns. Maximum errors at 10, 20 and 40
sections were 2.22, 0.86 and 0.34 mV. On the actual trees compare maximum
section lengths 4, 2 and 1 mm with time steps 20, 10 and 5 ps. Count crossings
at 30%, 50% and 70% of the swing during one cycle. More than two at a
level calls for checking false clocks at the corresponding receiver.
Also compute the union of all voltage intervals between 0.99 and 2.31 V
traversed more than twice per cycle. This measure in mV catches reversals
between the three thresholds. It treats adjacent samples as joined by
straight lines and assigns no weight to isolated points of tangency.

Treat peaks as unclamped linear sensitivities. This excludes nonlinear
pin currents, distributed return discontinuities, neighboring signals,
frequency dependent loss, repeated cycles and receiver hysteresis.
Neither a threshold count nor a damping resistor trial qualifies the
interface. Use installed source and load models and measure each pin
before specifying routing or termination changes.

## Cooling contacts on R

Run from this folder with the R geometry archive as S, matching CAM
folder as CAM, and regenerated field arrays including revision.txt as F.

```sh
python3 test_contact.py
python3 contact.py "$S/filled.json.gz" "$CAM" "$S"
python3 spatial.py "$S/filled.json.gz" "$F" "$S/relieved" --relieved "$CAM" --pitch 1 --sector 3 --step .125 --plots
python3 spatial.py "$S/filled.json.gz" "$F" "$S/relieved-fine" --relieved "$CAM" --pitch .5 --sub 5 --sector 3 --sink .1 --step .125 --quick
python3 guard.py "$S/filled.json.gz" "$F" "$S/relieved-high.csv" --relieved "$CAM" --bus 60.3 --off .08 --cutoffs 48 --step .125
python3 guard.py "$S/filled.json.gz" "$F" "$S/relieved-thin.csv" --relieved "$CAM" --bus 60.3 --off .08 --cutoffs 48 --interface .0968
```

The original interface covers a 12 × 13.5 mm rectangle centered on each
top tab. Check back copper against it with 0.1 and 0.05 mm raster pitches.
Count filled hole caps as continuous area. Find the shortest gap to
each other proposed land, 68 rear mask flashes and ten unplated holes,
using bounding rectangles for the openings. This reader is limited to
the exported R mask and drill syntax. Check CAM integrity first.

With `--relieved`, restrict the heat-transfer area to drain-net back
copper, inset 0.5 mm on every edge and exclude a 2 mm margin around
each opening box. Apply only the retained fraction of each thermal
cell to interface conductance. Keep the plate itself continuous. Ignore
transfer through adjacent dielectric at that interface. This tests
sensitivity to contact size. It cannot establish an insulation distance,
flatness, pressure distribution, solder height or manufacturable plate
geometry. See [cooling](../COOLING.md) for the release hold.

### R clock results — HOLD

Board digest begins `9b7f66844be3`. Read `clock-tree.json` for the
extracted branch points, `clock-edge.png` for the nominal first rising
edge, and `clock-edge.csv` for 432 receiver records. Each row below
combines both buses, three receivers per bus and three line models on
the 1 mm / 5 ps grid. Count a case once if a threshold is crossed more
than twice in the cycle. The band column uses every possible threshold
from 30 to 70%. Worst retrace gives the width of that set of thresholds
on the worst receiver. It is not an input noise voltage.

| Added Ω | Minimum V | Maximum V | Latest first midpoint ns | Extra at 50% / 18 | Extra anywhere in band / 18 | Worst retrace mV |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | −3.126 | 6.552 | 4.984 | 2 | 4 | 1320 |
| 22 | −1.656 | 4.993 | 5.802 | 0 | 6 | 364 |
| 39 | −0.890 | 4.211 | 6.458 | 0 | 6 | 968 |
| 43 | −0.742 | 4.061 | 6.700 | 0 | 6 | 916 |
| 47 | −0.605 | 3.922 | 6.922 | 0 | 6 | 869 |
| 51 | −0.477 | 3.792 | 7.100 | 2 | 6 | 810 |
| 56 | −0.329 | 3.643 | 7.360 | 2 | 6 | 636 |
| 68 | −0.210 | 3.498 | 7.845 | 4 | 8 | 417 |

Refining from 4 to 2 mm and then 1 mm changed extrema by at most
20.12 and 6.07 mV, first midpoint by 10.07 and 1.67 ps and retrace
by 19.09 and 4.07 mV. All 144 three-threshold counts agreed at each
refinement. This is consistency within a simplified line model.

**A single source resistor has no demonstrated clean setting.** With
the existing connection, both driver inputs see repeated crossings
through the whole band in the fast case. With 47 Ω all 18 cases have
two crossings at each of the three sampled levels. However the ADC
inputs retrace portions of the band between those levels, including
U11.13 and U12.13 even in the nominal case. Compare shorter branches,
per-branch damping and output slew in a receiver-specific model.
Measure the waveforms, input clamp current and actual clock counts,
including driver-to-ADC handoff. Repeat timing after any layout change.

### Steady holding current at the board sensors

Use the same inputs as the contact check. Use `--pitch 1` with the
default two coolers and `--pitch .5 --sink .1` to refine the strong
cooler. The output is an **upper screen at the sensors only**.

```sh
python3 holding.py "$S/filled.json.gz" "$F" "$CAM" "$S/holding-1.csv"
python3 holding.py "$S/filled.json.gz" "$F" "$CAM" "$S/holding-.5.csv" --pitch .5 --sink .1
```

For a given cooler and interface the steady conductance matrix K is
symmetric. With unit heat distributed on the two lands of a thermistor
in proportion to pad area, solve Kx = w. Then for any power vector p,
the area-weighted temperature rise wᵀ K⁻¹ p equals xᵀ p. Do this once
per sensor. Reuse both responses while varying electrical angle and
current. As a check solve the forward problem at 25 A with sectors
3 and 1 and require agreement within 10⁻⁵ °C at both sensors.

Keep fixed background and 5 A battery-path losses. Assume independent
rotor sectors for each motor, including both current signs for each
dominant phase. Add the first motor and background in one sector to
the second motor's incremental losses in the other. In this model
the conduction share is affine in current and the current-squared
losses have degree at most three. Fit the exact cubic from 0, 10, 20
and 30 A. Search each of the 36 combinations for the largest equal
winding amplitude up to 30 A compatible with both probes at 81, 78 or
75 °C. The latter two are reserve sensitivities. The interpolated
probe average can differ from the maximum cell under the pad reported
by spatial.py. Verify the actual sensor response and filtering.

This assumes constant material properties and never simulates a closed
thermal controller. The six sectors are discrete rotor angles. Resolve
intermediate angles, current ripple, shaft load, local heating, ambient,
position error, motor sensors and motor winding temperature separately.
A value capped at 30 A says nothing about higher current.

### Final hot-start refinement on R

Use the R filled geometry, corresponding cached DC fields and archived
manufacturing geometry for the relief calculation. From this directory run

```sh
python3 guard.py filled.json.gz cache relieved-reference-fine.csv \
  --relieved manufacturing --bus 60.3 --off .08 --cutoffs 44 46 48 \
  --step .125 --durations .125 .25 .375 .5 --preheat 24 --pitch .5
```

Repeat with a separate output file and `--interface .0968`. Require every
`search_ends_hot` to be true. Compare the 48 °C results with the 1 mm
preheat search at the same time step. See [thermal limits](../COOLING.md#half-second-screen-failed-on-the-finer-grid).

### Local capacitor sharing on R

Run `python3 sharing_scan.py sharing.csv sharing-peaks.csv --plot sharing.png`.
At 20 kHz on the 0.20 mm mesh, three equal 0.75 µF devices with 5 mΩ
series resistance share 1 A almost exactly equally. At 5 MHz the
magnitudes are 0.579, 0.254 and 0.487 A in C62, C63 and C190.
At this point the copper inductance inferred from reactive power is
22.81 nH versus 22.49 nH for a forced equal split. For all seven
frequency samples and both meshes the seventh field solve agreed
with the reconstructed equal drive within 0.00000026 mΩ.

The following peak branch magnitudes per 1 A sinusoidal input include
interpolated frequencies. Branch currents add as vectors, so one branch
can exceed the input while current circulates through the others.

| Capacitances in µF, C62 / C63 / C190 | Series loss each | 0.25 mm | 0.20 mm | Peak frequency at 0.20 mm |
|---|---:|---:|---:|---:|
| 0.75 / 0.75 / 0.75 | 5 mΩ | 0.797 A | 0.810 A | 4.44 MHz |
| 0.75 / 0.75 / 0.75 | 1 mΩ | 1.862 A | 1.932 A | 4.53 MHz |
| 0.30 / 1.50 / 0.30 | 5 mΩ | 3.638 A | 3.723 A | 4.85 MHz |

In the last row C63 peaks at −76.9°, C62 and C190 at +91.6° and
+84.5° at that same frequency. The maximum among the actual field
samples was 3.329 A for C63. Interpolate each resistance and inductance
matrix linearly against log frequency. Repeat with 4,096, 8,192 and
16,384 intervals. The largest relative change in peak magnitude on the
last doubling was below 0.0014%. A separate two-branch cancellation
case checks the analytical current and equivalent impedance. Mesh
refinement changes the last row by about 2.3%. Neither check resolves
the error in interpolation between field samples or actual part spread.
The deliberately unequal case is a sensitivity. It does not predict
installed ripple. Verify biased capacitance and loss, and measure
the individual bypass currents and local temperatures on both bridges.

## Driver pin replay on R · HOLD

Run driver_port.py on filled.json.gz with output driver-port.csv and
`--grid .20,.16`, then port_transient.py on the R folder containing
that CSV and 150V/comparison.csv. Close the M2 B loop through Q9/Q10
and C63. Include C72, C73 and the two U22 inputs relative to pad 49.
The earlier trial with C64 used a different return and is superseded.
The frequency study contains 48 rows. At 10 MHz and 0.16 mm with 1 A
injected, C72 carries 0.483 A nominal, 2.833 A derated, and 4.572 A
with lower C73 loss. The magnitudes exceed net input because of
circulation. These are sinusoidal ratios, not ripple ratings.

Replay the 60.3 V, 2 µH short with 1.4 µs delay and 120 mA sink for
the original switch and both assumed 150 V variants. Prescribe current
from ngspice. Integrate the coupled passive network with 750 nF, 50 nF
and 80 µF, and 5, 5 and 25 mΩ respectively. Use separate constant
matrices from DC, 2 and 10 MHz. Check the implicit trapezoid recurrence
against the coupled equations. Among nine 0.16 mm, 0.1 ns cases the
minimum VM is 49.43 V and minimum VDRAIN is 49.42 V. Both peak at the
initial 60.3 V. Peak C73 current magnitude spans 162–168 A.

| Moving interval | Fastest rise per case, V/µs | Fastest fall per case, V/µs |
|---|---:|---:|
| 10 ns | 87.36 to 141.34 | −125.33 to −55.87 |
| 100 ns | 36.00 to 58.48 | −25.57 to −17.31 |
| 1 µs | 5.61 to 6.75 | −3.84 to −3.17 |

These are VDRAIN averages. Even the 1 µs **rising** edge exceeds the
2 V/µs VDRAIN limit in [TI SLVSDY6A, p. 10](https://www.ti.com/lit/ds/symlink/drv8353.pdf).
Keep this separate from the 80 V VM and 102 V VDRAIN absolute voltage
limits. The replay cannot qualify either input. The switch current does
not respond to the reconstructed sag, other branches and the pack are
omitted, and the constant matrices cannot resolve broadband ringing.
Verify local pin waveforms during switching, recovery and disconnect.
Check any added filtering against the response time of drain sensing
and fault protection before relying on it.
