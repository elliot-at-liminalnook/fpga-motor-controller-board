# Bridge stress alternatives · no parts fitted

Run `python3 mitigation.py output loops.csv whole-plane.csv full-set.csv`
from this directory, giving the paths to the [geometry study](../../board/dual/fields/README.md).
The archive records the source SHA-256, loop, resistance, inductance, edge conditions
and component values. Use `alternatives.csv` to compare candidates. Keep the mandatory
[as-drawn stress check](extracted.py) separate. A successful study run means the
calculations finished. It cannot clear an overvoltage or authorize a modification.

## Reading the comparison

Candidate 0 uses the existing deck. Test three approaches on both transistors.

1. Add gate capacitance with series damping, to drain (`gd`) or source (`gs`).
   Expect slower transitions. A larger capacitance can also excite gate oscillation.
2. Add a series RC across drain and source (`ds`). The screen includes 12 nH
   of connection inductance. Include resistor and capacitor dissipation separately.
3. Feed drain overvoltage back to the gate through a bidirectional suppressor
   (`clamp`). Use the [Vishay SMBJ64A family data](https://www.vishay.com/docs/88392/smbj.pdf#page=2)
   as scale only. Two opposed junctions approximate the 1 mA breakdown interval.
   Also shift the high knee up by 10.5% for a 100 °C rise, using the tabulated maximum
   coefficient. Approximate slope from the 5.8 A clamp point at room temperature.
   Assume 50, 200 or 500 pF and 10 nH. No data establishes this dynamic model.
   This approach can defeat commanded turn-off, feed current into the driver or
   turn both devices on. A shorted suppressor could connect bus voltage to the
   gate. It needs a separate failure analysis and device-specific validation.

Select the largest inductance among the finest meshes for each geometry. Model
a 150 A interrupted current at 60.3 V and 120 mA gate sink, then halve the time
step. Exclude unresolved peaks (difference above 0.2 V). Compare ordinary 60 A
edges at 50.4 V and 80 mA sink. Source current is 550 mA. Drive variation is
assumed. Use the high-voltage small-signal capacitance on turn-off and average
charge capacitance with ideal supply on turn-on. These separate test circuits
are useful for relative ranking. Do not use their summed channel energies as
the thermal model without reconciling capacitance, recovery and drive timing.

The active interval ends at the last estimated hot threshold crossing on
turn-off, or starts at the first crossing on turn-on. Check against actual
dead time and discharge delay. The gate kick is the maximum modeled gate
voltage of the opposite device. Missing effects include distributed trace
impedance, common source and package inductance, driver handover to strong
pull-down, gate charge variation with voltage, body diode recovery, avalanche,
temperature feedback, actual component placement and repetitive pulse limits.
A value just below breakdown is inadequate evidence of operating margin.
