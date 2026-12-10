# ESD2CAN24DBZRQ1 (D, "CAN protection diodes"): the DC fault limit on the CAN wires

| Ref/pin | Net (circuit.py now) | Datasheet figure | Source |
|---|---|---|---|
| D1 pin 1 | CANH | VRWM -24 to 24 V; VBRF 25.5 to 35.5 V at 10 mA, measured before snapback (note 2) | CANESD SLVSFW5D p6, table 5.7 and note 2 |
| D1 pin 2 | CANL | as pin 1; VHold 30 V typical (TLP), no minimum given | CANESD p6 |
| D1 pin 3 | GND_F | (ground) | CANESD p3 |
| D1, all IO | - | Recommended VIN -24 to 24 V | CANESD p5, table 5.5 |
| D1, all IO | - | Absolute max only PPP 210 W and IPP 5.7 A, 8/20 us at 25 C; no steady (DC) power rating | CANESD p4, table 5.1 |
| D1 | - | Design target: +-24 V jump-start short | CANESD p12, table 7-1 and 7.2.2 |
| U (TCAN1044AV) pins 7 CANH, 6 CANL | CANH, CANL | VBUS -58 to 58 V; "Bus fault protection: +-58V" | CAN SLLSFJ3D p4 (abs. max), p1 |

Notes
- The CAN connectors (circuit.py, the `for _i in (1, 2)` loop) put CANH on pin 3, CANL on pin 4, the stop wire on pin 5.
  D1 is on CANH and CANL only. sim/18_can's 24 V wrong-plug case is on the stop wire (pin 5), so D1 is not in that case.
- "24 V working" is written (circuit.py comment above the connectors; datasheet-log.md, the ESD2CAN24DBZRQ1 block, pin 3),
  but nowhere is it stated as the CAN bus's DC fault limit, lower than the transceiver's 58 V.
- The project nowhere claims 58 V bus-fault protection for this board.
- Not in earlier reviews (audit, footprints, lessons-dual of 2026-12-10; claims-2026-12-10 also searched).
- Even without D1, the board's own battery range reaches 60.3 V, above the TCAN1044A's 58 V.
