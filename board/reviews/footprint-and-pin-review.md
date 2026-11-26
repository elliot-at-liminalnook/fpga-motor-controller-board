# Footprint and pin review: the prototype channel

Written 2026-11-25. A second, independent reading of the datasheets
against `board/channel/circuit.py`, the two pin tables in
`board/channel/pins/`, and KiCad's footprints in
`/usr/share/kicad/footprints`. Nothing in the project was changed.

## What to take away

- **Every pin number and name is right.** All 48 pins of the gate
  driver, all 16 of the converter, both isolator types, the switch and
  the MOSFET were re-read from the datasheets. No pin is on the wrong
  net, no supply is on the wrong rail, no required capacitor is
  missing, and both exposed pads go to ground.
- **Pin 1 and the numbering direction are right on every footprint.**
- **Three footprints do not match their part's drawing** well enough to
  build from: the shunt (worst), the gate driver's centre pad, and the
  MOSFET's small pads. None is a short circuit. All three are about
  how well the part solders and carries current or heat.
- **One circuit behaviour is worth a decision:** with the FPGA board
  unplugged, all three chip-select lines are held low, which selects
  all three chips at once.
- No absolute maximum rating is exceeded. The tightest one is the gate
  driver's supply pin, not the MOSFET.

Terms, once each. A **footprint** is the copper pattern on the board
that a part is soldered to. A **land** or **pad** is one piece of that
copper. A **package drawing** is the maker's dimensioned drawing of
the part. A **land pattern** is the maker's suggested footprint.
**Pitch** is the distance from the centre of one pin to the next. An
**exposed pad** (or thermal pad) is the large metal area under a chip
that carries heat out. **Absolute maximum** is the figure beyond which
the maker says the part may be damaged. **Recommended** is the range
the maker promises it works in.

Documents, cited below by these tags:

| Tag | Document |
|---|---|
| DRV | TI SLVSDY6A, DRV835x, rev. A June 2019 |
| FET | TI SLPS414B, CSD19532Q5B, rev. B May 2017 |
| ADC | TI SBAS979C, ADS7038, rev. C September 2024 |
| ISO | TI SLLSER1H, ISO776x, rev. H January 2024 |
| SW | TI SCES323R, SN74LVC1G66, rev. R September 2025 |
| WSLP | Vishay 30122, WSLP shunt resistors (a candidate, not a chosen part) |

Page numbers are PDF page numbers.

## Findings, worst first

| # | Part | What is wrong | Evidence | Suggested fix |
|---|---|---|---|---|
| 1 | Shunt, `R_2512_6332Metric` | No shunt part is chosen, and the footprint is the one for an ordinary 2512 resistor. A real 0.5 mΩ, 3 W part in this size wants very different copper. KiCad: two pads 1.225 × 3.35 mm with a 4.70 mm gap. Vishay WSLP2512 below 1 mΩ: pads 3.05 × 3.68 mm with a 1.27 mm gap, because each metal end of the part is 2.72 mm long. The KiCad pads would hold only the outer 1.2 mm of each end. The footprint also has no separate pads for the measuring wires. | WSLP page 2, table "Solder pad dimensions", row WSLP2512, 0.0005 to 0.00099 Ω: T = 2.72 ± 0.254, a = 3.05, b = 3.68, l = 1.27. Which letter is which was taken from the column order; the small drawing that defines them is an image I did not open, so treat as **unverified** until the part is chosen. KiCad numbers from the `.kicad_mod` file. | Choose the shunt part first. Then make a footprint from that maker's land pattern, with the two sense connections taken from the inner edges of the pads. Add its datasheet to the log. |
| 2 | DRV8353RS, `QFN-48-1EP_7x7mm_P0.5mm_EP5.15x5.15mm_ThermalVias` | The centre pad does not match the part. Part: 4.6 ± 0.1 by 4.975 ± 0.1 mm, and shifted 0.188 mm off centre toward pins 13 to 24. Footprint: 5.15 × 5.15 mm, centred. So the copper is 0.275 mm too wide on each of the pin 1–12 and pin 25–36 sides. The outer row of heat holes (at ±2.325 mm) sits on or outside the edge of the part's metal (±2.30 mm), and the solder-paste squares reach ±2.435 mm, past that edge. Paste outside the part's pad can form loose solder balls next to 0.5 mm pitch pins. | DRV page 94, drawing RGZ0048L (4223465/B): "4.6 ± 0.1", "4.975 ± 0.1", "(0.188)". DRV page 95, land pattern: pad (4.6) × (4.975), pin lands 0.6 × 0.24 at 6.8 mm across. KiCad file: pad 49 size 5.15 5.15 at 0 0; vias at ±2.325; paste squares 1 × 1 at ±1.935. KiCad's footprint was drawn from an Analog Devices package, per its own description. | Make a project footprint from DRV page 95: centre pad 4.6 × 4.975 offset 0.188, holes and paste inside it. Keep the pin lands. |
| 3 | ISO7761F (both) with ADS7038 ×2 and DRV8353RS | With the FPGA board unplugged or unpowered, the "F" isolators hold every output low. That is right for the six switch commands and for ENABLE. But chip select is active low, so CS_DRV, CS_ADC and CS_ADC2 are all asserted together. Both converters then drive the shared MISO line at once, and the driver can pull it low too. Two outputs fighting on one wire. | ISO page 29, table 7-2: input open, or input side unpowered, gives the default state, "Low for ISO776x with F suffix". ADC page 3, table 5-1, CS: "active low... SDO goes hi-Z when CS is high". DRV page 9: nSCS "logic low... enables serial interface". ADC page 4: current through any pin at most 10 mA. | Owner's decision. Options: put the three chip selects on an isolator without the F (default high), or add a small gate on the power side so chip selects only pass when ENABLE's isolator is alive. Pull-ups on the FPGA side cover "FPGA powered but not driving" only, not "FPGA side unpowered". |
| 4 | CSD19532Q5B, `TDSON-8-1` | Pin numbers and pitch are right, but the three source pads and the gate pad are smaller than TI asks: 0.85 × 0.5 mm against TI's 1.372 × 0.71 mm. The part's lead is up to 0.46 mm wide, leaving 0.02 mm of copper each side, and with the longest lead allowed about 0.19 mm of it hangs off the inner end of the pad. All of one MOSFET's current leaves through these three pads. The footprint was drawn for Infineon's package, not TI's. | FET page 9, section 7.2: small pads 1.372 × 0.710, pitch 1.270, gap to drain pad 1.100, drain pad 4.440 × 4.520. FET page 8, table: b 0.36 to 0.46, L 0.46 to 0.66, E1 5.90 to 6.10. KiCad file: pads 1 to 4 size 0.85 0.5 at x = −2.9; pad 5 size 4.55 4.41. The drain pad is fine: the part's metal (3.58 × 4.22 plus leads) sits inside it. | Make a project footprint from FET page 9. Same pad numbers (1 to 3 source, 4 gate, 5 drain), so the schematic does not change. |
| 5 | DRV8353RS supply pin VM | No rating is exceeded, but the limit on the battery wire is lower than the notes assume. VM is 80 V absolute and 75 V recommended. The MOSFET's 100 V is not the limit. 50.4 V leaves 24.6 V to the recommended figure. Braking pushes the battery wire up, so the brake resistor must act well below 75 V. | DRV page 10, section 7.1: VM −0.3 to 80 V; VIN 100 V; VDRAIN 102 V. DRV page 11, section 7.3: VM 9 to 75 V, VIN 6 to 95 V. | Write 75 V into `decisions.md` as the bus ceiling and check `sim/04_brake_resistor` against it. |
| 6 | DRV8353RS pin VDRAIN | The datasheet limits how fast this pin's voltage may rise: 2 V per microsecond. VDRAIN is tied straight to the battery wire. Plugging in a battery could be faster than that. Nothing in the project checks it. | DRV page 10, section 7.1: "MOSFET drain sense pin voltage slew rate (VDRAIN) 0 to 2 V/µs". | Unverified, not a known fault. Simulate or measure the plug-in edge; a soft-start on the battery input would settle it. |
| 7 | SN74LVC1G66, phase filter switches (U3, U5, U7) | When the switch opens, the 100 nF capacitor keeps its charge. When the phase voltage then falls, the switch's pin A is pushed below ground, by up to about 2.8 V (50.4 V through the 56 k / 3.3 k divider). The rating is −0.5 V. The datasheet allows this if the current stays under 50 mA; here the divider limits it to under 1 mA (2.8 V / 3.1 kΩ). So no damage, but the capacitor is not truly "out" and the reading is disturbed. | SW page 5, section 5.1: switch I/O −0.5 V to VCC + 0.5 V; I/O diode current ±50 mA; note 3 allows exceeding the negative rating within the clamp current. The 2.8 V and 3.1 kΩ are my arithmetic from `circuit.py`. | Check in `sim/03_switchable_filter` whether the open-switch case was simulated with the phase swinging. If not, add it. |
| 8 | ADS7038, converter 2 (U9), pins 15 and 16 | The FORCE and MOTOR TEMP connector pins go straight to converter inputs with only a capacitor. An input may not go above the supply by more than 0.3 V, nor carry more than 10 mA. A wire from outside the board can do both. | ADC page 4, section 6.1: AINx GND − 0.3 to AVDD + 0.3 V; any pin 10 mA. | Add a series resistor (1 kΩ or so, "no reference, design decision") at each connector pin, before the capacitor. |
| 9 | ADS7038, `QFN-16-1EP_3x3mm_P0.5mm_EP1.675x1.675mm` | Small. The pin pads are longer than TI's (0.8375 against 0.6 mm), which leaves 0.20 mm between pin pads and the centre pad where TI's pattern leaves 0.26 mm. | ADC page 84, land pattern RTE0016C (4219117/B). | Acceptable. Note the 0.20 mm in the board's design rules check. |

## Part by part: what was checked and passed

### DRV8353RS gate driver (48-pin VQFN, TI package RGZ)

Pins. DRV pages 8 to 9, figure and table "48-Pin DRV8353R Devices",
column DRV8353RS. All 48 numbers and names in `pins/DRV8353RS.csv`
agree. Nets, each against its description:

- Grounds: GND (1), AGND (27), DGND (41) all "connect to system
  ground". All on GND. Pass.
- VM (5), VDRAIN (6), VIN (43) on VBUS. The table allows VM tied to
  VDRAIN. Pass.
- VCP (7): 1 µF to VDRAIN. Fitted, VCP to VBUS. Pass.
- VGLS (2): 1 µF to GND. CPH/CPL (4, 3): 47 nF between. DVDD (40):
  1 µF to DGND. VREF (26): 0.1 µF to AGND. All fitted. Pass.
- VREF is on +3V3. Recommended 3 to 5.5 V (DRV page 11). Pass, with
  0.3 V below it.
- GHx, SHx, GLx, SPx: to the right gate, phase and shunt of each
  phase. SNx to GND, the low side of the shunt. Pass. (They share
  one ground net; routing each to its own shunt is a layout matter,
  already noted in the datasheet log.)
- nFAULT (28) and SDO (29): open drain, "requires an external
  pullup". Both have one. Pass.
- Regulator pins: BST–SW 0.01 µF, VCC 0.47 µF to GND, RCL resistor
  to GND, RT/SD resistor to VIN. All as the table says. Pass.
- The table's VIN row says "between the VIN and BGND pins". This
  package has no BGND pin. A slip in the datasheet; GND was used.
- Exposed pad (49) is on GND. The pin table has no row for it. The
  drawing (DRV page 94, note 3) only says it must be soldered. That
  it should be ground is **not stated on the pages I read**:
  unverified, though ground is the only sensible net.

Footprint. Body 7 × 7 mm (part 6.9 to 7.1). Pitch 0.5 mm both. 48
pins plus pad. Pin 1 at top left, counting anticlockwise seen from
above, in both. Pin lands 0.875 × 0.25 (TI 0.6 × 0.24). Pass, except
the centre pad: finding 2.

Ratings (DRV page 10 unless said).

| Pin | Limit | Here | Margin |
|---|---|---|---|
| VM | 80 V | 50.4 V | 29.6 V. See finding 5 |
| VDRAIN | 102 V | 50.4 V | wide |
| VIN | 100 V | 50.4 V | wide |
| Logic inputs | 5.75 V | 3.3 V | wide |
| Logic high needs | 1.5 V min (page 12) | 3.3 V | wide |
| SPx, SNx | ±1 V steady | 60 A × 0.5 mΩ = 0.03 V | wide |
| Gate drive out | 12 V and 12.5 V max; clamp 16 V max (pages 13, 15) | MOSFET gate allows ±20 V (FET page 1) | 4 V |
| SHx below ground | −5 V steady, −10 V for 200 ns | depends on layout | unverified |

### CSD19532Q5B MOSFET (TI "SON 5 × 6 mm", package Q5B)

Pins. FET page 1, "Top View": 1, 2, 3 source; 4 gate; 5 to 8 drain.
KiCad's symbol gives source 1, 2, 3, gate 4, drain 5, and the
footprint's pad 5 is the one large pad that pins 5 to 8 and the
underside metal all land on. Agrees. Nets: high side drain on VBUS,
source on the phase; low side drain on the phase, source on the
shunt. Pass. This closes the "NOT compared" line in the datasheet
log.

Footprint. Pitch 1.27 mm both. Body: part 5.0 × 6.0, footprint
outline 5.15 × 5.9. Pins 1 to 4 down the left seen from above, in
both. Drain pad covers the part's metal. Small pads: finding 4.

Ratings (FET page 1). 100 V against 50.4 V. Gate ±20 V against 12.5 V
at most. Package current limit 100 A against 60 A peak. Pulsed 400 A.
All pass on paper. How hot it gets at 30 A and 60 A is a heat
question, covered by `thermal.py`, not here.

### ADS7038 converter (16-pin WQFN, TI package RTE)

Pins. ADC page 3, figure 5-1 and table 5-1. All 16 numbers and names
in `pins/ADS7038.csv` agree. AVDD (7), DVDD (10), DECAP (8) each ask
for 1 µF to ground; each has one. Thermal pad: "connect to GND"; it
is. Unused inputs on converter 2 are grounded. Pass.

Footprint. ADC pages 83 and 84. Body 3 × 3 (2.9 to 3.1). Pitch 0.5.
Centre pad 1.68 ± 0.07 square; footprint 1.675. Pin 1 top left,
anticlockwise, in both. Pass; see finding 9 for one small gap.

Ratings (ADC page 4). Supplies 5.5 V against 3.3 V. Inputs: the phase
dividers give 2.8 V at 50.4 V and reach 3.3 V at 59.3 V; beyond that
the 56 kΩ resistor limits the current to about 1 mA at 100 V, under
the 10 mA limit. Pass. Connector inputs: finding 8.

### ISO7760F and ISO7761F isolators (16-pin wide SOIC, TI package DW)

Pins. ISO pages 3 to 5, figures 4-1 and 4-2 and table 4-1. ISO7760:
inputs on 2 to 7, outputs on 15 down to 10. ISO7761: the same except
OUTF on 7 and INF on 10. Supplies 1 and 16, grounds 8 and 9. KiCad's
symbols agree pin for pin. Side 1 is the FPGA side everywhere; the
one backward channel carries MISO on U11 and nFAULT on U12. Unused
inputs on U12 are tied to their ground. Each supply pin has the
0.1 µF the datasheet asks for (ISO page 31). Pass. This closes the
second "NOT compared" line in the log.

Footprint. ISO pages 46 and 47, DW0016B. Pitch 1.27. TI's standard
pattern: pads 2 × 0.6, rows 9.3 mm apart. KiCad: 2.05 × 0.6, rows
9.3 mm apart. Pin 1 top left, anticlockwise. Pass. The bare gap
between the two rows of pads is 7.25 mm (TI's figure: 7.3 mm). TI
also draws a wider "isolation option" with 8.1 mm; not needed at
50 V.

Ratings (ISO page 6). Supply 6 V against 3.3 V. Output current: 15 mA
absolute, 2 mA recommended at 3.3 V (ISO page 7); the 4.7 kΩ pull-up
on MISO draws 0.7 mA. Pass. Default states: finding 3.

### SN74LVC1G66 switch (SOT-23-5, TI package DBV)

Pins. SW pages 3 and 4: 1 A, 2 B, 3 GND, 4 C (high = on), 5 VCC.
`circuit.py` uses exactly these. Each has a 100 nF supply capacitor.
Pass.

Footprint. SW pages 34 and 35, DBV0005A. Pitch 0.95 both. TI pads
1.1 × 0.6 with rows 2.6 mm apart; KiCad 1.325 × 0.6 with rows
2.275 mm apart. The outer ends differ by 0.05 mm; KiCad's pads
reach further inward. Pins 1, 2, 3 down the left, 4 bottom right,
5 top right, in both. Pass.

Ratings (SW page 5). Supply 6 V against 3.3 V. Current-filter
switches see 0 to 3.3 V. Pass. Phase-filter switches: finding 7.

### Shunt resistor

Nets: one end on the low-side source and the driver's SPx pin, the
other on GND. Pass. Footprint and part: finding 1. Power at 60 A is
60² × 0.0005 = 1.8 W, and 0.45 W at 30 A, against the "3 W" written
in `circuit.py`. That 3 W has no datasheet behind it until a part is
chosen.

### The board file

`kicad/channel.kicad_pcb` was read once (20:39 on 2026-11-25) with
KiCad's Python module. All 6 MOSFETs, 3 shunts and 12 chips use the
footprints named in `circuit.py`, and every pad carries the net
`circuit.py` gives it. The file was being rewritten by other work
during this review, so this is true of that moment only.

## What this review did not cover

- **Passive parts, connectors, the inductor, the diode, the bulk
  capacitors.** No datasheet read, no footprint compared.
- **The shunt's real part.** None is chosen. Finding 1 compares
  against one candidate, and the meaning of the letters a, b, l in
  Vishay's table was inferred, not read from its drawing.
- **Solder paste and solder mask layers**, beyond the gate driver's
  paste squares. Stencil drawings were not compared.
- **Silkscreen and pin-1 marks** on the board.
- **Whether the exposed pad of the DRV8353RS must be ground.** Not
  found in the pin table; not searched for in the layout section.
- **Voltage spikes.** Phase-node undershoot against the SHx rating,
  ringing on the gate, and the battery plug-in edge (finding 6) all
  depend on layout and were not simulated or measured.
- **Heat.** Whether any part stays under its temperature limit.
- **Timing.** SPI clock edges and speeds through the isolators, and
  the two chips' different SPI conventions.
- **Component values.** Whether 237 kΩ, 3.24 kΩ and so on are right
  was not re-derived; only that each part sits on the right pins.
- **The regulator's own datasheet** (LM5008A), which the driver's
  datasheet points to.
- **Datasheet identity.** The files were read as found in the scratch
  folder. Their revisions match the log; their checksums were not
  re-computed, except that the switch datasheet's begins
  `fd95264bb45c277a`.
- KiCad footprint numbers are from KiCad 9's library as installed
  here. A different library version may differ.
