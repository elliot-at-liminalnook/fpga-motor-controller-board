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
| KTT | CSD19536KTT MOSFET, D2PAK (on the board 2026-11-27 to 2026-11-30, decisions.md 29 and 34; no longer used) | SLPS540C | C, May 2025 (printed: "SLPS540C – MARCH 2015 – REVISED MAY 2025") | 19e1a9660fac8577 |
| IFX | Infineon IPB027N10N5 MOSFET, D2PAK (since 2026-11-30, decisions.md 34). LCSC's copy (datasheet.lcsc.com, product C3289234), fetched 2026-11-30, not from infineon.com | "OptiMOS 5 Power-Transistor, 100 V", Final Data Sheet | Rev. 2.4, 2017-07-11 | 404e72ed35b614ee |
| IFXLF | Infineon IPB020N10N5LF MOSFET, D2PAK, the battery switch (since 2026-11-30, decisions.md 34). LCSC's copy (product C536484), fetched 2026-11-30, not from infineon.com | "OptiMOS 5 Linear FET, 100 V", Final Data Sheet | Rev. 2.1, 2017-02-16 | e381a5f69131702e |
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

## The FPGA block (added 2026-11-28)

The FPGA, its supplies, the watchdog and enable chain, the single
isolator and the CAN side (decisions.md, 30 and 31). The owner allowed
the makers' documents to be downloaded on 2026-11-28. They were read into
a scratch folder by two helpers and are not stored in the project. Page
numbers are PDF pages. Where a figure below was read by a helper and not
looked at again, the entry says so.

### Documents

| Tag | Part | Document | Revision | SHA-256 (first 16) |
|---|---|---|---|---|
| UP | Lattice iCE40 UltraPlus family | FPGA-DS-02008 | 2.4, February 2025 | 2ef891342e6bc31e |
| PIN | iCE40UP5K pinout spreadsheet (latticesemi.com document 51971) | "iCE40UP5K Pinout" | 1.1, 19 June 2017 | cee14ad47beaf222 |
| CHK | iCE40 hardware checklist | FPGA-TN-02006 | 2.4, September 2025 | 1d0b2f0832277bfb |
| PROG | iCE40 programming and configuration | FPGA-TN-02001 | 3.5, August 2026 | c09f115e41891c04 |
| PLL | iCE40 PLL guide | FPGA-TN-02052 | 1.4 | 2bab93a6951c67bf |
| PKG | Lattice package diagrams | FPGA-DS-02053 | 8.8, July 2026 | 9e8224ab72a438ee |
| OS | SN74LVC1G123 one-shot (the watchdog) | SCES586E | E, March 2024 | 7248ef0ff62af4d2 |
| AND | SN74LVC2G08 dual AND gate | SCES198N | N, December 2015 | 75dff6a7b9ba9888 |
| INV | SN74LVC1G14 Schmitt inverter | SCES218AA | AA, October 2025 | 3d59568b16a2b7ab |
| LDO | TLV733P regulator (TLV73312P, 1.2 V) | SBVS235C | C, July 2019 | 5af1ef361f574c01 |
| LSW | TPS22918 load switch | SLVSD76C | C, July 2017 | not recorded by the helper |
| ISO | ISO776x isolators (now the ISO7763) | SLLSER1H | H, January 2024 | fc874e117ffefc48 |
| CAN | TCAN1044A-Q1 / TCAN1044AV-Q1 CAN driver | SLLSFJ3D | D, October 2024 | 772463ba2db13b7d |
| FLASH | Winbond W25Q32JV | "W25Q32JV" | I, 4 May 2021 | d4213ea0965d6464 |
| OSC | ECS-2520MV oscillator | no number; footer "Rev. 2026" | | 386c37290564facd |

### Connections, pin by pin

| Part, pins | Net or value | Where it was read |
|---|---|---|
| iCE40UP5K-SG48, all 48 pins and the pad | [channel/pins/ICE40UP5K-SG48.csv](channel/pins/ICE40UP5K-SG48.csv) | PIN, sheet 1, rows 6 to 61. The pad is the only ground: UP page 42, note 1. KiCad's own symbol has the same 48 names (a cross-check, not a source) |
| VCC (5, 30), VCCPLL (29) | 1.2 V; allowed 1.14 to 1.26 V | UP page 29 |
| VCCIO_0 (33), VCCIO_2 (1), SPI_VCCIO1 (22), VPP_2V5 (24) | +3V3_FPGA, one rail; VPP_2V5 may be 2.30 to 3.46 V | UP page 29; one rail for all: UP page 30, figure 4.2 |
| Supply order | 1.2 V first, at 0.5 V or more before the 3.3 V pins get power; each supply rising at 0.6 to 10 V/ms | UP page 30, section 4.5. "Power up sequence must be followed": the ramp table's note |
| 4.7 uF and 100 nF at each supply pin; 100 ohm from 1.2 V to VCCPLL | as the checklist | CHK pages 8, 9 and 18 |
| SPI_SO (14) to the flash's data-in; SPI_SI (17) from its data-out; SPI_SCK (15); SPI_SS (16) | FLASH_DI, FLASH_DO, FLASH_SCK, FLASH_CS | UP pages 40 and 41; CHK page 12, figure 3.1 |
| CRESET_B (8), CDONE (7): 10 kohm pull-ups, to bank 1's rail; 10 kohm on SPI_SCK and SPI_SS | +3V3_FPGA | Values: CHK pages 11 and 12. Rail: UP page 40 |
| Clock in on pin 35 (IOT_46b_G0), 12 MHz; PLL to 36 MHz | CLK12 | Pin: PLL page 31. Limits (in 10 to 133 MHz, out 16 to 275, VCO 533 to 1066): UP page 37. The divider values are from IceStorm's `icepll`, not from Lattice |
| RGB0 to 2 (39 to 41): can only pull low | the three status lights | UP page 42 |
| A pin's own pull-up, 11 to 128 uA at 3.3 V, before and while the FPGA loads | sets the 4.7 kohm pull-downs: 128 uA x 4.7 kohm = 0.60 V | UP page 32; `failsafe.py` |
| A pin may go 0.2 V above its bank's supply, 3.6 V at the very most | why the oscillator is on the switched rail and three lines have 1 kohm in them | UP page 34 |
| Design file 104,161 bytes; flash must do fast read 0x0B and be ready 10 us after power-up or CRESET_B held low | W25Q32JV; CRESET_B held about 1 ms by 10 kohm and 100 nF | PROG pages 20 and 21 |
| TLV73312P: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT | +3V3, GND, +3V3 (tied to IN), open, +1V2 | LDO page 4 (read by a helper). EN on above 0.9 V, no pull-down inside: tie to IN |
| TPS22918: 1 VIN, 2 GND, 3 ON, 4 CT, 5 QOD, 6 VOUT | +3V3, GND, +1V2, 470 pF to ground, joined to VOUT, +3V3_FPGA | LSW page 3 (helper). ON is HIGH from 1.0 V, LOW to 0.5 V, for VIN 1 to 5.5 V: page 4. Rise: 0.55 x CT(pF) + 30 us/V, typical: page 14 |
| SN74LVC1G123: 1 A, 2 B, 3 CLR, 4 GND, 5 Q, 6 Cext, 7 Rext/Cext, 8 VCC | GND, WDT_KICK, +3V3, GND, WDT_OK, capacitor, capacitor and 10 kohm to +3V3, +3V3 | OS page 3 (helper). Triggers: pages 3 and 13. 10 kohm with 100 nF: 1.0 to 1.1 ms at 3.3 V, page 7. Pin 7 never straight to a supply: page 5 |
| SN74LVC2G08, both: 1 1A, 2 1B, 3 2Y, 4 GND, 5 2A, 6 2B, 7 1Y, 8 VCC | see circuit.py, "THE ENABLE CHAIN" | AND page 3 (helper). Inputs must not float; edges faster than 10 ns/V: page 5 |
| SN74LVC1G14: 1 N.C., 2 A, 3 GND, 4 Y, 5 VCC | open, LL_RC, GND, LOGIC_OK_D, +3V3 | INV page 4 (helper). Rising threshold 1.5 to 1.87 V at a 3 V supply: page 7. No row at 3.3 V |
| ISO7763 (no F): 1 VCC1, 2 INA, 3 INB, 4 INC, 5 OUTD, 6 OUTE, 7 OUTF, 8 GND1, 9 GND2, 10 INF, 11 INE, 12 IND, 13 OUTC, 14 OUTB, 15 OUTA, 16 VCC2 | side 1 the logic side at 5 V, side 2 the battery side at 3.3 V: see circuit.py | ISO page 5 (helper). Output HIGH when the input side has no power: table 7-2, page 29. Each side 2.25 to 5.5 V by itself: pages 1 and 7 |
| TCAN1044AV: 1 TXD, 2 GND, 3 VCC, 4 RXD, 5 VIO, 6 CANL, 7 CANH, 8 STB | CAN_TX_F, GND_F, +5V_F, CAN_RX_F, +5V_F, CANL, CANH, GND_F | CAN page 3 (helper). VCC 4.5 to 5.5 V; STB has a pull-up, low for normal mode; TXD held low lets go after 1.2 to 4.0 ms; 100 nF on VCC and VIO |
| W25Q32JVSSIQ: 1 /CS, 2 DO, 3 IO2, 4 GND, 5 DI, 6 CLK, 7 IO3, 8 VCC | FLASH_CS, FLASH_DO, pulled up, GND, FLASH_DI, FLASH_SCK, pulled up, +3V3_FPGA | FLASH page 6 (helper). 2.7 to 3.6 V; fast read to 133 MHz; 20 us from supply to chip select |
| ECS-2520MV-120-BN: 1 Tri-state, 2 Gnd, 3 Output, 4 Vdd | +3V3_FPGA, GND, CLK12, +3V3_FPGA | OSC page 1 (helper). 50 parts per million; pad 1 high or open runs the output. Pad 1's corner: see the footprint table below |

### Footprints of the new parts

Since 2026-11-28 every new chip's footprint is drawn in
[channel/footprints.py](channel/footprints.py) from its maker's own
drawing, and `check.py` section 6 compares each pad on the board with the
numbers typed again there. The full reading of each drawing, with how
sure each number is, is in
[channel/landpatterns.md](channel/landpatterns.md). (A "land" is the
copper pad a pin is soldered to; a "land pattern" is the maker's drawing
of all of them.)

| Part | Footprint (all in `channel.pretty`) | Maker's drawing |
|---|---|---|
| iCE40UP5K-SG48 | `QFN-48-1EP_7x7mm_P0.5mm_EP5.35x5.35mm_Lattice_SG48` | Lattice Package Diagrams FPGA-DS-02053-8.8 page 36 (outline only): body 7.0, pitch 0.50, terminal 0.225 x 0.40, pad underneath 5.20 / 5.35 / 5.50. **Lattice gives no land pattern for SG48**; the lands (0.24 x 0.40, 1:1 with the terminal) follow Lattice's general QFN advice |
| SN74LVC1G123, SN74LVC2G08 (DCT) | `TI_DCT0008A_SSOP-8_3x3mm_P0.65mm` | TI DCT0008A, 4220784/D, in SCES586E page 24: lands 1.1 x 0.4, pitch 0.65, rows 3.8 centre to centre |
| SN74LVC1G14, TLV73312P (DBV, 5 pins) | `TI_DBV0005A_SOT-23-5` | TI DBV0005A, 4214839/K, in SCES218AA page 37 and SBVS235C page 37 (the same drawing): lands 1.1 x 0.6, pitch 0.95, rows 2.6 |
| TPS22918 (DBV, 6 pins) | `TI_DBV0006A_SOT-23-6` | TI DBV0006A, 4214840/G, in SLVSD76C page 28: lands 1.1 x 0.6, pitch 0.95, rows 2.6 |
| ISO7763 (DW) | the DW0016B footprint already used | ISO page 47 |
| TCAN1044AV (D) | `TI_D0008A_SOIC-8_3.9x4.9mm_P1.27mm` | TI D0008A, 4214825/C, in SLLSFJ3D page 36: lands 1.55 x 0.6, pitch 1.27, rows 5.4 |
| W25Q32JVSSIQ (208 mil) | `Winbond_SOIC-8_208mil_5.28x5.28mm_P1.27mm` | Winbond W25Q32JV revision I page 67 (outline only). **Winbond gives no land pattern.** The lands are worked out from the outline so that each covers the lead's foot with room to spare: design decision. `check.py` tests the cover, not a maker's number |
| ECS-2520MV | `ECS_2520MV_2.5x2.0mm` | ECS-2520MV datasheet page 1, figure 2: lands 0.9 x 0.8, gaps 0.95 and 0.65. The figure prints no pad numbers; pad 1's corner comes from figure 1 and a small inset on page 2. **Check pad 1 against a real part before ordering** |

Not covered: courtyards and printed outlines (no maker gives them);
paste for the FPGA's middle pad (Lattice says 75 %, with no window sizes).

### No reference, design decision (the FPGA block)

- Which FPGA pin carries which signal, apart from the configuration,
  clock and status-light pins.
- 1 kohm in the three isolator lines into the FPGA; 1 kohm for the
  status lights; 10 kohm on the flash's two unused data pins.
- The logic-lost delay of about 15 ms (10 kohm, 2.2 uF).
- 5 V on the CAN cable for the logic side; the connector's pin order;
  the programming header's pin order (the header was replaced by a USB-C
  socket later the same day: "The USB block" below).
- Powering the oscillator from the switched rail.

### Not read, or not found

- How fast the TLV733P's output rises into about 10 uF. Lattice wants 1.2 V
  to rise in 0.12 to 2 ms; the datasheet gives 250 us typical for the 1.0 V
  part with no load, and no limits.
- The one-shot's output level at power-up before its first edge.
- Timing and supply current of the ISO7763 with unequal supplies.
- The FPGA's running current (our own estimate: fpga/power).
- Any ESD protection for the CAN connector; a common-mode choke.
- The TPS22918's document hash.

## The USB block (added 2026-11-28)

A USB-C socket on the battery side, for writing the FPGA's flash and for
powering the 3.3 V rail from the cable (decisions.md, 32). The owner
allowed the makers' datasheets to be downloaded on 2026-11-28. FTDI's
website refuses automated downloads, and the owner allowed a
distributor's copy of FTDI's datasheet instead. The files were read in a
scratch folder and are not stored in the project. Page numbers are PDF
pages. Every figure below was read by Claude directly, from the text of
the PDF or from the page rendered as a picture.

### Documents

| Tag | Part | Document | Revision | Fetched from | SHA-256 (first 16) |
|---|---|---|---|---|---|
| FT | FTDI FT232H | DS_FT232H, document FT_000288 | 1.9 | Comet Electronics (store.comet.bg, download 19466), **a distributor, not FTDI** | bb449d1651a49c3e |
| MUX | TI TPS2116 | SLVSFG1A | A, May 2021 | ti.com | 5babd88afb84e2e6 |
| ESD | TI TPD4E1U06 | SLVSBQ9E | E, October 2026 | ti.com | 660abb5e6cedbf35 |
| LDO | TI TLV733P (here the 3.3 V TLV73333P) | SBVS235C | C, July 2019 | ti.com | 5af1ef361f574c01 (the file already logged above) |
| USBC | GCT USB4105 | drawing "USB4105" | B, 4 October 2019 | gct.co | fb331fbabee8392e |
| CC | TI TUSB320 (read only for the value of the standard's "Rd") | SLLSEN9F | F, March 2022 | ti.com, fetched earlier for the FPGA study | 1306e448c3f3b169 |
| ICEPROG | IceStorm's iceprog, the tool that writes the flash | source file iceprog/iceprog.c | Ubuntu's package fpga-icestorm 0~20250207git7fbf8c0 | archive.ubuntu.com (the source archive) | d560fd0a5ca6d1f2 (the archive) |
| INV, OSC, FLASH, UP | as in "The FPGA block" above | | | | |

### Connections, pin by pin

| Part, pins | Net or value | Where it was read |
|---|---|---|
| FT232HQ, all 48 pins and the centre pad | [channel/pins/FT232HQ.csv](channel/pins/FT232HQ.csv) | FT pages 9 to 11 (tables 3.1 to 3.4). Centre pad "floating. Connect it to GND": page 49, note 4 |
| VREGIN (40) | +5V_USB, the cable's 5 V after a ferrite bead | FT page 43, figure 6.1 ("bus powered"); 3.6 to 5.5 V: page 40 |
| VCCD (39), VCCIO (12, 24, 46) | +3V3_FT. With 5 V on VREGIN, VCCD is the chip's own 3.3 V output and feeds VCCIO, VPHY and VPLL | FT pages 10 and 43 |
| VPHY (3), VPLL (8) | each from +3V3_FT through a ferrite bead "600R/0.5A", with 100 nF | FT page 43, figure 6.1 (its 4.7 uF there are marked "N.F.", not fitted) |
| VCORE (38), VCCA (37) | 100 nF to ground each, nothing else | FT page 10: "+1.8V output. Should not be used. Terminate with 0.1uF" |
| Capacitors on VREGIN and VCCD | 4.7 uF and 100 nF each; 100 nF at each VCCIO pin; 10 nF from the socket's 5 V to ground | FT page 43, figure 6.1 |
| REF (5) | 12 kohm, 1 %, to ground | FT page 10 |
| TEST (42), AGND (4, 9, 41), GND | ground | FT page 10 |
| RESET# (34) | 10 kohm to +3V3_FT | FT page 43, figure 6.1 |
| OSCI (1), OSCO (2) | a 12 MHz oscillator on OSCI, OSCO open. 12 MHz within 30 parts per million; "CMOS output drive" | FT page 46 and table 6.1 |
| EEDATA (43), EECLK (44), EECS (45) | no memory chip: EECLK and EECS open, EEDATA pulled up through 10 kohm | Without an EEPROM the chip "defaults to a USB to asynchronous serial UART": FT page 47. The pull-up: no reference, design decision |
| ADBUS0 (13), ADBUS1 (14), ADBUS2 (15), ADBUS4 (17) | clock, data out, data in, flash chip select | FT page 9, column "MPSSE" (TCK/SK, TDI/DO, TDO/DI, GPIOL0); ICEPROG lines 96 to 106 |
| ADBUS6 (19), ADBUS7 (20) | read CDONE, pull CRESET_B low | ICEPROG lines 107 to 118 (GPIOL2, GPIOL3) |
| ADBUS3, ADBUS5, ACBUS0 to 9 | open | They rest as inputs with a pull-up of about 75 kohm inside the chip (ACBUS7 a pull-down): FT page 9, notes |
| DM (6), DP (7) | straight to the socket's D- and D+ | FT page 43 (0 ohm in the figure) |
| ECS-2520MV-120-DN (the bridge's oscillator) | (SUPERSEDED 2026-12-06: see "The audit fixes". It is on +3V3, with its output-enable pad on USB_POWERED.) as the FPGA's, on +3V3_USB. "D" = 20 parts per million, which includes ageing; 6 mA at most | OSC page 1 |
| USB4105-GF-A: A1, A12, B1, B12, shell | ground | USBC, pin table |
| A4, A9, B4, B9 | USB_VBUS | USBC, pin table. 5 A for the four together |
| A5 (CC1), B5 (CC2) | 5.1 kohm to ground each | The contacts: USBC. The value: CC page 10, "Rd (5.1k ± 10%)". **The USB Type-C standard itself was not read** |
| A6, B6 (D+); A7, B7 (D-) | USB_DP, USB_DM | USBC, pin table ("Dp1", "Dp2", "Dn1", "Dn2") |
| A8, B8 (SBU) | open | USBC |
| TPD4E1U06DBV: 1 D1+, 2 GND, 3 D2+, 4 D2-, 5 NC, 6 D1- | USB_DP, GND, USB_CC2, USB_CC1, open, USB_DM | ESD page 3. The four diodes are alike; which guards which is ours. 0.8 pF a line: page 1. Working voltage 5.5 V: page 5 |
| TLV73333PDBV: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT | +5V_USB, GND, +5V_USB, open, +3V3_USB | LDO page 4. 300 mA, input to 5.5 V: pages 1 and 6. Within 1.4 %: page 6. 218.6 C/W: page 5. "Do not force the output voltage to exceed the input voltage": page 14 |
| TPS2116DRL: 1 GND, 2 and 7 VOUT, 3 VIN1, 4 PR1, 5 MODE, 6 VIN2, 8 ST | GND, +3V3, +3V3_USB, divider, +3V3_USB, +3V3_BUCK, open | MUX page 3. Priority mode (MODE to VIN1, PR1 from VIN1 through a divider): pages 10 and 12. PR1 reference 0.92 to 1.08 V: page 6. With MODE and PR1 low the higher input is passed on: page 12. Blocks current flowing back: page 11. 40 mohm: page 6 |
| SN74LVC1G14 (the lock-out's inverter) | USB_SENSE in, USB_ABSENT out, on +3V3 | Input to 5.5 V whatever its supply: INV pages 1 and 6. Rising threshold at most 1.87 V at 3 V and 3.33 V at 5.5 V: page 7 |
| Six resistors between the bridge and the flash's lines | 1 kohm, and 2.2 kohm in the flash's data-out line | No reference, design decision. The limits they are checked against: FLASH page 61 (low below 0.3 x VCC); UP page 34 (low below 0.8 V; 8 mA); FT page 40 (16 mA) |

### Footprints of the new parts

| Part | Footprint | Maker's drawing |
|---|---|---|
| FT232HQ | `QFN-48-1EP_8x8mm_P0.5mm_EP6.2x6.2mm_FTDI_FT232HQ` (ours) | FT page 49, figure 8.1 (outline only): body 8.00, pitch 0.50, terminal 0.50 to 0.60 long and 0.20 to 0.30 wide, centre pad 6.15 to 6.25. **FTDI gives no land pattern.** Lands 0.80 x 0.25: the longest terminal plus a 0.2 mm toe, as wide as a middling terminal (design decision) |
| TPS2116 (DRL) | `TI_DRL0008A_SOT-5X3-8_1.2x2.1mm_P0.5mm` (ours) | TI DRL0008A, 4224486/G, MUX page 23: lands 0.67 x 0.3, pitch 0.5, rows 1.48 centre to centre |
| TPD4E1U06 (DBV, 6 pins) | `TI_DBV0006A_SOT-23-6`, already in use | The same drawing, 4214840/G, ESD page 19 |
| TLV73333P (DBV, 5 pins) | `TI_DBV0005A_SOT-23-5`, already in use | LDO page 37 |
| USB4105-GF-A | KiCad's `USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal` | USBC, "Recommended PCB Layout". KiCad's footprint was compared with the drawing number by number and agrees; `check.py` holds the drawing's numbers and tests them on the board, with the board's edge 2.60 mm behind the rear shell slots |
| Ferrite beads | KiCad's 0603 inductor footprint | No part number chosen |

### No reference, design decision (the USB block)

- Powering the bridge from the cable alone, and a resistor in each line
  to the flash instead of a buffer chip.
- The resistor values (1 kohm, 2.2 kohm); the 20 pF used for their speed.
- The lock-out's divider (10 kohm over 47 kohm) and its 100 nF.
- The supply switch-over's threshold (18 kohm over 10 kohm, 2.8 V), its
  4.7 uF output capacitor, and leaving its ST pin open.
- The cable's supply taking priority over the battery's regulator.
- The oscillator on the USB regulator's 3.3 V, not the bridge's own.
- The socket's shell joined straight to ground (FTDI's figure has 0 ohm).
- No memory chip (EEPROM) for the bridge.

### Not read, not found, or unverified

- **What the bridge's pins do when the chip has no supply** while the
  FPGA drives the flash's lines (the normal case on battery power). FTDI
  says the pins tolerate 5 V (pages 40 and 41) and nothing about no
  supply. The resistors limit the current to 3.3 mA.
- **What the gate driver does with 3.3 V on its logic pins and VREF but no
  battery** (the case on USB power alone). Its absolute maximum for those
  pins is 5.75 V with no condition on the supply (DRV page 10); nothing
  more is stated.
- The USB Type-C standard and the USB 2.0 standard themselves. The 4.4 V
  "weak cable" figure in `failsafe.py` is from memory of the standard:
  unverified.
- The bridge's current as a maximum: FTDI gives 24 mA for the core with no
  maximum, and 60 mA at most for the transceiver (pages 40 and 41).
- Whether the oscillator's output, 90 % of its supply at least (2.93 V at
  the regulator's lowest), meets the bridge's "OSCI Vin 2.97 V" minimum
  (page 46). By 0.04 V it does not, read strictly.
- The ferrite beads: no part chosen, so no datasheet.
- The track impedance of D+ and D-: not controlled, not calculated.

## The full-feature blocks (added 2026-11-29)

Every feature still open on the board, added on the owner's request of 2026-11-29 ("please add all remaining
features"), with the FPGA changed to a Lattice ECP5 for more logic (decisions.md, 33). The owner allowed going online
to fetch datasheets that day. TI's and Lattice's files came by plain download; Microchip's, TDK's, Littelfuse's came
through a headless Firefox (Ubuntu's own, driven by Selenium from Ubuntu's archive), which only opened the makers' pages
and saved their PDFs: no form was filled, no terms accepted. The files are kept outside the project
(~/.cache/foc-datasheets) and were read as text (pdftotext) or as rendered pages. Four helpers read most of them and
wrote the pin tables and notes; the figures that decide a value were then checked by Claude in the PDFs (the lines in
blocks.py, failsafe.py and usbpower.py, and every entry marked "checked" below). Page numbers are PDF pages; for these
documents they equal the printed ones.

### Documents

| Tag | Part | Document | Revision | SHA-256 (first 16) |
|---|---|---|---|---|
| DS | Lattice ECP5 (LFE5U-25F/-45F) | FPGA-DS-02012 data sheet | 3.4, Sep. 2025 | 26570f8bb2b80012 |
| HC | Lattice ECP5 | FPGA-TN-02038 hardware checklist | 2.1 | 7b32b411d44a9b58 |
| CFG | Lattice ECP5 | FPGA-TN-02039 sysCONFIG guide | 2.6 | ec48c3ab291485b2 |
| CLK | Lattice ECP5 | FPGA-TN-02200 sysCLOCK guide | 1.4 | 382c36a2676c1354 |
| PWR | Lattice ECP5 | FPGA-TN-02210 power guide | 1.4 | dda61d1f808612a9 |
| PKG | Lattice caBGA256 | FPGA-DS-02053 package diagrams | 8.8 | 9e8224ab72a438ee |
| PCB | Lattice BGA lands | FPGA-TN-02024 BGA layout guide | 5.7 | 41db3a8780e5f995 |
| PIN | Lattice ECP5U-25 pinout (CSV) | FPGA-SC-02033 | 2.0, Sep. 2021 | b7ed83dc233a8c34 |
| MIG | Lattice caBGA256 migration (CSV) | (no number) | 2.0, Mar. 2018 | a3c45869b3920ac4 |
| OFL | openFPGALoader, cable list and Lattice notes | src/cable.hpp, src/ftdiJtagMPSSE.cpp, doc/vendors/lattice.rst at tag v0.13.1 (the version Ubuntu packages) | v0.13.1 | 3dab32504431fd16, 2e161250f8d4868d, e8b537f5f27b1833 |
| SW | TI TPS4811-Q1 | SLUSEE5E | E, Apr. 2026 | 3cfe41fef1407b85 |
| BK12 | TI LM5164 | its datasheet (SNVSB11-series) | as downloaded 2026-11-29 | cce03619fbe13951 |
| BK5 | TI TPS62933 | its datasheet | as downloaded | 16ec2eac43c7374e |
| BK3 | TI TLV62569 | SLVSDG1C | C | 1ba6f55dfe678d06 |
| LDO | TI TLV733P (here TLV73325P) | SBVS235C | C, July 2019 | 5af1ef361f574c01 |
| MUX | TI TPS2116 | SLVSFG1A | A, May 2021 | 5babd88afb84e2e6 |
| LIM | TI TPS2553 | its datasheet | as downloaded | b6a2d18ce02fb21e |
| RX, TX | TI AM26LV32E, AM26LV31E | SLLS849E and its driver twin | E | 2e3c8f022c192972, d65bbb838129672a |
| ADC24 | TI ADS1220 | its datasheet | as downloaded | 218e25810febc1d7 |
| CANESD | TI ESD2CAN24-Q1 | SLVSFW5D | D, Mar. 2026 | 1ea6aa251e2334e2 |
| CMP | TI LM339LV (in the TL331LV family sheet) | its datasheet | as downloaded | 5c9acdfda744a95c |
| FF, AND, OR | TI SN74LVC1G74, 1G08, 1G32 | their datasheets | as downloaded | e46a5a867fec7422, ee55a40d4814fbc3, 58f445df950a0143 |
| GD | TI UCC27524 | its datasheet | as downloaded | c6d6c5d4f20a8272 |
| QB | TI CSD19538Q3A | SLPS494 | as downloaded | 17deeae3d6d52e19 |
| Q | TI CSD19536KTT (read again for its safe area) | SLPS540C | C | 19e1a9660fac8577 |
| ADC | TI ADS7038 (read again for its input-high level) | SBAS979C | C | 0197fc134bb87990 |
| DRV | TI DRV8353 (read again for its unused regulator) | SLVSDY6A | A | 8bb3a1d29ec9ea07 |
| ID | Microchip 24AA025E48 | DS20002124K | K, Aug. 2023 | b1affadbc4fc774a |
| IMU | TDK ICM-42688-P | DS-000347 | 1.9, Nov. 2024 | 9c6b57b0a2e45cf0 |
| FUSE | Littelfuse 456SDE | 456SDE series datasheet | as downloaded 2026-11-29 | 417b7b0b6e555318 |
| TVS | Littelfuse SMBJ series | SMBJ datasheet | as downloaded | d7df155be4b1f612 |
| SRN, SRP70, SRP40 | Bourns SRN8040TA, SRP7028A, SRP4020TA | their datasheets | as downloaded | 77ebfdb7695a8c99, 64bc2dfa9faf2ade, 601b2bd60f01531d |
| GH, XH | JST GH and XH connectors | eGH.pdf, eXH.pdf | as downloaded | b1dcb317b6b9a4fb, 9426b136902f1190 |

### Connections, part by part

Each part's pins and their nets are in its pin table (channel/pins/) and in circuit.py, where the comment above each
part says which page each connection rests on. This table gathers them.

| Part | Pins and what they connect to | Where it was read |
|---|---|---|
| LFE5U-45F (symbol from the -25F's table) | All 256 balls: [pins/LFE5U-25F-BG256.csv](channel/pins/LFE5U-25F-BG256.csv); banks in its -banks.csv. Supplies: VCC (6 balls) +1V1, VCCAUX (2) +2V5_AUX, VCCIO0 to 8 (13) +3V3, GND (27) | PIN, CABGA256 column; DS p51 table 3.2 (ranges); DS p98 (counts). -25F and -45F the same on every power, configuration and JTAG ball: MIG, compared by script |
| ECP5 configuration | CFG_2 R10 and CFG_0 N10 to ground, CFG_1 P10 4.7 kohm up (master SPI, 010); PROGRAMN R9, INITN T9, DONE P9 each 4.7 kohm up; MCLK N9 through 22 ohm, 1 kohm up at the flash; CSSPIN N8 4.7 kohm up; MOSI T8, MISO T7 10 kohm up | CFG p15 table 4.6, p14 notes 2 and 4, p17 to p19; HC p15 tables 6.1 to 6.3, p16 to p18 figures 6.1 to 6.3 |
| ECP5 JTAG | TCK T10 10 kohm down; TMS T11, TDI R11, TDO M10 10 kohm up. HC asks 4.7 kohm: see decisions 33 row h | DS p48 (on VCCIO8); HC p15 table 6.1 |
| ECP5 clock | 12 MHz into A7 (PCLKT0_0) | DS p93; HC p23; CLK p16 (a PCLK input may feed a PLL); DS p72 table 3.23 (PLL limits) |
| ECP5 inputs and outputs | as FPGA_BALLS in circuit.py; inputs from other chips only on banks 0, 1, 8 | DS p52 section 3.6 and p53 table 3.5 (hot socketing). Pins pulled down while configuring, 30 to 150 uA: DS p53, p54 table 3.7, p93 (checked) |
| ECP5 decoupling | 100 nF per supply ball, 3 x 10 uF core, bead + 10 uF VCCAUX, 10 uF per bank | HC p10 table 3.1, p11 figure 3.1, p12 table 3.2 |
| ECP5 input levels | LVCMOS33 low below 0.8 V, high above 2.0 V | DS p57 (checked) |
| TPS48111LQDGXRQ1 | VS (20) via 100 ohm and 1 uF; CS+ (18) via RSET 100 ohm and ISCP (19) via 3.4 kohm, both from the shunt's battery side; CS- (17) its other side; SRC (13) VBUS; PU (15)/PD (14) gate with 100 kohm, 10 ohm and 47 nF; BST (12) 1 uF to SRC; EN/UVLO (1) and INP (3) from ON_REQ through 1 kohm; INP_G (2) and DIODE (10) to ground; G (11) open; IWRN (8) 31.6 kohm; TMR (9) 68 nF; IMON (7) 8.87 kohm; FLT_I (5), FLT_T (4) 10 kohm up | SW p5 and p6 (pins); p29 figure 9-1 (wiring, checked as a rendered page); p30, p31 eq. 16, 17, 20; p20 figure 8-6 and eq. 3 (gentle start); p22 eq. 6, 7, 9, 11, 12; p8, p9 (thresholds); p39 table 9-3; p7 (ratings). Reverse battery beyond its ratings: p7 |
| LM5164DDAR | VIN (2) and EN/UVLO (3) VBUS; RON (4) 100 kohm; FB (5) 453/49.9 kohm with 453 kohm, 3.3 nF and 56 pF ripple injection; BST (7) 2.2 nF to SW (8); PGOOD (6) open; EP (9) ground | BK12 p3 (pins); p4, p5, p6 (ratings, reference, limits); p12 eq. 10 to 12; p14; p16 figure 7-1 and p17 table 7-1 (TI's 12 V design); p18, p19 (ripple, inductor) |
| TPS62933DRLR | VIN (3) +12V; EN (2) open; RT (1) open (500 kHz); SS (7) 33 nF; FB (8) 53.6/10.2 kohm; BST (6) 100 nF to SW (5) | BK5 p3 (pins); p6, p7; p19 to p21 (eq. 1, 2, 6); p29, p32 table 10-2 |
| TLV62569PDDCR x 2 | 3.3 V: VIN (4) and EN (1) +5V, FB (6) 453/100 kohm with 6.8 pF, PG (5) 100 kohm up; 1.1 V: EN from PG_3V3, FB 100/120 kohm, PG open | BK3 p3 (pins); p4 (VFB, EN, PG); p9 eq. 2 and table 4; p10 |
| TLV73325PDBVR | IN +3V3, EN PG_3V3, OUT +2V5 | LDO p4 (pins), p6 (accuracy, dropout, EN), p27 (part exists) |
| TPS2116DRLR x 2 | the 5 V one: priority mode (MODE to VIN1, PR1 300/100 kohm from VIN1); the sensor one: manual mode (MODE 100 kohm up, PR1 from the FPGA, 100 kohm down) | MUX p3, p6, p10 (truth table), p11, p12 |
| TPS2553DBVR | IN SENS_RAW, EN SENS_ON (100 kohm down), ILIM 47.5 kohm, FAULT 10 kohm up | LIM p4 (pins), p5 to p7, p15, p16 eq. 1 to 3 |
| AM26LV32EIPWR x 2 | 1A/1B..3A/3B the encoder pairs, 4A/4B open; G to +3V3, G_N to ground | RX p3 (pins), p5 (levels), p2 and p9 (fail-safe for open inputs only) |
| AM26LV31EIPWR | 1A, 2A from the FPGA; 1Y/1Z, 2Y/2Z to the connectors; 3A, 4A to ground | TX p3 (pins), p5 |
| ADS1220IPWR | AIN1/AIN2 the bridge, REFP0 BRIDGE_EXC, REFN0 ground, AIN0, AIN3, CLK to ground, SPI to the sensor bus | ADC24 p3 (pins), p8 (levels), p62 (the bridge example) |
| ICM-42688-P | pins 1, 12, 13, 14 SPI; 4, 9 interrupts (10 kohm up); 5, 8 +3V3; 7 and 11 ground; 2, 3, 10 open | IMU p20 table 10, p21 figures 6 and 7, p22 (capacitors), p65 (interrupts open drain after reset), p14 (levels) |
| 24AA025E48T-E/OT | SCL, SDA (4.7 kohm up), A0 and A1 to ground, VCC +3V3 | ID p6 table 2-1 and section 2.1, p9, p14 |
| ESD2CAN24DBZRQ1 | 1 CANH, 2 CANL, 3 GND_F | CANESD p3 |
| LM339LVPWR x 2 | as circuit.py (trip and over-voltage); outputs open drain | CMP p5 (pins), p12 (range, offset, VOL), p19 (pull-up 0.1 to 1 mA), p20 (inputs) |
| SN74LVC1G74DCTR | CLK TRIP_RESET (10 kohm down), D ground, PRE_N OC_N_CLEAN, CLR_N +3V3, Q TRIP, Q_N TRIP_OK | FF p3 (pins), p10 (function table) |
| SN74LVC1G08DBVR x 2, SN74LVC1G32DBVR | as circuit.py | AND/OR p3 (pins), p5 (input edges), p4 (Ioff, output with no supply) |
| UCC27524DR | VDD +12V; INA CHOP_IN, INB BRAKE_PWM; ENA, ENB to +3V3; OUTA through 4.7 ohm, OUTB to the brake MOSFET | GD p3 (pins), p6 (input levels), p7 (pull-ups and pull-downs), p16 |
| CSD19538Q3A | 1 to 3 source, 4 gate, 5 to 9 drain | QB p1, p3, p11 (land) |
| CSD19536KTT x 4 more | as the bridge's; gate of the reverse one from 1 Mohm over 330 kohm (VGS +-20 V) | Q p1, p3, p6 figure 4-10 (safe area, read by eye). None since 2026-11-30: the battery switch is an IPB020N10N5LF and the other three are IPB027N10N5s (below) |
| DRV8353RS, its regulator | RT/SD, FB, RCL to ground; SW, BST open; VIN and VCC keep their capacitors | DRV p49 section 8.3.5.2.5 and figure 53; p17; p10; p48. Unused-pin advice: NOT FOUND |
| 0456050.DRSDE fuse | BATT_P, BATT_F | FUSE p1 (ratings), p2 (curves, read by eye), p3 (lands, copper advice) |
| SMBJ58A | cathode BATT_F, anode ground | TVS p3 (58 V, 64.4 to 71.2 V, 93.6 V at 6.5 A) |
| Inductors | SRN8040TA-680M (12 V), SRP7028A-6R8M (5 V), SRP4020TA-2R2M (3.3 and 1.1 V) | SRN p1, SRP70 p1, SRP40 p1 (ratings, lands) |
| JST GH (BM..B-GHS-TBT), XH (S3B-XH-SM4-TB) | as circuit.py | GH p1: 1 A, 50 V; XH p1: 3 A, 250 V |
| FT232HQ, since 2026-11-29 | ADBUS0 TCK, ADBUS1 TDI, ADBUS2 TDO, ADBUS3 TMS (through 470 ohm); ADBUS4 to 7 and ACBUS open | OFL cable.hpp line 111, ftdiJtagMPSSE.cpp lines 92 and 93; FT p9 (MPSSE column). The rows for ADBUS4, 6, 7 in "The USB block" above no longer apply |

### No reference, design decision (the full-feature blocks)

All listed for the owner in decisions.md, 33. Chiefly: the reverse MOSFET's gate divider; the button's dividers; the
chopper's levels (57.4 / 55.4 V); the trip's levels (+-80 A); the 470 ohm and 10 kohm on the JTAG lines (HC asks
4.7 kohm); every "allowance" in blocks.py's load sum; the 1 kohm in the expansion lines; the encoder inputs' bias; the
force input's filter; the identity chip's pull-ups (2 kohm in ID p6 for 400 kHz).

### Not read, not found, or unverified

- What the TPS4811 does with braking current (negative across its shunt): not stated.
- The FT232H's pins with no supply (as before).
- The TLV62569's minimum on-time at 1.1 V out of 5 V: not given.
- The SN74LVC1G74's state at power-up: not given.
- TDK gives no land pattern for the ICM-42688-P; KiCad's LGA-14 is used (its pad centres match IMU p54).
- The ECP5's working current: only Lattice's Diamond power calculator gives it, and Diamond is not open source.
- openFPGALoader's JTAG clock for an FT232H: assumed 6 MHz, not read.
- The USB standard (as before), the TVS's behaviour at plug-in (not simulated), a battery's short-circuit current.

## The audit fixes (added 2026-12-06)

The audit of 2026-12-06 (reviews/full-audit-2026-12-06.md) found faults in the circuit; the owner asked for every one
to be fixed. This section logs the parts those fixes add and the connections they change. What each fix is, and why,
is in reviews/audit-fixes-2026-12-06.md and beside each part in channel/circuit.py.

How the documents were fetched: TI's by plain download. Nexperia's site refused that, so its two came through headless
Firefox (the owner's go-ahead of 2026-11-29): the pages were only opened and the PDFs saved; no form, no terms.
**FTDI's datasheet could not be fetched:** its site answered with a robot check ("Just a moment..."), which is not
bypassed. Nothing about the FT232H is newly verified here. The files are in `~/.cache/foc-datasheets/audit-2026-12-06`
and were read as text (pdftotext). Page numbers are PDF pages.

### Documents

| Tag | Part | Document | Revision | SHA-256 (first 16) |
|---|---|---|---|---|
| SW1 | Nexperia BAS16 (switching diode, SOT23) | "BAS16 series" product data sheet | Rev. 6, 24 September 2014 | 07b89f7a98208f4c |
| ZD | Nexperia BZX84-C15, BZX84-C5V1 (Zener diodes, SOT23) | "BZX84 series" product data sheet | Rev. 7, 1 January 2023 | e6278027e055c1b0 |
| ISO | TI ISO7763 | SLLSER1H | H, January 2024 | fc874e117ffefc48 |
| AND2 | TI SN74LVC2G08 | SCES198N | N, December 2015 | 75dff6a7b9ba9888 |
| INV | TI SN74LVC1G14 | SCES218AA | AA, October 2025 | 744dfc4231654ba6 |
| AMP | TI INA240 | SBOS662C | C, December 2021 | 0ed9568bacb908c3 |
| CAN | TI TCAN1044A-Q1 | SLLSFJ3D | D, October 2024 | 772463ba2db13b7d |
| OSC | ECS-2520MV | no number; footer "Rev. 2026" | the same file as in "The FPGA block" | 386c37290564facd |

The others cited below (TPS2116, TPS4811-Q1, DRV8353, LM339LV, ADS7038, SN74LVC1G08, SN74LVC1G74, the SMBJ series, the
456SDE fuse, the Infineon MOSFETs, Lattice's documents) are the files already listed in "The full-feature blocks".

### Connections, part by part

| Part | Pins and what they connect to | Where it was read |
|---|---|---|
| BAS16, "power hold diode" | 1 anode: HOLD_OUT (the hold gate's output). 3 cathode: ON_REQ. 2: not connected | SW1 p2 table 3 (pins). 100 V reverse (p2); forward 0.715 V at most at 1 mA, 0.855 V at 10 mA (p6); leakage 30 nA at 25 V, 30 uA at 25 V and 150 C (p6). **checked** |
| SN74LVC1G08, "power hold gate" | output Y now HOLD_OUT, not ON_REQ | Its output drives both ways ("balanced CMOS push-pull outputs", AND p10 section 7.3.1): that was the fault. With no supply the output may be at up to 6.5 V (p4) and leaks 10 uA at most (Ioff, p6). **checked** |
| BZX84-C15, "reverse MOSFET gate clamp" | 3 cathode: REV_GATE. 1 anode: GND (the MOSFET's source) | ZD p2 table 2 (pins); p6: 13.8 to 15.6 V at 5 mA, leakage 0.05 uA at 10.5 V; p4: 250 mW. The MOSFET's gate limit is +-20 V (IFX p3). **checked** |
| LM339LV, comparator 4 of "trip comparators 2" | IN4- OV_SENSE (the bus x 10 / 334), IN4+ OV_TRIP_REF (3.3 V x 12.1 / 22.1), OUT4 joined to OC_N | CMP p6: inputs from -0.1 V to 5.6 V; p8: common-mode range ground to supply; open-drain outputs may be joined (as the other six). Until 2026-12-06 this comparator was spare (IN4+ ground, IN4- 3.3 V, its own pull-up) |
| SN74LVC2G08 x 3, "trip gates A, B, C" | 1A INH_x and 2A INL_x (from the FPGA), 1B and 2B TRIP_OK, 1Y DRV_INH_x and 2Y DRV_INL_x (to the gate driver), VCC +3V3, GND | AND2 p1: 4.7 ns at most at 3.3 V, Ioff; p5: inputs want edges faster than 10 ns/V (both are logic outputs); p6: Ioff 10 uA. Pin numbers as the two "enable gates" (logged in "The FPGA block") |
| DRV8353RS, INHx and INLx | now DRV_INH_x and DRV_INL_x (from the trip gates) | DRV p12: 100 kohm pull-down inside each; tPD 200 ns typical from a command to the gate output; tSLEEP 1 ms. p10: VM 80 V and VDRAIN 102 V absolute maximum. **checked** |
| SN74LVC1G14 x 3, "Hall A, B, C Schmitt inverter" | A HALL_x_F (after 1 kohm and 1 nF), Y HALL_x_N (to the FPGA, balls B12, B11, B10), VCC +3V3, GND | INV p6: input 0 to 5.5 V whatever the supply; p5: 6.5 V absolute maximum; p1: 4.6 ns at most at 3.3 V. Pins as the other six of this part on the board |
| TPS2116, "5 V switch-over" | ST (pin 8) now USB_POWERED, with 10 kohm to +3V3 | MUX p3: "Open drain status pin. Pulled low when VIN1 is not being used"; p11: high (let go) while VIN1 powers the output, low for VIN2, for both off and in thermal shutdown; p6: 0.1 V at 1 mA. **checked** |
| ECS-2520MV-120-DN, the bridge's oscillator | pad 1 (tri-state) now USB_POWERED, not +3V3. Vdd still +3V3 | OSC p1: pad 1 at 0.7 x Vdd or more, or open: output active; at 0.3 x Vdd or less: high impedance. 6 mA at most at 3.3 V below 19 MHz. **checked** (This replaces the entry in "The USB block" that says the oscillator is on +3V3_USB: that rail went on 2026-11-29.) |
| ADS7038 x 2 | AVDD now +3V3_ADC: +3V3 through 2.2 ohm, with the two 1 uF AVDD capacitors | ADC p3: AVDD is "also used as the reference voltage"; p6: 455 uA typical, 550 uA at most, at full rate. **checked** |
| 41.2 kohm x 8 and 3.3 kohm x 4 | each voltage divider (bus, three phases): two 41.2 kohm in series over 3.3 kohm | Vishay doc 20035 p2: 75 V across an 0603 (as bom.md, problem 5). The values: design decision |
| JST GH 5-pin x 2 (BM05B-GHS-TBT), "CAN connector 1, 2" | 1 +5V_F, 2 GND_F, 3 CANH, 4 CANL, 5 RUN_F_IN, shell GND_F | GH p1 (keyed, locking, 50 V class): the same family as the tip, Hall, limit, encoder and force connectors |
| BZX84-C5V1, "stop line clamp" | 3 cathode: RUN_F (the isolator's INB). 1 anode: GND_F | ZD p5: 4.8 to 5.4 V at 5 mA; leakage 2 uA at 2 V. ISO p6: an input may be at -0.5 V to its supply + 0.5 V; supply 6 V at most. ISO p7: reads high from 0.7 x its supply |
| SMBJ5.0A, "logic supply surge diode" | 1 cathode: +5V_F. 2 anode: GND_F | TVS p3: stands off 5.0 V (800 uA leakage), starts at 6.40 to 7.00 V (10 mA), 9.2 V at 65.3 A |
| INA240A1 x 3 | unchanged | AMP p5: output swings to within 0.2 V of its supply and 10 mV of ground, worst case; p1: gains made are 20, 50, 100, 200. Used by blocks.py 7f to show why gain 20 stays |
| TPS48111 | unchanged; the button's dividers are 300 kohm and 560 kohm (were 620 kohm each) | SW p9: INP high from 2.0 V at most, low to 0.8 V at least; p8: EN falling 0.3 to 0.9 V; p7: EN/UVLO 15 V recommended, 20 V absolute, CS+ to CS- +-0.3 V; p5: "INP has an internal pull-down to GND", strength not given. **checked** |

### No reference, design decision (the audit fixes)

All listed for the owner in decisions.md, 35. Chiefly: the over-voltage trip's level (60.3 V); the button's new
divider values; the 2.2 ohm of the converters' reference filter; the 4.7 kohm in the stop line; six mounting holes of
3.2 mm and the 3.6 mm kept clear round each; which nets have test points; three alignment marks; the hand-laid links
at the battery switch controller; the distances asked for in test_audit.py.

### Not read, not found, or unverified (the audit fixes)

- **FTDI's FT232H datasheet could not be fetched** (robot check). What its OSCI pin tolerates with no supply is still
  not verified; the oscillator's output is now off on battery power so that the answer does not matter.
- The BZX84-C15's current between 10.5 V (where its leakage is given) and 13.8 V (where it may start): not given. A
  full battery puts 12.5 V on the gate.
- The BZX84-C5V1's current at 3.5 to 4.8 V: only 2 uA at 2 V is given. The stop line needs it under 0.3 mA at 3.5 V.
- The strength of the pull-down inside the TPS4811's INP pin: not given.
- What the TPS4811's current monitor reads with the current reversed (braking): not given. Its pins are within their
  limits either way.
- The SN74LVC1G74's delay from PRE to Q on its own: only one general figure (5.9 ns) is given.
- The DRV8353's delay from a command to its gate output has a typical figure only (200 ns), no maximum.
- Nexperia's own land pattern for SOT23 was not compared with the footprint used (TI's DBZ, drawn for the same
  JEDEC outline).
- No fabricator's stack-up or copper weight has been read. Every copper figure in powerpaths.py is still assumed.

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

### ISO7760F (the six switch commands): all 16 pins (NOT ON THE BOARD since 2026-11-28: one ISO7763 replaced all three)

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

### ISO7761F and ISO7761 (no F): all 16 pins of each (NOT ON THE BOARD since 2026-11-28)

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

### IPB027N10N5, all nine (since 2026-11-30, decisions.md 34)

The six in the bridge, the reverse-battery MOSFET (Q, "entry") and the
brake resistor's two (Q, "chopper"). Document IFX above; pages are PDF
pages.

| Pin | Name | Nets | Datasheet says | Where |
|---|---|---|---|---|
| 1 | G | GH_x, GL_x; REV_GATE; CHOP_G; CHOP_D (the freewheel one, gate to source) | Gate, pin 1 | IFX page 1, the pin picture and symbol |
| 2 (the tab) | D | VBUS, PH_x; BATT_N; CHOP_D; VBUS | Drain, "Pin 2, Tab". Pin 2 is a cut-short centre lead with no land: the outline lists N = 2 leads | IFX page 1; page 10 |
| 3 | S | PH_x, GND; GND; GND; CHOP_D | Source, pin 3 | IFX page 1 |

The generic KiCad symbol numbers G 1, D 2, S 3, as page 1 does.

| Fact | Where |
|---|---|
| 100 V; ±20 V on the gate; junction −55 to 175 °C | IFX page 3, table 2 (page 4 for 100 V) |
| 2.4 mΩ typical, 2.7 mΩ most, 10 V gate, 100 A; 2.8 / 3.5 mΩ at 6 V, 50 A; threshold 2.2 / 3.0 / 3.8 V at 184 µA; gate resistance 1.2 / 1.8 Ω | IFX page 4, table 4 |
| Ciss 7920 / 10300 pF, Coss 1210 / 1570, Crss 53 / 93, at 50 V | IFX page 4, table 5 |
| Qgs 37 nC, Qgd 23 / 34, Qg 112 / 139 (0 to 10 V), plateau 4.6 V, Qoss 142 / 189; all at 50 V, 100 A; "defined by design, not subject to production test" | IFX page 4, table 6 |
| Body diode 0.92 / 1.2 V at 100 A; Qrr 166 / 332 nC | IFX page 5, table 7 |
| 0.4 °C/W typical, 0.6 most, junction to case | IFX page 3, table 3 |
| Pulsed drain current 664 A ("see diagram 3") | IFX page 3, table 2 |
| Safe area at 50 V, 25 °C case: about 0.3 A held, 0.9 A for 10 ms, 3 A for 1 ms. Too small for the battery switch, which is an IPB020N10N5LF (below) | IFX page 6, diagram 3, read by eye from the page drawn at 400 dpi |
| On-resistance against temperature, "max" curve: 2.70, 3.47, 4.45, 5.04, 5.69 mΩ at 25, 75, 125, 150, 175 °C (1.65 times at 125 °C); "typ" curve 2.41, 3.00, 3.74, 4.17, 4.62 | IFX page 8, diagram 9, read by finding the lines' pixels on the page drawn at 150 dpi |
| Threshold against temperature, typical at 184 µA: 3.00, 2.12, 1.81, 1.45 V at 25, 125, 150, 175 °C | IFX page 8, diagram 10, read the same way |
| Single-pulse thermal impedance, as a share of 0.6 °C/W: 0.26 at 1 ms, 0.52 at 10 ms, 0.95 at 100 ms, 1.0 at 1 s | IFX page 6, diagram 4, read the same way at 300 dpi |
| Gate voltage rises in a straight line to the plateau, so charge to the 3.0 V threshold is about 37 × 3.0 / 4.6 = 24 nC (no table gives it) | IFX page 9, diagram 14 |
| Footprint: tab land 9.30 to 9.50 by 10.70 to 10.90 mm (F2, F4), lead lands 4.50 to 4.70 by 1.25 to 1.45 (F3, F6), 3.65 to 3.85 between them (F5), 16.05 to 16.25 overall (F1); body 8.51 to 9.45 by 9.80 to 10.31, 4.30 to 4.57 high; lead tip to body end 14.61 to 15.88. The middle of each range is used. No stencil is given: the paste is a design decision | IFX page 10, figure 1 (drawing Z8B00003324, revision 01). Used in [channel/footprints.py](channel/footprints.py), typed again in `check.py` section 6 |

### IPB020N10N5LF, the battery switch (since 2026-11-30, decisions.md 34)

Document IFXLF above; pages are PDF pages.

| Pin | Name | Net | Datasheet says | Where |
|---|---|---|---|---|
| 1 | G | SW_GATE | Gate, pin 1 | IFXLF page 1, the pin picture and symbol |
| 2 (the tab) | D | BATT_S | Drain, "Pin 2, Tab"; pin 2 is a cut-short lead with no land (N = 2) | IFXLF page 1; page 10 |
| 3 | S | VBUS | Source, pin 3 | IFXLF page 1 |

| Fact | Where |
|---|---|
| 100 V; ±20 V on the gate; junction −55 to 150 °C; 0.25 / 0.4 °C/W junction to case | IFXLF page 3 |
| 1.8 / 2.0 mΩ at 10 V, 100 A; threshold 2.5 / 3.3 / 4.1 V at 270 µA | IFXLF page 4 |
| Qg 195 nC and Qgd 141 nC typical, at 50 V and 180 A; no maximum given | IFXLF page 4 |
| Safe area at 50 V, case 25 °C: about 5.1 A held, 13.4 A for 10 ms, 25.6 A for 1 ms | IFXLF page 6, diagram 3, read by finding the lines' pixels on the page drawn at 300 dpi |
| On-resistance against temperature, normalised to 25 °C (one typical curve, no max curve): 1.25 at 75 °C, 1.54 at 125 °C, 1.71 at 150 °C. Used by `switchheat.py` | IFXLF page 8, diagram 9, read the same way at 150 dpi |
| Junction to ambient 62 K/W on a minimal footprint, 40 K/W on 6 cm² of copper (for comparison; not used) | IFXLF page 3 |
| Package drawing Z8B00003324 revision 01, the same numbers as the IPB027N10N5's (F1 to F6, D, E, H) | IFXLF page 10 |

### CSD19536KTT (the bridge's six and then the battery switch, 2026-11-27 to 2026-11-30)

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

## MOSFET candidates (added 2026-11-30)

Twenty-four 100 V MOSFETs were read as cheaper candidates for the
CSD19536KTT. One, the IPB027N10N5, is now on the board (its pins are
logged above, "IPB027N10N5, all nine"); the others are not in
`circuit.py`, so they have no connection to log. Their documents (LCSC's copies, with revision and SHA-256)
are listed in
[docs/research/mosfet-alternatives.md](../docs/research/mosfet-alternatives.md).
The page for each figure used is in
[mosfet_alternatives.py](../docs/research/mosfet_alternatives.py). If
one is chosen, its pins and the pages they come from go into this log
like any other part's.

## Read again on 2026-12-09, on a new machine

The files read before were kept in `~/.cache/foc-datasheets` on the last machine and did not come with the project.
They are now kept in `docs/datasheets/` (out of git). The owner, 2026-12-09: datasheets may be downloaded without asking.

| Part | Document | Revision | First 16 of SHA-256 | Read for |
|---|---|---|---|---|
| DRV8353 | SLVSDY6A | A (the same file as above: the hash matches) | 8bb3a1d29ec9ea07 | The command modes: page 30, tables 1 and 2; page 59 (PWM_MODE); the driver's own pause between switches, pages 36 to 37 |
| ADS7038 | SBAS979C | C, September 2024 | 0197fc134bb87990 | Channels as digital inputs or outputs: pages 1, 3; levels, page 6; a register write is one 24-bit frame, page 23; registers, page 30 |
| SN74LVC595A | as downloaded | not read | 7f1841efc14c80c7 | Fetched as a candidate expander; not needed, since the ADS7038 has the pins. Nothing is cited from it |
| Sipeed Tang Primer 25K (the FPGA module) | "Tang Primer 25K Specification v1.0", from a distributor's copy (akizukidenshi.com), not Sipeed's own page | v1.0, 2023-09-15, board version 52300 | f0676232cbd32e3e | Pins: section 3, counted by script (75; 8 with a configuration role; 17 fixed at 3.3 V, 58 on VCCIO0/1, 2/3, 6/7). Supply 3.6 to 5.5 V and connector part numbers: sections 1.2, 1.4. Supply current: NOT GIVEN |
| SN74LVC1G66 | SCES323R | R, September 2025 | fd95264bb45c277a | The control input's high level, 0.7 x VCC (page 6) and its current (page 7), for driving it from an ADS7038 channel: `dual/circuit.py`, "the slow settings" |
| INA240 | SBOS662C | C | a9f6c81d224a1a2d | Gain 20 (A1), 400 kHz, 2 V/µs, output swing to within 0.05 V of the supply: page 5. Used as the amplifier's model in `sim/14_closed_loop/netlist.py` and for the reading's delay in `fpga/dual/rtl/channel_core.v` |
| LM339LV | SNOSDA4D | D | 5c9acdfda744a95c | Output low 150 mV at 4 mA, page 8; delay 600 ns typical, page 9. The trip comparators' model and the trip time's hand sum |
| IPB027N10N5 | Infineon data sheet, Rev. 2.4 | 2.4 | 404e72ed35b614ee | On resistance 2.4 mΩ typical, 2.7 at most, page 4; built-in diode 0.92 V at 100 A, page 5. The diode's 0.70 V knee in the model is assumed, not read |
| SN74LVC1G123 | SCES586E | E | 7248ef0ff62af4d2 | Pulse length for 10 kΩ and 100 nF: 1.0 to 1.1 ms. The watchdog's time |
| DRV8353 (again) | SLVSDY6A | A | 8bb3a1d29ec9ea07 | Delay from command to gate 200 ns, wake time after ENABLE 1 ms at most: page 12. The driver's model, the FPGA's wait after enabling, and the reading's delay |
| ADS7038 (again) | SBAS979C | C | 0197fc134bb87990 | On-the-fly mode, pages 25 to 26 and 37; conversion 600 ns at most, CS high 200 ns at least; output high 0.8 x AVDD at 2 mA, page 6. The converter's model and `fpga/dual/rtl/ads7038_link.v` |

## The two-channel board: CAN (block 7, added 2026-12-09)

`dual/circuit.py`, group "can", is a copy of the channel board's CAN circuit ("The FPGA block" and "The audit fixes"
above). This section is the evidence for the copy. Each file was downloaded again from its maker's own site on
2026-12-09 into `docs/datasheets/`, and every IC pin below was read from it again, not taken from the rows above.

What this section does not cover: the footprints (the channel board's are reused and were not compared again), and
anything about how the block behaves. Nothing of this block is simulated: `sim/14_closed_loop/netlist.py` leaves the
whole group out and says so.

### Documents

| Short name | Part | Document | Revision | First 16 of SHA-256 | From |
|---|---|---|---|---|---|
| ISO | TI ISO7763 | SLLSER1H | H, January 2024 | fc874e117ffefc48 (the same file as above: the hash matches) | ti.com/lit/ds/symlink/iso7760.pdf |
| CAN | TI TCAN1044A-Q1 | SLLSFJ3D | D, October 2024 | 772463ba2db13b7d (matches) | ti.com/lit/ds/symlink/tcan1044a-q1.pdf |
| CANESD | TI ESD2CAN24-Q1 | SLVSFW5D | D, March 2026 | 1ea6aa251e2334e2 (matches) | ti.com/lit/ds/symlink/esd2can24-q1.pdf |
| GH | JST GH connectors | eGH.pdf | as downloaded | b1dcb317b6b9a4fb (matches) | jst-mfg.com/product/pdf/eng/eGH.pdf |
| not fetched | Nexperia BZX84 series (the stop line's Zener) | | | | assets.nexperia.com answered 403 to a scripted download. No other source was tried |
| not fetched | Littelfuse SMBJ series (the 5 V surge diode) | | | | littelfuse.com answered 403 to a scripted download. No other source was tried |

### Connections, pin by pin

"Far side" is the CAN cable's side of the isolator (`+5V_F`, `GND_F`); the battery side is the board's 3.3 V and ground.

**ISO7763DW, "the isolator"** (ISO page 5: figure 4-4 for the DW package, table 4-1, column ISO7763)

| Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|
| 1 | VCC1 | +5V_F | Power supply, side 1. 2.25 to 5.5 V; 6 V at most | p5; p7; p6 |
| 2 | INA | CAN_RX_F (from the CAN driver's RXD) | Input, channel A. High from 0.7 x its side's supply, low to 0.3 x | p5; p7 |
| 3 | INB | RUN_F (the stop line, after 4.7 kohm) | Input, channel B. Not below -0.5 V or above its supply + 0.5 V | p5; p6 |
| 4 | INC | GND_F | Input, channel C. Tied low on purpose since 2026-12-09: with the far side powered its output is low | p5; p29 |
| 5 | OUTD | CAN_TX_F (to the CAN driver's TXD) | Output, channel D | p5 |
| 6 | OUTE | open | Output, channel E. Unused | p5 |
| 7 | OUTF | open | Output, channel F. Unused | p5 |
| 8 | GND1 | GND_F | Ground connection for VCC1 | p5 |
| 9 | GND2 | GND | Ground connection for VCC2 | p5 |
| 10 | INF | GND | Input, channel F. Unused: tied low. No reference, design decision | p5 |
| 11 | INE | GND | Input, channel E. Unused: tied low. No reference, design decision | p5 |
| 12 | IND | CAN_TX (from the module; waits for the socket) | Input, channel D. Open, the output goes to its default, HIGH for the part without F | p5; p29, table 7-2 |
| 13 | OUTC | FAR_LOST (to the inverter below) | Output, channel C. LOW while the far side is powered (it follows INC); HIGH, the default, "when VCCI is unpowered": table 7-2. Undetermined while a supply is between 1.7 and 2.25 V: note 1 | p5; p29 |
| 14 | OUTB | RUN_ISO (to the AND gate below) | Output, channel B. HIGH when the input side has no power: table 7-2, which is why it is gated | p5; p29 |
| 15 | OUTA | CAN_RX (then 1 kohm to CAN_RX_R, the socket's net) | Output, channel A. 2 mA at a 3.3 V supply | p5; p7 |
| 16 | VCC2 | +3V3 | Power supply, side 2 | p5 |
| | | 100 nF from VCC1 to GND1 and from VCC2 to GND2 | "Decoupling capacitor ... 0.1 µF"; a 0.1 µF bypass capacitor is recommended at each supply | p31; p34 |

KiCad's own symbol `Isolator:ISO7763DW` is used. Its sixteen pin numbers and names were printed by script and are
the table's.

**TCAN1044AVDRQ1, "CAN driver"** (CAN page 3: figure 5-2 for the D package, table 5-1)

| Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|
| 1 | TXD | CAN_TX_F | CAN transmit data input; integrated pull-up. Held low, the driver is turned off after 1.2 to 4.0 ms | p3; p8, p17 |
| 2 | GND | GND_F | Ground connection | p3 |
| 3 | VCC | +5V_F | 5 V supply voltage. 4.5 to 5.5 V; 6 V at most | p3; p4 |
| 4 | RXD | CAN_RX_F | CAN receive data output. High at least 0.8 x VIO, low at most 0.2 x VIO: with VIO at 5 V that is 4.0 V and 1.0 V, against the isolator's 3.5 V and 1.5 V | p3; p8; ISO p7 |
| 5 | VIO | +5V_F | I/O supply voltage for devices with suffix V. 1.7 to 5.5 V | p3; p4 |
| 6 | CANL | CANL | Low-level CAN bus line | p3 |
| 7 | CANH | CANH | High-level CAN bus line | p3 |
| 8 | STB | GND_F | Standby input; integrated pull-up. "If normal mode is the only intended mode of operation, the STB pin can be tied directly to GND" | p3; p16 |
| | | 100 nF at VCC and at VIO | "typically 100nF, should be placed near the CAN transceiver's main VCC and VIO supply pins" | p24 |

The other way, the isolator's output into TXD: TXD reads high from 0.7 x VIO = 3.5 V and low to 0.3 x VIO = 1.5 V
(CAN p8). The isolator's output at a 5 V supply is at least its supply less 0.4 V, 4.6 V, at 4 mA, and at most 0.4 V
low (ISO p13, "Electrical Characteristics, 5-V Supply"). On the battery side at 3.3 V it is at least 3.0 V at 2 mA and
at most 0.3 V (ISO p15); what the module's pin needs has not been read (the socket's block).

**ESD2CAN24DBZRQ1, "CAN protection diodes"** (CANESD page 3: figure 4-1, table 4-1)

| Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|
| 1 | IO | CANH | ESD protected IO | p3 |
| 2 | IO | CANL | ESD protected IO | p3 |
| 3 | GND | GND_F | Connect to ground. 24 V working voltage | p3; p1 |

**The stop line's far-side gate (added 2026-12-09): RUN = RUN_ISO AND NOT FAR_LOST.** Both parts were already on the
board; their datasheets were downloaded from ti.com on 2026-12-09 (hashes in block 3's table).

| Part | Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|---|
| SN74LVC1G14DBVR, "far side lost, inverter" | 1 | N.C. | open | No internal connection | SCES218AA p3 |
| | 2 | A | FAR_LOST | Schmitt input. At 3 V: switches high between 1.5 and 1.87 V, low between 0.84 and 1.16 V. The isolator gives 3.0 V or more, 0.3 V or less (ISO p15) | p3; p7 |
| | 3 | GND | GND | | p3 |
| | 4 | Y | FAR_OK | Output: VCC - 0.1 V at 100 µA; 2.4 V at 16 mA on 3 V | p3; p7 |
| | 5 | VCC | +3V3 | | p3 |
| SN74LVC1G08DBVR, "stop line AND far side has power" | 1 | A | RUN_ISO | Input: high from 2 V, low to 0.8 V, at 3 to 3.6 V | SCES217AA p3; p5 |
| | 2 | B | FAR_OK | Input, as A | p3; p5 |
| | 3 | GND | GND | | p3 |
| | 4 | Y | RUN (to the may-run gate) | Output | p3 |
| | 5 | VCC | +3V3 | | p3 |

**JST GH 5-pin x 2 (BM05B-GHS-TBT), "CAN connector 1, 2"**: 1 +5V_F, 2 GND_F, 3 CANH, 4 CANL, 5 RUN_F_IN, shell GND_F.
GH page 1: 1.0 A, 50 V, "secure locking function", "housings are designed to prevent incorrect mating". The order of
the pins is ours: no reference, design decision (the channel board's order).

### No reference, design decision (block 7)

- 1 kohm between the isolator's CAN_RX output and the module: the channel board's value. Whether this module needs it
  is **unverified**: its pins' behaviour before their supply is up has not been read.
- 10 kohm pull-down and 4.7 kohm series resistor on the stop line; 120 ohm end-of-bus resistor on a jumper; 4.7 µF on
  the far side's 5 V: the channel board's values.
- Since 2026-12-09 the isolator's channel C says "far side lost" and gates the stop line. Losing the cable then
  turns both gate drivers off at once, with no ramp down and no 15 ms wait. `decisions.md` 36 b cut the old
  board's timer for this; the gate goes against that entry in part, and is for the owner to confirm.
- RUN does not go to the module (`fpga/dual/rtl/dual_top.v` has no pin for it).

### Not drawn, not read, or unverified (block 7)

- **Not drawn:** the stop line's 5.1 V Zener (BZX84-C5V1) and the far side's surge diode (SMBJ5.0A). Their datasheets
  could not be fetched from the makers' sites (403), so they were not read again and the parts are left out. The
  channel board's rows for them ("The audit fixes") stand for that board only. Without them a wrong voltage on the
  stop wire or a surge on the cable's 5 V has nothing to stop it but the 4.7 kohm.
- **Unverified:** the module's input levels for CAN_RX_R (the socket's block, not drawn).
- **Fixed 2026-12-09:** as first drawn, an unpowered far side made RUN high, which is "run" (ISO table 7-2). RUN is
  now gated with the isolator's channel C; `dual/check.py` part 7 works the four cases through the parts drawn.
  **Still not covered:** a far-side supply between 1.7 and 2.25 V (outputs undetermined, table 7-2 note 1); the stop
  wire held high with the 5 V wire broken (note 2: an input can weakly power the unpowered side); timing.
- The footprints: not compared again.
- Not simulated: the whole block.

## The two-channel board: the encoder ports (block 8, added 2026-12-09)

`dual/circuit.py`, groups "encoder1" and "encoder2": one of the channel board's two encoder ports, copied for each
motor, with the supply fixed at 5 V. As for block 7, each file was downloaded again from its maker's site on
2026-12-09 and every IC pin below was read from it again.

What this section does not cover: the footprints (the channel board's, not compared again); the encoder itself (none
is chosen, so its current and its output levels are not known); and how the block behaves. Nothing of it is simulated.

### Documents

| Short name | Part | Document | Revision | First 16 of SHA-256 | From |
|---|---|---|---|---|---|
| RX | TI AM26LV32E | SLLS849E | E, August 2023 | 2e3c8f022c192972 (the same file as above: the hash matches) | ti.com/lit/ds/symlink/am26lv32e.pdf |
| LIM | TI TPS2553 | SLVS841G | G, October 2026 | b6a2d18ce02fb21e (matches) | ti.com/lit/ds/symlink/tps2553.pdf |
| GH | JST GH connectors | eGH.pdf | as downloaded | b1dcb317b6b9a4fb (matches) | jst-mfg.com/product/pdf/eng/eGH.pdf |

### Connections, pin by pin (each channel the same; nets are M1_... or M2_...)

**AM26LV32EIPWR, "encoder receivers"** (RX page 3: figure 5-1 for the PW package, table 5-1)

| Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|
| 1 | 1B | ENC_AN | Differential input (inverting). An input may be at -7 to +7 V in use, +-14 V at most | p3; p4 |
| 2 | 1A | ENC_AP | Differential input (noninverting). Read as high from +0.2 V across the pair, low from -0.2 V | p3; p5 |
| 3 | 1Y | ENC_A (to the module; waits for the socket) | Logic level output. High at least 2.4 V at 5 mA, VCC - 0.1 V at 100 µA; low at most 0.5 V at 5 mA | p3; p5 |
| 4 | G | +3V3 | Active-high select. G high: the outputs are on | p3; p9, table 8-1 |
| 5 | 2Y | ENC_B (to the module) | Logic level output | p3 |
| 6 | 2A | ENC_BP | Differential input (noninverting) | p3 |
| 7 | 2B | ENC_BN | Differential input (inverting) | p3 |
| 8 | GND | GND | Ground | p3 |
| 9 | 3B | ENC_ZN | Differential input (inverting) | p3 |
| 10 | 3A | ENC_ZP | Differential input (noninverting) | p3 |
| 11 | 3Y | ENC_Z (to the module) | Logic level output | p3 |
| 12 | G (overbar; G_N here) | GND | Active-low select. With G high its level does not matter (X in table 8-1); tied low | p3; p9 |
| 13 | 4Y | open | Logic level output. Unused | p3 |
| 14 | 4A | open | Unused. Inputs open: the output is high (table 8-1, "Open"); "open circuit fail-safe" | p3; p9; p1, p8 |
| 15 | 4B | open | Unused, as 4A | p3; p9 |
| 16 | VCC | +3V3 | Power supply. 3 to 3.6 V | p3; p4 |
| | | 100 nF from VCC to ground | "Place 0.1-µF bypass capacitors close to the power-supply pins" | p11 |

**TPS2553DBVR, "encoder supply switch"** (LIM page 4: figure 5-1 for the DBV package, table 5-1, column TPS2553 SOT-23)

| Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|
| 1 | IN | +5V (the board's 5 V; waits for the supplies, block 3) | Input voltage, 2.5 to 6.5 V; "connect a 0.1µF or greater ceramic capacitor from IN to GND" | p4; p5; p21 |
| 2 | GND | GND | Ground connection | p4 |
| 3 | EN | +5V (always on) | "Enable input, logic high turns on power switch" (the TPS2553; the TPS2552 is the other way). High from 1.1 V; 0 to 6.5 V allowed | p4; p5 |
| 4 | FAULT (overbar) | open | Active-low open-drain output, asserted during overcurrent, overtemperature or reverse voltage. Not used: no reference, design decision | p4 |
| 5 | ILIM | ENC_ILIM, 47.5 kΩ 1 % to ground | Resistor sets the current limit; 15 to 232 kΩ. Least 25230 / R^1.016, typical 23950 / R^0.977, most 22980 / R^0.94 (R in kΩ, mA): 499 / 551 / 610 mA, worked again by hand | p4; p5; p16 eq. 1, p17 eq. 2 and 3 |
| 6 | OUT | +5V_ENC (the connector's pin 1) | Power-switch output. Continuous current to 1.2 A | p4; p5 |

**JST GH 10-pin (BM10B-GHS-TBT), "encoder connector"**: 1 +5V_ENC, 2 GND, 3 ENC_AP, 4 ENC_AN, 5 ENC_BP, 6 ENC_BN, 7 ENC_ZP,
8 ENC_ZN, 9 TEMP_MOTOR_IN (the motor's thermistor), 10 GND, shell GND. GH page 1: 1.0 A, 50 V; the supply's limit of
610 mA at most is under it. The order of the pins is ours: no reference, design decision.

### No reference, design decision (block 8)

- **The motor's thermistor on pins 9 and 10 of the encoder connector.** Claude's choice on 2026-12-09, not the
  owner's. The channel board had it on the Hall port, which this board does not have; pins 9 and 10 were an absolute
  encoder's clock pair there, which is cut.
- One supply switch for each port, not one for both: a short on one cable leaves the other encoder alone.
- EN tied to the 5 V and FAULT open: the FPGA design has no pins for them.
- 120 Ω across each pair through a solder jumper, and 4.7 kΩ bias resistors: the channel board's values.
  `channel/blocks.py` works the bias out (1.65 V on the - input; 0.2 V needed, RX p5), but it reads the channel
  board's parts, not these.
- 10 µF on the encoder's 5 V: the channel board's value.

### Not read, or unverified (block 8)

- **Unverified:** the bias with the receiver's own input resistance counted. RX p5 gives 4 kΩ at least, 17 kΩ
  typical, for each input; the sum in `channel/blocks.py` leaves it out. By hand with 4 kΩ from each input to
  ground the + input sits near 1.5 V and the - input near 1.0 V: about 0.5 V apart, more than the 0.2 V needed. But
  where that resistance really goes to inside the part was not found in the datasheet, so this is not a result.
- **Unverified:** the module's input levels for ENC_A, ENC_B, ENC_Z (the socket's block, not drawn).
- With the jumper made and the cable unplugged the output is not defined (RX p9, the "?" rows): open-circuit
  fail-safe only (RX p1, p8).
- What the supply switch does in its limit beyond holding the current (heating, switching off and on): LIM pages 14
  to 16 were not read through.
- The footprints: not compared again.
- Not simulated: the whole block. In `sim/14_closed_loop` the encoder goes straight to the FPGA's pins.

## The two-channel board: the supplies (block 3, added 2026-12-09)

`dual/circuit.py`, group "supply": the channel board's 12 V, 5 V and 3.3 V regulators, copied with their values. Its
1.1 V and 2.5 V regulators and its switch-over to USB power are not copied (the module makes its own rails; there is
no USB socket). Each file was downloaded again from its maker's site on 2026-12-09 and every IC pin below was read
from it again. The load on each rail is added up by hand in `dual/circuit.py` and again by `dual/check.py`, part 5.

What this section does not cover: the footprints (the channel board's, not compared again); heat; the order the rails
come up in; and how the regulators behave. Nothing of this block is simulated.

### Documents

| Short name | Part | Document | Revision | First 16 of SHA-256 | From |
|---|---|---|---|---|---|
| BK12 | TI LM5164 | SNVSAU4D | D, February 2026 | cce03619fbe13951 (the same file as above: the hash matches) | ti.com/lit/ds/symlink/lm5164.pdf |
| BK5 | TI TPS62933 | SLUSEA4D | D, August 2022 | 16ec2eac43c7374e (matches) | ti.com/lit/ds/symlink/tps62933.pdf |
| BK3 | TI TLV62569 | SLVSDG1C | C, October 2017 | 1ba6f55dfe678d06 (matches) | ti.com/lit/ds/symlink/tlv62569.pdf |
| SRN | Bourns SRN8040TA | its datasheet | as downloaded | 77ebfdb7695a8c99 (matches) | bourns.com/docs/product-datasheets/srn8040ta.pdf |
| SRP70 | Bourns SRP7028A | its datasheet | as downloaded | 64bc2dfa9faf2ade (matches) | bourns.com/docs/product-datasheets/srp7028a.pdf |
| SRP40 | Bourns SRP4020TA | its datasheet | as downloaded | 601b2bd60f01531d (matches) | bourns.com/docs/product-datasheets/srp4020ta.pdf |
| | TI SN74LVC2G08, SN74LVC1G14, SN74LVC1G74, SN74LVC1G08 | their datasheets | as downloaded | 75dff6a7b9ba9888, 744dfc4231654ba6, e46a5a867fec7422, 627e4419b28215e0 | ti.com/lit/ds/symlink/. Read for one row each: ICC 10 µA, and 500 µA more for an input that is not at a rail (pages 6, 7, 7, 6) |

### Connections, pin by pin

**LM5164DDAR, "12 V regulator"** (BK12 page 3: figure 4-1, table 4-1)

| Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|
| 1 | GND | GND | Ground connection for internal circuits | p3 |
| 2 | VIN | VBUS | Regulator supply input. 6 to 100 V. 2 x 2.2 µF 100 V beside it (the channel board's value; TI's figure shows 2.2 µF) | p3; p4; p1 |
| 3 | EN/UVLO | VBUS | Starts above 1.5 V. May be joined to VIN ("or connect directly to VIN"); rated 100 V | p3; p14; p4 |
| 4 | RON | BK12_RON, 100 kΩ to ground | Sets the on-time. RON (kΩ) = VOUT x 2500 / frequency (kHz): 300 kHz. On-time (µs) = RON / (VIN x 2.5): 0.53 µs at 75 V; 50 ns at least | p3; p12 eq. 11, 12; p17; p4 |
| 5 | FB | BK12_FB: 453 kΩ from +12V, 49.9 kΩ to ground | Feedback input; regulates at 1.181 / 1.2 / 1.218 V: 12.09 V | p3; p5; p16, p17 |
| 6 | PGOOD | open | Open-drain power good. Not used | p3 |
| 7 | BST | BK12_BST, 2.2 nF to SW | "Required to connect a high-quality 2.2nF 50V X7R ceramic capacitor between BST and SW" | p3 |
| 8 | SW | BK12_SW, to the 68 µH coil | Switching node | p3 |
| pad | EP | GND | No internal connection; connect to the GND pin | p3 |
| | | 453 kΩ from SW, 3.3 nF to +12V, 56 pF to FB | TI's 12 V, 1 A, 300 kHz design: RA 453 kΩ, CA 3.3 nF, CB 56 pF, LO 68 µH | p16 figure 7-1; p17 table 7-1; p19 |

Ratings read: 1 A out (p1). Peak current limit 1.25 / 1.5 / 1.75 A; valley limit 0.95 A at least (p6).

**TPS62933DRLR, "5 V regulator"** (BK5 page 3: figure 7-1; table 7-1 on pages 3 and 4)

| Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|
| 1 | RT | open | "Float for 500 kHz" | p3 |
| 2 | EN | open | "Driving EN high or leaving this pin floating enables the converter". 6 V at most, so it is not joined to the 12 V | p3; p5 |
| 3 | VIN | +12V | 3.8 to 30 V. 10 µF and 0.1 µF beside it | p3; p6; p32 |
| 4 | GND | GND | | p3 |
| 5 | SW | BK5_SW, to the 6.8 µH coil | | p3 |
| 6 | BST | BK5_BST, 100 nF to SW | "A 0.1-µF ceramic capacitor must be connected between the BST to SW pins" | p3; p29 |
| 7 | SS | BK5_SS, 33 nF to ground | Soft start. "Do not float"; 6.8 nF at least. 33 nF: about 5 ms | p4; p28, p29 |
| 8 | FB | BK5_FB: 53.6 kΩ from +5V, 10.2 kΩ to ground | 0.8 V reference (788 to 812 mV): 5.004 V. TI's own example values | p4; p6; p28, p29 |

Ratings read: the TPS62933 (no letter) is the 3 A part with the SS pin (p3, the comparison table). High-side current
limit 4.2 A at least; low-side 2.9 A at least (p6, p7). TI's example coil is 6.8 µH (p31).

**TLV62569PDDCR, "3.3 V regulator"** (BK3 page 3: the DDC drawing and the pin table, column SOT23-6)

| Pin | Name | Net | What the datasheet says | Page |
|---|---|---|---|---|
| 1 | EN | +5V | "Logic high enables the device ... Do not leave floating". High from 1.2 V; 6 V at most | p3; p4 |
| 2 | GND | GND | | p3 |
| 3 | SW | BK33_SW, to the 2.2 µH coil | | p3 |
| 4 | VIN | +5V | 2.5 to 5.5 V; 6 V at most. 4.7 µF beside it | p3; p4; p10 |
| 5 | PG | open | Open-drain power good, the P version. "If it's not used, leave the pin floating" | p3 |
| 6 | FB | BK33_FB: 453 kΩ from +3V3 with 6.8 pF across it, 100 kΩ to ground | 0.588 / 0.6 / 0.612 V: 3.318 V. 6.8 pF is recommended with a 100 kΩ lower resistor | p3; p4; p9 |

Ratings read: 2 A out, 1.5 MHz typical (p1, p8). High-side current limit 3 A at least for this package (p5).
2.2 µH with 10 µF is one of the combinations of table 4 (p9); TI's example uses the same pair (p8).

**The coils** (page 1 of each): SRN8040TA-680M 68 µH, 1.65 A (heating), 1.75 A (saturation). SRP7028A-6R8M 6.8 µH,
4.5 A, 8 A. SRP4020TA-2R2M 2.2 µH, 4.0 A, 6.0 A (in the text taken from that PDF the 6.0 runs into a drawing's
dimension; it was read from the row by eye).

### The loads' figures, and where each was read (the sum itself is in `dual/circuit.py`)

| Load | Figure used | Page |
|---|---|---|
| INA240 | 2.6 mA at most over temperature (2.4 mA at 25 °C) | INA240 p5 |
| ADS7038 | analog 0.60 mA at most at full rate (the 5 V row); digital 0.56 mA (the 5 V row, a typical figure: no most is given) | ADS7038 p6 |
| LM339LV | 50 µA a comparator at most over temperature (35 µA at 25 °C) | LM339LV p12, section 5.11, the LM339LV's own table. (Until a review on 2026-12-09 this row cited p8, which is the TL3x1LV's table, section 5.7; the figures happen to be the same) |
| DRV8353, the VREF pin | 2.5 mA at most, 1.5 mA typical, given with VREF at 5 V; ours is at 3.3 V | DRV8353 p15, "IVREF, VREF input current" |
| AM26LV32E | 17 mA at most, no load | RX p5 |
| ISO7763, one side at 3.3 V | 8.4 mA at most with its inputs low and steady; 6.6 mA at 1 Mbit/s | ISO p16 |
| SN74LVC1G123 | 20 µA resting, 280 µA while timing, at 3 V | SN74LVC1G123 p5 |
| Logic gates and switches | 10 µA each; 500 µA more for an input not at a rail | their pages 6 or 7 |
| TPS2553 (the encoders) | 610 mA at most with 47.5 kΩ | LIM p16 eq. 1 |

### No reference, design decision, allowance or assumption (block 3)

- **Assumed: the module's current.** Sipeed's specification says only "Working Current: Depends on actual operating
  conditions" (section 1.2). 200 mA at 5 V and 50 mA at 3.3 V for its I/O banks are the channel board's allowances
  for a different FPGA. If the module draws more, the 12 V rail is the one that runs out.
- Corrected on 2026-12-09 after a review: the gate driver's VREF pin was an allowance of 1 mA, "not read". The
  datasheet does give it (p15: 2.5 mA at most); the sum now uses that. 3.3 V went from 140 to 143 mA.
- Corrected on 2026-12-09 after the same review: the 3.3 V regulator's output capacitor is now "10 µF 10 V X7R" and
  its input capacitor "4.7 µF 10 V X7R", TI's own example parts (BK3 p8). The output one was "10u 6.3V" with no kind
  named. BK3 p9 (table 4, note 2) counts on the working capacitance being as little as half the printed figure, and
  p10 asks for X7R or X5R. No capacitor maker's own curve has been read.
- **The same wrong pages may be cited elsewhere.** "Read again on 2026-12-09, on a new machine" above cites LM339LV
  page 8 (output low) and page 9 (delay) for the trip comparators' model. Those pages are the TL3x1LV's tables. The
  LM339LV's own are sections 5.11 and 5.12, pages 12 and 13; page 13 gives the same 600 ns typical. The output-low
  figure was not read again here, and that row is left as it was.
- **Allowance:** 85 % efficiency for each regulator. No efficiency curve was read at these loads.
- The input and output capacitors of the 12 V and 5 V regulators are the channel board's values.
- 12 V as a step on the way, used by nothing else.

### Not read, or unverified (block 3)

- **Unverified:** the 12 V regulator's temperature at 0.75 A from 50 V.
- **Unverified:** the order the rails come up in, and whether the module or the isolator minds.
- **Unverified:** what an encoder draws. The 5 V sum uses each port's limit (610 mA), which is the most it can be.
- The pull resistors' 8.9 mA for a channel is a sum by Ohm's law with each at its worst; no script repeats it.
- The footprints: not compared again.
- Not simulated: the whole block. The simulated bus also lacks the 12 V regulator's two input capacitors and the
  regulators' draw (`sim/14_closed_loop/netlist.py` says so).

## The two-channel board: the module's socket (block 2, added 2026-12-09)

`dual/circuit.py`, group "socket": the two connectors the FPGA module plugs into, its supplies, a programming
header, and the module pin chosen for each of the board's 41 signals.

What this section does not cover: whether the module starts (three resistors are not drawn); the footprint (none
exists); which pad is pin 1; the FPGA's clock; Gowin's own rules for the FPGA's pins.

### Documents

| Short name | What | Document | Revision | First 16 of SHA-256 | From |
|---|---|---|---|---|---|
| SPEC | Sipeed Tang Primer 25K (the module) | "Tang Primer 25K Specification v1.0" | v1.0, 2023-09-15 | f0676232cbd32e3e | **A distributor's copy** (akizukidenshi.com), the file already in `docs/datasheets/`. Not compared with Sipeed's own |
| WIKI | Sipeed's own page for the module | wiki.sipeed.com/hardware/en/tang/tang-primer-25k/primer-25k.html | as fetched 2026-12-09 | not kept | Sipeed. Says "2x60P BTB" and 75 general pins. No pin table |
| not fetched | Sipeed's own files: specification, schematic, "PCB Lib", "Designator drawing" | dl.sipeed.com/shareURL/TANG/Primer_25K | | | The site serves an empty page that loads its file list with a script; a plain download gets no file. Not scripted around, and no other source was tried |
| HRS | Hirose DF40 connectors | "[DF40] Series Catalog", 25 pages | as downloaded 2026-12-09 | 07c0175a0133f222 | hirose.com (the DF40 series page's own catalogue link), kept as `hirose_df40.pdf` |

### What was read, and where

| Fact | Used for | Page |
|---|---|---|
| The module carries DF40C-60DP-0.4V(51); the base board carries DF40C-60DS-0.4V(51); "BTB female connector has several heights for users to choose" | the two sockets | SPEC section 1.2 |
| DF40C-60DS-0.4V: receptacle, 60 positions, stacking height 1.5 mm, with its "Recommended PCB Pattern". DF40C-60DP-0.4V: listed with 60 positions (which kind of part page 14 calls it was not read) | the part is what SPEC says it is | HRS p8; p14 |
| Rated current 0.3 A a contact, 50 V | five 5 V contacts carry the module's supply; 200 mA is assumed | HRS p5 |
| **"This connector has no polarity"** | nothing on the part says which end is pin 1 | HRS p8 note 4; p14 note 5 |
| The board gives the module 3.6 to 5.5 V on VCC_5V; "Working Current: Depends on actual operating conditions" | +5V to J2 pins 52, 54, 56, 58, 60 ("VDD_5V0 Input") | SPEC section 1.4; section 3 |
| "Mainboard provides VCCIO0/1, VCCIO2/3, VCCIO6/7 for Coreboard" | +3V3 to J1 24, 26; J2 2, 4; J1 29, 31 | SPEC section 1.4; section 3 |
| "Reasonably configure READY, DONE, and JTAG_TCK through resistors on the Mainboard" | **not drawn**: no values, no direction | SPEC section 1.4 |
| For each of the 120 pins: ground, supply, camera link, or an FPGA ball with its bank, bank voltage and second job. 75 FPGA pins | `MODULE_IO`, `MODULE_OTHER` in `dual/circuit.py`, taken from the PDF's text by script; 17 grounds | SPEC section 3 (four pages) |
| Bank 4, 5 and 10 pins are fixed at 3.3 V; the others follow their VCCIO input | all three VCCIO inputs get 3.3 V, so every pin is at 3.3 V | SPEC section 3, "Bank Voltage" |
| Second jobs: JTAG_TCK, TMS, TDO, TDI on J2 21, 23, 25, 27; RECONFIG J2 13; CLKHOLD_N J2 17; READY J1 17; DONE J1 25 | none of these carries a signal of ours; the four JTAG pins go to the programming header | SPEC section 3 |

### The signals' pins

The table of port, net, socket pin and FPGA ball is in `dual/circuit.py` between TABLE-BEGIN and TABLE-END, and
`dual/check.py` part 6 fails if it stops matching the data. In short: motor 1 on J2 (banks 2, 3 and three pins of
bank 5), motor 2 on J1 (banks 7 and 6), CAN and the watchdog on J1 (bank 1). Which pin carries which signal is
**ours: no reference, design decision.**

### No reference, design decision (block 2)

- The choice of pin for each signal, and its rules (one connector for each channel; no pin with a start-up or
  programming job; the clock-capable pins of banks 0 and 1 left free).
- 100 nF at each bank supply, 10 µF and 100 nF at the 5 V pins. The specification asks for none.
- The module's 1.8 V, 2.5 V and 3.3 V outputs left open. No current is stated for them.
- The programming header: six pins, 3.3 V, ground and the four JTAG pins, in our own order.

### Not drawn, not read, or unverified (block 2)

- **Unverified: the pinout itself against Sipeed's own site.** It is Sipeed's document in a distributor's copy.
- **Unverified: which pad of each socket is pin 1,** and where J1 and J2 sit against each other. Hirose's part has
  no polarity; the answer is in Sipeed's drawings, not fetched. Nothing may be laid out before this is known.
- **Not drawn: the socket's footprint.** KiCad's library has none for the 60-position DF40. The name in
  `dual/circuit.py` is a placeholder. Hirose's land pattern (HRS p8) has not been turned into one.
- **Not drawn: the resistors on READY, DONE and JTAG_TCK.** Until they are, the module may not start.
- **Unverified:** whether a pin's second job (clock and PLL inputs) or Gowin's rules for the GW5A-25 restrict any
  chosen pin. Gowin's pin list was not read. Nothing has been built for this FPGA with the open-source tools.
- **Not read:** the module's own oscillator and which ball it is on; the FPGA design's clock is not written.
- **Not read:** what the "(51)" at the end of the Hirose part number stands for; the mated height Sipeed's own
  base board uses.
- **Unverified:** the order the module's 5 V and its bank supplies must come up in. On this board the 3.3 V
  follows the 5 V.
- The module's current: assumed, as in block 3.
- Not simulated: the socket. The FPGA design is joined to the board's nets directly.
