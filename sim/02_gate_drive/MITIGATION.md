# Bridge stress alternatives · no parts fitted

Run `python3 mitigation.py output loops.csv whole-plane.csv full-set.csv`
from this directory, giving the paths to the [geometry study](../../board/dual/fields/README.md).
The archive records the source SHA-256, loop, resistance, inductance, edge conditions
and component values. Use `alternatives.csv` to compare candidates. Keep the mandatory
[as-drawn stress check](extracted.py) separate. A successful study run means the
calculations finished. It cannot clear an overvoltage or authorize a modification.

## Reading the comparison

Candidate 0 uses the existing deck. Test three approaches on both transistors.

1. Add gate capacitance with series damping, to drain (`gd`) or source (`gs`).
   Expect slower transitions. A larger capacitance can also excite gate oscillation.
2. Add a series RC across drain and source (`ds`). The screen includes 12 nH
   of connection inductance. Include resistor and capacitor dissipation separately.
3. Feed drain overvoltage back to the gate through a bidirectional suppressor
   (`clamp`). Use the [Vishay SMBJ64A family data](https://www.vishay.com/docs/88392/smbj.pdf#page=2)
   as scale only. Two opposed junctions approximate the 1 mA breakdown interval.
   Also shift the high knee up by 10.5% for a 100 °C rise, using the tabulated maximum
   coefficient. Approximate slope from the 5.8 A clamp point at room temperature.
   Assume 50, 200 or 500 pF and 10 nH. No data establishes this dynamic model.
   This approach can defeat commanded turn-off, feed current into the driver or
   turn both devices on. A shorted suppressor could connect bus voltage to the
   gate. It needs a separate failure analysis and device-specific validation.

Select the largest inductance among the finest meshes for each geometry. Model
a 150 A interrupted current at 60.3 V and 120 mA gate sink, then halve the time
step. Exclude unresolved peaks (difference above 0.2 V). Compare ordinary 60 A
edges at 50.4 V and 80 mA sink. Source current is 550 mA. Drive variation is
assumed. Use the high-voltage small-signal capacitance on turn-off and average
charge capacitance with ideal supply on turn-on. These separate test circuits
are useful for relative ranking. Do not use their summed channel energies as
the thermal model without reconciling capacitance, recovery and drive timing.

The active interval ends at the last estimated hot threshold crossing on
turn-off, or starts at the first crossing on turn-on. Check against actual
dead time and discharge delay. The gate kick is the maximum modeled gate
voltage of the opposite device. Missing effects include distributed trace
impedance, common source and package inductance, driver handover to strong
pull-down, gate charge variation with voltage, body diode recovery, avalanche,
temperature feedback, actual component placement and repetitive pulse limits.
A value just below breakdown is inadequate evidence of operating margin.

## Revision R • 25 network cases

The worst single-capacitor loop used here is M2B, 28.820 nH and 1.911 mΩ.
Candidate numbers match the CSV and retained input decks. Pair energy
combines the two separate ordinary-edge tests. It excludes heat in the
added parts. The active time is measured from the discharge command.

| Candidate | Change | Short peak | Pair energy | Last active |
|---|---|---:|---:|---:|
| 0 | as drawn | 111.12 V | 355 µJ | 919 ns |
| 4 | 220 pF to drain, 10 Ω | 95.13 V | 722 µJ | 1088 ns |
| 6 | 470 pF to drain, 10 Ω | 88.69 V | 1085 µJ | 1273 ns |
| 9 | 4.7 nF to source, 1 Ω | 99.71 V | 436 µJ | 1445 ns |
| 15 | 33 nF across switch, 2.2 Ω | 105.81 V | 273 µJ | 918 ns |
| 18 | feedback clamp, 50 pF, high hot knee | 92.81 V | 447 µJ | 961 ns |
| 21 | same clamp assumption at 200 pF | 132.53 V | 10760 µJ | 4544 ns |

No network selected. Cases 3, 19 and 23 also failed the 0.2 V numerical
agreement test. At 200 pF, the clamp model can still have the gate above
the threshold screen at the end of the time window. Its apparent last
active time is censored. The 50 pF results depend on an unverified, very
different device response. The ordinary edge energies rule out treating
the lower-voltage gate-capacitance results as a free improvement. Repeat
the coupled short, energy, gate-drive and heat studies before changing
anything on the schematic.

## Unfitted 150 V bridge comparison

Run `python3 alternative_fet.py output full-set.csv` using the archived
R geometry. Leave the braking devices unchanged. The comparison reuses the
2 µH cable, 1 µs current filter, 0.8 and 1.4 µs assumed delays, three gate
sink settings, 60.3 V bus, M2B resistance and inductance, and both time
steps of [the coupled short](../../board/dual/TRIP.md). Each candidate
must settle off and meet the numerical consistency tests. The two new
columns track the absolute drain peak and minimum phase voltage relative
to the ideal return. The actual voltage on the driver's pins depends
on how the total loop inductance divides up. That distribution is missing.

The [Infineon IPB029N15NM6 data sheet](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb029n15nm6-datasheet-en.pdf)
gives a 150 V alternative. Use 75 V small-signal capacitances, a
square-law fit to the 50 A plateau, and the independent 100 A body diode
voltage. Repeat with table maximum capacitances and gate resistance.
Also reduce all three typical capacitances by 25% as an assumed sensitivity.
These are independent scenarios. There is no joint probability or
guaranteed minimum. Exclude reverse recovery, nonlinear capacitance,
temperature dependence, source inductance and avalanche from the model.
It does not predict total switching loss or safe operating area.

**Mechanical check.** Page 1 assigns gate 1, drain 2 and tab, source 3,
consistent with [the board pads](../../board/channel/footprints.py).
The U01 outline uses 5.08 mm lead spacing against 5.10 mm on copper.
Maximum package span 15.90 mm leaves only 0.25 mm total inside the
16.15 mm land span before alignment tolerance. Body maxima are
9.45 × 10.20 mm. Review the actual lead position, tab wetting, toe and
heel allowance, placement origin and stencil before considering a change.

**Purchasing check.** On December 12 the indexed
[Mouser US listing](https://www.mouser.com/en/ProductDetail/Infineon-Technologies/IPB029N15NM6ATMA1?qs=VVKQmw408U%2FVc3bMuNG6SA%3D%3D)
showed 2,097 IPB029N15NM6ATMA1 units, with $3.64 each at ten.
Twelve would cost $43.68 before shipping and handling, compared with
$49.00 allocated to Q1–Q12 at the existing $4.0834 unit estimate.
This comparison mixes distributors and dates. Reprice the four remaining
devices, inspect lead time and request fresh quotes before relying on it.

**Operating cost.** Maximum specified on-resistance at 10 V gate and
25 °C rises from 2.7 to 2.9 mΩ. The extra 0.2 mΩ dissipates 0.72 W
per continuously conducting device at 60 A under those conditions.
Check the 8 V and hot limits, switching and recovery energy, timing,
driver voltage and current, layout and heatsink again before selection.
The review BOM and manufacturing files still use the original part.

### Coupled 60.3 V result • prototype candidate only

Six combinations per row, independent maxima. The low-capacitance
sensitivity reduces all three capacitances by 25%. The two time steps
differed by less than 0.001 V and 0.003 A on these cases.

| Device model | Peak VDS | Peak loop current | Maximum turn-off channel energy |
|---|---:|---:|---:|
| Existing 100 V | **114.36 V** | 174.94 A | 1.638 mJ |
| 150 V typical | 108.27 V | 168.55 A | 1.652 mJ |
| 150 V table maxima for C and RG | 98.17 V | 171.22 A | 2.117 mJ |
| 150 V low capacitance | 119.36 V | 166.24 A | 1.316 mJ |

Of the options tested, prioritize qualifying the 150 V bridge over a
drain-to-gate clamp. It survived the numerical voltage comparison across
the tested sensitivities without a new gate feedback path. The 118.49 V
absolute drain excursion in the low-capacitance model would exceed
driver ratings if applied directly. The lumped model places the whole
series impedance upstream of that point. It cannot tell how much appears
at the driver, and the result does not qualify any part for use.

## Accepted pulse length and turn-on ringing

Use `python3 sim/02_gate_drive/narrow.py FOLDER` with the revision's
`full-set.csv` in FOLDER. The test requires the same PCB hash and loop
screen as [extracted.py](extracted.py). For this sensitivity, retain the
loop **through both edges**. Start with load current in the freewheel
diode and command the upper gate for a chosen number of 36 MHz periods.
Retain both gate discharge resistors. Compare a charge-equivalent fixed
capacitance with the fixed capacitance at high drain voltage. The latter
is called `small`. Repeat with time steps of 0.2 and 0.1 ns.

The [driver description](https://www.ti.com/lit/ds/symlink/drv8353.pdf)
describes a timed gate drive that can end on a subsequent command.
The 4 µs drive setting therefore cannot guarantee a minimum pulse.
Assume the driver accepts the command and compare phase voltage, gate
charge response and high- and low-side stress. Fixed propagation would
shift both edges equally. Pulse filtering, asymmetric propagation and
detailed driver state transitions are outside this calculation.

The low device sees phase voltage relative to ground. The upper device
sees the local drain voltage minus phase voltage. Count all crossings
of half the 60.3 V bus. The integral of time above half bus can include
several disconnected intervals. Channel energy uses only positive
instantaneous channel power for the upper switch. Waveform CSVs are
decimated by five for viewing. Compute extrema before decimating.

There is very little damping in this model. A long-lived oscillation
or excursion past breakdown means the switching hypothesis needs review.
Use the curves to identify sensitivity to the gate command. Do not use
the indicated peak beyond device rating to select a replacement. Check
nonlinear capacitances, diode recovery, impedance and damping over the
actual frequency range, package parasitics and both switch waveforms.

### Rev A pulse results — HOLD

R, board SHA-256 starting `9b7f66844be3`. The longest single extracted
path in this set was M2B at 28.820 nH and 1.911 mΩ. All 72 cases completed
at both 0.2 and 0.1 ns. The table gives fine-step values at 60 A with
0.55 A source and 0.10 A sink. Pairs show charge / small capacitance.

| Command clocks | Time above 30.15 V (ns) | Low switch peak (V) | High switch peak (V) |
|---:|---:|---:|---:|
| 1 | 0 / 0 | −0.90 / −0.90 | 61.41 / 61.23 |
| 4 | 91.5 / 199.4 | 100.37 / 119.94 | 77.40 / 88.86 |
| 12 | 645.4 / 544.7 | 118.74 / 119.94 | 77.16 / 88.75 |
| 24 | 910.7 / 806.3 | 118.74 / 119.94 | 77.12 / 88.74 |
| 48 | 1544.7 / 1431.3 | 118.74 / 119.94 | 77.15 / 88.73 |

On one clock the phase stays near the modeled diode drop. Skipping a
late start addresses that control error. Voltage stress remains a
separate blocker. **39 of 72** low switch peaks exceed 100 V, including
**22 of 36** at 24 and 48 clocks. At 24 clocks and 60 A, reducing source
current to 150 mA gives 74.60 / 106.65 V. At 100 mA it gives 69.44 /
80.40 V, but the charge model then delivers just 337.5 ns above half
bus for a 666.7 ns command while dissipating 1.34 mJ in the upper channel.
Changing gate strength requires new control, thermal and blanking checks.

Maximum changes on refinement were 0.264 V low switch, 0.746 V high
switch and 3.0 ns above half bus. Crossing counts agreed in 71 cases.
The four-clock, 5 A, 440/80 mA charge case remains unresolved. See
`geometry/R/narrow/width.csv` (phase_peak_V is the low device and
peak_VDS_V is the high device), `width.png` and the individual decks.

### Voltage-dependent capacitance comparison

Run `python3 charge_curve.py`, then `python3 narrow.py GEOMETRY --curve`
after the constant-capacitance runs. Use the [Infineon IPB027N10N5
datasheet](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb027n10n5-ds-en.pdf)
revision 2.4, diagram 11 and tables 5–6. Interpolate approximate readings
of Crss and Coss linearly with voltage. For each switch apply the integral
of Crss to the drain-gate voltage and the integral of Coss minus Crss to
the drain-source voltage. Keep each differential capacitance fixed beyond
the plot endpoints. Use ngspice's [charge expression](https://ngspice.sourceforge.io/docs/ngspice-41-manual.pdf#page=84).
Hold Cgs at 7.867 nF. The curves were measured at zero gate bias. Their
extension to a conducting channel is an assumption.

At 50 V this gives 143.41 nC output charge against 142 nC typical. A
50 to 0 V drain swing at the 4.6 V plateau gives 24.15 nC against 23 nC
typical. Integrated current in both directions on −10 to 120 V ramps at
1 V/ns agrees with direct integration of the piecewise linear curves
within 0.004%. This checks the implementation. Channel dynamics, diode
recovery, package parasitics, avalanche and driver handover remain open.

### Why the low switch peaks can be high

An independent energy check helps interpret the nearly undamped decks.
Run `python3 energy_check.py GEOMETRY`. Connect an initially uncharged
capacitor through a lossless inductor to a voltage step U with zero
initial current. At voltage V, the supply has provided U Q(V). The
capacitor stores the integral of v C(v) from zero to V. The remainder
is magnetic energy. At the first positive voltage maximum the current
returns to zero, so these energies are equal. The peak charging current
occurs at V = U. The code recovers 2 U and U √(C/L) for fixed C.

| Step | Fixed C peak | Diagram 11 peak | Inductor energy remaining at 100 V, diagram model |
|---|---:|---:|---:|
| 50.4 V | 100.8 V | 149.4 V | 3.30 µJ |
| 60.3 V | 120.6 V | 175.0 V | 5.21 µJ |

In the second row changing the last differential capacitance and its
constant extension from 0.90 nF to 0.70 or 1.10 nF moves the ideal peak
to 190.1 or 164.2 V. The 24-clock 60 A ngspice case at the nominal
550/100 mA settings gave 171.0 V in the nonlinear model and 118.7 or
119.9 V with constant capacitors. This explains the scale and the
sensitivity. The ideal calculation omits both transistors, reverse
recovery, any existing motor current, finite rise time, breakdown and
all loss. Its residual energy is neither avalanche energy nor a safe
operating limit. In this limit reducing L changes charging current
and timing but cannot lower the peak on its own. Characterize the
actual turn-on edge and losses as well as loop area and the return.

### Nonlinear paired time steps on R

Run `narrow.py GEOMETRY --curve`, then repeat with `--gear` and
`--iterate` even when some events fail. Keep the partial tables and
failure logs. Run `resolve_edges.py GEOMETRY`. Match only the 36 distinct
input combinations from the fixed charge table. The companion small
capacitance table has the same input keys. Require identical counts of
half-bus crossings, peak differences at most 0.2 V on **both** switches
and at most 3 ns change in total time above half bus.

**34 of 36 paired.** The default trapezoid run supplied 28. Two further
cases used the increased iteration budget. Four more at 5 A and
550/100 mA agreed at 0.15 and 0.075 ns. For all accepted pairs the
largest changes were 0.098 V on the low switch, 0.118 V on the high
switch and 1.5 ns in time. Where multiple pairs succeeded, the largest
spread between accepted fine runs was 0.072 V and 0.8 ns. The 24 and
48 clock cases at 60 A and 300/100 mA failed to settle numerically even
at the additional 0.125/0.0625 and 0.08/0.04 ns steps. The script exits
with a failure to preserve those two omissions.

At 24 clocks, 60 A and 60.3 V the nonlinear screen gives the following
peaks. Gate currents describe the modeled charge and discharge sources.
The energy column integrates positive high-side channel dissipation only.

| Source / sink | Low switch | High switch | Channel |
|---|---:|---:|---:|
| 100 / 100 mA | 100.07 V | 89.67 V | 622 µJ |
| 150 / 100 mA | 120.00 V | 89.76 V | 524 µJ |
| 440 / 80 mA | 164.94 V | 84.11 V | 491 µJ |
| 550 / 100 mA | 171.02 V | 90.19 V | 406 µJ |
| 660 / 120 mA | 174.21 V | 93.95 V | 331 µJ |

Even the slowest case leaves no modeled voltage margin. Lower drive
also increases estimated channel heating here. The open-loop unclamped
peaks above rating show why qualification is blocked. Avalanche, lead
impedance and commutation dynamics determine the real voltage and energy.
Keep these pulse results separate from the coupled short circuit.

### Common source sensitivity on R · incomplete

Run common_source.py with the R directory and a fresh output folder.
Hold the extracted 28.82 nH total constant and allocate 0, 0.5, 1, 2 or
4 nH to each source lead. The gate return remains outside that lead.
See [TI SLPA009A](https://www.ti.com/lit/an/slpa009a/slpa009a.pdf)
for the feedback mechanism. These are assumed partitions. The
board extraction does not resolve the internal package.

With no source allocation the abrupt baseline reproduced 171.03 V on
the low side at 60.3 V and gave 148.62 V at 50.4 V. Using an approximately
1.1 ns driver command transition at 50.4 V gave 148.62 V with zero lead
inductance and 148.04 V at 0.5 nH per source. At 0.5 nH the external
phase peaked at 146.32 V and the high-side gate reached 11.88 V relative
to its internal source. Eight of twelve requested pairs did not converge,
including every finite-rise case at 60.3 V. Keep all failed decks and
attempts. The four results do not establish a trend or a worst case.

## Local rail damping on R

**Release hold applies to ordinary operation.** The modeled off-side
device exceeds its rating when turning the other device on at 30 A.
A fault-only clamp study misses that failure. Keep the installed 100 V
part and the proposed changes separate. No rail network was added to
the manufacturing outputs.

At revision 93bbe87 run rail_damping.py with the R geometry directory
and an output CSV. Repeat with `--network 470,.22,4` and separately
with `--corners` for each of `100,.47,5`, `220,.33,10` and `470,.22,4`.
Units are effective nF, Ω and total connection nH. Put the initially
charged series branch across the bridge DC rails downstream of the
28.82 nH M2B loop. Use a 24-clock high-side command at 550/100 mA
source/sink and positive outgoing phase current. The short starts with
zero current and the upper switch already on, 2 µH cable, 1 µs filter,
1.4 µs additional delay and 120 mA turn-off. Other cases hold the
low-side gate off. Values below are the larger of the two peak VDS
readings on the modeled IPB027N10N5.

| Local branch | Normal 50.4 V 30 A | Peak 50.4 V 60 A | Elevated 60.3 V 60 A | Short 60.3 V |
|---|---:|---:|---:|---:|
| As drawn | 141.35 | 148.63 | 171.03 | 118.26 |
| 47 nF 0.68 Ω 2 nH | 65.38 | 75.40 | 85.38 | 117.41 |
| 100 nF 0.47 Ω 5 nH | 61.64 | 70.21 | 80.15 | 109.11 |
| 220 nF 0.33 Ω 10 nH | 72.43 | 71.90 | 88.23 | 96.53 |
| 470 nF 0.22 Ω 4 nH | 56.96 | 62.17 | 72.07 | 91.30 |

The short here uses nonlinear capacitances. The earlier 104.89 V
coupled result used fixed values. Neither predicts the actual peak
after avalanche. The 220 nF trial gave 97.72 V on the off-side
device and 103.69 V at the local rail at 660/120 mA and 60.3 V.
That rail is distinct from the driver's VDRAIN pin.

**First experiment for a revised layout.** Try the 470 nF network
first, subject to mounting inductance and capacitance under DC bias.
At 50.4 V the resistor absorbs 21.39 µJ at 30 A and 80.47 µJ at
60 A. One such pulse each 50 µs represents 0.43 and 1.61 W per
branch respectively. The simulated short drives 85 A through it and
deposits 287 µJ in the resistor. Check pulse rating, terminal layout,
local heat, simultaneous switching and repeated braking. The 5 A
sensitivity failed numerically. The 30 A phase stayed above half bus
for 1.435 µs on a 0.667 µs command. Verify delivered volt-seconds,
dead time and opposing drive. A smaller peak alone is insufficient.

**Alternative transistor.** The IPB029N15NM6 proxy without a branch
gave 116.08, 127.64, 142.71 and 105.02 V respectively. With the
100 nF branch these became 60.66, 67.13, 77.09 and 98.45 V.
For each capacitance fit a constant above a 30 V knee and a linearly
increasing value below it. The integrated excess charge is half the
slope magnitude times knee voltage squared. Check against the
[datasheet inputs](../../board/datasheet-log.md) and vary the knee
to 15 and 45 V or reduce charge and capacitance by 25%. This is a
sensitivity model. Gate charge does not directly measure the reverse
transfer curve.

Require paired step sizes differing by two, peak agreement within
0.2 V, energy agreement within 2 µJ, and integrated loop voltage and
branch current within 0.5% of flux and charge excursions. Of 100
requested rows including repeats, 21 were unresolved and seven
exceeded the voltage screen. Keep all attempted rows. The screen
also checks final gate discharge. It cannot establish safe operation
across temperature, diode recovery, avalanche, opposite current,
component spread or driver limits. Re-extract the changed layout,
check both switches and repeat the [driver-pin study](../../board/dual/fields/README.md#driver-pin-replay-on-r--hold).

### 5 A follow-up on the 470 nF candidate

One of the 21 unresolved rows above closed on a finer paired retry.
Run the archived damping/retry5.py from the source root with the path
to studies/geometry/R. At 0.08 and 0.04 ns maximum trapezoidal steps,
the peak across the upper device was 53.294 V and the lower 53.003
and 53.002 V. Positive channel energy was 20.182 µJ and branch loss
0.981 µJ. Relative flux and charge discrepancies were below 1e-8.
Gear at 0.02 ns gave 53.294 and 53.002 V. Four of eight attempts
aborted, including both 0.01 ns runs. Numerical sensitivity remains.
All 20 still unresolved rows concern the alternative transistor.

### Mounting sensitivity · 32 additional rows

Run mount.py from the review evidence with the same R geometry argument
as retry5.py. Keep the 0.22 Ω resistor and fitted transistor model.
Treat 235 and 470 nF as hypothetical effective values. Half capacitance
is a sensitivity test, not a claim about a component. The elevated case
uses 660/120 mA drive. Every row found a paired solution. Entries are
the larger peak VDS in V for either transistor.

| Effective nF | Connection nH | Normal | Peak | Elevated | Short |
|---:|---:|---:|---:|---:|---:|
| 235 | 2 | 58.70 | 66.01 | 76.12 | **101.86** |
| 235 | 4 | 58.12 | 64.99 | 74.90 | 99.56 |
| 235 | 8 | 68.65 | 69.77 | 95.73 | 95.64 |
| 235 | 12 | 84.66 | 88.40 | **114.22** | 92.72 |
| 470 | 2 | 57.21 | 62.81 | 73.05 | 93.09 |
| 470 | 4 | 56.96 | 62.17 | 72.44 | 91.30 |
| 470 | 8 | 70.33 | 73.33 | 98.62 | 88.69 |
| 470 | 12 | 86.14 | 91.51 | **116.72** | 87.44 |

Three rows exceeded rating. Lower inductance helped elevated turn-on
but increased the fault peak in this model. The 470 nF, 2 nH short
also reached 87.40 A in the added branch. Do not freeze a component
value from one nominal result. Resolve the achievable biased capacitance,
package and mounting loop, pulse rating and the separate driver pin
limits on the proposed layout before selecting the switch voltage class.
