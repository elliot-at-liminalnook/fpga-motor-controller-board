# Re-check: board/dual/pinlog/TangPrimer25K_J1_J2.md (2026-12-10)

Part: Sipeed Tang Primer 25K module (GW5A-25 MG121N) through two DF40 sockets, J12 = module J1, J13 = module J2, plus the J14 programming header.

Read-only: nothing was run except pdftotext/pdftoppm on the datasheets and an XML parse of the netlist that already exists, board/dual/out/dual.xml.

## Result

- **Rows checked:** all 126 pin rows (J12 1-60, J13 1-60, J14 1-6). The 10 rows of the partial-power table were also checked.
- **Pin number, ball, bank, name and net:** 0 wrong.
  - Every ball, bank, pin name and power or ground pin agrees with SPEC p6-9 (J2 odd pins p6, J2 even p7, J1 odd p8, J1 even p9) and with SOM p3 and p5.
  - Every net agrees with circuit.py: `socket_nets()` with MODULE_OTHER, CHANNEL_PINS, BOARD_PINS, JTAG_PINS and STARTUP_PINS, traced by hand.
  - The nets also agree with the exported netlist out/dual.xml, pin by pin for J12, J13, J14, R139-R142 and C149-C153. Caveat: dual.xml (14:56) is 7 minutes older than circuit.py (15:03), but the hand trace of the current circuit.py gives the same nets.
- **Rows wrong:** 15, all in the citation or requirement column. None is an electrical defect.

## Rows wrong, with the correction

| rows | what the row says | what the datasheet says | correction |
|---|---|---|---|
| J13 (module J2) pins 1, 19, 29, 35, 41, 47, 53, 59 (GND), 8 rows | "ground; SPEC s3 p7-9" | J2's odd pins, all its ground pins included, are on SPEC **p6**. SPEC p7 (J2 even pins) has no ground. | "ground; SPEC s3 p6; SOM p5". The J12 ground rows are correct: pins 1, 15, 27, 45, 59 on p8; 2, 28, 50, 60 on p9. |
| J13 pins 52, 54, 56, 58, 60 (VDD_5V0 Input), 5 rows | "0.3 A/contact, 50 V (HRS p3 table)" | The ratings are on HRS **p5**, the "Product Specifications" table (PDF page 5, printed 5): "Rated Current 0.3A (Note 1)", "Rated Voltage 50V AC/DC". Note 1 says the 120-position part is 0.25 A. HRS p3 is the features page. | "0.3 A/contact (60 positions), 50 V AC/DC (HRS p5, Product Specifications)". The values and 5 x 0.3 = 1.5 A are correct. |
| J13 pin 15 (ball E1, RDWR_B) | "weak pull-up while loading (UG987 3.3 p8)" | UG985 p6 lists RDWR_B as "I, internal weak pull-down". UG304 3.3 p5 says "The state of CONFIG-related I/Os varies depending on the configuration mode". | "RDWR_B: internal weak pull-down as a configuration pin (UG985 p6). Its state during MSPI loading is not stated (UG304 3.3 p5)." The pin is open, so OK still stands. |
| J13 pin 17 (ball D1, CLKHOLD_N/SSI3; SOM p3 calls it SSPI_HOLDN) | "weak pull-up while loading (UG987 3.3 p8)" | UG985 p5 lists CLKHOLD_N as "I, internal weak pull-down" and SSI3 as "I, internal weak pull-up". UG304 3.3 p5 is as above. | "CLKHOLD_N: internal weak pull-down (UG985 p5). State during MSPI loading not stated (UG304 3.3 p5)." The pin is open. UG987 3.5.1 p10 asks for a pull-down on SSPI_HOLDN *or* a pull-up on SSPI_CSN; it is met by R142 (4.7k TMS/SSPI_CSN to MOD_3V3). OK still stands. |

## Confirmed as cited (spot list of the claims re-read)

**Gowin datasheet, DS1103-1.1.1E** (the document's own page numbers):
- T3-3 p45: VCCIO abs max 3.75 V.
- T3-6 p48: VCCIO 1.14-3.465 V.
- T3-20 p56: LVCMOS33 3.135-3.465 V.
- T3-7 p48-49: VCCIO ramp 0.06-15 mV/us; the VCCIO line is on p49.
- T3-8 p49: hot-socket leakage 150 uA (I/O) and 120 uA (TDI/TDO/TMS/TCK), only at VIN = VIL(max).
- T3-11 p50: POR on VCCIO of banks 4/5/7.
- T3-16 p53: IIH 210 uA for VCCIO < VIN < VIH(max); pull-up 400/150/50 uA.
- T3-23 p61: LVCMOS33 VIL 0.8 V, VIH 2.0 to 3.45 V, VOH = VCCIO - 0.4 V.

**Gowin hardware design guide, UG987-1.3.3E:**
- 2.4 fig 2-1 p4: ferrite bead plus capacitor on each supply.
- T3-1 p6: RECONFIG_N high for 1 ms after power is stable. Note [1]: READY/DONE are open drain with a weak pull-up inside.
- 3.1.2 p7: "external pull-up resistance is required"; fig 3-1 shows 1k pull-ups on READY and DONE (the 4.7k parts are LED drivers).
- 3.3 p8: PUDC_B low means every GPIO is weakly pulled up; note [1] says 25K parts use Medium strength.
- 3.5.1 p10: the SSPI_HOLDN / SSPI_CSN sentence.
- fig 4-1 p13: 4.7k TCK pull-down, 0.1 uF at the header's VCCIO pin, SP3003_04XTG ESD array.

**Gowin pinout, UG985-1.9.5E:**
- p6: TMS, TCK, TDO, TDI and RECONFIG_N have weak pull-ups inside.
- Pin List MG121N, p12-15:
  - p12: B2 = D08/LPLL1_T_FB0, C2 = D09/LPLL1_C_FB0, E1 = GCLKC_10B/RDWR_B/LPLL1_C_IN1, D1 = CLKHOLD_N/SSI3, D8 = RECONFIGN, E8 = READY.
  - p13: D7 = DONE; A2 shorted to IOB8A D05/SO/SSI1.
  - p12/p14: A3 shorted to IOB10B D04/SI/SSI0.
  - p12: B1 shorted to IOB10A SSPI_CS_N; C1 shorted to IOB14A SSPI_CLK.
  - p15: IOT29A/PUDC_B is grounded inside the package, so the pull-up-during-loading claim applies.

**Gowin I/O guide, UG304-1.3.8E:** 3.3 p5: after configuration the I/O state is "None", set by software.

**Sipeed module schematic (SOM):**
- p2: VCCX H3/G9/G6/G3, VCCIO4 D4 and VCCIO5/10 D2 are all on VDD_3V3; C1015-C1017 give 100 nF per VCCIO pair.
- p3: MIPI M0_* pins.
- p4: TMI7003C (1V8/3V3/2V5) and two SY8089, EN tied to VCC_5V; 10 uF + 100 nF on VDD_3V3.
- p5: the connector pinout and the shield tabs to GND.

**Sipeed dock schematic, DOCK p1:** L1/L2/L3 are PZ1608D300-3R0TF beads from VDD_3V3 to VCCIO0/1, VCCIO6/7 and VCCIO2/3. D8_RECONFIG is a label with no other connection.

**Sipeed specification, SPEC s1.4 p5:** VCC_5V 3.6-5.5 V; working current "Depends on actual operating conditions".

**TI parts:**
- DRV8353 (DRV):
  - p5: nFAULT and SDO are open drain and need a pull-up.
  - p11: open-drain pull-up voltage 0-5.5 V; open-drain current up to 5 mA.
  - p12: logic inputs (ENABLE, INHx, INLx, nSCS, SCLK, SDI) have VIH 1.5 V and a 100 kohm pull-down to GND.
- ADS7038 (ADS) p3: "SDO goes hi-Z when CS is high".
- ISO7763 (ISO) p29 table 7-2: an open input gives the default output, High for parts without the F suffix (the part is ISO7763DWR).
- TLV62569 (TLV):
  - p4: VFB 0.588/0.6/0.612 V; tSS 900 us.
  - p6: power-save mode "rises slightly above the nominal output voltage", not quantified.
- AM26LV32E (AM26) p5: Ioff +-100 uA at VCC = 0.

## Use within ratings (voltage on the net vs the pin's limits)

- **+3V3 bank supplies and every signal driven from +3V3:**
  - From the TLV62569 feedback (453k 1 % over 100k, as circuit.py states), +3V3 is 3.20 V at the low corner (0.588 x (1 + 453 x 0.99/101)) and 3.44 V at the high corner (0.612 x (1 + 457.5/99)).
  - Against VCCIO: inside 3.135-3.465 V (T3-20 p56) and well under the 3.75 V abs max (T3-3 p45).
  - T3-3 gives no separate abs max for I/O input voltage. The binding limit is VIH max 3.45 V (T3-23 p61), which leaves 10 mV at the high corner, plus an unquantified power-save rise (TLV p6). The pinlog already records this as minor.
- **DRV8353 open-drain lines:**
  - nFAULT: 10k to 3.44 V is 0.34 mA.
  - SDO: 4.7k is 0.73 mA.
  - Both are under the 5 mA open-drain limit, and the pull-up voltage is inside 0-5.5 V (DRV p11).
- **MOD_3V3 (bank 4/10 pull-ups R139, R140, R142; J14 pin 1):** each pull-up goes to its own bank's supply, so no over-voltage is possible. The TMI7003C datasheet was not read, so MOD_3V3's own tolerance and current are unverified. The pinlog says so.
- **Bank 5 encoder inputs (J13 7/9/11):**
  - In steady state, at most 3.44 V from the AM26LV32E on +3V3 arrives into a bank on MOD_3V3. That is at or under VIH max 3.45 V; above VCCIO the input current is <= 210 uA (T3-16 p53).
  - During power-up and power-down it is unverified, because the hot-socket limit is given only at VIN = 0.8 V (T3-8 p49). The pinlog already lists this as a minor defect.
- **+5V:**
  - Spread: TPS62933 VFB is 0.788-0.812 V (TPS62933 SLUSEA4D p6, TJ 0-85 C). Assuming 1 % resistors (circuit.py does not state the tolerance of the 53.6k/10.2k pair), +5V is 4.85-5.17 V, inside the module's 3.6-5.5 V (SPEC s1.4 p5).
  - Current: 5 contacts x 0.3 A = 1.5 A (HRS p5) against circuit.py's 200 mA allowance for the module.
- **Unused or open pins:** spare GPIOs, the MIPI pins, VDD_1V8 and VDD_2V5 are open, so nothing is applied to them.

## Noted but not counted as wrong

- **J13 7/9 (balls F2/F1):**
  - The pinlog and MODULE_IO give the second job as GCLKT_12/GCLKC_12, following SPEC p6 and SOM p3. UG985-1.9.5E p12 gives IOB26A/GCLKT_9B and IOB26B/GCLKC_9B.
  - The makers' documents disagree. It makes no difference to a plain encoder input. circuit.py already says "Not followed up".
- **J12 52 (ball E11):** SPEC p9 gives GCLKT_14A and UG985 p13 gives GCLKT_14. Naming only.
- **J12 17/25 (READY/DONE):** 4.7k is used where Gowin's fig 3-1 shows 1k. The row states both values and calls it OK. No source gives a maximum pull-up value, and the module also has a weak pull-up inside.
- **Two circuit.py comments with wrong citations (not pinlog rows):**
  - Line 1099 cites "UG987 4.1.1" for the TMS/SSPI_CSN pull-up; it is 3.5.1 p10. The pinlog's J13 23 row already says so.
  - Line 725 cites "specification v1.0, section 1.2" for "Working Current: Depends on actual operating conditions"; it is section 1.4, p5.
