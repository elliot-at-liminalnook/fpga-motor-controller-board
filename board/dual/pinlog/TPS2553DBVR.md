# TPS2553DBVR (U47 motor 1, U49 motor 2): IN bypass capacitor placement

Datasheet: docs/datasheets/tps2553.pdf, TI SLVS841G (rev. October 2026). Board: board/dual/kicad/dual.kicad_pcb (14:31), board/dual/layout.py, board/dual/circuit.py encoder_port().

| Part | Pin | Net (circuit.py now) | Datasheet says | Source | Board now | Verdict |
|---|---|---|---|---|---|---|
| TPS2553 DBV | 1 IN | +5V | 0.1 uF or more ceramic from IN to GND "as close to the IC as possible" | SLVS841G p4, table 5-1 (pin functions) | C127 +5V pad at (60.69, 106.275); U47 pin 1 at (52.845, 106.295): 7.85 mm. C130 / U49 the same (152.69 vs 144.845): 7.85 mm | far |
| TPS2553 | IN/GND | +5V / GND | bypass between IN and GND "as close to the device as possible" | SLVS841G p21, 9.2.1.2.4 | as above | far |
| TPS2553 | IN/GND | +5V / GND | 100 nF "near the IN and GND pins", low-inductance trace | SLVS841G p25, 9.4.1 | C127 ground pad (62.24) is 9.5 mm from pin 2 (52.845, 107.245) | far |
| TPS2553 | layout | - | Figure 9-7 draws the input capacitor at pins 1-2 (IN, GND) | SLVS841G p26, Figure 9-7 | capacitor on the OUT/ILIM side, past R105 / R118 | contrary |
| TPS2553 | 5 ILIM | M<n>_ENC_ILIM | RILIM traces "as short as possible" | SLVS841G p25, 9.4.1 | R105 pad 1 at 57.29, pin 5 at 55.445: 1.85 mm | fine |
| TPS2553 | 3 EN | +5V | tied to IN | circuit.py encoder_port(); LIM p5 (EN high from 1.1 V) per circuit.py note | pin 3 is +5V too, no nearer capacitor | - |

Nearest other +5V capacitor to U47 pin 1: C152 at 50.6 mm (pcbnew). None nearer.
Cause: layout.py line 441 packs the whole encoder group in parts order with pack_in ("KEPT LOOSE: more parts are coming here"); no put_beside for the switch.
Free room left of U47: between U48's courtyard (right edge 44.77) and U47 pin 1 (52.845), y 104-112, no footprint.
Earlier reviews (audit, footprints, lessons-dual 2026-12-10): no mention of this capacitor's placement. LAYOUT.md line 104 lists the decoupling-distance check as not done.
Not covered: the board is not routed, so the final copper length is unknown; TI gives no distance in mm.
