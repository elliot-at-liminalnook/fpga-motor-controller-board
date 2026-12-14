# A failed regulator can reach the FPGA even after the motor stop

**Do not clear the power fault hold on PCB `bffa57f7`.** The independent stop can withdraw permission from the motor drivers. It cannot open the path from the 5 V supply through a shorted switch inside U902 to the FPGA input banks. The [normal supply test](SUPPLIES.md) still passes. The distinction matters when assessing whether the robot can depend on its computer or a powered joint during a fault.

## The FPGA can exceed its rating within microseconds

Model a short from U902 pin 1 to pin 7. Current flows through L902 into the 3.3 V capacitors and the load. The [TPS628303K](https://www.ti.com/lit/ds/symlink/tps628302.pdf#page=10) can stop driving its transistor under a detected fault. It cannot turn off a physical short across that transistor. Changing to a latching regulator cannot by itself interrupt this path.

| First excursion, study load and finite input bank | Coil and capacitor model | Time to 3.465 V | First possible indication at the late thresholds | Time to 3.75 V |
|---|---|---:|---:|---:|
| 34 mΩ total | Constant 0.47 µH and initial capacitances | 3.129 µs | 3.553 µs | 5.162 µs |
| 34 mΩ total | Manufacturer curves | 3.072 µs | 3.476 µs | Unknown beyond 12 A at 4.393 µs |
| 84 mΩ total | Manufacturer curves | 3.293 µs | 3.765 µs | 5.659 µs at 9.27 A |
| 84 mΩ total | Linear reduction to the 12 A table point and curved capacitances | 3.241 µs | 3.705 µs | 5.572 µs at 9.36 A |

The 84 mΩ result establishes the hazard without extending the maker curve. The 34 mΩ study gives 5.111 µs when only the capacitance varies. Neither result predicts when a device would suffer damage. A capacitor near the FPGA may also see a different voltage from one at U902.

The starting conditions are 5.0039 V and 3.2549 V, with 51.465 and 75.412 µF effective capacitance. The input delivers 0.291 A, the output draws 0.403 A and the coil starts at the load current. For the first row, the upper 3.519 V alarm at the regulator occurs 1.609 µs before the absolute ceiling. The falling 5 V alarm follows at 3.568 µs. Both times exclude delay in the comparator, filters, logic and disconnect. The local thresholds at the module differ slightly as [copper voltage drops](SUPPLIES.md) change.

## The data support a fault finding, with limits on its timing

[The script](shorted_buck.py) compares 108 cases per rail. It uses two board loads, either fixed input current or a fixed input voltage, three inductances spanning ±20%, three capacitance scales spanning ±10%, and 0, 20 or 70 mΩ extra path resistance. The base uses the maximum winding resistance at 25 °C. These are sensitivity cases. They omit the internal short resistance distribution, controller reaction, protection inside other loads and the switching phase at failure.

- **U902 to the 3.3 V rail.** The constant-value equations reach 3.75 V in 4.005–6.731 µs. In 43 cases the coil stays below 12 A until that crossing. The 12 A value marks a specified drop in inductance. Heating and damage require separate checks.
- **U901 to the 5 V rail.** Model a short from pin 3 to pin 5 through L901. The reference calculation reaches U902's 5.5 V operating limit in about 5.91 µs and its 6 V absolute limit in 8.47 µs. All 108 predictions at 6 V depend on extending inductance above 8 A. The time to that limit remains unverified. A component on the module may have a lower limit.
- **Numerical check.** With constant values the direct charge-transfer solution agrees with the independent differential-equation integration to within 0.000001 µs in eight reference cases. This tests arithmetic. It does not validate the assumed physical circuit.

[The curve reader](inductor_curves.py) extracts the blue lines from [Bourns SRP4020TA, revision 07/20, page 2](https://www.bourns.com/docs/product-datasheets/srp4020ta.pdf#page=2) and [SRP7028A, revision 11/26, page 3](https://www.bourns.com/docs/product-datasheets/srp7028a.pdf#page=3). The first graph indicates about 19% reduction at 12 A and the second about 14.5% at 8 A. The page 1 tables use 20% for both. Curve stroke widths correspond to roughly 0.010 and 0.14 µH. Treat these plots as typical small-signal estimates. Preserve the table values and check both readings.

The additional 48 cases use [capacitance versus voltage](BIAS.md) and either the printed inductance graph or a straight line to the table point. They stop at the graph edge or the table current. Seven of 24 U902 trials reach 3.75 V first. All other trials run out of data, including all 24 U901 trials. Reducing the maximum integration step by four changes the last event time by less than 0.001 µs. See `supply-short.csv`, `supply-short-check.csv`, `supply-nonlinear.csv` and `supply-short.json` in the [qualification output](README.md).

## None of the three example disconnects earns protection credit

A series electronic fuse could disconnect a failed regulator from the load. The [first comparison](shorted_buck.py) puts its earliest trip exactly at the highest normal voltage. It then uses the late threshold and a typical response delay. This allows no extra resistor tolerance, ripple or noise. It ignores current limiting. The results estimate how little time the voltage detector has under these assumptions.

| Example from Texas Instruments | Threshold range | Typical response | Smallest time left to 3.75 V | Late in 108 constant-value cases |
|---|---:|---:|---:|---:|
| [TPS25981, SLVSGG6D, pp. 8–9](https://www.ti.com/lit/ds/symlink/tps25981.pdf#page=8) | 1.176–1.224 V | 1.2 µs | −76 ns | 4 |
| [TPS25947 adjustable option, SLVSFC9C, pp. 9 and 11](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=9) | 1.183–1.223 V | 1.2 µs | 61 ns | 0 |
| [TPS25963x, SLVSET8A, pp. 7–8](https://www.ti.com/lit/ds/symlink/tps2596.pdf#page=7) | 1.170–1.220 V | 1.3 µs | −212 ns | 20 |
| Hypothetical separate detector and switch | ±0.5% | 0.25 µs assumed | 1,528 ns | 0 |

All predicted misses occur after the 12 A table point. The test establishes neither a guaranteed miss nor a guaranteed interruption. The published times may end as the output starts falling. None bounds the full interruption under this fault. See `cutoff-study.csv` and the [candidate source hashes](../datasheet-log.md#logic-supply-disconnect-study).

## Separate the test for lost torque from the test for damaged electronics

1. Keep a hardware veto independent of FPGA operation. Prove that loss or overvoltage of a shared supply cannot defeat both permission paths. Require [independent support](PERMISSION.md) for a loaded joint.
2. Compare isolation on the input and output sides of U901 and U902. Solve for the actual split of capacitance, the energy still in each coil after interruption, and where the regulator-side voltage goes. Include reverse current through the module and signal pins.
3. Require a worst-case trip time, controlled turnoff and restart, voltage drop at full load, thermal limits and tests for a failed disconnect or a failed monitor. Repeat the startup, local supply and switching tests with the exact fitted parts. No candidate is installed on this revision.
