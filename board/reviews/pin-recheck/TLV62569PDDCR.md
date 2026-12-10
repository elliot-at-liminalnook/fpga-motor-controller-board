# Re-check: board/dual/pinlog/TLV62569PDDCR.md (U53, TLV62569PDDCR)

Read-only. Nothing was run except pdftotext on the datasheet and a text read of board/dual/kicad/dual.kicad_sch.
Datasheet: docs/datasheets/tlv62569.pdf, TI SLVSDG1C (Dec 2016, rev. Oct 2017), 30 pages. PDF page number = printed page number.

## Pinout (SLVSDG1C p3, "5 Pin Configuration and Functions", DDC = SOT23-6 column)
1 EN (I, "Do not leave floating"), 2 GND (PWR), 3 SW (PWR), 4 VIN (PWR), 5 PG (O, open drain, TLV62569P only,
pull-up "should not be connected to any voltage higher than 5.5V"), 6 FB (I).
Symbol channel:TLV62569 as embedded in dual.kicad_sch: EN 1, GND 2, SW 3, VIN 4, PG 5, FB 6. Matches. Instance is U53.

## Rows

| Row | Pin no./name/function | Cited page | Net in circuit.py (line 836-837) | Within rating | Verdict |
|---|---|---|---|---|---|
| 4 VIN | correct | p4 (VUVLO falling 2.3 typ / 2.45 max, hyst. 100 mV) and p7 7.3.5 ("shuts down the device") both correct | +5V, matches | yes, see below | correct |
| 1 EN | correct | p3 correct | +5V, matches | yes: EN abs max 6 V (p3) | correct |
| 3 SW | correct | p3 6.1: SW (DC) -0.3 to VIN+0.3 V; note (1) "stress ratings only and the device is not switching"; SW (AC, <10 ns) -3 to 9 V. Correct. Datasheet has no "body diode" or "reverse" text anywhere (full-text search), as the row says | BK33_SW; L (SRP4020TA) BK33_SW -> +3V3 at line 839, matches | yes in operation; power-down case as the row states (brief, not a datasheet figure) | correct |
| 5 PG | correct | p7 table 1 (LOW for 1.4 V < VIN < VUVLO; HIGH Z for VIN <= 1.4 V) correct | RUN, matches; RUN_NOR -10k- RUN is at line 1265, not 1254 | yes, see below | correct (stale line number only) |
| 2 GND | correct | p3 correct | GND, matches | - | correct |
| 6 FB | correct | p3, p4 (VFB 0.588/0.6/0.612 V) correct | BK33_FB, matches (453k 1% to +3V3, 100k 1% to GND, 6.8p across upper) | yes | correct |

## Ratings check (net voltage against the pin's limits)
- VIN, EN on +5V. Abs max 6 V (p3 6.1); recommended VIN 2.5 to 5.5 V (p4 6.3). +5V comes from the TPS62933 with
  53.6k over 10.2k (circuit.py 823-824): TPS62933 VFB 788/800/812 mV (SLUSEA4D p6) gives 5.00 V typ, 5.08 V at VFB max;
  5.17 V if the two resistors are 1 % (circuit.py states no tolerance for them). Under 5.5 V. NOT COVERED: transients.
  The TPS62933's own output OVP is 112/115/118 % (SLUSEA4D p7), i.e. 5.6 to 5.9 V, above the 5.5 V recommended and
  just under the 6 V absolute maximum; a load-dump overshoot to that level is not checked anywhere I read.
- PG on RUN. RUN's only high source is the SN74LVC1G02 NOR (VCC = +3V3) (circuit.py 1119) through 10 kohm (1265); the
  other connection is an input (circuit.py 390). So PG sees at most +3V3 (3.6 V): under the 6 V abs max (p3) and the
  5.5 V pull-up limit (p3, p7 7.4.2). Sink 3.6 V / 10k = 0.36 mA, under ISINK_PG 1 mA (p4 6.3); VPG,OL 0.4 V max at
  1 mA, VIN = 5 V (p4).
- FB at 0.6 V (0.65 V even if +3V3 sat at 3.6 V): under the 5.5 V abs max (p3).
- SW: in operation within -0.3 to VIN+0.3 V DC (p3). Power-down: the row's own statement stands, +3V3 holdover can
  put SW above VIN+0.3 V briefly; the datasheet gives no figure for it (checked). Not re-computed here.

## Rows checked: 6. Rows wrong: 0.

Nits (not datasheet errors; circuit.py line numbers have drifted since the log was written):
- PG row: "10k R, line 1254" -> circuit.py line 1265 (`R("can", "10k", "RUN_NOR", "RUN", ...)`).
- "Circuit text checked: circuit.py 1244-1253" -> the [18] comment is lines 1250-1255 ("a buck cannot lift above its input" is line 1255).
- "M<n>_FPGA_EN 1.5k pull-down (circuit.py 368)" -> line 369.
- check.py "~690-710" -> the PG check is lines 696-715 (PG_HIZ_BELOW at 696, the comparison at 711). Close enough.
