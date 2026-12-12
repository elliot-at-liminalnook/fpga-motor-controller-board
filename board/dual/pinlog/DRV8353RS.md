# DRV8353RS (U1, U22): SPx and VDRAIN routing claim, checked 2026-12-10

| Pin | Name | Net now (circuit.py) | What the datasheet says | Source | Verdict |
|---|---|---|---|---|---|
| 11, 14, 21 | SPA, SPB, SPC | GND (line 181: `f"SP{p}": "GND"`) | Low-side VDS monitor measures SHx to SPx; "If the current shunt amplifier is unused, tie the SP pins to the common ground point of the external half-bridges" | SLVSDY6A p38, 8.3.1.4.4, Fig. 35 | On the board the pads join GND at the driver (GND is a plane net, layout.py line 152), 21/33/45 mm in x from Q6/Q4/Q2 (U22: same, from Q12/Q10/Q8). Not the half-bridges' common point. Departure from guidance |
| 11, 14, 21 | SPA, SPB, SPC | GND | LS_REF = 0: low-side VDS measured SHx to SPx | p63 Table 18; drv8353_cfg.v W6 = 0x2A3 (bit 8 = 0) | SPx is the reference in use |
| 11, 14, 21 | SPA, SPB, SPC | GND | Low-side gate loop is GLx to gate, "then follows the low-side MOSFET source back to the SPx/SLx pins"; minimise it | p78, 11.1 | Return goes through the plane; overlaps LAYOUT.md "gate tracks paired with their returns" (not done) |
| - | SLx | (not on this part) | "Do not connect the SLx pins directly to GND ... use dedicated traces" | p78, 11.1 | Literally about DRV8350/R's SLx pins; DRV8353 has SPx instead (p38). Supports, does not bind |
| - | SPx | - | "SPx pins should stay connected to the source of the low-side MOSFET as it serves as the reference for the low-side gate driver" | p45, 8.3.4.4 | Context is CSA_FET = 1 (VDS sense mode), not used here; the gate-reference part is general |
| 6 | VDRAIN | VBUS (line 175) | "Connect to the common point of the MOSFET drains"; "if a significant distance ... use a dedicated trace to connect to the common point of the drains" | p9 pin table; p78, 11.1 | Joined to the VBUS plane at the driver; "significant distance" is not quantified by TI |
| 15/16 (ISTRONG, ROFF) | GLx | - | specified GLx to SPx/SLx | p15/16 table | Consistent with SPx being the gate return |
| - | VDS trip at 0.6 V | - | 0.54 / 0.6 / 0.66 V (min/typ/max) at VDS_LVL = 1001b | p16 electrical characteristics | Datasheet tolerance +-60 mV; the plane-offset error was not computed by reviewer or by me |
| - | SPx abs max | - | +-1 V continuous, +-5 V 200 ns transient (SNx, SPx) | p10, 7.1 | A dedicated trace to the source must keep source bounce vs GND inside this |

Board (dual.kicad_pcb, 14:31 today): U1 at (73.5, 34.0), U22 at (165.5, 34.0); low-side Q2/Q4/Q6 at x 28.5/40.5/52.5, Q8/Q10/Q12 at 120.5/132.5/144.5.
No track or via ends on U1/U22 pads 5, 6, 11, 14, 21 -- but at this moment no gate net (M1_GL_A, M1_GH_A, M2_GL_A, ...) has any track either:
the board's signal routing is absent, so "joined by fill only" describes a partly built board. The structural point holds anyway:
GND and VBUS are in layout.py's PLANES, so the router drops them into the plane at the pad.
Earlier reviews (audit, footprints, lessons-dual 2026-12-10): no finding on SPx/VDRAIN routing (audit 15 is the VDRAIN slew rate, a different point).

## Dual Rev A changes · 2026-12-12

Both chips use VIN pin 43 on +12 V with CIN to GND. VCC pin 44 still has
only its capacitor and RT/SD pin 47 stays grounded. Pins 5 and 6 retain
the battery supply. The cost of protecting the adjacent low-voltage pin
is another 0.5 mA budgeted on +12 V and two new supply routes. Each
GH and GL output now has a 100 kΩ resistor on the switch side to the
corresponding source. See [source table](../../datasheet-log.md#dual-rev-a--gate-discharge-and-inactive-buck--2026-12-12).
The measurements above describe the earlier placement only.
