# TCAN1044AVDRQ1 (U46): the cable's 5 V, what it must supply

| Part | Pin / item | Net (circuit.py now) | Datasheet figure | Source |
|---|---|---|---|---|
| TCAN1044AVDRQ1 | 3 VCC | +5V_F (circuit.py 507) | 4.5 / 5 / 5.5 V recommended | SLLSFJ3D p4, 6.4 |
| TCAN1044AVDRQ1 | 5 VIO | +5V_F | 1.7 to 5.5 V | p4, 6.4 |
| TCAN1044AVDRQ1 | ICC dominant | +5V_F | 45 typ / 70 max mA (RL 60 ohm); 49 / 80 mA (RL 50 ohm); 130 mA max with bus fault | p5, 6.6 |
| TCAN1044AVDRQ1 | ICC recessive | +5V_F | 4.5 typ / 7.5 max mA | p5, 6.6 |
| TCAN1044AVDRQ1 | UVCC | +5V_F | rising 4.2 / 4.4 V; falling 3.5 / 4 / 4.25 V; hysteresis 200 mV | p5, 6.6 |
| SMBJ5.0A (D, far side) | leakage | +5V_F to GND_F | ID 800 uA at VWM 5.0 V | vishay_smbj.pdf p2, row SMBJ5.0A |
| J7, J8 (CAN 1, 2) | pin 1 | +5V_F, wired pin to pin to chain the cable | none: no minimum voltage, no current stated | circuit.py 511-512 |

What the project states today:
- bringup_check.py 85, 509-511: cable side's current = ISO7763 side 1 + TCAN1044A RECESSIVE (7.5 mA) + bleed + TVS 0.8 mA + stop pull-down = 19.3 mA at most; bench limit 2 x that, rounded = 40 mA. Printed in BRINGUP.md 107, 129, 243 (row 3.5).
- The dominant current (70 / 80 / 130 mA, p5) appears in no sum. A board sending at ~50 % dominant averages ~35 mA more than the 19.3 mA figure; 70 mA + ~12 mA peak exceeds the 40 mA bench limit outright.
- No file states the minimum cable 5 V at J7/J8 pin 1 (circuit.py 502 gives the chip's 4.5 to 5.5 V, never as a requirement on the cable); circuit.py 469 gives only "5.5 V at most".
- Not raised in audit-2026-12-10.md, footprints-2026-12-10.md, lessons-dual-2026-12-10.md, claims-2026-12-10.md (grep for 19.3, 40 mA, dominant, ICC, UVCC).
