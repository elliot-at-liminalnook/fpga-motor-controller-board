# TPD4E1U06DBVR (U56, U57): leakage on the motor-thermistor line

| Pin | Net (circuit.py now) | Figure | Source |
|---|---|---|---|
| 6 D1- | M<n>_TEMP_MOTOR_IN (10k to +3V3, line 272; 1k on to TEMP_MOTOR, line 273) | ILEAK 1 nA typ, 10 nA max at VIO = 2.5 V, over the recommended temperature range | SLVSBQ9E p5, table 5.6 |
| 6 D1- | same | VRWM 5.5 V, given at IIO = 10 uA (the only current figure above 2.5 V) | p5, table 5.6 |
| 6 D1- | same | Fig 5-6 ILEAK vs temperature: drawn at VIN = 2.5 V only | p6 |
| 6 D1- | same | Fig 5-5 diode curve: mA scale, cannot resolve nA or uA at 3.3 V | p6 |
| 6 D1- | same | VIO 0 to 5.5 V recommended; 3.3 V is inside it | p4, table 5.4 |
| 1 D1+ | M<n>_+5V_ENC | as above | p3, p5 |

Finding: circuit.py lines 629-634 apply the 2.5 V leakage figure (10 nA -> 0.1 mV) to a node that sits at up to +3V3
(open or cold thermistor). Above 2.5 V the datasheet bounds the current only by the 10 uA at 5.5 V test point, i.e.
up to 0.1 V across 10 kohm. Comment and log row (datasheet-log.md line 1577) should say so and mark it NOT VERIFIED.
Not raised in audit-2026-12-10, footprints-2026-12-10, lessons-dual-2026-12-10 (full-audit-2026-12-06 line 76 is about
clamping level, a different point).
