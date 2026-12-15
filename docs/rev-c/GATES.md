# A larger gate resistor can make the handoff worse

**Keep adjustable gate resistance and test both directions before shortening the time between switches.** In the first 48 V comparison, 0.5 Ω allowed a driver pin to reach −0.622 V. The [LMG1210 absolute limit](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=4) is −0.5 V relative to that driver's return. Raising the resistor to 1.5 Ω reduced the dip. It also slowed turn-off enough to let both transistor channels carry about 16 A together in one 10 ns handoff. The software prototype uses a longer gap of 10 clocks, about 59.52 ns.

## Gate timing affects two different current peaks

Each motor phase connects to the supply through an upper switch and to the return through a lower switch. The gate driver charges and discharges their control terminals. The dead time is the interval between the command to turn one switch off and the command to turn its partner on. If both conduct briefly, the supply can drive current directly through the pair. An unnecessarily long gap can also heat the bridge as motor current flows through a transistor in reverse.

A [first test](../../revc/evidence/gate-grid.csv) at +30 A with a 0.5 Ω resistor and a 10 ns gap produced about 105 A through a transistor channel. At that peak much of the extra current was charging the other transistor's capacitance. The [nonlinear model](../../revc/driven.py) calculates the channel terms directly. It excludes displacement current from the simultaneous-conduction estimate. For each time sample, take the smaller positive drain-to-source channel current of the two switches, or zero if either current is negative. Its peak and integral distinguish overlap from short charging pulses. They cannot identify the cause of all the current in a real layout.

The [basic experiment](../../revc/gate_grid.py) tests eight resistances, five gaps and −30, 0 and +30 A. Temperature is fixed at 25 °C. The model assumes 0.8 nH total power loop including 0.05 nH per source shared with the local gate path, another 1 nH per gate, a 10 mΩ feed, 8 Ω across its inductance for high-frequency losses, 25 pF per driver output, 4.6 V floating and 5 V grounded bias. The table uses −30 A and the finer ngspice solutions from the [paired checks](../../revc/evidence/gate-validation.csv).

| Gate resistor | Gap | Lowest driver output | Highest transistor voltage | Simultaneous current peak | Additional energy per pair of edges |
|---|---:|---:|---:|---:|---:|
| 0.5 Ω | 10 ns | −0.622 V | 90.92 V | 0.277 A | 5.69 µJ |
| 1.5 Ω | 10 ns | −0.140 V | 81.01 V | 16.13 A | 9.36 µJ |
| 2.5 Ω | 10 ns | −0.004 V | 71.62 V | 52.39 A | 26.46 µJ |
| 4 Ω | 10 ns | −0.0003 V | 63.82 V | 100.07 A | 76.91 µJ |
| 1.5 Ω | 20 ns | −0.257 V | 81.56 V | 0.0013 A | 7.56 µJ |
| 1.5 Ω | 60 ns | −0.327 V | 81.79 V | 0.00009 A | 12.32 µJ |

The [comparison table](../../revc/evidence/gate-summary.csv) flags voltage and rate of change separately from simultaneous conduction. It counts overlaps above 1 A as a way to compare the cases. That value has no status as a device limit. Twenty of 24 cases exceeded it at 10 ns, nine at 20 ns, three at 30 ns and none at 40 or 60 ns. The driver pin violated its voltage screen in 14 of the 120 cases, all at 0.5 Ω. Even a brief excursion matters because the driver data give no allowance here.

## The driver current curves disagree with a second test

[TI Figures 1–2](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=8) show drive current against output voltage. The [reader](../../revc/driver_curve.py) uses the original plot boundaries and 250 vector points per direction. It approximates the current as a saturating term plus a small linear contribution. In math, \(I=a\tanh(V/b)+cV\), with V the voltage available to charge or discharge the gate. The root mean square residual is 0.026 A during charging and 0.044 A during discharge. Fitting every second point and testing the rest gives maximum errors of 0.059 and 0.182 A.

The [independent timing check](../../revc/evidence/driver-curve.csv) integrates the charge needed for a 1 nF capacitor from 10% to 90% at 5 V. Static curves give 3.01 ns up and 1.51 ns down. [TI's switching table](https://www.ti.com/lit/ds/symlink/lmg1210.pdf#page=7) gives typical times of 3.5 and 2.3 ns. The matched model scales the two currents by 0.861 and 0.655, respectively. Compare this assumption with the original curves and the specified peak-current range. Both solvers match the independent integral to 0.05 ps. That checks arithmetic under shared assumptions. Loading and the separate floating supply still require physical evidence.

## Check the energy entering and leaving an entire switching cycle

The [energy calculation](../../revc/event_pair.py) pairs an upward and downward transition at the same signed current. It subtracts the loss of remaining steadily on for the same time in each state. Subtracting once per pair cancels energy stored in the alternating transistor capacitances when end states agree. It adds transistor, driver, resistor and optional damping losses. It reports feed losses separately. These estimates exclude quiescent circuitry, bias conversion, shared rail changes and motor heating.

The alternative balance integrates the input and driver supplies minus motor power. It checks individual terminal powers, the known inductance and capacitance changes, and current balance. After 190 ns of settling, the basic sweep's largest remaining 10 ns variation was below 0.014 V and 0.022 A. Eight cases also ran in ngspice and Xyce at 40, 20 and 10 ps. The [raw rechecks](../../revc/evidence/gate-cross.csv) retain results including snubber, gate and endpoint information. Maximum discrepancy among the compared resolutions was under 0.016 V for drain voltage, 0.00022 V for the low driver output, 0.061 A for simultaneous conduction and 0.0014 µJ for incremental energy.

These numerical checks cannot bound real voltage spikes. The [reference converter comparison](TRANSISTOR.md) still misses most measured events. Neither simulator reproduces package coupling, protection clamps, load motion during switching, dynamic resistance, a moving gate supply, actual turn-on and turn-off waveforms or a coupled motor harness. Use measured device-pin voltages and current, known board parasitics and independently verified timing before relying on any candidate. The [document record](datasheet-log.md#gate-driver-curves-and-measurement-response) identifies the source data.

Run `python3 -B -m revc.driver_curve --local` and `python3 -B -m revc.gate_grid --local` after the [nonlinear model checks](TRANSISTOR.md). The [driver manifest](../../revc/evidence/driver-curve.json) and [gate study manifest](../../revc/evidence/gate-grid.json) pin the inputs, simulators, fitting coefficients and comparison limits.
