# Re-check of board/dual/pinlog/TPS2553DBVR.md

Datasheet read: docs/datasheets/tps2553.pdf, TI SLVS841G, "revised October 2026" (p1 header), 46 pages.
Printed page numbers equal PDF page numbers. Text via pdftotext; Figure 9-7 rendered to an image and looked at.
Circuit: board/dual/circuit.py, encoder_port(), line 654-657. Symbol: channel:TPS2553 as embedded in
board/dual/kicad/dual.kicad_sch. Board: board/dual/kicad/dual.kicad_pcb read with pcbnew (no writes).
Nothing was built, simulated or routed.

## Pins (datasheet p4, Figure 5-1 DBV top view and Table 5-1, TPS2553 SOT-23 column)

| Pin | Name | Datasheet function | Symbol pin | circuit.py net | Board pad net (U47 / U49) |
|---|---|---|---|---|---|
| 1 | IN | input voltage; 0.1 uF or more ceramic IN to GND "as close to the IC as possible" | 1 IN | +5V | +5V / +5V |
| 2 | GND | ground | 2 GND | GND | GND / GND |
| 3 | EN | enable, logic high turns the switch on (TPS2553; also p3 Table 4-1 "Active high") | 3 EN | +5V | +5V / +5V |
| 4 | FAULT | active-low open-drain output | 4 FAULT | None (open) | unconnected / unconnected |
| 5 | ILIM | resistor to set current limit, 15k to 232k | 5 ILIM | M<n>_ENC_ILIM | M1_ENC_ILIM / M2_ENC_ILIM |
| 6 | OUT | power-switch output | 6 OUT | M<n>_ENC_SW | M1_ENC_SW / M2_ENC_SW |

All six agree: datasheet, symbol, circuit.py and board pads.

## Rows of the pin log

| Row | Pin / name | Net in log vs circuit.py | Cited source | Quote / content checked | Result |
|---|---|---|---|---|---|
| 1 | 1 IN | +5V = +5V | p4, Table 5-1 | "0.1uF or greater ceramic capacitor from IN to GND as close to the IC as possible": found, p4 | correct |
| 2 | IN/GND | +5V/GND = +5V/GND | p21, 9.2.1.2.4 | "0.1uF or greater ceramic bypass capacitor between IN and GND as close to the device as possible": found, p21 | correct |
| 3 | IN/GND | +5V/GND = +5V/GND | p25, 9.4.1 | "100nF bypass capacitor near the IN and GND pins ... low-inductance trace": found, p25 | correct |
| 4 | layout | - | p26, Figure 9-7 | figure draws the input capacitor on the IN (pin 1) trace down to the ground pour that pin 2 joins; ILIM resistor and output capacitors on the right | correct |
| 5 | 5 ILIM | M<n>_ENC_ILIM = M<n>_ENC_ILIM | p25, 9.4.1 | "traces routing the RILIM resistor ... as short as possible": found, p25 (also p16, 8.5.1) | correct |
| 6 | 3 EN | +5V = +5V | p5 | VIH 1.1 V min, VEN 0 to 6.5 V: p5, 6.3 Recommended Operating Conditions | correct |

Rows checked: 6. Rows wrong (pin, name, function, page, net): 0.

## Stale: the "Board now" column and verdicts of rows 1-5

The pin log is dated 14:57; dual.kicad_pcb was written again at 15:04 and the capacitor has since moved. Its
coordinates (C127 at 60.69, U47 pin 1 at 52.845) no longer describe the board. Now (pcbnew, absolute pad centres):

- U47 pin 1 (+5V) (54.545, 107.8); pin 2 (GND) (54.545, 108.75); pin 5 (ILIM) (57.145, 108.75).
- C127 pad 1 (+5V) (52.775, 107.8): 1.77 mm from pin 1. Pad 2 (GND) (52.775, 106.25): 3.06 mm from pin 2.
- R105 pad 1 (M1_ENC_ILIM) (58.99, 106.275): 3.09 mm from pin 5 (the log says 1.85 mm).
- U49 / C130 / R118: the same offsets (C130 +5V pad 1.77 mm from pin 1; R118 pad 1 3.09 mm from pin 5).

So rows 1-3 "far" and row 4 "contrary" no longer hold: the capacitor now sits on the IN/GND side, left of pins 1-2,
as Figure 9-7 draws it. The correction is to replace the board column with the figures above. A small point, not a
fault: C127's GND pad is on the side away from pin 2 (pin 2 is below pin 1, the GND pad above it), so the GND
return is 3.06 mm against 1.77 mm for the +5V side. TI gives no distance in mm, so neither figure passes or fails a
datasheet limit. Board not routed: copper lengths still unknown.

## Not in the log (no row, not an error)

OUT (pin 6) and FAULT (pin 4) have no rows here; this log is about the input capacitor's placement. Both are
checked in the pin table above.

## Ratings: voltage on each net vs the pin's limits

Limits: p5, 6.1 Absolute Maximum Ratings: IN, OUT, EN, ILIM, FAULT -0.3 to 7 V; IN to OUT -7 to 7 V; ILIM source
current 1 mA max. p5, 6.3 Recommended: VIN 2.5 to 6.5 V; VEN 0 to 6.5 V; RILIM 15 to 232 kohm.

+5V rail (IN, EN): TPS62933 with 53.6k over 10.2k (circuit.py 823-824). TPS62933 datasheet (docs/datasheets/
tps62933.pdf) p6: VFB 784 to 816 mV over TJ -40 to 150 C. Nominal 0.8 x (1 + 53.6/10.2) = 5.00 V. Worst high,
ASSUMING 1 % resistors (circuit.py does not state their tolerance): 0.816 x (1 + 54.14/10.10) = 5.19 V. Under
6.5 V recommended and 7 V absolute. Its output over-voltage protection trips at 112 to 118 % of the set point
(tps62933 p7, "OVP detect"): up to 6.13 V on the worst set point, still under 6.5 V. Not covered: a load-release
overshoot before OVP acts, and anything reaching the rail from outside.

EN tied to IN: VEN = VIN, within 0 to 6.5 V; high whenever VIN is above 1.1 V (p5). Figure 9-7 draws a resistor
from IN to EN; the datasheet text does not require one, and EN's absolute maximum (7 V) is the same as IN's.

ILIM: 47.5 kohm to GND, inside 15 to 232 kohm (p4 Table 5-1; p5). The ILIM pin voltage is set inside the part and
the datasheet does not state it, so the 1 mA source limit could not be checked by figure; a resistor to GND in the
stated range is the datasheet's own configuration (p16, 8.5.1).

OUT (M<n>_ENC_SW): fed only from IN through the switch, so 0 to +5V; IN to OUT within +-7 V. Not covered: a
voltage driven back into the encoder connector's pin 1 from outside.

FAULT: open. An open-drain output left unconnected takes no voltage; no rating applies.

All pins inside their absolute maximum and recommended ranges, with the resistor-tolerance assumption above.
