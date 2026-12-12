# Choosing the phase copper

**Engineering trials only.** These boards preceded the final routing
run. Each row refers to the first twelve hexadecimal digits of the board
SHA-256. The review archive's studies/geometry directory contains the
corresponding extracted metal, revision, checks and mesh tables. The same
[solver](README.md) was run on each, with signal tracks held fixed.
Operating current and temperature limits require separate qualification.

## Where heat was being generated

Drive 60 A between the channel 1 phase B high-side source pad and the
shunt, at 100 °C copper. Use the 0.05 mm mesh. Loss includes all layers
and via walls on this net. The smaller number in the last column is the
loss during the separate test from the low-side drain to the same shunt.

| Trial | Board | Geometry change | High side | Low side |
|---|---|---|---:|---:|
| J | 29b138622a2d | Original copper after fixing the battery tongue | 5.24 W | 3.51 W |
| L | fbb163a2196a | Reshape return vias along the low-side source | 5.01 W | 3.27 W |
| K | 8209d7892f3c | L with parallel copper on inner layer 2 | 3.98 W | 2.29 W |
| M | 9b2fb968f06e | K with nine high-side source vias, rejected for 51 clearance violations | 3.57 W | 2.29 W |
| N | d24d4904ece6 | K with six vias clear of the signal crossing | 3.62 W | 2.29 W |

On J, the back-layer cuts gave 0.558 mΩ from Y 21.3 to 32 mm.
The solver gave 0.683 mΩ within that interval at 60 A, 22% above
the cut model. The complete path was 1.457 mΩ. On K only 39.1 A on
average went through the back layer in that region. Comparing back-only
cut resistance with the total path after adding a parallel layer would
give a misleading result. The separate wire side of the shunt still
needs to be included for thermal calculations.

## Current sharing and cost of the change

Two simultaneous 60 A regeneration paths are an intentionally severe
snapshot. On J the front-to-ground-plane segment nearest the low-side
pad took 11.28 A, compared with 3.00 A for equal division among 20.
On K the maximum fell to 5.76 A, using 22 vias per phase. The model
assigns the entire source pad one potential. At the 0.225 and 0.175 mm
meshes the maxima on K were 5.15 and 5.76 A. That local estimate still
moves appreciably with grid spacing even though the corresponding return
resistances changed only 0.32%. Verify current sharing and pad temperature
physically. The positive rail's total loss in this stress case rose from
16.91 W on J to 17.25 W on N. The new inner copper displaces some
battery copper and puts switching voltage under the gate crossing.

N was chosen for a fresh routing trial. The trade is 48 extra drilled
vias on the board, a smaller supply plane and possible added coupling
in exchange for lower source and phase losses. No additional layer,
assembly operation or change to the outline. Recheck both motors, the
supply rails and the switch loops on the regenerated review board.

## Review candidate Q

Board SHA-256
`662f657a4b96733414911bc6a244972c306c00d700b421fb505047d79b10780a`.
The cleaned board replaces P and has the same power geometry except
for three ground stubs. There were 30 load cases at three pitches each.
Maximum relative residual was 1.0 × 10⁻⁹. Every complete-path resistance
changed by less than 0.92% between the two finest pitches. All figures
use 100 °C copper and 25 µm walls. The voltage column is loss divided
by the total current entering each network.

| Test | Current | Drop | Loss | Highest terminal pin |
|---|---:|---:|---:|---:|
| J15 to Q1 and Q7 | 40 A | 17.55 mV | 0.70 W | 11.08 A |
| Q4 and Q10 to J16 | 40 A | 17.62 mV | 0.70 W | 10.30 A |
| Both bridges to brake positives | 120 A | 143.74 mV | 17.25 W | 15.14 A |
| Brake switches to bridge returns | 120 A | 98.39 mV | 11.81 W | — |
| Each switched brake post to switch | 60 A | 8.40 mV | 0.50 W | 16.89 A |

With equal sharing, J15's nine pins would each carry 4.44 A. The
11.08 A maximum is 2.49 times that. Verify complete wetting, post
temperature and clamping under load. The 120 A braking snapshot costs
about 30.1 W in the four copper paths combined (supply, return and two
switched nets, plus rounding). It excludes switch and resistor heat.
It does not imply a permitted duty cycle.

For channel 1 phase B at 60 A, the high-side path to the shunt gives
1.009 mΩ, 60.53 mV and 3.63 W. The low side gives 0.639 mΩ and
2.30 W. The shunt to wire adds 0.594 mΩ and 2.14 W either way.
The worst of these three phases is C with 1.628 mΩ above the shunt
and out to the wire combined. Include the shunt itself separately.
Check the 508 A/mm² front-layer face at (57.58, 43.85) mm on phase B.
This single-cell value depends on grid and ideal pad geometry.

The back layer carries only 38.96 A on average in the upper B interval.
Its contribution to loss normalized to 60 A is 0.279 mΩ compared with
the full-current cut estimate of 0.577 mΩ. On the wire side all 60 A
cross the interval. Here spreading raises the estimate from 0.177 to
0.211 mΩ (+19%). The cut model alone misses pad and barrel losses.

### Refined brake return

| Device | Highest via location in mm | 0.175 mm plane | 0.025 mm crop | Spread including offset and wider crop |
|---|---|---:|---:|---:|
| Q4 | 53.65, 21.45 | 6.23 A | 6.94 A | 1.04% |
| Q10 | 159.65, 21.45 | 5.57 A | 5.72 A | 0.15% |

Q4's busiest 0.30 mm hole reaches about 321 A/mm² in the wall.
Use at least the 6.94 A figure when estimating heat. This is conditional
on the [coarse boundary and contact assumptions](README.md).
Both hot regions and concentrated terminal currents remain on hold for
thermal and physical qualification. See the review archive's phase,
battery and regeneration maps and geometry/Q CSVs.

## Review candidate R

PCB SHA-256
`9b7f66844be376359849adf430da5ff60fb5f60491509761838cba37cc753f00`.
R changes R168 and R175 to 39 Ω in their existing footprints.
The extracted conductor geometry is identical to Q after removing the
revision digest. The DC figures above apply to both. Use the R switching
studies for the changed brake network.

The 0.20 mm whole-board extraction with one local capacitor per leg puts
the largest bridge loop on M2B at 28.82 nH, versus 28.46 nH at 0.25 mm.
The corresponding equal three-capacitor cases are 26.80 and 26.52 nH.
These are current distribution assumptions. The worst single-capacitor
case produces 88.76 V at 60 A, 60.3 V bus and 100 mA gate sink, versus
72.40 V for the old baseline. Its predicted ringing is 26.96 MHz.
The fixed 150 A fault exceeds rating at 104.11 V and so does the
[time-dependent fault](../TRIP.md). Both use the same switch model.
The frequency-dependent ground study changes that prediction appreciably.
For example, on M1B at 150 A, using the 20 kHz impedance for the entire
edge gives 103.71 V and using the 10 MHz impedance gives 96.68 V. Neither
single frequency establishes the actual transient peak.

The brake test at 64.4 V and 79 A reaches 96.54 V on branch A and
96.33 V on B at low gate resistance. Voltage, delay, switching losses,
pulse rating and parasitic assumptions remain qualification items.
