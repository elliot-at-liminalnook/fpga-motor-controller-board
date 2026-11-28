# Datasheet log: the prototype channel

Every chip connection in [channel/circuit.py](channel/circuit.py), with
the page it was read from. Datasheets were fetched from ti.com on
2026-11-25 to a scratch folder for reading. They are not stored in the
project.

## Documents

| Tag | Part | Document | Revision | SHA-256 (first 16) |
|---|---|---|---|---|
| DRV | DRV8353RS gate driver | SLVSDY6A | A, June 2019 | 8bb3a1d29ec9ea07 |
| FET | CSD19532Q5B MOSFET (on the board until 2026-11-27) | SLPS414B | B, May 2017 | 353ce937cff0b719 |
| KTT | CSD19536KTT MOSFET, D2PAK (on the board since 2026-11-27, decisions.md 29) | SLPS540C | C, May 2025 (printed: "SLPS540C – MARCH 2015 – REVISED MAY 2025") | 19e1a9660fac8577 |
| ADC | ADS7038 converter | SBAS979C | C, September 2024 | 0197fc134bb87990 |
| ISO | ISO776x isolators | SLLSER1H | H, January 2024 | fc874e117ffefc48 |
| SW | SN74LVC1G66 switch | SCES323R | R, September 2025 | see [the reference board's log](../sim/baseline_vesc6/datasheet-log.md) |
| SHUNT | Bourns CSS2H-2512R-L500F current shunt | "CSS2H-2512 Series Current Sense Resistor" | REV. 01/26 | 7e32b223f4b0f086 |
| AMP | INA240 current amplifier (INA240A1, gain 20) | SBOS662C | C, December 2021 | 0ed9568bacb908c3 |
| LM | LM5008A regulator (the regulator inside the DRV8353R) | SNVS583H | H, October 2018 (printed: "SNVS583H – MARCH 2009 – REVISED OCTOBER 2018") | e346e257622b0a91 |

## What was read

| Fact | Where |
|---|---|
| DRV8353RS pin numbers, all 48 | DRV pages 8 to 9. Copied into [channel/pins/DRV8353RS.csv](channel/pins/DRV8353RS.csv) |
| Gate driver works from 9 to 100 V; has optional regulator and three low-side amplifiers; gain 5, 10, 20 or 40 | DRV page 1 |
| ENABLE low: sleep mode, all gate drivers off, all MOSFETs off | DRV page 53 |
| Overcurrent seen as voltage across a MOSFET: all MOSFETs off, nFAULT low. Threshold 0.06 to 2 V on the SPI version | Threshold: DRV page 38. The action ("all the external MOSFETs are disabled and the nFAULT pin is driven low"): DRV page 51, section 8.3.6.3, and only in the latched and retry fault modes; the other two modes report only, or do nothing (page corrected 2026-11-25) |
| nFAULT and SDO are open-drain and need pull-ups | DRV pages 8 to 9, and table 21 on page 67 |
| Capacitors the driver needs: 0.1 µF and 10 µF on VM, 1 µF VCP to VDRAIN, 1 µF on VGLS, 47 nF CPH to CPL, 1 µF on DVDD | DRV pages 8 to 9 and table 21 on page 67 |
| VGLS is an 11 V regulator output: the low-side gate voltage | DRV page 9 (corrected 2026-11-25; was "page 8") |
| Regulator parts: 0.01 µF BST to SW, 0.47 µF on VCC, a Schottky diode SW to ground, inductor, output capacitor, ripple resistor, two feedback resistors | DRV table 22, page 68 (corrected 2026-11-25; was "page 67") |
| Where the driver's capacitors go: the 0.1 µF on VM "as near to the VM pin as possible"; the DVDD capacitor "as near to the pin as possible" with a short path on to the GND/DGND pin; a capacitor between CPL and CPH, between VCP and VDRAIN, and between VGLS and ground (no closeness stated for these three); the regulator's input capacitor "near the VIN pin" | DRV page 78, section 11.1 and 11.1.1. No distance in mm is given for any of them. Measured by [channel/drivercaps.py](channel/drivercaps.py) |
| The regulator's VCC capacitor "must be placed as near as possible to the VCC and RTN pins" (the datasheet calls this capacitor C3 there; CVCC in table 22) | DRV page 48 |
| Which two pins each named capacitor sits across (CVM1, CVM2, CVCP, CVGLS, CSW, CDVDD, CVREF; CIN, CBST, CVCC, COUT) | DRV table 21 on page 67 and table 22 on page 68 (corrected 2026-11-25). Table 21 gives CVCP's second pin as VM; the pin table (pages 8 to 9) and page 78 say VDRAIN |
| Regulator output = 2.5 V × (upper + lower) / lower | DRV page 47, equation 7. The table on page 67 names the two resistors the other way round from the equation. The roles used here follow the figure. |
| On-time = 1.385×10⁻¹⁰ × RT / VIN, and must exceed 400 ns at the highest input | DRV page 49, equation 8 |
| Frequency ≈ VOUT / (1.385×10⁻¹⁰ × RT) | DRV page 47, equation 6 |
| Off-time figures are given for RCL = 100 kΩ | DRV page 17 |
| The regulator needs 25 to 50 mV of ripple at its feedback pin; a series resistor provides it, and the load can be taken after it | DRV page 47 |
| CSD19532Q5B: 100 V; 4.0 mΩ typical, 4.9 mΩ maximum at a 10 V gate; total gate charge 48 nC; gate-to-drain charge 8.7 nC; junction to case 0.8 °C/W maximum | FET pages 1 and 3 |
| CSD19532Q5B: on-resistance at 125 °C is about 1.75 times its 25 °C value | FET page 6, figure 8. Read by eye from the curve: 1.0 at 25 °C, about 1.35 at 75 °C, about 1.75 at 125 °C, about 2.0 at 150 °C |
| CSD19532Q5B: junction temperature up to 150 °C | FET page 1 |
| CSD19532Q5B pins: 1, 2, 3 source; 4 gate; 5 to 8 drain | FET page 1, "Top View". Compared with KiCad's symbol in [reviews/footprint-and-pin-review.md](reviews/footprint-and-pin-review.md): they agree |
| CSD19532Q5B land pattern (the copper to solder it to): source and gate pads 1.372 × 0.710 mm at 1.270 mm pitch; 1.100 mm of bare board to the drain pad; drain pad 4.440 × 4.520 mm overall, of which the last 0.590 mm is four fingers 0.710 mm wide with 0.560 mm notches between; the pattern's centre line is 3.456 mm from the finger tips and 0.984 mm from the drain pad's inner edge | FET page 9, section 7.2, read from the drawing as an image. Used in [channel/footprints.py](channel/footprints.py), typed again in `check.py` section 6 |
| CSD19532Q5B stencil (solder paste openings): 1.072 × 0.562 mm on each small pad; eight of 1.294 × 0.746 mm on the drain pad in two columns 0.350 mm apart, rows 0.300 mm apart; 0.766 × 0.508 mm on each finger; 6.586 mm overall | FET page 9, section 7.3. That the stencil pattern shares the land pattern's centre line is read from the drawing, which marks one centre line and no offset |
| CSD19532Q5B package: 5.00 × 6.00 mm nominal (D1, E1); leads 0.36 to 0.46 mm wide (b) | FET page 8, section 7.1. Used for the footprint's outline only |
| DRV8353RS land pattern, package RGZ0048L: 48 pin lands 0.6 × 0.24 mm with 0.05 mm corner radius, 0.5 mm pitch, 6.8 mm between the centres of opposite rows; centre pad 4.6 × 4.975 mm, its centre 0.188 mm off the package centre towards pins 13 to 24; twelve 0.2 mm vias in it at ±0.74 and ±2.05 mm across, ±0.786 and ±2.236 mm up and down from the pad's own centre line (two, four, four, two) | DRV page 95, drawing 4223465/B, read as an image. The part's own centre metal is 4.6 ± 0.1 by 4.975 ± 0.1 mm with the same 0.188 offset: DRV page 94. Vias are optional (page 95, note 5) |
| DRV8353RS stencil: nine openings of 1.28 × 1.37 mm on the centre pad at 1.48 and 1.57 mm pitch, 69 % of the pad; pin openings the same as the lands | DRV page 96 |
| ADS7038 pin numbers, all 16; supply 2.35 to 5.5 V; the supply is also its reference; 1 µF on AVDD, DVDD and DECAP | ADC pages 1 and 3. Pins copied into [channel/pins/ADS7038.csv](channel/pins/ADS7038.csv) |
| ADS7038 lets go of its data output when not selected | ADC page 3 |
| ISO776xF outputs default LOW when the input side loses power | ISO page 1 |
| Isolator default, in full: when the input is open, or the input side's supply is unpowered, the output goes to its default: HIGH for ISO776x, LOW for ISO776x with F suffix. When the OUTPUT side's supply is unpowered the output is "undetermined". Outputs are also undetermined while a supply is between 1.7 and 2.25 V (note 1). A strongly driven input can weakly power an unpowered supply through a protection diode (note 2) | ISO page 29, table 7-2 |
| ISO7761 without F: 5 forward and 1 reverse channel, default HIGH, same DW-16 package and ratings as the F version | ISO page 28, table 7-1 |
| ISO7761 pins: one drawing serves both the plain and the F part. Inputs on 2 to 6, outputs on 15 down to 11, OUTF on 7, INF on 10 | ISO page 4, figure 4-2 |
| ISO7761DWR (no F, wide SOIC) is listed as an active, orderable part | ISO page 38 |
| Isolator inputs: about 1.5 MΩ inside the chip to the supply (plain part) or to ground (F part). Output: about 20 Ω | ISO page 29, figure 7-3 |
| ADS7038 CS is active low; SDO goes high-impedance (lets go of the wire) when CS is high | ADC page 3, table 5-1 |
| ADS7038: current through any pin except supply pins at most 10 mA (absolute maximum) | ADC page 4, section 6.1 |
| DRV8353RS nSCS: "a logic low on this pin enables serial interface communication". SDO is high-impedance 10 ns after nSCS goes high | DRV page 9 (pin table); page 18 (tDIS_nSCS) |
| DRV8353RS logic inputs (ENABLE, INHx, INLx, nSCS, SCLK, SDI) each have 100 kΩ to ground inside the chip. So an nSCS left unconnected would read LOW, selected: it must be driven | DRV page 12; figure 37 on page 39 |
| DRV8353RS in 6x PWM mode: INHx and INLx both low gives both gates low | DRV page 30, table 1 |
| ISO7760 and ISO7761 pins | From KiCad's library symbols, used by pin NAME. Superseded 2026-11-25: all 16 pins of the ISO7760 and of the ISO7761 have now been compared with ISO figures 4-1 and 4-2 (pages 3 and 4) and table 4-1 (page 5), and agree. See the last section. (This row used to say "NOT compared with the datasheet".) |
| SN74LVC1G66 pins: 1 = A, 2 = B, 3 = GND, 4 = C, 5 = VCC | SW page 3, logged earlier |

### The shunt and its footprint

Read from SHUNT page 2 as a picture (the drawings' numbers do not come
out of the text in a usable order). Used in
[channel/footprints.py](channel/footprints.py).

| Fact | Where |
|---|---|
| Solder pads: two, each 1.80 mm along the part by 3.40 mm across it, with 3.40 mm of bare board between them | SHUNT page 2, "Recommended Pad Layout" |
| Two "sense terminals" are drawn leaving the inner edge of each solder pad at the middle of its width, then running out side by side. The drawing gives them no width, length or spacing | SHUNT page 2, "Recommended Pad Layout" |
| Body 6.35 ± 0.15 mm by 3.05 ± 0.20 mm; the resistive middle is 3.00 mm long | SHUNT page 2, "Product Dimensions" |
| The part has two terminals | SHUNT page 2, "Electrical Schematic" |
| SPx: amplifier input, "connect to the low-side power MOSFET source and high-side of the current shunt resistor". SNx: amplifier input, "connect to the low-side of the current shunt resistor" | DRV page 9 (pin table, RGZ package: SPA 11, SNA 12, SNB 13, SPB 14, SPC 21, SNC 22) |

Not read from SHUNT here: its ratings (they are in [bom.md](bom.md),
section 1, with what is unverified).

## Worked values

    Regulator output:  2.5 V × (3.24 kΩ + 10 kΩ) / 10 kΩ = 3.31 V
    Regulator on-time: 1.385×10⁻¹⁰ × 237 kΩ / 50.4 V = 651 ns
                       at 60 V: 547 ns, above the 400 ns minimum
    Regulator frequency: 3.31 V / (1.385×10⁻¹⁰ × 237 kΩ) = 101 kHz
                       (at heavy load only; circuit.py says about 37 kHz at this board's 15 mA, from sim/07_buck_regulator)
    Inductor ripple: (50.4 − 3.31) V × 651 ns / 330 µH = 93 mA
    Ripple at the feedback pin: 93 mA × 1 Ω × (2.5 / 3.31) = 70 mV, above the 25 to 50 mV needed
    Voltage full scale: 3.3 V × (56 + 3.3) / 3.3 = 59.3 V
    Current full scale at gain 20: 1.65 V / (20 × 0.5 mΩ) = ±165 A; at gain 40: ±82.5 A

## A shortfall found while writing this log

The ADS7038's pin table (ADC page 3) asks for a 1 µF capacitor on AVDD
and another on DVDD. The first schematic gave each converter one
capacitor for both pins. See STATUS.md for whether that has been
corrected.

**Resolved, 2026-11-25.** `circuit.py` now gives each converter three
1 µF capacitors: one on AVDD, one on DVDD, one on DECAP (ADC page 3,
table 5-1). This section is kept as history.

## No reference, design decision

- Shunt 0.5 mΩ; filter values; divider values; 10 kΩ pull-ups and
  pull-downs; 4.7 kΩ on the shared data line; bulk capacitor values;
  inductor 330 µH.
- RCL is no longer in this list (2026-11-25). It was "100 kΩ (the
  datasheet's own test condition)". The circuit now has 1.1 MΩ, and it
  has a source: see "RCL" in the last section.
- Amplifier gain is set over SPI by the FPGA, not by a part.
- Each amplifier's two inputs go to their shunt on nets of their own
  (SNS_P_x, SNS_N_x), which meet the shunt's solder pads only at two
  copper fingers in the footprint: decision 23. Until 2026-11-25 the
  negative inputs were tied straight to the ground plane at the driver.
- The sense fingers' size (0.30 by 1.00 mm), the 0.5 mm spacing of the
  hand-laid pair, and the check's limits (0.2 mm, 5 mm).

- The gate driver footprint's via copper ring, 0.5 mm round TI's 0.2 mm
  hole: the size KiCad's footprint used. TI gives the hole only.
- The MOSFET's heat vias (25, 0.3 mm holes at 0.8 mm) are ours, placed by
  `layout.py` in the solid part of the drain pad. TI's stencil pattern
  does not allow for holes in the pad: solder will run into them unless
  they are filled or the stencil is changed. Not resolved.

## Not read

- **Panasonic EEHZS1K101UV (bulk capacitors): land pattern UNVERIFIED.**
  The board uses KiCad's `Capacitor_SMD:CP_Elec_10x12.5` (two pads of
  4.4 × 2.5 mm, centres 8.4 mm apart, read from the footprint file). The
  maker's land pattern was not read: the only Panasonic file at hand is
  a four-page brochure with no drawing, and lesson 09 read the
  catalogue's ratings (pages 41 to 42) but not its drawing (pages 16 to
  17). The part's ratings are cited in `sim/09_bus_capacitors/README.md`
  section 4, not here. Compare the footprint with the drawing before any
  board is ordered.

- The LM5008A's own datasheet, which the DRV8353 datasheet points to for
  the regulator's full design procedure. **Changed 2026-11-25:** one
  passage of it has now been read (page 15, the RCL rule; tag LM in the
  Documents table). The rest of its design procedure is still not read.
- Any datasheet for a passive part, connector, inductor or diode.
- Package drawings for any part other than the MOSFET and the gate driver
  (those two are in the table above). The review in `reviews/` compared
  the others with KiCad's footprints but the footprints are still KiCad's.

## Connections, pin by pin (added 2026-11-25 after review)

What to take away: the sections above list facts that were read. This
section lists connections: for each chip pin, the net `circuit.py` puts
on it, what the datasheet says the pin is for, and the page. It answers
[reviews/datasheet-log-review.md](reviews/datasheet-log-review.md).
Every page cited here was printed with `pdftotext -f N -l N` and the
words were found on it. Nothing in `circuit.py` was found to contradict
a datasheet.

What this section does not cover: the gate driver's pins that already
have a row above (the charge pump, DVDD, VGLS, the regulator pins,
nFAULT, SDO, nSCS, ENABLE, INHx, INLx); whether any value is a good
choice; anything that needs a drawing read digit by digit.

### ISO7760F (the six switch commands): all 16 pins

Figure 4-1 (ISO page 3) came out as text, so it could be read without
turning the page into a picture. It was compared with table 4-1 (ISO
page 5, column "ISO7760") and with KiCad's symbol `ISO7760DW`, which
`ISO7760FDW` is derived from. All three agree on all 16 pins. One
drawing and one table column serve both the plain and the F part.
Side 1 (pins 1 to 8) is the FPGA's side; side 2 (pins 9 to 16) is the
power side.

| Pin | Name | Net in circuit.py | Datasheet says | Where |
|---|---|---|---|---|
| 1 | VCC1 | +3V3_F | Power supply, side 1 | ISO pages 3 and 5 |
| 2 | INA | PWM_AH_F | Input, channel A | ISO pages 3 and 5 |
| 3 | INB | PWM_AL_F | Input, channel B | ISO pages 3 and 5 |
| 4 | INC | PWM_BH_F | Input, channel C | ISO pages 3 and 5 |
| 5 | IND | PWM_BL_F | Input, channel D | ISO pages 3 and 5 |
| 6 | INE | PWM_CH_F | Input, channel E | ISO pages 3 and 5 |
| 7 | INF | PWM_CL_F | Input, channel F | ISO pages 3 and 5 |
| 8 | GND1 | GND_F | Ground connection for VCC1 | ISO pages 3 and 5 |
| 9 | GND2 | GND | Ground connection for VCC2 | ISO pages 3 and 5 |
| 10 | OUTF | INL_C | Output, channel F | ISO pages 3 and 5 |
| 11 | OUTE | INH_C | Output, channel E | ISO pages 3 and 5 |
| 12 | OUTD | INL_B | Output, channel D | ISO pages 3 and 5 |
| 13 | OUTC | INH_B | Output, channel C | ISO pages 3 and 5 |
| 14 | OUTB | INL_A | Output, channel B | ISO pages 3 and 5 |
| 15 | OUTA | INH_A | Output, channel A | ISO pages 3 and 5 |
| 16 | VCC2 | +3V3 | Power supply, side 2 | ISO pages 3 and 5 |

All six channels run from the FPGA to the power side.

### ISO7761F and ISO7761 (no F): all 16 pins of each

Figure 4-2 (ISO page 4) and table 4-1 (ISO page 5, column "ISO7761")
agree with KiCad's symbol `ISO7761DW` (`ISO7761FDW` is derived from
it) on all 16 pins. Channels A to E run from side 1 to side 2. Channel
F runs the other way: its input is pin 10 on side 2, its output pin 7
on side 1.

| Pin | Name | Net on the ISO7761F | Net on the ISO7761 (no F) | Datasheet says | Where |
|---|---|---|---|---|---|
| 1 | VCC1 | +3V3_F | +3V3_F | Power supply, side 1 | ISO pages 4 and 5 |
| 2 | INA | EN_F | CS_DRV_F | Input, channel A | ISO pages 4 and 5 |
| 3 | INB | CURR_FILTER_F | CS_ADC_F | Input, channel B | ISO pages 4 and 5 |
| 4 | INC | PHASE_FILTER_F | CS_ADC2_F | Input, channel C | ISO pages 4 and 5 |
| 5 | IND | MOSI_F | GND_F (spare) | Input, channel D | ISO pages 4 and 5 |
| 6 | INE | SCLK_F | GND_F (spare) | Input, channel E | ISO pages 4 and 5 |
| 7 | OUTF | nFAULT_F | MISO_F | Output, channel F | ISO pages 4 and 5 |
| 8 | GND1 | GND_F | GND_F | Ground connection for VCC1 | ISO pages 4 and 5 |
| 9 | GND2 | GND | GND | Ground connection for VCC2 | ISO pages 4 and 5 |
| 10 | INF | nFAULT | MISO | Input, channel F | ISO pages 4 and 5 |
| 11 | OUTE | SCLK | not connected (spare) | Output, channel E | ISO pages 4 and 5 |
| 12 | OUTD | MOSI | not connected (spare) | Output, channel D | ISO pages 4 and 5 |
| 13 | OUTC | PHASE_FILTER | CS_ADC2 | Output, channel C | ISO pages 4 and 5 |
| 14 | OUTB | CURR_FILTER | CS_ADC | Output, channel B | ISO pages 4 and 5 |
| 15 | OUTA | EN | CS_DRV | Output, channel A | ISO pages 4 and 5 |
| 16 | VCC2 | +3V3 | +3V3 | Power supply, side 2 | ISO pages 4 and 5 |

Direction, in words: on the ISO7761F, enable, the two filter commands,
MOSI and SCLK go from the FPGA to the power side, and nFAULT comes
back. On the ISO7761 without F, the three chip selects go to the power
side and MISO comes back. Why each signal sits on an F or a no-F part
is in `circuit.py`'s comment and decisions.md, 19; the facts behind it
are ISO page 28 (table 7-1) and page 29 (table 7-2), logged above.

The two spare channels (D and E of the part without F): inputs tied to
GND_F, outputs left unconnected. No reference, design decision. The
datasheet's text was searched for "unused", "floating", "left open"
and "not connected" and gives no instruction for a spare channel.
decisions.md, 19, records that the spare outputs are driven LOW in use
and are not connected to anything.

Decoupling, all three isolators: 100 nF from VCC1 to GND1 and 100 nF
from VCC2 to GND2. This is the datasheet's own value: "a 0.1-μF bypass
capacitor is recommended at input and output supply pins (VCC1 and
VCC2)", placed "as close to the supply pins as possible" (ISO page 34;
also the table on ISO page 31). No voltage rating is given there, and
`circuit.py` states none.

### DRV8353RS: the pins that had a number but no connection

Pin numbers and words are from the pin table, DRV pages 8 to 9.

| Pin | Name | Net in circuit.py | Datasheet says | Where |
|---|---|---|---|---|
| 1 | GND | GND | Device power ground. Connect to system ground | DRV page 8 |
| 27 | AGND | GND | Device analog ground. Connect to system ground | DRV page 8 |
| 41 | DGND | GND | Device ground. Connect to system ground | DRV page 8 |
| 49 | PAD (thermal pad) | GND | Not in the pin table. The package note says it "must be soldered to the printed circuit board for thermal and mechanical performance". No page read says which net to solder it to: tying it to ground is logged as **no reference, design decision** | DRV page 94, note 3 |
| 8, 17, 18 | GHA, GHB, GHC | GH_A, GH_B, GH_C (gate of each high-side MOSFET) | High-side gate driver output. Connect to the gate of the high-side power MOSFET | DRV page 8 |
| 9, 16, 19 | SHA, SHB, SHC | PH_A, PH_B, PH_C (the phase nodes, which are the high-side MOSFETs' sources; since 2026-11-27 the shunt sits between each phase node and its motor wire) | High-side source sense input. Connect to the high-side power MOSFET source | DRV page 9 |
| 10, 15, 20 | GLA, GLB, GLC | GL_A, GL_B, GL_C (gate of each low-side MOSFET) | Low-side gate driver output. Connect to the gate of the low-side power MOSFET | DRV page 8 |
| 11, 14, 21 | SPA, SPB, SPC | GND (since 2026-11-27; the low-side MOSFET sources are on GND) | "If the current shunt amplifier is unused, tie the SP pins to the common ground point of the external half-bridges." The low-side VDS monitor measures from SHx to SPx | DRV page 38, section 8.3.1.4.4 (pin table: page 9) |
| 12, 13, 22 | SNA, SNB, SNC | GND (since 2026-11-27) | Shunt amplifier input. Nothing read says what to do with it when the amplifier is unused: **no reference, design decision** | DRV page 9 |
| 25, 24, 23 | SOA, SOB, SOC | not connected (since 2026-11-27) | Shunt amplifier output. Left open, as an unused output | DRV page 9 |
| 5 | VM | VBUS | Gate driver power supply input. "Connect to either VDRAIN or separate gate driver supply voltage". The circuit takes the first option | DRV page 9 |
| 6 | VDRAIN | VBUS | High-side MOSFET drain sense input and charge pump reference. Connect to the common point of the MOSFET drains | DRV page 9 |
| 43 | VIN | VBUS | Buck regulator power supply input. A VM-rated capacitor "between the VIN and BGND pins". The RS package's pin table has no pin called BGND; the capacitor (CIN) goes to GND, as table 22 says | DRV page 9; table 22, page 68 |
| 26 | VREF | +3V3 | Shunt amplifier power supply input and reference. 0.1 µF, 6.3 V between VREF and AGND. Table 21 calls this capacitor optional | DRV page 9; table 21, page 67 |
| 30 | SDI | MOSI | Serial data input. Data is captured on the falling edge of SCLK | DRV page 9 |
| 31 | SCLK | SCLK | Serial clock input | DRV page 9 |

That is 28 pins. With the 21 that have rows in "What was read", all 49
now have an entry.

### ADS7038, both converters: all 17 pins

Numbers and words from ADC page 3, figure 5-1 and table 5-1.

| Pin | Name | Net, converter 1 | Net, converter 2 | Datasheet says | Where |
|---|---|---|---|---|---|
| 15 | AIN0 | CURR_A | TEMP_MOTOR (through 1 kΩ) | Channel 0; analog input by default | ADC page 3 |
| 16 | AIN1 | CURR_B | FORCE (through 1 kΩ) | Channel 1; analog input by default | ADC page 3 |
| 1 | AIN2 | CURR_C | GND (spare) | Channel 2; analog input by default | ADC page 3 |
| 2 | AIN3 | SENS_A | GND (spare) | Channel 3; analog input by default | ADC page 3 |
| 3 | AIN4 | SENS_B | GND (spare) | Channel 4; analog input by default | ADC page 3 |
| 4 | AIN5 | SENS_C | GND (spare) | Channel 5; analog input by default | ADC page 3 |
| 5 | AIN6 | VBUS_SENSE | GND (spare) | Channel 6; analog input by default | ADC page 3 |
| 6 | AIN7 | TEMP_FET | GND (spare) | Channel 7; analog input by default | ADC page 3 |
| 7 | AVDD | +3V3 | +3V3 | Analog supply, also the reference; 1 µF to GND | ADC page 3 |
| 8 | DECAP | ADC1_DECAP | ADC2_DECAP | 1 µF to GND for the internal supply | ADC page 3 |
| 9 | GND | GND | GND | Ground for the power supply; all signals are referred to it | ADC page 3 |
| 10 | DVDD | +3V3 | +3V3 | Digital I/O supply; 1 µF to GND | ADC page 3 |
| 11 | CS | CS_ADC | CS_ADC2 | Chip select, active low | ADC page 3 |
| 12 | SDO | MISO | MISO | Serial data out; hi-Z when CS is high | ADC page 3 |
| 13 | SCLK | SCLK | SCLK | Serial clock for the SPI interface | ADC page 3 |
| 14 | SDI | MOSI | MOSI | Serial data in | ADC page 3 |
| 17 | Thermal pad | GND | GND | "Exposed thermal pad; connect to GND". The table gives it no number; 17 is the footprint's | ADC page 3 |

Converter 2's six spare inputs (AIN2 to AIN7) tied to ground: **no
reference, design decision.** The datasheet's text was searched page
by page for "unused", "not used", "floating" and "left open". It gives
no instruction for an unused input. No reasoning for grounding them is
written in `circuit.py` or decisions.md, so none is given here.

The 1 kΩ in series with converter 2's AIN0 and AIN1: design decision
(decisions.md, 20, and the comment in `circuit.py`). The limits it
protects are the datasheet's: 10 mA through any pin (ADC page 4,
section 6.1, logged above).

### SN74LVC1G66, all six: A, B and C

Pin numbers from SW figure 4-1 (page 3, DBV package); what each pin
does from the "Pin Functions" table on SW page 4. The copy read for
this section: SCES323R, "REVISED SEPTEMBER 2025", SHA-256 beginning
fd95264bb45c277a.

| Pin | Name | Net, current filter switch | Net, phase filter switch | Datasheet says | Where |
|---|---|---|---|---|---|
| 1 | A | CURR_x | PF_x (the far end of the 100 nF) | Bidirectional signal to be switched | SW pages 3 and 4 |
| 2 | B | CF_x (the 15 nF) | GND | Bidirectional signal to be switched | SW pages 3 and 4 |
| 3 | GND | GND | GND | Ground pin | SW pages 3 and 4 |
| 4 | C | CURR_FILTER | PHASE_FILTER | Controls the switch (L = OFF, H = ON) | SW page 4; table 7-1, page 15 |
| 5 | VCC | +3V3 | +3V3 | Power pin; 1.65 to 5.5 V recommended | SW page 4; page 6 |

(x is A, B or C: three switches of each kind.)

- "C high closes the switch", which `circuit.py` states in a comment
  with no page: confirmed, SW page 4 and page 15.
- 3.3 V supply: inside the 1.65 to 5.5 V range (SW page 6).
- On-resistance, which is in series with every switched capacitor:
  at a 3 V supply, 7.5 Ω typical and 15 Ω maximum with the signal at
  either rail; peak 11.5 Ω typical, 25 Ω maximum across the signal
  range (SW page 7). The table has no 3.3 V row. Not covered: what
  that resistance does to each filter.
- Both control nets come from F isolator outputs, so C is always
  driven (SW page 6, note 1: unused inputs must be held at VCC or
  GND).
- 100 nF on each switch's supply: **no reference, design decision.**
  The datasheet shows 0.1 µF only in its test circuits (SW pages 13
  and 14). Pages 1 to 14 and 18 to 19 were searched for "bypass" with
  no result; the rest was not searched.

### INA240A1, all three: all 8 pins (added 2026-11-27)

Numbers and words from AMP page 3, figure 6-1 (PW package, TSSOP) and
table 6-1. The footprint follows the land pattern on AMP page 37.

| Pin | Name | Net | Datasheet says | Where |
|---|---|---|---|---|
| 1 | NC | not connected | Reserved. Connect to ground or leave floating | AMP page 3 |
| 2 | IN+ | SNS_P_x (the shunt's phase-node side) | Connect to supply side of shunt resistor | AMP page 3 |
| 3 | IN− | SNS_N_x (the shunt's motor side) | Connect to load side of shunt resistor | AMP page 3 |
| 4 | GND | GND | Ground | AMP page 3 |
| 5 | VS | +3V3, 100 nF to GND beside it | Power supply, 2.7 V to 5.5 V. "TI recommends a bypass capacitor value of 0.1 µF" | AMP page 3; page 23, section 10.1 |
| 6 | REF2 | +3V3 | With REF1 to GND, the output sits at half the supply for no current | AMP page 14, section 8.4.3.2, figure 8-6 |
| 7 | REF1 | GND | As above | AMP page 14 |
| 8 | OUT | SO_x (to the 1 kΩ filter resistor) | Output voltage. Largest capacitive load 1 nF | AMP page 3; page 5 |

Ratings used: common-mode input −4 V to 80 V (recommended), −6 V to
90 V (absolute); supply 2.7 V to 5.5 V; gain 20 for the A1; gain error
at most 0.20 %; offset at most ±25 µV (AMP pages 4 and 5). The
electrical table is measured with a 5 V supply. This board runs it from
3.3 V, inside the allowed range. That its other figures hold at 3.3 V
is **assumed, not read** ([lesson 11](../sim/11_inline_current_sensing/README.md)).

### CSD19536KTT, all six (since 2026-11-27)

| Pin | Name | Net, high side | Net, low side | Datasheet says | Where |
|---|---|---|---|---|---|
| 1 | G | GH_x | GL_x | Gate | KTT page 1, "Pin Out" |
| 2 (the tab) | D | VBUS | PH_x | Drain. Page 1 calls the drain "Pin 2"; the package drawing numbers the tab "4" and says "Pin 2 and Pin 4 connected" | KTT page 1; page 13, note 3 |
| 3 | S | PH_x | GND | Source | KTT page 1, "Pin Out" |

KiCad has no symbol of its own for this part. `circuit.py` uses its
generic `Transistor_FET:Q_NMOS_GDS`, whose pins are G 1, D 2, S 3
(read from KiCad's library file on 2026-11-27). The footprint numbers
the tab 2 so the two agree; pin 2's own stub has no land (page 14
draws none).

| Fact | Where |
|---|---|
| 100 V; 2.0 mΩ typical, 2.4 mΩ maximum with a 10 V gate at 100 A; gate charge 118 nC typical, 153 maximum (10 V); gate-to-drain 17 nC, gate-to-source 37 nC, to threshold 24 nC; gate resistance 1.4 Ω typical | KTT page 3, section 4.1 |
| 0.4 °C/W junction to case, maximum | KTT page 3, section 4.2 |
| Junction from −55 to 175 °C | KTT page 1, absolute maximum ratings |
| On-resistance at 125 °C about 1.7 times its 25 °C value (10 V gate) | KTT page 5, figure 4-8, read by eye: the red curve lies between 1.6 and 1.8. Lesson 06 read the same curve from the page drawn at 400 dpi: 1.0 at 25 °C, 1.30 at 75, 1.69 at 125, 1.89 at 150, 2.11 at 175 |
| Transient thermal impedance, single pulse, as a fraction of 0.4 °C/W: 0.13 at 1 ms, 0.33 at 10 ms, 0.81 at 100 ms, 1.0 at 1 s | KTT page 4, figure 4-1, read from the page drawn at 400 dpi (lesson 06, check 4) |
| Body 9.05 to 9.25 mm along the leads, 10.06 to 10.26 across, 4.4 to 4.7 high; lead tip to body end 14.7 to 15.5 | KTT page 13 |
| Land pattern: two leads 3.82 × 1.05 mm, 5.08 mm apart, centred 6.9 mm from the package centre line; tab 7.48 × 8.55 mm centred 3.4 mm the other side; corners R0.05 | KTT page 14. Used in [channel/footprints.py](channel/footprints.py), typed again in `check.py` section 6 |
| Stencil: 42 openings of 0.97 × 0.95 mm on the tab, 6 columns at 1.17 mm and 7 rows at 1.15 mm, 60.5 % coverage; the first column 0.48 mm from the package centre line | KTT page 15 |
| "Vias are optional depending on application ... It is recommended that vias under paste be filled, plugged or tented" | KTT page 14, note 6 |

### CSD19532Q5B, all six: the drain, pins 5 to 8 (on the board until 2026-11-27)

| Pin | Name | Net, high side | Net, low side | Datasheet says | Where |
|---|---|---|---|---|---|
| 1, 2, 3 | S | PH_x | GND (SP_x until 2026-11-27) | Source | FET page 1, "Top View" |
| 4 | G | GH_x | GL_x | Gate | FET page 1, "Top View" |
| 5, 6, 7, 8 | D | VBUS | PH_x | Drain, all four | FET page 1, "Top View" |

The datasheet shows four drain pins. KiCad's symbol has one, numbered
5 (per [reviews/footprint-and-pin-review.md](reviews/footprint-and-pin-review.md)
and the comment in `footprints.py`; not re-read here). Pins 6, 7 and 8
do not appear in `circuit.py`. The joining is in the footprint,
[channel/channel.pretty/TI_Q5B_SON-8_5x6mm_P1.27mm.kicad_mod](channel/channel.pretty/TI_Q5B_SON-8_5x6mm_P1.27mm.kicad_mod),
read 2026-11-25: it has no pads numbered 6, 7 or 8. It has five copper
pads all numbered "5": one rectangle 3.85 × 4.52 mm and four fingers
0.79 × 0.71 mm. Each finger overlaps the rectangle by 0.2 mm (the
rectangle ends at x = 2.866 mm, the fingers begin at 2.666 mm), so the
five are one piece of copper on the drain net. `footprints.py` says
this is on purpose. Not covered: whether `check.py` tests for it. That
file was not read for this section.

### Values, and where each comes from

Sourced:

- **RCL, 1.1 MΩ.** The rule: after a current limit, "the minimum
  off-time set by this resistor must be greater than the maximum
  normal off-time" (LM page 15, "RCL"). The formula: off-time =
  10⁻⁵ / (0.285 + VFB / (6.35×10⁻⁶ × RCL)) (DRV page 49, equation 9;
  the equation is typeset as a picture and came out of the text
  broken, so it was checked by working the two cases below). At
  VFB = 2.5 V: 100 kΩ gives 2.4 µs; 1.02 MΩ gives 14.9 µs; 1.1 MΩ, the
  standard value above, gives 15.6 µs. The longest normal off-time is
  9.3 µs, or 14.9 µs with the datasheet's margins
  (sim/07_buck_regulator; decisions.md, 21).
- **Ripple resistor, 1 Ω.** "Generally, R3 is 0.5 to 3 Ω", and it must
  give at least 25 mV of ripple at the feedback pin (LM page 15).
- **Schottky diode, 100 V 1 A.** A Schottky power diode is advised;
  its "reverse voltage rating must be at least as great as the maximum
  VIN, and its current rating be greater than the maximum current
  limit threshold (610 mA)" (LM page 15).
- **Inductor rating, 0.75 A.** It must carry the highest current
  limit, 0.61 A (decisions.md, 21; the 610 mA is on LM page 15). The
  DRV datasheet gives the typical limit as 0.51 A (DRV page 49).
- **CVREF, 100 nF.** 0.1 µF, 6.3 V between VREF and AGND (DRV page 9).
  `circuit.py` states no voltage rating for it.
- **16 V on CVCP, CVGLS, CBST, CVCC; 6.3 V on CDVDD.** The datasheet's
  own ratings (DRV pages 8 to 9; table 21, page 67; table 22, page 68).
- **100 nF on each isolator supply pin.** ISO page 34, above.

No reference, design decision:

- **100 V rating on CVM1, CVM2 and the charge-pump capacitor.** The
  datasheet says only "VM-rated" and "VDRAIN-rated" (DRV pages 8 to
  9). No reasoning for 100 V is written in `circuit.py` or
  decisions.md.
- **CIN, 2.2 µF 100 V.** The datasheet gives a rating rule and no
  value ("VIN-rated", table 22, DRV page 68). No reasoning for the
  value is written in `circuit.py` or decisions.md.
- **COUT, 22 µF 6.3 V.** Table 22 (DRV page 68) says "OUT-rated" and
  gives no value. No reasoning is written in `circuit.py` or
  decisions.md.
- **Shunt rating, 3 W 1 %.** No reasoning is written in `circuit.py`
  or decisions.md.
- **1 kΩ on TEMP_MOTOR and FORCE.** With 1 kΩ a 12 V mistake pushes
  about 8 mA into the pin, under the 10 mA limit (`circuit.py`
  comment; decisions.md, 20).
- **10 kΩ with each of the two thermistors.** These are the upper half
  of a divider with the thermistor, not pull-ups on a logic line
  (`circuit.py` notes: "with the thermistor"). No reasoning for the
  value is written in `circuit.py` or decisions.md.
- **100 nF on each analog switch**, **converter 2's spare inputs to
  ground**, **the isolator's spare channels**, **the gate driver's
  pad to ground**: see each part's section above.

### Still open

- The LM5008A datasheet beyond page 15.
- The on-resistance of the MOSFET against temperature, and the
  land-pattern numbers, remain read from drawings by eye.
- Which rail the isolator's internal 1.5 MΩ goes to is in a drawing
  (ISO page 29) and was not re-read.
- Where a "no reasoning is written" line appears above, the reasoning
  needs writing by whoever chose the value, or the value needs
  choosing again.
- bom.md cites "table 22 page 67" for COUT. Table 22 is on page 68 and
  gives no value. bom.md was not changed.
