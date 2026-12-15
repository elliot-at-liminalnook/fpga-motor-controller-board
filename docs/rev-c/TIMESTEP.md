# A tiny numerical time step created two false slew alarms

**Keep the original voltage peaks and reject two unconverged slope readings.** In two cold switching tests, ngspice produced an unusually small step exactly when the upper switch received its command. The numerical slope went above the [driver's 300 V/ns limit](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=4). Neither the finer solutions nor the second simulator reproduced it. The result does not establish the switching rate on real hardware.

## Both unusual samples fell at the same command boundary

Voltage slope here means the change in motor terminal voltage divided by time. A short simulation step can make a small solver error look like a dangerously fast change. At 50.4 V, 0 °C and 10 clocks, the assumed propagation mismatch moves the turn-on command to 12 + 59.524 − 3.4 = 68.124 ns in the record. Both large apparent slopes occurred there. The principal transition followed more than 10 ns later.

| Gate and current | Native time step | Voltage change | Apparent V/ns | Peak V/ns in the five other runs |
|---|---:|---:|---:|---:|
| 3.3 Ω, +10 A | 1.455 fs | 1.423 mV | 978 | 29.189–29.191 |
| 2.2 Ω, +25 A | 0.454 fs | 42.456 mV | 93,614 | 30.998–31.002 |

A femtosecond (fs) is a millionth of a nanosecond. The [raw samples](../../revc/evidence/edge-steps.csv) include neighboring times and voltages. The [24 runs](../../revc/evidence/edge-probe.csv) cover both directions for each pair in ngspice and Xyce at 50, 25 and 12.5 ps maximum step. Both outliers came from the 50 ps ngspice configuration. The 2.2 Ω case also had a negative driver voltage violation. That warning is separate and remains open.

## A matching trend carries more weight than a smoothed trace

The [reader](../../revc/edge_probe.py) reports the maximum native step slope, then independently computes the largest change over each interval of 10, 50, 100, 250 and 500 ps. It evaluates windows beginning or ending at every knot of the piecewise-linear trace. This avoids relying on a favorable choice of time origin. Both methods must agree across reruns before discarding a native alarm.

The [review](../../revc/edge_settle.py) requires both edges at every solver and resolution, no warnings, less than 0.5 V/ns spread in the other five native peaks and less than 0.5 V/ns spread in all six 10 ps peaks. All those peaks must be below the driver threshold. The tolerance is less than 2% of these transitions and small beside the difference between the suspicious samples and the reproduced slopes. A spike that survives refinement stays open. This procedure cannot dismiss a transistor voltage or gate pin limit.

Run `python3 -B -m revc.edge_probe --local` after `python3 -B -m revc.edge_map --local`. The [manifest](../../revc/evidence/edge-probe.json) retains model and solver identity, input hashes and the numerical outputs.
