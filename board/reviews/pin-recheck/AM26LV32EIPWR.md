# Re-check of board/dual/pinlog/AM26LV32EIPWR.md (2026-12-10)

Read-only: nothing was built, simulated or run in the project. Sources read with pdftotext (and two SOM pages
rendered to images to read the schematic lines):
- RX  = docs/datasheets/am26lv32e.pdf, TI SLLS849E (rev. E, Aug 2023). Printed page = PDF page.
- DS  = docs/datasheets/gowin_ds1103e.pdf, DS1103-1.1.1E. Pages cited are the PRINTED numbers "nn(87)";
        PDF page = printed + 10 (p45 is PDF 55, p49 is PDF 59, p61 is PDF 71).
- UG  = docs/datasheets/gowin_ug304e.pdf, UG304-1.3.8E (printed "n(130)").
- SOM = docs/datasheets/sipeed_tang_primer_25k/som_52300_schematic.pdf (5 pages).
- SPEC = docs/datasheets/tang_primer_25k_spec_v1.0_en.pdf, section 3 "Description of pinout".
- Nets: board/dual/circuit.py (encoder_port(), CHANNEL_PINS, MODULE_IO, MODULE_OTHER, socket_nets()) and the
  exported netlist board/dual/out/dual.xml (U48 = "encoder receivers, motor 1" in dual.kicad_sch).

## Result: 13 rows checked, 0 rows wrong in substance; 3 rows with a citation to correct

| # | Row | Verdict | Notes |
|---|---|---|---|
| 1 | U48 VCC, G on +3V3 | OK | RX p3 fig. 5-1 / table 5-1: VCC = pin 16, G (active-high) = pin 4; G-bar = pin 12 (G_N here), on GND. Netlist: U48-16 +3V3, U48-4 +3V3, U48-12 GND, U48-8 GND. channel/pins/AM26LV32E.csv matches RX p3 for all 16 pins. |
| 2 | U48 1Y/2Y/3Y = M1_ENC_A/B/Z | OK | RX p3: 1Y pin 3, 2Y pin 5, 3Y pin 11, "Logic level output". Netlist: U48-3 M1_ENC_A, U48-5 M1_ENC_B, U48-11 M1_ENC_Z. Inputs: 1A/1B = 2/1 on M1_ENC_AP/AN, 2A/2B = 6/7 on BP/BN, 3A/3B = 10/9 on ZP/ZN; 4A/4B/4Y (14/15/13) open. |
| 3 | M1_ENC_A/B/Z at J2 7/11/9, balls F2/A1/F1, bank 5 | OK (stale line ref) | CHANNEL_PINS[1] ends ("J2",7),("J2",11),("J2",9); MODULE_IO J2 7 = F2 bank 5, J2 9 = F1 bank 5, J2 11 = A1 bank 5. SOM p5: J2 7 = IOB26A, 9 = IOB26B, 11 = IOB24A; SOM p3 (U1D "Bank5"): IOB24A = A1, IOB26A = F2, IOB26B = F1. SPEC sec. 3: J2 7 F2 bank 5 3.3V, 9 F1, 11 A1. CORRECTION: the constraint table is now at circuit.py lines 966-968, not "~960-962". |
| 4 | Bank 5 supply: VCCIO5/VCCIO10 on VDD_3V3, SOM p2 | OK | SOM p2, U1G "Power": ball D2 "VCCIO5/VCCIO10" to VDD_3V3 (D4 VCCIO4 also VDD_3V3). Side note, not in this pinlog: circuit.py line ~896 cites this as "SOM p3"; p2 is the right page. |
| 5 | VDD_3V3 from U1300 TMI7003C fed by VCC_5V, SOM p4 | OK | SOM p4: U1300 TMI7003C, VIN1/2/3 on VCC_5V, SW2 -> L1301 -> VDD_3V3 (442K/100K feedback). |
| 6 | Board VCCIO inputs: only VCCIO0/1, 2/3, 6/7 to +3V3 | OK (stale line ref) | MODULE_OTHER: J1 24,26 VCCIO0/1; J1 29,31 VCCIO6/7; J2 2,4 VCCIO2/3; socket_nets() maps every "VCCIO..." to +3V3. SPEC p. "3. Description of pinout": J2 2,4 "VCCIO2/3 Input"; Minimum System note "Mainboard provides VCCIO0/1, VCCIO2/3, VCCIO6/7". CORRECTION: the cited "circuit.py lines 887-891" are now the module 5 V supply comment; the bank-supply text is at lines 893-896 and the data at 1013-1029 (MODULE_OTHER) and 1055 (socket_nets). |
| 7 | U48 VOH >= VCC - 0.1 V at 100 uA, RX p5 | OK | RX p5, 6.5: VOH, VID = 200 mV, IOH = -100 uA, min VCC - 0.1 V (and 2.4 V min at -5 mA). |
| 8 | U48 Ioff +-100 uA, VCC = 0, VO 0 or 5.5 V, RX p5 | OK | RX p5, 6.5: "Output current with power off", VCC = 0 V, VO = 0 or 5.5 V, max +-100 uA. |
| 9 | GW5A IHS 150 uA max at VIN = VIL(max), DS p49 table 3-8 | OK | DS printed p49 (PDF 59), 3.1.4 Table 3-8: IHS, I/O, VIN = VIL(MAX), 150 uA (120 uA on TDI/TDO/TMS/TCK). |
| 10 | GW5A-25 abs max VCCIO -0.5..3.75 V, no I/O VIN row, DS p45 table 3-3 | OK | DS printed p45 (PDF 55): Table 3-3 lists VCC, VCCIO, VCCX, VCCLDO, VEFUSE only; continuation on p46 adds MIPI and temperature, still no I/O input-voltage row. |
| 11 | Gowin sequencing + "Support hot socket", UG p4-5 sec. 3.1 and 3.3 | Quotes OK, CITATION WRONG | "Support hot socket" is on p4 in chapter 2 "GPIO Overview", not sec. 3.1 (3.1 is "GPIO Level Standard", p5, and says nothing on this). The sequencing sentence is sec. 3.3 "Power Supply Requirements", starting p5 and ending p6 ("...core voltage / and pin voltage"). CORRECTION: "UG304-1.3.8E p4 ch. 2 (GPIO Overview); p5-6 sec. 3.3". |
| 12 | TMI7003C timing not on disk: UNVERIFIED | OK | No TMI7003C file in docs/datasheets. Still unverified. |
| 13 | 3.3 V on a pin of an unpowered bank: UNVERIFIED (DS p49) | OK | DS gives IHS only at VIN = VIL(max) (row 9) and no I/O VIN absolute maximum (row 10). Still unverified. |

## Ratings: is each pin used within its limits?

- U48 VCC (16) on +3V3. +3V3 = 0.6 V x (1 + 453k/100k) = 3.318 V nominal; with VFB 0.588-0.612 V (TLV62569
  SLVSDG1C p4) 3.25-3.38 V before resistor tolerance (1 % resistors would add about +-0.02 V). Inside RX p4
  recommended 3.0-3.6 V and far under the 6 V absolute maximum (RX p4, 6.1). OK.
- G (4) on +3V3: RX p4 VI(G) -0.5..6 V abs, VIH 2..5.5 V recommended. OK. G-bar (12) on GND: VIL 0..0.8 V. OK.
- 1Y/2Y/3Y into FPGA bank 5: RX p4 VO -0.5..6 V abs. At the FPGA the output can reach U48's VCC, so at most
  about 3.38-3.40 V. GW5A-25 LVCMOS33 VIH max is 3.45 V (DS printed p61, Table 3-23, PDF 71) and DS gives no I/O
  absolute maximum (Table 3-3, p45). So with bank 5 powered the pin is under VIH(max) by about 50 mV. Note that
  this is margin against a recommended DC figure, not an absolute maximum, and depends on the module's own
  VDD_3V3 being up. With bank 5 UNPOWERED (module 3.3 V later than or absent while the board's +3V3 is up) the
  pin sees up to 3.4 V on an unsupplied bank: not quantified by Gowin, as rows 12-13 already say. Current into the
  pin is limited only by U48's output drive (IO +-20 mA abs, RX p4); no series resistor is drawn.
- 1A/1B..3A/3B: bias from +3V3 (2.2k up on +, 4.7k/4.7k on -), encoder up to 5 V: inside VIC -7..7 V (RX p4
  recommended) and VI -14..14 V abs (RX p4). OK. 4A/4B/4Y left open (receiver 4 unused).

## Gaps (not errors in the rows)

- The pinlog is a check of one claim (bank 5 back-drive), not a full pin log: it has no pin NUMBERS, and no rows
  for G-bar (12), GND (8), the A/B inputs or the unused fourth receiver. All were checked here against RX p3 and
  the netlist and are right; the log could carry them.
- board/dual/out/dual.xml (14:56) is older than circuit.py (15:03); the U48 rows of encoder_port() agree with it,
  but the netlist was not regenerated (read-only task).
