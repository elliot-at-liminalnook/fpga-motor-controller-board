# Re-check: board/dual/pinlog/SN74LVC1G14DBVR.md

Read only. Datasheet docs/datasheets/sn74lvc1g14.pdf, read with pdftotext: TI SCES218AA, April 1999, revised
October 2025 (header of every page). Nets read from board/dual/circuit.py (15:03) and from the pad nets in
board/dual/kicad/dual.kicad_pcb (15:04). Distances worked out from the footprint and pad coordinates in that
.kicad_pcb file, as text. pcbnew was not run.

## Result

6 rows checked. 0 rows wrong on pin, name, function, net or page. All 6 rows are STALE in their two distance
columns, and so is the "Cause" paragraph. The pinlog measured a board written at 14:31. layout.py and
dual.kicad_pcb were rewritten at 15:04, and the capacitors now sit next to their pins.

## Pin, name, function, page

| Row | Pinlog says | Datasheet | circuit.py / pcb net | Verdict |
|---|---|---|---|---|
| U18 pin 5 VCC, +3V3 | 5 VCC | Table 4-1 p4: DBV pin 5 = VCC, "Positive Supply"; Fig. 4-1 p3 DBV top view | by_name VCC "+3V3" (line 356); pcb U18 pad 5 = +3V3 | OK |
| U18 pin 3 GND, GND | 3 GND | Table 4-1 p4: DBV pin 3 = GND, "Ground" | GND; pcb U18 pad 3 = GND | OK |
| U39 pin 5 VCC, +3V3 | 5 VCC | as above | +3V3 (same loop, motor 2); pcb U39 pad 5 = +3V3 | OK |
| U39 pin 3 GND, GND | 3 GND | as above | GND; pcb U39 pad 3 = GND | OK |
| U54 pin 5 VCC, +5V_F | 5 VCC | as above | by_name VCC "+5V_F" (line 1116); pcb U54 pad 5 = +5V_F | OK |
| U54 pin 3 GND, GND_F | 3 GND | as above | GND_F; pcb U54 pad 3 = GND_F | OK |

- Package: SN74LVC1G14DBVR is "SOT-23 (DBV) | 5" in the ordering table (p17 area, pdftotext line 886). So the DBV
  column of Table 4-1 applies.
- Source "SCES218AA p13, 7.3" is right for the capacitor claim. Section 7.3, Power Supply Recommendations, is on the
  page with footer 13. It recommends 0.1 uF and says the capacitor "must be installed as close to the power pin as
  possible". No distance in mm is given. Figure 7-3 (p14) is a layout example for the DPW package only, not DBV.
- Gap, not an error: the Source column cites only p13. The pin numbers come from Table 4-1 on p4, which the row
  does not cite. circuit.py line 1104 does cite "SCES218AA p4".
- Capacitor refs and notes match: C56 and C115 have Note "trip inverter 1 decoupling", and C154 has Note "far-side
  inverter decoupling". Each is on +3V3/GND or +5V_F/GND_F with pad 1 on the supply and pad 2 on ground. U18 and U39
  have Note "trip, Schmitt inverter 1" (A = M<n>_OC_N, Y = M<n>_OC). U54 has Note "stop line, far-side Schmitt
  inverter".

## Distance columns: stale (all 6 rows)

These are pad centre to pad centre, on the current dual.kicad_pcb. All parts are on F.Cu.

| Part | Pinlog: cap pad to pin | Now | Pinlog: nearest 100 nF | Now |
|---|---|---|---|---|
| U18 pin 5 to C56 pad 1 | 26.4 | 1.77 | C121 / C55, 6.0 | C56 itself, 1.77 (next: C59, 6.76) |
| U18 pin 3 to C56 pad 2 | 22.0 | 5.57 | | |
| U39 pin 5 to C115 pad 1 | 26.4 | 1.77 | C114, 6.0 | C115 itself, 1.77 (next: C118, 6.76) |
| U39 pin 3 to C115 pad 2 | 22.0 | 5.57 | | |
| U54 pin 5 to C154 pad 1 | 7.9 | 1.77 | C125, 4.1 | C154 itself, 1.77 (next: C124, 10.12) |
| U54 pin 3 to C154 pad 2 | 3.4 | 5.57 | | |

How these were worked out: for example, U18 is at (85.425, 86.250) with rotation 0, so pad 5 (+1.3, -0.95) is at
(86.725, 85.300). C56 is at (88.495, 84.525) with rotation 90, so pad 1 (-0.775, 0) is at (88.495, 85.300). That
puts them 1.77 mm apart. I used KiCad's counter-clockwise, y-down rotation. If that convention were wrong, the figure
would be 2.35 mm. Either way the capacitor sits beside the pin, not 26 mm away. The capacitor is turned so that
pad 1 faces the VCC pin. Its ground pad is 5.57 mm from pin 3, on the other side of the chip, so the ground return
goes through the plane. Nothing here checks that return.

"Cause" paragraph: out of date. layout.py now packs a chip and its own capacitors as one piece (pack's docstring,
layout.py ~388-391, dated 2026-12-10, and beside_its_chip, line 381). The line numbers it cites are also stale: the
trip pack_in is now line 526 and the CAN cable side is line 661 (it cited 437 and 568). LAYOUT.md line 104 still lists
"a check ... of each small chip's decoupling distance" as not done. That is still true: nothing measures this
automatically.

Correction: re-measure the distance columns on the 15:04 board (VCC 1.77 mm, GND 5.57 mm for all three). Replace
the "Cause" paragraph with a note that the 14:31 fault was fixed by the 15:04 pack change. Add "Table 4-1 p4" to
the Source column for the pin numbers.

## Ratings in use (SCES218AA p5 Absolute Maximum, p6 Recommended)

Absolute maximum (p5): VCC -0.5 to 6.5 V. VI -0.5 to 6.5 V. VO in the high or low state -0.5 to VCC + 0.5 V.
IIK and IOK -50 mA. IO +-50 mA. Current through VCC or GND +-100 mA. Recommended (p6): VCC 1.65 to 5.5 V,
VI 0 to 5.5 V.

- U18 and U39: VCC is +3V3, within limits. Input M<n>_OC_N has a 3.3 kohm pull-up to +3V3 and LM339LV open-drain
  outputs pulling down, so it is 0 to 3.3 V: OK. Input M<n>_OC (U19/U40) is driven by U18/U39 at 0 to 3.3 V: OK.
- U54: VCC is +5V_F, the cable's 5 V. circuit.py assumes 5.5 V at most, which is the edge of the recommended range
  and under the 6.5 V absolute maximum. That 5.5 V is an assumption about the cable's supply. Nothing on this board
  limits it.
- U54 input RUN_F: in normal use 0 to 5 V. With 24 V on the stop wire and the cable's 5 V present, circuit.py gives
  6.36 V. That is under the 6.5 V absolute maximum (p5) with 0.14 V margin, but over the 5.5 V recommended (p6), as
  circuit.py says. The 0.855 V diode drop comes from the BAS16 datasheet, which I did not re-read here. With -24 V
  on the stop wire: 2.4 mA through the input clamp, against IIK -50 mA (p5). Footnote 2 on p5 allows going below
  -0.5 V when the current rating is kept: OK. With 24 V and the cable's 5 V absent: VCC up to 5.2 V, under 6.5 V: OK.
- U54 output STOP_F drives the isolator's input (a high-impedance input). VO stays within 0 to VCC: OK.

Not covered: whether the cable's 5 V really stays at or under 5.5 V; the BAS16 figure; the input and output
thresholds (p7), which no row of this pinlog claims.
