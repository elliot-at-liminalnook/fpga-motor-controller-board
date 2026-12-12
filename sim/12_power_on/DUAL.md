# Connecting and disconnecting the dual controller

**Require monitored precharge.** The [pack harness](../../board/dual/BATTERY.md)
includes a separate current-limited path. A live plug bypasses it. The
simulation below forces that fault to find the consequences.

Run `python3 sim/12_power_on/dual.py` with ngspice installed. The script
reads the actual capacitor network, gate resistors and fuse model. The
12 bulk capacitors total 1.20 mF. In this stress test no credit is taken
for the active brake circuits at power-up.

## Uncontrolled connection

With the design example of 50.4 V, 50 mΩ and 0.45 µH, about 764 A flows for a tenth
of a millisecond in the model. The series circuit calculation gives 762 A.
The values are 29.1 and 28.4 A²s for the pulse. This screens one event.
It cannot establish connector life, repeatability or a clearing time.

A stiffer 2 mΩ source produces 82 V on the bus with half a metre of lead,
exceeding the gate driver VM limit. Even a 5 mΩ source produces 81.7 V
at 1 µH. Across 25 cases, the series circuit peak and ngspice agree within
0.3%. The calculation uses a resistance inferred from the pack fuse's
rated losses. Measure actual impedances, including a cold fuse.

## A sleeping gate driver

Each switch has 100 kΩ to its source in parallel with a nominal 150 kΩ
inside the driver. As the drain rises it couples charge into the gate.
The hand calculation integrates the voltage-dependent capacitance and
subtracts the charge drained during each 0.5 µs step. At an equal voltage
split the gate rises to 1.26 V by calculation and 1.25 V in ngspice.
Using one decay factor for the whole rise previously underestimated the
hot current by over a factor of ten.

At 100 °C with high gate charge and low threshold, both switches can
conduct together. The simulated peak in the 50 mΩ example is 1.2 A.
It reaches 22.9 A at 5 mΩ, above the approximate 19 A screen read from
the safe operating area plot. These estimates depend on a simplified
transistor model. With the 4.7 Ω precharge path the same hot model stays
below 0.41 V on both gates. The [open lead study](../26_gate_faults/run.py)
covers static discharge separately. See the device pages and tolerances
in [the test](dual.py).

## Residual charge

The passive estimate uses all six voltage dividers in parallel and the
printed capacitor values, with 23 s for each fall to 37 %. The board
holds about 1.59 J at 50.4 V. Tolerances, a broken resistor or a motor
turning the shaft change the result. Never rely on a timed wait. Isolate
sources and verify the voltage as described in the
[bench plan](../../board/dual/BRINGUP.md).
