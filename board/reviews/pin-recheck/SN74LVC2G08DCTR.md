# Re-check of board/dual/pinlog/SN74LVC2G08DCTR.md (2026-12-10, read-only)

Datasheets read (docs/datasheets, pdftotext -layout):
- sn74lvc2g08.pdf = TI SCES198N (Dec 2015)
- drv8353.pdf = TI SLVSDY6A (Jun 2019)
- tlv62569.pdf = TI SLVSDG1C (Oct 2017)
Nothing was run in the project. circuit.py was read, not executed, so the reference designators U21 / U42 are NOT verified.

## Pin/net header (enable gate and trip gates) -- checked, correct
SCES198N p3, section 5 "Pin Configuration and Functions", Pin Functions table (DCT = DCU = YZP numbering):
1 1A in, 2 1B in, 3 2Y out, 4 GND, 5 2A in, 6 2B in, 7 1Y out, 8 VCC. board/channel/pins/SN74LVC2G08.csv matches all eight.

board/dual/circuit.py (read 2026-12-10):
- enable gates, line ~365: 1A=M<n>_FPGA_EN, 1B=M<n>_TRIP_OK, 1Y=M<n>_EN_REQ, 2A=M<n>_EN_REQ, 2B=SYS_OK, 2Y=M<n>_EN, VCC=+3V3, GND=GND. Matches the log. FPGA_EN has 1.5 kohm to GND (line ~368, PULL_DOWN = "1.5k"). Matches.
- trip gates, line ~309: 1A=INH_x, 1B=TRIP_OK, 1Y=DRV_INH_x, 2A=INL_x, 2B=TRIP_OK, 2Y=DRV_INL_x, VCC=+3V3. Matches; INH/INL are in PULLED_DOWN (line 146).
- SYS_OK = SN74LVC1G08(A=WDT_OK, B=RUN), VCC +3V3 (line ~392). Matches.
- RUN_NOR -> 10 kohm -> RUN (line ~1269); TLV62569PDDCR PG = RUN, EN = +5V, VIN = +5V (line ~837). Matches.
- LM5164 VIN = EN/UVLO = VBUS (line ~789); TPS62933 VIN = +12V (line ~807). Matches.

## Table rows

| # | Row | Datasheet check | Result |
|---|---|---|---|
| 1 | 2G08 VCC operating 1.65-5.5 V; data retention only 1.5 V | SCES198N p5, 6.3 Recommended Operating Conditions: exactly so | correct |
| 2 | 2G08 VO 0 to VCC | SCES198N p5, 6.3: VO 0 .. VCC | correct |
| 3 | 2G08 VIL 0.8 V at VCC 3-3.6 V | SCES198N p5, 6.3: 0.8 V max | correct |
| 4 | DRV8353 ENABLE/INHx/INLx VIL 0.8 max, VIH 1.5 min | SLVSDY6A p12, 7.5, "LOGIC-LEVEL INPUTS (ENABLE, INHx, INLx, nSCS, SCLK, SDI)" | correct |
| 5 | DRV8353 RPD 100 kohm typ | SLVSDY6A p12, same logic-input group, "To GND", 100 kohm typ | correct |
| 6 | DRV8353 tWAKE 1 ms max; p53-54 8.4.1.1/8.4.1.2 wording | p12: tWAKE 1 ms max "VVM > VUVLO, ENABLE = 3.3 V to outputs ready"; p53 8.4.1.1 and p54 8.4.1.2 both say tWAKE "must elapse before the device is ready for inputs" | correct |
| 7 | DRV8353 VM UVLO falling 8.0 / 8.3 / 8.8 V | SLVSDY6A p15, VVM_UV: 8.0/8.3/8.8 is the DRV835x (non-R) row. The board's part is DRV8353RS (circuit.py), an R device (p3 device table: DRV8353R = 350 mA (R); DRV8353RS = SPI). Its row "DRV835xR: VM falling, UVLO report" is 8.0 / 8.3 / **8.6** V max | WRONG: max is 8.6 V for DRV8353RS. Conclusion of the row unchanged (still far above where +3V3 collapses). The p53 quote "when VVM < VUVLO, all external MOSFETs are disabled" is correct |
| 8 | TLV62569 tSS 900 us typ | SLVSDG1C p4, 6.5: 900 us for TLV62569PDDC (800 us is DBV only). Board uses TLV62569PDDCR. 0.15/3.3 x 900 = 40.9 us | correct |
| 9 | TLV62569 PG 95 % rising, 90 % falling; VOL 0.4 V at 1 mA | SLVSDG1C p4, 6.5: VPG 95 % / 90 % typ; VPG,OL 0.4 V max at ISINK = 1 mA (VIN = 5.0 V, TJ = 25 C conditions) | correct. Note: these are typical/25 C figures, as circuit.py already says ("NOT COVERED") |

Also confirmed (cited in the log's text, not a row): SLVSDG1C p7 Table 1 "PG Pin Logic": PG low for 1.4 V < VIN < VUVLO; released for VIN <= 1.4 V. Matches.

## Ratings (net voltage vs absolute maximum)
SN74LVC2G08 abs max (SCES198N p4, 6.1): VCC -0.5..6.5 V; VI -0.5..6.5 V; VO (high/low state) -0.5..VCC+0.5 V. Recommended VI 0..5.5 V (p5).
- VCC = +3V3: inside 1.65-5.5 V operating.
- Inputs: FPGA_EN, INH_x, INL_x come from FPGA banks fed from +3V3 (circuit.py ~893-897, "every signal on this board is at 3.3 V"); TRIP_OK from SN74LVC1G74 at +3V3; EN_REQ from the same gate; SYS_OK from SN74LVC1G08 at +3V3. All <= 3.3 V nominal, well inside 5.5 V recommended / 6.5 V abs max. Inputs are Ioff/5.5 V tolerant (p1, p6 Ioff), so an input high while VCC is lower is not a damage case.
- Outputs: M<n>_EN, DRV_INH_x, DRV_INL_x drive DRV8353 digital pins, abs max -0.3..5.75 V (SLVSDY6A p10, 7.1, "Digital pin voltage (ENABLE, ... INHx, INLx ...)"); VIH 1.5 V min (p12). 3.3 V output is within both.
Within ratings. Not covered: rail-sag behaviour between 0.8 and 1.65 V (the log's own subject) and edge rates.

## Summary
Rows checked: 9 table rows plus the 8-pin header mapping (enable gates and trip gates). Rows wrong: 1 (row 7, DRV8353RS VM UVLO falling max is 8.6 V, SLVSDY6A p15 DRV835xR row, not 8.8 V).
