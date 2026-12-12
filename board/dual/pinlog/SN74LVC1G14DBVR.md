# SN74LVC1G14DBVR: bypass capacitor placement (claim check)

**Rev A update.** [Trip diagnostics](../TRIP.md) and [current pin sources](../../datasheet-log.md) supersede the original wiring below.

Datasheet: docs/datasheets/sn74lvc1g14.pdf (TI SCES218AA, Oct 2025). Board: board/dual/kicad/dual.kicad_pcb (written 14:31, after layout.py 14:30).
Distances: pad centre to pad centre, pcbnew, script /tmp/claude-1000/s/375823816851/scratchpad/meas.py.

| Part | Pin | Net (circuit.py now) | Capacitor (circuit.py note) | Cap pad to pin, mm | Nearest 100 nF on that net, mm | Source |
|---|---|---|---|---|---|---|
| U18 (trip1, inverter 1) | 5 VCC | +3V3 | C56 "trip inverter 1 decoupling" | 26.4 | C121 / C55, 6.0 | SCES218AA p13, 7.3 |
| U18 | 3 GND | GND | C56 pad 2 | 22.0 | | SCES218AA p13, 7.3 |
| U39 (trip2, inverter 1) | 5 VCC | +3V3 | C115 "trip inverter 1 decoupling" | 26.4 | C114, 6.0 | SCES218AA p13, 7.3 |
| U39 | 3 GND | GND | C115 pad 2 | 22.0 | | SCES218AA p13, 7.3 |
| U54 (can, far side) | 5 VCC | +5V_F | C154 "far-side inverter decoupling" | 7.9 | C125, 4.1 | SCES218AA p13, 7.3 |
| U54 | 3 GND | GND_F | C154 pad 2 | 3.4 | | SCES218AA p13, 7.3 |

SCES218AA p13, 7.3 Power Supply Recommendations: a 0.1 uF bypass capacitor is recommended, installed "as close to the power pin as possible". No figure in mm is given.

Cause: layout.py line 437 (trip) and line 568 (CAN cable side) use pack_in(chips_first(...)). chips_first (board/channel/layout.py 593) keeps each cap right after its chip in order. But pack() (board/channel/layout.py 584-585) wraps to a new row when a part does not fit. U18/U39 end a row at the right (x 88.7 / 180.7), so C56/C115 start the next row at the left (x 64.3 / 156.3), 4.1 mm from U19/U40.
layoutcheck.py line 438 says the other chips' decoupling "is placed against its pin by layout.py's put_beside". That is false for these three. LAYOUT.md line 104 lists the decoupling-distance check as not done.
Earlier reviews (audit, footprints, lessons-dual, claims 2026-12-10): no finding on these capacitors' placement.
