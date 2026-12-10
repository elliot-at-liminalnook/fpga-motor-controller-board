# BAS16LT1G pin log (board/dual/circuit.py, read 2026-12-10)

Datasheet: onsemi BAS16LT1/D Rev. 16, September 2026, docs/datasheets/onsemi_bas16.pdf (BAS). Read with pdftotext;
p1 maximum ratings, p2 electrical table and p3 Fig. 2 checked on rendered pages (the "m" in the extracted text is µ:
IR is in µA). Package: case 318 (98ASB42226B), style 8 on PDF p7; recommended footprint on PDF p6.

One instance only: D2, group "can", value BAS16LT1G, symbol channel:BAS16 (board/channel/pins/BAS16.csv: 1 A, 2 NC, 3 K),
footprint channel:TI_DBZ0003A_SOT-23-3, note "stop line clamp to the far side's 5 V" (circuit.py line 1097).

Nets traced from circuit.PARTS:
- RUN_F: R103 10k pin 2 (from RUN_F_IN, connector J7/J8 pin 5, R102 10k to GND_F), U54 SN74LVC1G14 pin 2 (A), D2 pin 1.
- +5V_F: the cable's 5 V (J7/J8 pin 1), U45 ISO7763 VCC1, U46 TCAN1044AV VCC and VIO, U54 VCC, C122/C124/C125/C154 100 nF,
  C126 4.7 uF, D3 SMBJ5.0A cathode, R145 2.7k bleed to GND_F, D2 pin 3.

| ref | pin | name | net | datasheet requirement (page) | as drawn | OK/defect |
|---|---|---|---|---|---|---|
| D2 | 1 | ANODE | RUN_F | Style 8: pin 1 anode (PDF p7; also p1 drawing "1 ANODE"). Forward: VF <= 715 mV at 1 mA, 855 mV at 10 mA, 1000 mV at 50 mA, all at TA = 25 C only (p2). IF 200 mA peak; IFSM 36 A for 1 us, 3 A for 1 ms (p1). Capacitance 2.0 pF max at VR = 0 (p2). No application circuit given | Anode on the stop line after the 10 kohm series resistor. Normal run: RUN_F at the cable's 5 V, diode at ~0 V. Stop: RUN_F 0 V, 5.5 V reverse at most. 24 V wrong plug with 5 V present: ~1.8 mA forward, 1.5 mW. 24 V with 5 V absent: ~1.9 mA. 60.3 V battery on the stop wire (not a covered case): ~5 mA forward, within 200 mA. ESD on pin 5 through 10 kohm: < 1 A for well under 1 us, within IFSM 36 A at 1 us | OK. Minor: the RUN_F <= 6.36 V sum (5.5 V + 0.855 V) uses the 25 C maximum; p2 gives no maximum when cold; Fig. 2 (p3, typical) shows VF rising about 0.13-0.15 V from 25 C to -40 C at ~2 mA. Estimate at -40 C, ~1.9 mA: about 0.86 V (typical -40 C curve plus the 25 C max-to-typical spread), RUN_F ~6.36 V against U54's 6.5 V limit (G14 p5). Under it, but no guaranteed figure covers it |
| D2 | 2 | NO CONNECTION | (none) | Style 8: pin 2 "NO CONNECTION" (PDF p7). No instruction to tie it | Pad present, no net | OK |
| D2 | 3 | CATHODE | +5V_F | Style 8: pin 3 cathode (PDF p7). VR 100 V continuous (p1); IR <= 1.0 uA at 100 V 25 C, 30 uA at 25 V 150 C, 50 uA at 75 V 150 C (p2) | Cathode on the far side's 5 V. Largest reverse voltage: +5V_F at the SMBJ5.0A's 9.2 V surge clamp (TVS p2) with RUN_F low, or 5.5 V against RUN_F held near -0.5 V by U54's input clamp with -24 V on the wire: <= ~10 V, against 100 V. Leakage into RUN_F (wire open, run reads low): 30 uA x 20 kohm = 0.6 V, under U54's 1.41 V low threshold (sum in circuit.py) | OK |
| D2 | (all) | partial power | | Diode has no supply of its own | Only far-side nets touch it; battery-side rails (12 V, 5 V, 3.3 V) and the module being unplugged do not reach it (isolator U45 between). Far side unpowered with the stop wire high: diode forward-feeds +5V_F, R145 holds it at ~1.2 V (circuit.py sum); diode current < 0.5 mA | OK |
| D2 | footprint | SOT-23-3 | | onsemi recommended footprint (PDF p6): 3 pads 0.56 wide x 0.95 long, 0.95 pitch (1.90 between pins 1 and 2), 2.90 outside-to-outside, so pad centres +/-0.975 mm and inner gap 1.0 mm. Leads: b 0.37-0.50, HE 2.10-2.64 (p6) | channel:TI_DBZ0003A_SOT-23-3: pads 1.3 x 0.6 at x = +/-1.05, pins 1 and 2 at y = -/+0.95, pin 3 opposite; pads span 0.40 to 1.70 mm from centre, covering onsemi's 0.50 to 1.45; same pin order and handedness as the onsemi top view rotated 90 degrees | OK (closes the "onsemi's own was not compared" item in datasheet-log.md) |
| D2 | symbol | | | onsemi style 8 order 1 A, 2 NC, 3 K (PDF p7) | board/channel/pins/BAS16.csv heading cites Nexperia BAS16_SER; pins 1 A, 2 NC, 3 K are identical | OK (already logged in datasheet-log.md, "The BAS16's symbol ...") |

Not covered: no board operating temperature range is written in circuit.py, so the cold case above is taken at -40 C
(U54's TA range, G14 p6). The -NC ordering codes added in Rev. 16 (p4, p5) are not explained in the datasheet; the part
drawn is plain BAS16LT1G.
