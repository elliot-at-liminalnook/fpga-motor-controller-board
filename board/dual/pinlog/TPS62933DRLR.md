# TPS62933DRLR (U52): layout placement check, 2026-12-10

Source: docs/datasheets/tps62933.pdf (SLUSEA4D), via pdftotext -layout. Pads: pcbnew.LoadBoard('board/dual/kicad/dual.kicad_pcb').
No tracks yet on +12V, BK5_SW, BK5_BST, BK5_FB or +5V (placement only).

| pin | name | net (circuit.py 800-801) | part that serves it | centre-to-centre distance (mm) | datasheet |
|---|---|---|---|---|---|
| 3 | VIN | +12V | C141 100n pad 1 (8.28,10.68) | 6.9 | p3 pin table: "Input bypass capacitors must be directly connected to this pin and GND"; p38: "100-nF capacitor connected directly to the VIN and GND pins" |
| 3 | VIN | +12V | C140 10u pad 1 (4.58,10.93) | 3.2 | p40 12.1: input caps "as close as possible to the IC" |
| 4 | GND | GND | C141 pad 2 (9.83,10.68) | 8.5 | p38, p40 as above |
| 4 | GND | GND | C140 pad 2 (6.49,10.93) | 5.2 | p40 |
| 4 | GND | GND | C144 pad 2 (7.92,16.29) | 7.8 | p40 (output caps close to IC) |
| 5 | SW | BK5_SW | L2 pad 1 (13.88,13.60) | 11.1 | p40: "Keep the SW trace as physically short and wide as practical" |
| 8 | FB | BK5_FB | R136 pad 1 (1.50,15.41) | 5.1 | p40: "Place the feedback divider as close as possible to the FB pin" |
| 8 | FB | BK5_FB | R135 pad 2 (9.75,13.62) | 7.5 | p40 |
| - | L2 out | +5V | C144 pad 1 / C145 pad 1 from L2 pad 2 (19.32,13.60) | 14.6 / 18.7 | p40 |

Cause: board/dual/layout.py 544-545, pack_in(self.chips_first(by("5 V")), 0.8, 9.9, 11.8, 23.0, ...) fills a box in list order; no part is put against a pin.
board/dual/layoutcheck.py 438 prints that other chips' decoupling "is placed against its pin by layout.py's put_beside": untrue for U52.
Earlier reviews: not named (audit finding 19 is capacitor dielectrics; footprints review is the land pattern descr). LAYOUT.md line 104 lists the decoupling-distance check as not done, but not this placement.
