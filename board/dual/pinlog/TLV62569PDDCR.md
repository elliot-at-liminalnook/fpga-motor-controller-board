# TLV62569PDDCR (U53), claim: "+3V3 under 1.65 V once PG lets go" has no source

| Pin | Net (circuit.py now) | Datasheet fact | Source (SLVSDG1C, docs/datasheets/tlv62569.pdf) | Verdict |
|---|---|---|---|---|
| 4 VIN | +5V | UVLO falling 2.3 typ / 2.45 max; UVLO "shuts down the device" | p4 Electrical Characteristics; p7 7.3.5 | claim's citation correct |
| 1 EN | +5V | - | p3 | - |
| 3 SW | BK33_SW -> L3 -> +3V3 | SW (DC) -0.3 to VIN+0.3 V; note (1): stress ratings, "the device is not switching" | p3, 6.1 | correct; no body-diode Vf or reverse-current figure anywhere in the datasheet |
| 5 PG | RUN (NOR gate via 10k R, line 1254) | LOW for 1.4 V < VIN < VUVLO; HIGH Z for VIN <= 1.4 V | p7 table 1 | correct |
| 2 GND | GND | - | p3 | - |
| 6 FB | BK33_FB | - | p3, p4 | - |

Circuit text checked: circuit.py 1244-1253 ("the rail, which a buck cannot lift above its input"); check.py ~690-710 ("(never above its input)", a constant comparison PG_HIZ_BELOW < min(1.65, 1.5); nothing compares +3V3 with +5V).
Earlier reviews: audit-2026-12-10.md line 781 asked to "state this and check it"; it was stated, with an unsourced reason, and not checked. Not a repeat.
Physics (no datasheet figure): below UVLO the high-side switch is off; +3V3 output-capacitor holdover can leave +3V3 above +5V by up to the switch's body-diode drop (implied by the VIN+0.3 V SW limit, not stated). The case is brief: nothing sources +3V3 except the regulator, so it lasts only while +3V3's caps discharge (roughly 23 uF x 0.6 V / ~0.18 A, about 80 us at full load; longer at light load).
Consequence: bridges still held off by other means: M<n>_FPGA_EN 1.5k pull-down (circuit.py 368) with the module dead at +5V <= 1.4 V; on a normal power-down VBUS is far below the DRV8353 VM lock-out (audit finding 18 verifier note). So this is a wording/justification gap plus a brief SW > VIN+0.3 V event during power-down, not a functional fault.
