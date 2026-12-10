# Re-check of board/dual/pinlog/TPS62933DRLR.md (U52), 2026-12-10

Read only. Nothing in the project was run or changed.

Sources:
- Datasheet: docs/datasheets/tps62933.pdf, TI SLUSEA4D (revised August 2022). Its sha256 starts 16ec2eac43c7374e, the
  same as board/datasheet-log.md line 382. Read with pdftotext -layout; page numbers are the printed page footers.
- Nets: board/dual/circuit.py lines 806-807 (the U52 part() call) and 819-824 (its passives), as on disk now.
- Pads: board/dual/kicad/dual.kicad_pcb, read as text by a small parser of my own in the scratchpad. pcbnew was not
  used. Pad centres are rotated by each footprint's angle.

## Pins, names, functions and cited pages: all 9 rows correct

| row | pin | name | datasheet check | net in circuit.py | net on the PCB pad | verdict |
|---|---|---|---|---|---|---|
| 1 | 3 | VIN | p3, Fig 7-1 and Table 7-1: VIN = 3, "Supply input pin ... Input bypass capacitors must be directly connected to this pin and GND". p38 sec 10.3: "Use a 100-nF capacitor connected directly to the VIN and GND pins" | "VIN": "+12V"; C 100n 25V +12V/GND (line 820) | U52.3 +12V, C141.1 +12V | correct |
| 2 | 3 | VIN | p40 sec 12.1: "Place the input and output capacitors as close as possible to the IC" (the log quotes this only in part) | C 10u 25V +12V/GND (line 819) | C140.1 +12V | correct |
| 3 | 4 | GND | p3: GND = 4, ground pin, "The path to CIN must be as short as possible"; p38 and p40 as above | "GND": "GND" | U52.4 GND, C141.2 GND | correct |
| 4 | 4 | GND | p40 | GND | C140.2 GND | correct |
| 5 | 4 | GND | p40 (output capacitors close to the IC) | C 22u +5V/GND (lines 823-824) | C144.2 GND | correct |
| 6 | 5 | SW | p3: SW = 5, "Switching output ... Connect to the power inductor". p40: "Keep the SW trace as physically short and wide as practical" | "SW": "BK5_SW"; L by_number 1 = BK5_SW (line 821) | U52.5 BK5_SW, L2.1 BK5_SW | correct |
| 7 | 8 | FB | p4 Table 7-1 (continued): FB = 8, "Connect FB to the tap of an external resistor divider". p40: "Place the feedback divider as close as possible to the FB pin" | "FB": "BK5_FB"; R 10.2k BK5_FB/GND (line 823) | U52.8 BK5_FB, R136.1 BK5_FB | correct |
| 8 | 8 | FB | p40 | R 53.6k +5V/BK5_FB (line 822) | R135.2 BK5_FB | correct |
| 9 | - | L2 out | p40 (not an IC pin) | L by_number 2 = +5V | L2.2 +5V, C144.1 +5V, C145.1 +5V | correct |

Small point (not an error): row 1 cites the pin table as "p3". Fig 7-1 and the first part of Table 7-1 are on p3. FB (row 7) is
on p4, in the table's continuation. The log gives the FB row only p40. The pin itself is on p4.

## Stale since the log was written (log 14:57; circuit.py 15:03, layout.py 15:04, dual.kicad_pcb 15:04)

These are not wrong pins. They are line numbers and positions that no longer match the files.

1. Header "net (circuit.py 800-801)": wrong now. Lines 800-801 are the 12 V regulator's output capacitors. The U52 call is at
   **lines 806-807**.
2. Every pad coordinate and distance in the table is out of date. The 5 V parts were placed again after the log was
   written. Measured now, from U52's pad centre to the other part's pad centre, straight line:

   | row | log said (mm) | now (mm) | pad now |
   |---|---|---|---|
   | 1 C141.1 to U52.3 | 6.9 | 1.56 | (3.97, 12.09) |
   | 2 C140.1 to U52.3 | 3.2 | 3.71 | (1.82, 12.10) |
   | 3 C141.2 to U52.4 | 8.5 | 1.87 | (3.97, 13.64) |
   | 4 C140.2 to U52.4 | 5.2 | 3.96 | (1.82, 13.99) |
   | 5 C144.2 to U52.4 | 7.8 | 5.95 | (4.62, 18.48) |
   | 6 L2.1 to U52.5 | 11.1 | 7.05 | (13.88, 14.20) |
   | 7 R136.1 to U52.8 | 5.1 | 4.83 | (8.10, 15.81) |
   | 8 R135.2 to U52.8 | 7.5 | 4.74 | (6.45, 15.81) |
   | 9 L2.2 to C144.1 / C145.1 | 14.6 / 18.7 | 18.17 / 13.42 | L2.2 (19.33, 14.20) |

   U52 now sits at (6.27, 11.845), 0 degrees, top side. Pads 1-4 are at x 5.53 and pads 5-8 at x 7.01, at y 11.1 to 12.6.
   C141 (100 nF) is now the part nearest to VIN/GND, as p38 asks.
3. "Cause: board/dual/layout.py 544-545": the pack_in call for the 5 V parts is now at **line 634**. Its box changed from
   (0.8, 9.9, 11.8, 23.0) to (0.8, 10.5, 11.8, 20.4), with gap=0.25. It still packs a box. Nothing places a part against
   a pin.
4. "board/dual/layoutcheck.py 438 prints ... put_beside": no longer true. Lines 436-440 now measure the distances. A comment
   there records that the old claim was wrong.

## Ratings: the circuit keeps every pin within its absolute maximum (p5, sec 8.1; recommended conditions p5, sec 8.3)

| pin | net and voltage on it | abs max (p5) | recommended (p5) | verdict |
|---|---|---|---|---|
| 3 VIN | +12V, nominally 12 V | -0.3 to 32 V | 3.8 to 30 V | within ratings |
| 5 SW | BK5_SW, swings from about 0 to 12 V | -0.3 to 32 V DC; -3 to 33 V for < 10 ns | -0.1 to 30 V DC; -3 to 32 V for < 10 ns | within ratings |
| 6 BST | BK5_BST, 100 nF 16 V to SW; the chip charges it internally | BST-SW -0.3 to 6 V; BST to SW + 6 V | BST-SW up to 5.5 V | within ratings, because nothing outside drives it |
| 8 FB | BK5_FB, about 0.8 V (divider tap) | -0.3 to 6 V | -0.1 to 5.5 V | within ratings |
| 4 GND | GND | - | - | - |
| (not in the log) 2 EN | open, so enabled (p3) | -0.3 to 6 V | to 5.5 V | within ratings: not tied to +12V |
| (not in the log) 1 RT | open, so 500 kHz (p3) | -0.3 to 6 V | - | within ratings |
| (not in the log) 7 SS | BK5_SS, 33 nF to GND | -0.3 to 6 V | - | within ratings; p4 says "Do not float" and sets 6.8 nF as the least; 33 nF meets that |

What this ratings check does not cover:
- "12 V" is the net's name and the design value of the LM5164 stage. I did not re-derive it here from the LM5164
  datasheet. A fault that put VBUS straight onto +12V (for example a shorted LM5164 high-side switch) is not covered.
  Whether VBUS can exceed 32 V was not checked.
- Ringing on SW depends on the layout, which is not routed yet ("No tracks yet" in the log). It cannot be checked
  against the -3 V / 33 V transient limit until there is copper.
- p38 also says "Do not allow the output voltage to exceed the input voltage". Whether anything can back-feed +5V when
  +12V is off was not checked.

## Result

TPS62933DRLR: 9 rows checked. 0 rows wrong on pin number, name, function, cited page or net. Every row's pad coordinates
and distances are stale: the board was placed again after the log was written. The header's circuit.py line reference
(800-801, should be 806-807) and the layout.py and layoutcheck.py line references in "Cause" are stale too.
