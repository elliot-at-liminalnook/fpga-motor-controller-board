# Re-check: board/dual/pinlog/LM339LVPWR.md (second LM339LV of each channel, comparators 3 and 4)

Read only. Datasheet: docs/datasheets/lm339lv.pdf, TI SNOSDA4D (rev. D, Nov 2023), 71 pages; pages are PDF pages, read with pdftotext.
Nets: board/dual/circuit.py lines 343-351 (cmp dict and the second part() call) and 1237-1243 (OV_SENSE divider).
Pin numbers: board/channel/pins/LM339LV.csv (the symbol is generated from it) agrees with Table 4-1 for all 14 pins.

## Result: 6 rows checked, 0 wrong

| Pin | Name | Datasheet (p5 Fig 4-5 / Table 4-1, SOIC/TSSOP column) | Net in circuit.py | Cited pages | Verdict |
|---|---|---|---|---|---|
| 8 | IN3- | 8 = IN3-, input, "Negative input pin of the comparator 3" | IN3- = M<n>_OV_SENSE; divider 41.2k + 41.2k over 3.3k (85.7k total), 1 nF C0G (lines 1240-1243) | p6 5.3: -0.1 to 5.6 V, yes. p12 5.11: VCM (GND) to (V+), VOS +-3 mV over -40..125 C, yes | correct |
| 9 | IN3+ | 9 = IN3+ | IN3+ = M<n>_OV_TRIP_REF; 10k over 23.7k from +3V3 (lines 340-341) = 2.321 V at 3.3 V | p6, p12 as above | correct |
| 14 | OUT3 | 14 = OUT3, output | OUT3 = M<n>_OC_N (cmp dict), 3.3k pull-up to +3V3 (line 353) | p20: the list under 6.4.3.2, case 1a (IN- above IN+ and offset -> low), yes | correct (see note 1) |
| 10 | IN4- | 10 = IN4- | IN4- = GND | p21 6.4.5: do not tie inputs together; any voltage in range with >= 50 mV between them; "one input can be grounded", yes | correct |
| 11 | IN4+ | 11 = IN4+ | IN4+ = M<n>_OC_HI_REF; 10k / 18.7k / 10k ladder: 3.3 x 28.7 / 38.7 = 2.447 V | p21 6.4.5; p20 case 1b (IN- below IN+ -> output high, i.e. released), yes | correct |
| 13 | OUT4 | 13 = OUT4 | OUT4 = M<n>_OC_N | p5 | correct |

## Ratings (net voltage against the pin's limits)

Limits: p6 5.1 absolute maximum: inputs -0.3 to 6 V from GND, 10 mA into an input; output -0.3 to 6 V. p6 5.3: inputs -0.1 to 5.6 V.
p20 6.4.3.1: input range "100mV below GND to 100 mV above V+". p20 6.4.3.2: inputs fault tolerant 0 to 5.5 V even with V+ at zero.
p19 6.4.1: pull-up current 100 uA to 1 mA recommended; outputs may be OR'd.

- IN3- (OV_SENSE = VBUS x 3.3 / 85.7 = VBUS x 0.0385). The bus is clamped by the SMBJ58A: 93.6 V at 6.4 A (docs/datasheets/vishay_smbj.pdf p2, row SMBJ58A). At 93.6 V: 3.60 V. Under the 6 V absolute maximum (reached at 155.8 V of bus) and under 5.6 V (5.3; 145 V of bus). Within fault tolerance with V+ off (5.5 V = 142.8 V of bus). Source impedance about 3.2 kohm: the 10 mA input limit cannot be reached below the 6 V rating. Within limits.
  NOT COVERED by the row: above about 88 V of bus (3.4 V on the pin, at a 3.3 V rail), IN3- is above V+ + 0.1 V, outside the p20 6.4.3.1 range and the p12 VCM range. p20 case 2 (IN- above range, IN+ inside) says the output is low, which is the tripped state wanted, so this is safe. The offset figure no longer applies there. The datasheet itself is inconsistent: 5.6 V on p6 against V+ + 0.1 V on p20.
- IN3+ 2.32 V, IN4+ 2.45 V, IN4- 0 V: all inside 0..V+ (3.3 V). Within limits.
- OUT3, OUT4: pulled to 3.3 V (abs max 6 V; pull-up 0 to 5.5 V p19). Sink current 3.3 V / 3.3 kohm = 1.0 mA, at the top of the 0.1 to 1 mA advice (p19). Total combined sink current must be under 200 mA (p19); this is 1 mA. Within limits.

## Notes (not wrong rows; citation precision and stale text elsewhere)

1. OUT3/OUT4 "open drain" and "shared" are not backed by a citation in the row. Add p19 6.4.1: open drain, logical OR of outputs allowed, pull-up 0.1 to 1 mA. Table 4-1 only says "Output".
2. "p20 6.4.3" is strictly the numbered list under 6.4.3.2 (Fault Tolerant Inputs) on p20. The content matches.
3. The pinlog's footer gives "circuit.py line ~1233". The "SNOSDA4D p8" text is at line 1239. Its claim is right: p8 is 5.7, TL3x1LV; p12 is 5.11, LM339LV; the figures are the same.
4. More p8 citations for the LM339LV, not listed by the pinlog, in board/datasheet-log.md:
   - Line 497 cites "p8: common-mode range". The row is also STALE: it describes the over-voltage check on comparator 4, using the bus x 10 / 334 and 3.3 V x 12.1 / 22.1. circuit.py now uses comparator 3, VBUS x 3.3 / 85.7 and 3.3 V x 23.7 / 33.7.
   - Line 935 cites "page 8" for the output-low level and "page 9" for the delay. The LM339LV's own values are on p12 (5.11): VOL 150 mV typical at 4 mA, the same figure. I did not open p13 for the delay.
5. Scope: this pinlog covers only comparators 3 and 4. IN1+/IN1-/IN2+/IN2-/OUT1/OUT2/V+/GND of this package (pins 1-7, 12) are not in it. No other LM339LV pinlog exists in board/dual/pinlog/.
