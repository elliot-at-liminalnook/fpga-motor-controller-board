# Re-check of board/dual/pinlog/BAS16LT1G.md (2026-12-10, read-only)

Sources opened: docs/datasheets/onsemi_bas16.pdf (onsemi BAS16LT1/D Rev. 16, Sept 2026, 8 pages), pdftotext of
p1-p7, rendered p1 (maximum ratings table, to read the µ symbols) and rendered p6 (case 318 outline, footprint).
Nets: board/dual/circuit.py line 1124-1125 (source) and board/dual/out/dual.xml (netlist, 14:56; circuit.py was
saved later at 15:03, but the D2 line in the source gives the same nets). Footprint file:
board/channel/channel.pretty/TI_DBZ0003A_SOT-23-3.kicad_mod.

## Rows checked: 6 (pin 1, pin 2, pin 3, partial power, footprint, symbol)

| row | datasheet check | net check | ratings check | result |
|---|---|---|---|---|
| D2 pin 1 ANODE, RUN_F | p7 STYLE 8 "PIN 1. ANODE"; p1 drawing "1 ANODE", "STYLE 8". p2: VF max 715 / 855 / 1000 mV at 1 / 10 / 50 mA, CD 2.0 pF at VR = 0. p1 (rendered): IF 200 mA, IFSM 36.0 A at 1 µs, 3.0 A at 1 ms. Fig. 2 on p3 has -40 C and -55 C curves (typical) | circuit.py by_name A -> RUN_F; netlist RUN_F = D2.1, R103.2, U54.2 (A); RUN_F_IN = J7.5, J8.5, R102.1, R103.1 | Forward currents 1.8-5.5 mA << 200 mA; 1.5 mW << 225 mW PD (p1). RUN_F 5.5 + 0.855 = 6.36 V < U54 VI max 6.5 V (SCES218AA p5). U54 TA -40 to 125 C for DBV (p6), so the -40 C cold case is the right one. Cold-case caveat already stated in the row | OK |
| D2 pin 2 NC | p7 STYLE 8 "2. NO CONNECTION" | circuit.py "NC": None; netlist net unconnected-(D2-NC-Pad2) | n/a | OK |
| D2 pin 3 CATHODE, +5V_F | p7 STYLE 8 "3. CATHODE"; p1 VR 100 V; p2 IR max 1.0 µA at 100 V, 50 µA at 75 V 150 C, 30 µA at 25 V 150 C | circuit.py K -> +5V_F; netlist +5V_F = C122, C124, C125, C126, C154, D2.3, D3.1 (K), J7.1, J8.1, R145.1, U45.1 (Vcc1), U46.3 (VCC), U46.5 (VIO), U54.5 (VCC): matches the log's list | Worst reverse ~9.2 V (Vishay SMBJ p2, SMBJ5.0A VC 9.2 V) or ~6 V with RUN_F clamped negative (U54 IIK -50 mA, p5); both << 100 V | OK (nit, below) |
| D2 partial power | diode has no supply pin (p7 style 8) | only +5V_F / RUN_F nets, both far side | rail ~1.19 V per circuit.py sum; < 0.5 mA forward | OK |
| D2 footprint | p6 recommended footprint: 3x 0.56 wide, 3x 0.95 long, 0.95 pitch, 2.90 overall; b 0.37-0.50, HE 2.10-2.64 (table p6) | .kicad_mod: pad 1 (-1.05,-0.95), pad 2 (-1.05,+0.95), pad 3 (+1.05,0), all 1.3 x 0.6: spans 0.40-1.70 mm covering onsemi's 0.50-1.45 mm | n/a | OK |
| D2 symbol | p7 style 8 order 1 A, 2 NC, 3 K | board/channel/pins/BAS16.csv: 1 A, 2 NC, 3 K (cites Nexperia BAS16_SER) | n/a | OK |

## Rows wrong: 0

No pin number, name, function, page/figure or net is wrong. Every rating cited is on the page given.

## Nits (not wrong, worth tidying)

1. Header: "note ... (circuit.py line 1097)". The part is now at circuit.py line 1124 (the note at 1124, nets at 1125);
   the file was edited after the log was written. Correction: "circuit.py line 1124".
2. Pin 3 row: "Leakage into RUN_F ... 30 uA x 20 kohm = 0.6 V ... (sum in circuit.py)". circuit.py's own sum
   (line ~466) adds U54's 5 µA input current (SCES218AA p7): 35 µA x 20 kohm = 0.70 V. Correction: "0.70 V with
   the inverter's 5 uA (circuit.py sum)". Still under the 1.41 V low threshold; conclusion unchanged.
3. Pin 1 row: "24 V wrong plug with 5 V present: ~1.8 mA" vs circuit.py's (24 - 5.5) / 9.9 kohm = 1.9 mA. Rounding
   only; either is far inside 200 mA.

## Not covered by this re-check

- The ESD figure ("< 1 A for well under 1 us") was not recomputed against an ESD model; only the 36 A at 1 µs
  rating it is compared with was confirmed (p1).
- The 60.3 V case was checked for the diode only, not for the 0603 resistors around it.
- The netlist dual.xml is 7 minutes older than circuit.py; nets were confirmed from the circuit.py source line as
  well, but no fresh netlist was generated (read-only instruction).
