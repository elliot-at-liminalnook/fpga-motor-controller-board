# ISO7763DW (U45), claim check: CAN_TX in the battery side's 1.7-2.25 V band

| Pin / item | Net (circuit.py now) | Source | Finding |
|---|---|---|---|
| IND (side 2 input) | CAN_TX | circuit.py 498 | input side of channel D is VCC2 = +3V3 |
| OUTD (side 1 output) | CAN_TX_F -> TCAN1044AV TXD | circuit.py 497, 507 | far-side output |
| VCC2 | +3V3 | circuit.py 498 | VCCI for channel D |
| VCC1 | +5V_F (cable) | circuit.py 497 | far side can stay powered by other nodes |
| UVLO | - | SLLSER1H p7 (5.3): UVLO+ 2 typ / 2.25 max, UVLO- 1.7 min / 1.8 typ | band confirmed |
| Function table | - | SLLSER1H p29 table 7-2, note (1): undetermined when 1.7 V < VCCI, VCCO < 2.25 V | OUTD not guaranteed HIGH while +3V3 in band |
| TCAN STB | GND_F (normal mode) | circuit.py 507; CAN p3, p16 | transceiver active, TXD low = dominant |
| TCAN TXD dominant time-out | - | CAN p8, p17 (as cited in circuit.py 504) 1.2 to 4.0 ms | only bounds a dwell longer than 1.2 ms |
| 3.3 V soft start | - | TLV62569 SLVSDG1C, tSS 900 us typ (PDDC) | linear ramp gives ~150 us in band at power-up: shorter than the time-out, so it does not act |
| PG on RUN | RUN | circuit.py 831, 1244-1253 | covers the stop line only, not CAN_TX |
| Existing NOT COVERED | - | sim/18_can/README.md ~132-135 | generic "isolator output LOW by itself in the band while its input is high"; bus consequence and battery-side band for channel D not stated |
