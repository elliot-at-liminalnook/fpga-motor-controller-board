# Re-check: board/dual/pinlog/SN74LVC1G123DCTR.md (U43, watchdog)

Datasheet: docs/datasheets/sn74lvc1g123.pdf, TI SCES586E (July 2004, revised March 2024), read with pdftotext.
The PDF's page numbers match its printed page numbers.
Read-only: no lesson, simulation, build, router or pcbnew run. Board positions come from parsing the text of
board/dual/kicad/dual.kicad_pcb (file dated 15:04).

The pin log is dated 14:57. circuit.py (15:03) and layout.py and dual.kicad_pcb (15:04) all changed after it.
So every circuit.py line number in it is now 12 lines out, and U43, R99 and C120 have moved.

## Pin, name, function, net (datasheet Figure 4-1 DCT, p3; Table 4-1 Pin Functions, p3)

| Pin | Name (Table 4-1) | Function (Table 4-1) | Net in circuit.py 383-384 | Net on board pad | Result |
|---|---|---|---|---|---|
| 1 | A | I, falling-edge input; needs B and CLR held high | GND | GND | OK (A held low, so B triggers) |
| 2 | B | I, rising-edge input; needs A low and CLR high | WDT_KICK | WDT_KICK | OK |
| 3 | CLR | I, clear, active low | +3V3 | +3V3 | OK (held high) |
| 4 | GND | ground | GND | GND | OK |
| 5 | Q | O, output | WDT_OK | WDT_OK | OK |
| 6 | Cext | "Connects only to the external capacitor" | WDT_C | WDT_C | OK (only C119 pad 1 on it) |
| 7 | Rext/Cext | "Connects to the external capacitor and resistor" | WDT_RC | WDT_RC | OK (R99 and C119 pad 2) |
| 8 | VCC | power | +3V3 | +3V3 | OK |

Pins 1 to 5 have no rows in the pin log. They were checked here as well.

## Pin-log rows, one by one

| # | Row | Result | Correction |
|---|---|---|---|
| 1 | pin 6 Cext (WDT_C) at (97.245, 70.62), circuit.py 371-372 | pin, name, net correct; position and line stale | now (97.245, 72.100); circuit.py 383-384 |
| 2 | pin 7 Rext/Cext (WDT_RC) at (97.245, 69.97) | pin, name, net correct; position and line stale | now (97.245, 71.450); circuit.py 383-384 |
| 3 | pin 8 VCC (+3V3) at (97.245, 69.32) | pin, name, net correct; position and line stale | now (97.245, 70.800); circuit.py 383-384 |
| 4 | C119 WDT_C/WDT_RC: 10.6 mm to pin 6, 12.1 mm to pin 7; circuit.py 374; hole layout.py 148 | nets correct; pads unchanged at (107.75, 69.275)/(109.3, 69.275); distances stale (U43 moved) | 10.9 mm to pin 6, 12.2 mm to pin 7; circuit.py 386. layout.py 148 (MOUNT_HOLES, SEAM_X+11, y 73) still correct. Still far. |
| 5 | R99 +3V3/WDT_RC: pad 2 (98.3, 78.805), 8.9 mm to pin 7; circuit.py 373 | nets correct; position stale | pad 2 now (94.950, 79.940), 8.8 mm to pin 7; circuit.py 385. Still far. |
| 6 | C120: +3V3 pad (93.35, 73.165), 5.5 mm to pin 8; circuit.py 375 | finding NO LONGER HOLDS | C120 now at (99.015, 70.025), rotated 90; +3V3 pad (99.015, 70.800) is 1.77 mm from pin 8, on the same y; GND pad (99.015, 69.250). Inside layoutcheck.py's MAX_DECOUPLING of 3.0 mm (a design-decision limit, no datasheet figure). circuit.py 387. Note: pin 4 (GND) is on the far side of the chip (93.445, 72.750), so the capacitor's ground return goes through the plane, not straight to pin 4. |
| 7 | TI decoupling: "0.1-uF decoupling capacitor ... as close as possible to the device", SCES586E 8.2.2 (after Table 8-1), p15 | correct | (8.2.2 starts on p14; the sentence is on p15 just after Table 8-1, before 8.2.3) |
| 8 | TI bypass: "as close to the power terminal as possible", section 9, p16 | correct | - |
| 9 | Cext/Rext placement: no TI note, 10.1 p16 only about trace corners | correct | 10.1 and 10.2 (Figure 10-1) are about trace corners only. Note: p5 footnote 2 does give a connection rule for Rext/Cext (see ratings below), not a placement rule. |
| 10 | Cause: system group split by pack_in either side of the hole, layout.py 475-476 | cause still true; line stale | now layout.py 564-565 ("left of the hole" / "right of the hole") |
| 11 | Project's claim "placed against its pin by put_beside", layoutcheck.py 438, contradicted | stale: the claim has been withdrawn | layoutcheck.py 439-442 now says the old claim was wrong and measures the distance (MAX_DECOUPLING = 3.0 mm) |
| 12 | Tracks on WDT_C/WDT_RC: none | correct | still 0 track pieces on WDT_C, WDT_RC (also WDT_KICK, WDT_OK) |
| 13 | Earlier reviews: no placement finding | not re-checked (not a pin fact) | reviews/pins-2026-12-10.md P22 now carries this finding, with the 14:31 positions |

## Ratings: voltage on each pin vs the datasheet

Every net on U43 is GND (0 V) or +3V3. WDT_KICK comes from FPGA bank 1 (J1 pin 16, ball G7, circuit.py 990), and
circuit.py 893-894 puts all bank supplies at +3V3. WDT_C and WDT_RC sit between 0 V and +3V3 (an RC network from +3V3).

| Item | Datasheet | On this board | Result |
|---|---|---|---|
| VCC, absolute maximum | -0.5 to 6.5 V (5.1, p4) | 3.3 V | OK |
| VCC, recommended | 1.65 to 5.5 V (5.3, p4) | 3.3 V | OK |
| Input voltage A, B, CLR, absolute maximum | -0.5 to 6.5 V (5.1, p4) | 0 to 3.3 V | OK |
| Input voltage, recommended | 0 to 5.5 V (5.3, p4) | 0 to 3.3 V | OK |
| Output Q in high or low state, absolute maximum | -0.5 to VCC + 0.5 V (5.1, p4) | 0 to 3.3 V (drives one SN74LVC1G08 input) | OK |
| VIH / VIL at VCC 3 to 3.6 V | 2 V min / 0.8 V max (5.3, p4) | FPGA drives 3.3 V LVCMOS on WDT_KICK | OK (FPGA output levels not checked here) |
| Unused inputs held at VCC or GND | 5.3 footnote 1, p5 | A = GND, CLR = +3V3 | OK |
| Rext, recommended minimum at VCC >= 3 V | 1 kohm (5.3 continued, p5) | 10 kohm | OK |
| Rext/Cext not tied directly to VCC or GND | 5.3 footnote 2, p5 | through 10 kohm to +3V3 and 100 nF to WDT_C | OK |
| Rext/Cext and Cext absolute maximum | none listed separately in 5.1 (p4) | 0 to 3.3 V | no separate rating; within VCC |

Not covered here: the 1.0 to 1.1 ms pulse figure cited elsewhere as p7; the FPGA's output levels; the
SN74LVC1G08 that reads Q.

## Summary

Rows checked: 13 pin-log rows, plus pins 1 to 5 (not in the log) and the ratings.
Wrong on pin number, name, function, datasheet page or net: 0.
Stale since the 15:03/15:04 changes: 8 rows (1, 2, 3, 4, 5, 6, 10, 11). Row 6's finding (C120 too far) no longer
holds (1.77 mm now). Row 11's contradiction has been fixed in layoutcheck.py. Rows 4 and 5 (C119 and R99 far from
pins 6 and 7) still hold.
