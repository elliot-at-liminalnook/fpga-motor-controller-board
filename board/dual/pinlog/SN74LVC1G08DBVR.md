# SN74LVC1G08DBVR (U44, may-run gate): decoupling placement check

| Part | Pin | Net (circuit.py 377-379) | Source | Finding |
|---|---|---|---|---|
| U44 SN74LVC1G08DBVR | 5 VCC | +3V3 | SCES217AA p14 8.3: "a 0.1uF bypass capacitor is recommended" | C121 100n +3V3/GND: value matches |
| U44 | 5 VCC | +3V3 | SCES217AA p14 8.4.1: "Place near the positive supply terminal", short ground return | C121 +3V3 pad (93.35, 78.805) is 4.63 mm from pin 5 (96.045, 75.035); C121 rot 0, its GND pad (94.9, 78.805) is the one nearer U44 |
| U44 | 3 GND | GND | same | GND pad 2.4 mm from pin 3 |

Positions: pcbnew on board/dual/kicad/dual.kicad_pcb. Placement: layout.py 474-475 pack_in (not put_beside).
layoutcheck.py 438 says the other chips' decoupling is "placed against its pin by layout.py's put_beside": not true for U44/C121.
No +3V3 tracks on the board yet near U44 (the net is on the plane only), so the copper path is not yet known.
