# Re-check of board/dual/pinlog/LM5164DDAR.md (U51, TI LM5164DDAR)

Datasheet: docs/datasheets/lm5164.pdf, SNVSAU4D (Sept 2018, rev. Feb 2026), read with pdftotext.
Nets: board/dual/circuit.py lines 788-801 (part U51 by_name, and the R/C/L calls after it), and the pad nets in
board/dual/kicad/dual.kicad_pcb (read as text, 15:04 copy). Nothing was run: no lesson, simulation, build or router.

Note: the pinlog file is a placement table (part, net, pin, distance, layout requirement, page), not a full pin
table. All 8 rows were checked. The full pin map was checked as well (table at the end).

## Rows checked: 8. Rows wrong on pin / name / function / page / net: 0

| row | pin + name in log | datasheet (p3, Table 4-1) | net in circuit.py | quote and page in log | verdict |
|---|---|---|---|---|---|
| R131 100k | pin 4, RON | pin 4 RON, on-time resistor to GND | R 100k BK12_RON-GND (l.794) | p24 item 9: "locate the RRON resistor as close as possible to the device", 20 pF limit: verbatim. p25 fig 7-19: "Place resistor R8 close to the RON pin". | correct |
| C135 2.2n | pin 7 BST / pin 8 SW | pin 7 BST, pin 8 SW | C 2.2n 50V X7R BK12_BST-BK12_SW (l.795) | p25 fig 7-19 label "Connect BST cap close to BST and SW": verbatim | correct |
| R132 453k | pin 5, FB | pin 5 FB | R 453k +12V-BK12_FB (l.797) | p23 item 8 (the log drops "RFB1 and RFB2," with an ellipsis, fair); p24 7.4.1.2; p25 fig 7-19 "Place FB resistors very close to FB & GND pins" | correct |
| R133 49.9k | pin 5, FB | pin 5 FB | R 49.9k BK12_FB-GND (l.798) | same | correct |
| C137 56p | pin 5, FB | pin 5 FB | C 56p BK12_RA-BK12_FB (l.800) | p24 7.4.1.2 "high impedance node sensitive to noise": verbatim | correct |
| R134 453k | pin 8, SW | pin 8 SW | R 453k BK12_SW-BK12_RA (l.799) | p25 fig 7-19 label "Type 3 ripple injection" | correct |
| C138 22u | L1 pad 2, +12V | (coil, not an IC pin) | C 22u 25V +12V-GND (l.801); L1 pin 2 = +12V (l.796) | p24 7.4.1.1 "Place the output capacitor close to the VOUT side of the inductor": verbatim | correct |
| C139 22u | L1 pad 2, +12V | (coil) | same | same | correct |

## Stale figures in the log (not pin errors, but out of date)

The log was written from the 14:31 board. layout.py (15:04) has since moved U51 to (15.0, 40.0) and the small parts
into a row under it (layout.py lines 636-645; its comment cites "the pin review of 2026-12-10"). The board file of
15:04 gives (pad centre to pad centre, same method as the log):

| row | log says | board now |
|---|---|---|
| U51 pin 4 / pin 5 | (12.3, 40.505) / (17.7, 40.505) | (12.3, 41.905) / (17.7, 41.905) |
| L1 pad 2 | (14.0, 21.0) | (14.6, 23.0) |
| R131 to pin 4 | 18.1 mm | 11.4 mm |
| C135 to pin 7 / pin 8 | 18.7 / 18.9 mm | 15.6 / 15.5 mm |
| R132 to pin 5 | 20.4 mm | 12.6 mm |
| R133 to pin 5 | 19.6 mm | 11.3 mm |
| C137 to pin 5 | 18.7 mm | 5.5 mm |
| R134 to pin 8 | 16.1 mm | 11.6 mm |
| C138 to L1 pad 2 | 16.3 mm | 12.9 mm |
| C139 to L1 pad 2 | 21.5 mm | 13.3 mm |

"Cause" line: layout.py line 552 / pack_in(..., 0.8, 23.6, 7.1, 49.5) and "U51 is at (15.0, 38.6)" no longer
describe the file; the placement is now lines 640-645 (small parts in x 0.8-21.4, y 43.4-49.7). The finding still
stands: every part is still 5.5 to 15.6 mm from its pin, not at it (layout.py's own comment says so).

## Full pin map (datasheet p3, Table 4-1 and Figure 4-1) against circuit.py and the board

| pin | name | net (circuit.py l.789 by_name) | board pad net | ok |
|---|---|---|---|---|
| 1 | GND | GND | GND | yes |
| 2 | VIN | VBUS | VBUS | yes |
| 3 | EN/UVLO | VBUS | VBUS | yes |
| 4 | RON | BK12_RON | BK12_RON | yes |
| 5 | FB | BK12_FB | BK12_FB | yes |
| 6 | PGOOD | none (open) | unconnected-(U51-PGOOD-Pad6) | yes |
| 7 | BST | BK12_BST | BK12_BST | yes |
| 8 | SW | BK12_SW | BK12_SW | yes |
| EP | EP ("Connect the EP to the GND pin", p3) | GND | GND (pads 9 and "") | yes |

## Ratings (datasheet p4, 5.1 Absolute Maximum Ratings; 5.3 Recommended Operating Conditions)

| pin | most voltage on its net | abs max (p4) | verdict |
|---|---|---|---|
| VIN (2), EN/UVLO (3) | VBUS. Bus surge diode SMBJ58A clamps at 93.6 V at 6.4 A (docs/datasheets/vishay_smbj.pdf p2, row SMBJ58A) | 100 V; recommended VIN and VEN/UVLO up to 100 V | within, 6.4 V margin at the diode's rated clamp point. NOT COVERED: a surge above 6.4 A, where the datasheet gives no clamp voltage |
| SW (8) | follows VIN, so up to the same 93.6 V | 100 V; -1.5 V DC, -3 V for 20 ns | within on the high side. Negative ringing not checked (needs a simulation or measurement) |
| BST (7) | SW + internal bias; only the boot capacitor outside | BST-GND 105.5 V, BST-SW 5.5 V | within (no external source on BST) |
| BST-SW capacitance | 2.2 nF 50 V X7R | 1.5 to 2.5 nF abs max (p4); p3 asks for 2.2 nF 50 V X7R | within and as asked; a 2.2 nF part within +-13 % stays inside 1.5-2.5 nF (tolerance not named in circuit.py) |
| FB (5) | 12.09 V x 49.9k / (453k + 49.9k) = 1.20 V in regulation | 5.5 V | within. NOT COVERED: if R133 opens, FB rises toward 12 V through 453 kohm (about 26 uA), over 5.5 V |
| RON (4) | resistor to GND only, no outside source | 5.5 V | within |
| PGOOD (6) | open | 14 V | not exercised |

No pin is used outside its absolute maximum in normal operation.
