# Re-check of board/dual/pinlog/DRV8353RS.md (2026-12-10)

Datasheet: docs/datasheets/drv8353.pdf, TI SLVSDY6A (rev. A, June 2019), 101 pages. The printed page number
equals the PDF page number (footers checked on pages 9, 10, 14, 15, 16). Read with pdftotext, page by page.
Nothing in the project was run or changed. The board file was only read (dual.kicad_pcb, 15:04 today).

The part is the 48-pin RGZ DRV8353RS: pin table pages 8 and 9, "Pin Functions—48-Pin DRV8353R Devices",
column DRV8353RS. The symbol's pin table board/channel/pins/DRV8353RS.csv agrees for the pins in question:
6 VDRAIN, 11 SPA, 14 SPB, 21 SPC.

## Rows checked: 9. Rows wrong: 1.

| # | Row | Pin / name vs datasheet | Quote and page | Net in circuit.py and on the board | Result |
|---|---|---|---|---|---|
| 1 | SPx, tie to common ground point | 11 SPA, 14 SPB, 21 SPC (p9) | Quote exact, p38, section 8.3.1.4.4; Figure 35 is "DRV8353 and DRV8353R VDS Monitors" (p38) | circuit.py line 181 `f"SP{p}": "GND"`; pads 11/14/21 of U1 and U22 are GND in dual.kicad_pcb. layout.py line 152 PLANES holds GND. Positions: U1 x 73.5, U22 x 165.5; Q2/Q4/Q6 at 28.5/40.5/52.5, Q8/Q10/Q12 at 120.5/132.5/144.5, all y 34. So 21/33/45 mm holds. Q2 and Q8 are low-side (pad 3, source, on GND) | correct |
| 2 | SPx, LS_REF = 0 | as row 1 | p63, Table 18 (CSA Control, address 0x06): bit 8 LS_REF, 0b = low-side VDS measured "across SHx to SPx" | fpga/dual/rtl/drv8353_cfg.v line 54, W6 = 11'h2A3: bit 8 = 0, bit 10 (CSA_FET) = 0 | correct |
| 3 | SPx, low-side gate loop | as row 1 | Quote exact, p78, section 11.1 | GND | correct |
| 4 | SLx, "do not connect directly to GND" | SLx not on DRV8353 (p38 says DRV8350/R use SLx) | Quote exact, p78, section 11.1 | n/a | correct |
| 5 | SPx, reference for the low-side gate driver | - | Quote exact, p45, section 8.3.4.4 "MOSFET VDS Sense Mode (SPI Only)", CSA_FET = 1 context | CSA_FET = 0 in W6 (row 2) | correct |
| 6 | VDRAIN | 6 VDRAIN (p9) | "Connect to the common point of the MOSFET drains" p9; "significant distance ... dedicated trace" p78, 11.1. TI gives no distance | circuit.py line 175 `"VDRAIN": "VBUS"`; pad 6 of U1 and U22 is VBUS on the board | correct |
| 7 | ISTRONG, ROFF on GLx | see correction | see correction | - | **wrong page, misleading pin column** |
| 8 | VDS trip 0.6 V | - | p16 electrical characteristics, SPI device, VDS_LVL = 1001b: 0.54 / 0.6 / 0.66 V | drv8353_cfg.v W5 = 11'h329: bits 3-0 = 1001b (register 0x05, p62 Table 17, VDS_LVL bits 3-0) | correct |
| 9 | SPx absolute maximum | - | p10, 7.1: "Continuous shunt amplifier input pin voltage (SNx, SPx)" -1 / 1 V; "Transient 200-ns ..." -5 / 5 V | - | correct |

## The wrong row (row 7), and the correction

The row reads: Pin "15/16 (ISTRONG, ROFF)", Name GLx, Source "p15/16 table".

- **Page.** ISTRONG ("Gate strong pulldown current, GHx to SHx and GLx to SPx/SLx", 2 A typ) and ROFF ("Gate hold
  off resistor, GHx to SHx and GLx to SPx/SLx", 150 kohm typ) are on **page 14**, in 7.5 Electrical
  Characteristics (continued). They are not on page 15 or 16.
- **Pin column.** "15/16" sits in the Pin column, where it reads as pin numbers. Pin 15 is GLB and pin 16 is SHB
  (p8). The GLx pins are **10 (GLA), 15 (GLB), 20 (GLC)** (p8). The pin column should read "10, 15, 20".
- Corrected row: `| 10, 15, 20 | GLx | - | ISTRONG 2 A and ROFF 150 kohm are specified GLx to SPx/SLx | p14, 7.5 electrical characteristics | Consistent with SPx being the gate return |`
- The verdict ("consistent with SPx being the gate return") stands.

## Ratings: is each pin used inside its absolute maximum?

- **SPA/SPB/SPC (11, 14, 21) on GND.** Limit -1 to +1 V continuous, -5 to +5 V for 200 ns (p10, 7.1). The net is 0 V,
  so the netlist is inside the rating. NOT COVERED: the rating is against the chip's own ground; the real stress
  is the voltage between the driver's GND pads and the low-side sources across 21 to 45 mm of plane while the
  bridge switches. Nobody has computed it (the pinlog says so). It cannot be checked from the netlist.
- **VDRAIN (6) on VBUS.** Absolute maximum 102 V (p10, 7.1); recommended 7 to 100 V (p11, 7.3). The board's
  battery is 50.4 V at most and the bus trip is 60.3 V (circuit.py ENTRY and trip_level). The SMBJ58A holds
  93.6 V at 6.4 A (circuit.py comment, Vishay p2), still under 102 V. Inside the rating.
  - The slew-rate limit is also an absolute maximum: VDRAIN 0 to 2 V/us (p10, 7.1). The circuit has nothing on
    the board that limits it. It relies on an off-board pre-charge, listed in circuit.py REQUIRED_OFF_BOARD
    (lines 1286 and 1343). It is inside the rating only if that pre-charge exists.
  - With the bridge off and the battery's path open, back-EMF can raise the bus above any of these values. The
    only guard is the FPGA keeping the back-EMF under 58 V (circuit.py FPGA_MUST, open in check.py part 13).
- **Not a row in this pinlog, but on the same net:** VM (pin 5) is also VBUS (circuit.py line 175; pad 5 on the
  board is VBUS). Its absolute maximum is 80 V (p10) and its recommended maximum is 75 V (p11, 7.3). So VM sets
  the bus limit, not VDRAIN. The surge diode's 93.6 V clamp is above 80 V. circuit.py already says "the 80 V of the
  capacitors and gate drivers" (line 1178), and datasheet-log.md line 1693 also has it. It is not a new finding,
  but the VDRAIN row's 102 V is not the limit that binds.
