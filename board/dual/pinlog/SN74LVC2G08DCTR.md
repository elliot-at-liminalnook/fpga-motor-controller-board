# SN74LVC2G08DCTR (U21 / U42, enable gates) -- claim "rail band 1.5 to 1.65 V"

**Rev A update.** [Trip diagnostics](../TRIP.md) and [current pin sources](../../datasheet-log.md) supersede the original wiring below.

Nets traced in board/dual/circuit.py as of 2026-12-10 (lines shift; file being edited):
enable gate: 1A = M<n>_FPGA_EN (1.5 kohm to GND), 1B = M<n>_TRIP_OK, 1Y/2A = M<n>_EN_REQ, 2B = SYS_OK, 2Y = M<n>_EN, VCC = +3V3.
SYS_OK = SN74LVC1G08(WDT_OK, RUN), VCC +3V3. RUN = RUN_NOR via 10 kohm, and TLV62569P PG (open drain) on RUN.
Trip gates: 1A = INH_x / 2A = INL_x (1.5 kohm pull-downs), B = TRIP_OK, Y = DRV_INH_x / DRV_INL_x.
Supply chain: VBUS -> LM5164 (EN/UVLO = VBUS) -> +12V -> TPS62933 -> +5V -> TLV62569P (EN = +5V) -> +3V3.

| Part | Item | Figure | Source | Bearing on the claim |
|---|---|---|---|---|
| SN74LVC2G08 | VCC operating | 1.65 to 5.5 V; "Data retention only" 1.5 V | SCES198N p5, 6.3 | confirmed: below 1.65 V the gate is unspecified |
| SN74LVC2G08 | VO | 0 to VCC | SCES198N p5, 6.3 | EN can never exceed the rail |
| SN74LVC2G08 | VIL at 3-3.6 V | 0.8 V | SCES198N p5 | -- |
| DRV8353 | ENABLE/INHx/INLx VIL / VIH | 0.8 V max / 1.5 V min | SLVSDY6A p12, 7.5 | confirmed. Note: 0.8-1.5 V is neither guaranteed low nor high, so the truly unspecified rail band is 0.8-1.65 V, not 1.5-1.65 V |
| DRV8353 | RPD on logic inputs | 100 kohm typ | SLVSDY6A p12 | helps, not a guarantee against a driven high |
| DRV8353 | tWAKE | 1 ms max, ENABLE high to outputs ready | SLVSDY6A p12; p53-54 8.4.1.1/8.4.1.2 "must elapse before the device is ready for inputs" | mitigation, not a guarantee of ignoring inputs |
| DRV8353 | VM UVLO falling | 8.0 min / 8.3 typ / 8.8 max V | SLVSDY6A p15 | refutes the NORMAL power-down half: +3V3 only collapses when VBUS is far below this (LM5164 and TPS62933 keep +5V up), so MOSFETs are held off (p53 "when VVM < VUVLO, all external MOSFETs are disabled") |
| TLV62569 | tSS | 900 us typ | SLVSDG1C p4 | 0.15 V of 3.3 V -> ~41 us in the band (linear ramp assumed) |
| TLV62569 | PG thresholds | 95 % rising, 90 % falling; VOL 0.4 V at 1 mA | SLVSDG1C p4 | PG holds RUN low throughout soft start |

Earlier reviews: audit-2026-12-10.md finding 18 (lines 751-783) covers +3V3 at 1.7-2.25 V (gates in spec, isolator undetermined) and, at line 781, PG releasing below 1.4 V of input. It does not cover the rail between 1.5 and 1.65 V with PG holding. Not found in footprints- or lessons-dual-2026-12-10.md.

Current text that overclaims: circuit.py ~1247-1249 "So below about 3.0 V of rail RUN, SYS_OK and both ENABLEs are low whatever the isolator's outputs do" -- by the datasheet this holds only down to 1.65 V of rail. check.py part 13 [18] (around line 691-711) checks only the 1.7-2.25 V band and the PG-release case.

Verdict: real as a documentation/coverage gap (minor). Power-down half of the scenario is refuted for normal shutdown (DRV UVLO); remains for power-up soft start and for a 3.3 V regulator fault/overload sag with +5V and VBUS healthy.
