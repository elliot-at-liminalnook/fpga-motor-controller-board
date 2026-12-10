# LM5164DDAR (U51) placement check — SNVSAU4D, docs/datasheets/lm5164.pdf

Board read: board/dual/kicad/dual.kicad_pcb (written 14:31, after layout.py 14:30), with pcbnew. Pad centre to pad centre.

| part | net | to | distance | datasheet requirement | page |
|---|---|---|---|---|---|
| R131 100k | BK12_RON | U51 pin 4 (12.3, 40.505) | 18.1 mm | "locate the RRON resistor as close as possible to the device"; RON to GND parasitic < 20 pF | p24 item 9; p25 fig 7-19 |
| C135 2.2n | BK12_BST / BK12_SW | U51 pin 7 / pin 8 | 18.7 / 18.9 mm | "Connect BST cap close to BST and SW" | p25 fig 7-19 |
| R132 453k | BK12_FB | U51 pin 5 (17.7, 40.505) | 20.4 mm | "Place both feedback resistors ... close to the FB pin" | p23 item 8; p24 7.4.1.2; p25 fig 7-19 |
| R133 49.9k | BK12_FB | U51 pin 5 | 19.6 mm | same | same |
| C137 56p | BK12_FB | U51 pin 5 | 18.7 mm | FB "high impedance node sensitive to noise" | p24 7.4.1.2 |
| R134 453k | BK12_SW | U51 pin 8 | 16.1 mm | ripple injection (fig 7-19 label) | p25 |
| C138 22u | +12V | L1 pad 2 (14.0, 21.0) | 16.3 mm | "Place the output capacitor close to the VOUT side of the inductor" | p24 7.4.1.1 |
| C139 22u | +12V | L1 pad 2 | 21.5 mm | same | same |

Cause: board/dual/layout.py place_supplies() line 552, pack_in(by("12 V"), 0.8, 23.6, 7.1, 49.5, ...) packs every
"12 V ..." note part not placed explicitly into a strip at x 0.8-7.1 mm; U51 is at (15.0, 38.6).
No tracks yet on any BK12_* or +12V net. layoutcheck.py uses copper_distances only for gate-driver caps (line 426).
Earlier reviews: footprints-2026-12-10.md covers only U51 EP vias and the footprint description; claims-2026-12-10.md #29
covers min off-time. LAYOUT.md line 103 lists "a check of ... each small chip's decoupling distance" as not done, but does
not record this placement.
Not checked: whether 18 mm of RON track exceeds 20 pF (an estimate suggests it does not); this is a TI layout guideline
breach, not an absolute-max violation.
