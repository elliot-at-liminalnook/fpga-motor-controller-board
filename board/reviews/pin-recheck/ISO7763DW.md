# Re-check of board/dual/pinlog/ISO7763DW.md (U45, TI ISO7763DW)

Read-only. Nothing was run except pdftotext on the PDFs and a read of KiCad's
installed symbol library.

Sources used (all in docs/datasheets):
- ISO = iso7763.pdf, TI SLLSER1H (Rev. H, Jan 2024), 52 pages
- CAN = tcan1044a-q1.pdf, TI SLLSFJ3D (Rev. D, Oct 2024)
- BK3 = tlv62569.pdf, TI SLVSDG1C (Rev. C, Oct 2017)

Result: 11 rows checked. 0 rows wrong in substance (pin, name, function, net,
datasheet figure). 2 rows have wrong line references, and 1 row cites no page.
Details below.

## Row by row

| # | Row | Check | Verdict |
|---|---|---|---|
| 1 | IND -> CAN_TX, side 2 input, VCCI = +3V3 | ISO p5 fig 4-4 and table 4-1 (column ISO7763): IND = pin 12, I, "Input, channel D", on the VCC2 (pin 16) side. circuit.py 498: "IND": "CAN_TX", "Vcc2": "+3V3" | OK |
| 2 | OUTD -> CAN_TX_F -> TCAN1044AV TXD | ISO p5: OUTD = pin 5, O, "Output, channel D", side 1. circuit.py 497 "OUTD": "CAN_TX_F"; 507 TCAN "TXD": "CAN_TX_F". CAN p3 table 5-1: TXD pin 1, digital input, integrated pull-up | OK |
| 3 | VCC2 = +3V3 | ISO p5: VCC2 pin 16, "Power supply, side 2". circuit.py 498 | OK |
| 4 | VCC1 = +5V_F | ISO p5: VCC1 pin 1, "Power supply, side 1". circuit.py 497 | OK |
| 5 | UVLO: UVLO+ 2 typ / 2.25 max, UVLO- 1.7 min / 1.8 typ, cited p7 (5.3) | ISO p7, 5.3 Recommended Operating Conditions: Vcc(UVLO+) nom 2, max 2.25 V; Vcc(UVLO-) min 1.7, nom 1.8 V; hysteresis 100 min / 200 nom mV | OK |
| 6 | Function table, p29 table 7-2 note (1) | ISO p29 table 7-2 note (1): outputs undetermined when 1.7 V < VCCI, VCCO < 2.25 V. Default HIGH for the part without F (same table) | OK |
| 7 | TCAN STB = GND_F, normal mode; TXD low = dominant (CAN p3, p16) | circuit.py 507 "STB": "GND_F". CAN p3 table 5-1: STB pin 8, input with pull-up. CAN p16 8.3.1.7: STB "can be tied directly to GND" for normal mode only; 8.3.2: dominant corresponds to logic low on TXD | OK |
| 8 | TXD dominant time-out 1.2 to 4.0 ms (CAN p8, p17; circuit.py 504) | CAN p8: tTXD_DTO min 1.2, max 4.0 ms. CAN p17 8.3.3 describes it. circuit.py 504 says so | OK |
| 9 | 3.3 V soft start tSS 900 us typ (PDDC), SLVSDG1C | BK3 p4 (Electrical Characteristics): tSS 900 us typical for TLV62569PDDC/DRL/PDRL (800 us for DBV); no min or max given | Value OK; **no page cited: add "BK3 p4"** |
| 10 | PG on RUN, circuit.py 831, 1244-1253 | PG is on RUN at circuit.py **837** (TLV62569 part, "PG": "RUN") and the reasoning is at **1250-1264**, with R RUN_NOR -> RUN at **1265**. Line 831 is the output-capacitor comment; 1244-1249 are audit_fixes and SYS_OK lines | Net OK; **line reference wrong: should be 837, 1250-1265** |
| 11 | Existing NOT COVERED, sim/18_can/README.md ~132-135 | The text ("An isolator output that goes LOW by itself in the undetermined band while its input is high...") is at README lines **151-155**, under "What this does not cover" (line 140). Lines 132-135 are the change notes | Content OK; **line reference wrong: should be 151-155** |

## Ratings (voltage on each net against the pin's absolute maximum)

ISO p6, 5.1: VCC1, VCC2 -0.5 to 6 V; INx, OUTx -0.5 to VCCx + 0.5 V, never over
6 V (note 3); output current +/-15 mA. ISO p7, 5.3: supplies 2.25 to 5.5 V;
IOH -4 mA at 5 V, -2 mA at 3.3 V; VIH 0.7 x VCCI.

| Pin | Net | Voltage on it | Limit | Verdict |
|---|---|---|---|---|
| VCC1 (1) | +5V_F | cable 5 V, 5.5 V at most (circuit.py's own figure); 5.2 V at most in the 24 V wrong-plug case (circuit.py comment) | 6 V abs, 5.5 V operating | Within. Swapped cable (rail below GND_F) is under -0.5 V: already logged as not survived, circuit.py ~1327 |
| VCC2 (16) | +3V3 | 3.318 V (circuit.py 827) | 6 V abs, 5.5 V operating | Within |
| IND (12) | CAN_TX | FPGA ball H8, bank 1 (circuit.py 988), whose VCCIO0/1 is on +3V3 (circuit.py 893-894, 1055) - the same rail as VCC2 | VCC2 + 0.5 V | Within: the driver cannot rise above the isolator's own supply |
| OUTD (5) | CAN_TX_F | swings to VCC1, at most 5.5 V | TCAN TXD (logic input) -0.3 to 6 V (CAN p4, 6.1) | Within. TXD is a CMOS input with a pull-up (CAN p3), well inside OUTD's -4 mA |

Pins not in the pinlog (they are in circuit.py 497-498), checked against ISO
p5 and KiCad's installed symbol `Isolator:ISO7763DW` (numbers agree on all 16
pins): INA(2) CAN_RX_F, INB(3) STOP_F, INC(4) GND_F, OUTE(6)/OUTF(7) open,
GND1(8) GND_F, GND2(9) GND, INF(10)/INE(11) GND, OUTC(13) FAR_LOST, OUTB(14)
STOP_ISO, OUTA(15) CAN_RX. Inputs on side 1 are driven from +5V_F parts and on
side 2 from GND, so all stay within VCCx + 0.5 V. Not wrong rows; the file is
a claim check for channel D, and the full 16-pin list is in
board/datasheet-log.md line 201.

## Observations (not wrong rows)

- Row 9's "about 150 us in the band" is 0.55 V / 3.3 V x 900 us, a linear ramp
  from a TYPICAL figure; BK3 gives no maximum tSS. The margin to 1.2 ms is 8x,
  but it is not bounded by the datasheet. The row also covers power-up only:
  the time +3V3 spends in 1.7 to 2.25 V while it decays at power-down is not
  worked out.
- ISO p29 note (2) (a strongly driven input can weakly power a floating VCC)
  is not mentioned in the pinlog. Here each input is driven from its own side's
  rail (CAN_TX from bank 1 on +3V3), so it does not obviously apply.
- board/datasheet-log.md line 201 calls side 1 "the logic side at 5 V"; in
  circuit.py side 1 is the far (cable) side. Wording only.

## What this re-check does not cover

- The FPGA output's VOH against ISO VIH (0.7 x 3.3 = 2.31 V): the Gowin
  datasheet was not opened.
- Whether the generated schematic/netlist matches circuit.py (no tool run).
