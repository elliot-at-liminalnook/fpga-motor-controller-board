# SN74LVC1G123DCTR (U43, watchdog): placement claim check

| Item | Board (pcbnew, kicad/dual.kicad_pcb, 14:31, layout.py 14:30) | Source | Result |
|---|---|---|---|
| U43 pin 6 Cext (WDT_C) | (97.245, 70.62) | circuit.py 371-372 by_name | - |
| U43 pin 7 Rext/Cext (WDT_RC) | (97.245, 69.97) | circuit.py 371-372 | - |
| U43 pin 8 VCC (+3V3) | (97.245, 69.32) | circuit.py 371-372 | - |
| C119 WDT_C/WDT_RC | (107.75, 69.275)/(109.3, 69.275): 10.6 mm to pin 6, 12.1 mm to pin 7 | circuit.py 374 | far; right of hole at SEAM_X+11, y 73 (layout.py 148) |
| R99 +3V3/WDT_RC | pad 2 (98.3, 78.805): 8.9 mm to pin 7 | circuit.py 373 | far |
| C120 decoupling | +3V3 pad (93.35, 73.165): 5.5 mm to pin 8 (2.5 mm to pin 3, CLR on +3V3) | circuit.py 375 | farther than "as close as possible" |
| TI decoupling guidance | "0.1-uF decoupling capacitor ... as close as possible to the device" | SCES586E 8.2.2 (after Table 8-1), p15 | confirmed text |
| TI bypass guidance | "as close to the power terminal as possible" | SCES586E section 9, p16 | confirmed text |
| Cext/Rext placement | no TI placement note (section 10 only discusses trace corners) | SCES586E 10.1, p16 | no reference, design decision |
| Cause | system group split in two by pack_in either side of the hole | layout.py 475-476 | confirmed |
| Project's own claim | "each is placed against its pin by layout.py's put_beside" - not true for C120/C121 | layoutcheck.py 438 | contradicted |
| Tracks on WDT_C/WDT_RC | none | pcbnew | unrouted |
| Earlier reviews | audit, footprints, lessons, claims: no placement finding for U43/C119/C120/R99 | board/reviews/*.md | new |
