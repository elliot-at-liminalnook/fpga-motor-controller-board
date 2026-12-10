# Re-check: board/dual/pinlog/SN74LVC1G08DBVR.md (U44, may-run gate)

Read-only. Datasheet: docs/datasheets/sn74lvc1g08.pdf, TI SCES217AA (revised August 2026), read with pdftotext.
Nets: board/dual/circuit.py. Positions: board/dual/kicad/dual.kicad_pcb, read as text (pcbnew not run).

## Datasheet facts used
- p3, section 4, DBV top view and Pin Functions table: 1 A input, 2 B input, 3 GND, 4 Y output, 5 VCC power.
  The symbol channel:SN74LVC1G08 in dual.kicad_sch and the PCB pads agree: 1 A, 2 B, 3 GND, 4 Y, 5 VCC.
- p4, 5.1 Absolute Maximum: VCC -0.5 to 6.5 V; VI -0.5 to 6.5 V; VO (high or low state) -0.5 to VCC+0.5 V; IO +/-50 mA; VCC/GND current +/-100 mA.
- p5, 5.3 Recommended: VCC 1.65 to 5.5 V; VI 0 to 5.5 V; input rise/fall 10 ns/V max at 3.3 V +/-0.3 V.
- p14, 8.3: "a 0.1μF bypass capacitor is recommended". p14, 8.4.1: place near the positive supply terminal, short ground return.

## Rows checked: 3

| Row | Pin/name/function | Page cited | Net vs circuit.py | Verdict |
|---|---|---|---|---|
| 1: pin 5 VCC, 0.1 uF | 5 VCC power: correct (p3) | p14 8.3: correct, quote exact | +3V3: correct (circuit.py 390; C121 "100n 50V X7R" +3V3/GND, line 391, PCB note "may-run gate decoupling") | Correct |
| 2: pin 5 VCC, placement | correct | p14 8.4.1: correct | +3V3 correct | WRONG (stale), see below |
| 3: pin 3 GND, placement | 3 GND ground: correct (p3) | "same" (p14 8.4.1): correct | GND correct | WRONG (stale), see below |

## Rows wrong, with correction
The pinlog (written 14:57) predates the last edits to circuit.py (15:03), layout.py and layoutcheck.py (15:04) and dual.kicad_pcb (15:04, committed 15:30). Its placement figures no longer describe the board.

- Header "circuit.py 377-379": U44 is now at circuit.py 389-390, C121 at 391. Lines 377-379 are comments.
- Row 2: the pinlog says pin 5 at (96.045, 75.035), C121 rot 0 with +3V3 pad at (93.35, 78.805), 4.63 mm away, GND pad nearer U44.
  Now: U44 at (94.745, 77.120) rot 0, so pin 5 is at (96.045, 76.170). C121 at (97.815, 75.395) rot 90: pad 1 +3V3 at (97.815, 76.170), pad 2 GND at (97.815, 74.620) (KiCad rotation, y down: local (x,y) -> (y, -x) for 90 deg; computed by hand, not by pcbnew).
  +3V3 pad to pin 5 = 1.77 mm, straight across on the same y. The +3V3 pad, not the GND pad, is now the one facing U44. Within layoutcheck.py's MAX_DECOUPLING 3.0 mm (a design decision, not a datasheet figure).
- Row 3: pin 3 GND is at (93.445, 78.070). C121's GND pad (97.815, 74.620) is 5.57 mm from it in a straight line, not 2.4 mm. The ground return path in copper is not known from this check (plane only, no tracks examined).
- Footer "layout.py 474-475 pack_in (not put_beside)" and "layoutcheck.py 438 ... not true for U44/C121": stale. layout.py 382-385 now has beside_its_chip() calling put_beside for each chip's capacitor (pack, "A CHIP AND ITS OWN CAPACITORS GO AS ONE PIECE (2026-12-10)"); the system group is placed by pack_in at layout.py 564-565. layoutcheck.py 438-440 now says the old "placed against the pin" claim was wrong and measures it (6b).

## Ratings: pins used within limits
- VCC (pin 5) = +3V3: inside 1.65 to 5.5 V recommended and 6.5 V absolute maximum (p4, p5).
- A (pin 1) = WDT_OK, from SN74LVC1G123 Q powered from +3V3 (circuit.py 383-384): at most about 3.3 V, under 6.5 V abs max and 5.5 V recommended.
- B (pin 2) = RUN, from a NOR gate powered from +3V3 (RUN_NOR, circuit.py 1119) through 10 kohm (line 1265), with the TLV62569 open-drain PG also on RUN (line 837): at most about 3.3 V. Within abs max.
  NOT within a recommended condition: the input edge rate. circuit.py 1261-1263 already records RUN's 10 kohm into about 4 pF as 12.1 ns/V at the steepest against the 10 ns/V limit (p5), OPEN for the owner. The pinlog has no row for this; it is an existing known issue, not a new finding.
- Y (pin 4) = SYS_OK, driving SN74LVC2G08 inputs (2B, both channels) and 1 kohm to the module (SYS_OK_R, line 1249): low current, far under +/-50 mA abs max. Output voltage is set by the device itself (VCC+0.5 limit cannot be exceeded by these loads).
- GND (pin 3) = GND.

## What this check does not cover
- The pinlog has no rows for pins 1, 2, 4 (A, B, Y). Their pin numbers and nets were checked here (above) but they have no logged entry; the datasheet reference log rule asks for one per IC connection.
- Pad positions computed by hand from the file text, not by pcbnew. Copper path lengths not measured. +3V3 overshoot not examined.
