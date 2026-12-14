# One extra bit restores the 60 A current reading

**Use a signed 17-bit difference before converting three phase currents into two coordinates.** A controller that loses this bit can treat a real 60 A load as 46.18 A. It then drives the winding harder. This defect appears in the wider operating range under study. The preserved dual controller caps its request at 30 A. Its files and the hardware protections remain unchanged.

## The subtraction needs more range than either sensor

A motor drive measures current in three windings. The Clarke transform describes the same rotating magnetic field with two perpendicular coordinates. For balanced currents one coordinate is the first winding current. The other is the difference between the last two winding currents divided by √3.

At one rotor angle and 60 A, the winding values are 0, +51.96 and −51.96 A. Both measurements fit in the ±80 A input range. The intermediate difference is **103.92 A**. The [inherited controller](../../fpga/dual/rtl/foc_core2.v) clipped it to just below 80 A before the division. Dividing that restricted value by √3 gives 46.19 A. The error depends on angle and begins just above 46.19 A for an ideal balanced sine wave.

The [Revision C experiment](../../revc/clarke.py) uses another register alongside the saturated sum and sign-extends the complete difference into the existing multiplier input at step five. All differences between two 16-bit signed numbers lie between −65,535 and +65,535. The larger absolute product with the fixed coefficient 18,919 is 1,239,856,665, inside a signed 32-bit result. Other arithmetic still uses its existing limits. The experiment changes only generated software copies.

## The corrected path passed 16,384 signed sine vectors

The [independent vector generator](../../revc/test/clarke.cpp) calculates physical winding values from trigonometry, rounds them to the input interface and checks the two outputs of the actual clocked controller. It uses all 1,024 table angles, both signs and eight amplitudes. It expects zero current along the magnet and the specified current perpendicular to it. The 15 mA numerical allowance covers six current steps of 2.44 mA for input rounding, trigonometry and intermediate products. It is separate from a sensor accuracy target.

| Amplitude | Original failures of 2,048 | Corrected failures | Largest original current error |
|---|---:|---:|---:|
| 0.05, 30 or 46 A | 0 per amplitude | 0 | Under 5 mA |
| 47 A | 244 | 0 | 0.816 A |
| 55 A | 748 | 0 | 8.816 A |
| 60 A | 900 | 0 | 13.816 A |
| 70 A | 1,108 | 0 | 23.816 A |
| 79 A | 1,236 | 0 | 32.816 A |

Both versions still take 66 clock cycles. The [results](../../revc/evidence/clarke.csv) cover the arithmetic at table angles. Between entries, rotor timing and table quantization add error. The tests do not establish chip timing, sensor calibration, permissible current, transistor survival or output torque. Use `python3 -B -m revc.clarke` to rerun the signed vector comparison.

## A separate proof covers every signed pair at the multiplier input

Run `python3 -B -m revc.formal_run clarke`. The [formal property](../../revc/formal/clarke.svh) captures an independent 27-bit difference on every cycle. After a reset, whenever the actual controller reaches step five, the operand presented to the multiplier must equal the difference from three ticks earlier and the other operand must equal 18,919. Both signed inputs may vary arbitrarily. The proof leaves the sine table unconstrained. That path has no effect on the operands in question.

[SymbiYosys with Z3](../../revc/evidence/formal-clarke.json) proved the property by induction. It produced examples reaching both ±65,535 after the multiplier self-check and counterexamples for the original saturation and a deliberately unsigned extension. This covers transfer of the operands. The signed vector trials also exercise multiplication, rotation and timing in software. No proof assumes that a physical multiplier is configured correctly. The [two-motor comparison](CARRIER.md) checks the consequence for the robot.
