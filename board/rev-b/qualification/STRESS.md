# Two battery sensing resistors deserve a temperature check

**Keep the 21-to-1 input divider. Verify temperature at R1002 and R1003 and timing at the buffer.** In the regulator trial, their 57.6 mW each at 50.4 V consumes 89% of the available 64.7 mW at 100 °C ambient. The [resistor limits](../datasheet-log.md#fixed-resistors-at-elevated-temperature-december-14) apply to local ambient. A simulated board surface temperature is a clue to the neighborhood, not a measurement of that ambient.

## Each pass through the circuit gets its own check

On PCB `442871826acfaaa6c500f4e6bd2949062f6617484f9fb244b327fa994c7ab2e9`, [the review](chip_circuits.py) found the expected terminal pair and component class at 854 Yageo and KEMET positions. It checks the value, tolerance, dielectric or resistor type, case, voltage class and both numbered endpoints against an independent list of intended functions. A substitution that reverses two names on a nonpolarized part can still break a simulation probe. See the [planted errors](tests_chip_circuits.py).

Run `python3 -B qualification/order_families.py` and `python3 -B qualification/chip_circuits.py` after [the population and drawing checks](README.md). Read `chip-families.csv` for the second manufacturer source on each order code. Read `chip-circuits.csv` by reference or intended function. Inspect `flags` and `next`. Empty cells mean the model has no estimate or the rating does not apply.

The manufacturer supplies the ratings. We selected the circuit targets and test cases. The 82 individual order sheets agree with a separate decoding of the series, tolerance, packaging suffix, value and body dimensions from the manufacturer families. For Yageo capacitors, the individual termination range must fit inside the family limits. KEMET's two flexible terminations use the larger drawing. Check the recommended land, drill and paste separately in [LANDS](LANDS.md) and [PRINT](PRINT.md).

## The two battery resistors fit the normal voltage

- At 50.4 V across 21 kΩ, the 2.4 mA current drops 24 V across each 10 kΩ resistor. The 1 kΩ bottom resistor produces 2.4 V. Nominal power at each upper resistor is 24² / 10,000 = 0.0576 W.
- At the 60.3 V fault comparison, either upper resistor would dissipate 82.45 mW **if held there**. This is a separate check on duration. It does not require continuous driving above the independent trip.
- On an earlier [dual 30 A model](../independent/THERMAL.md), the 0.5 mm independent grid gives 78 and 74 °C at the two centers with the frame and 73 and 69 °C with the heatsink. That run applies 48 V branch loads and groups divider heat at the positive contact. Repeat on the final geometry and resolve local ambient and termination heating before relying on these values.
- Doubling every resistance halves the dissipation. The source resistance increases from 952 Ω to 1.90 kΩ. With the same 1 nF capacitor, settling to 0.1% after a step takes 13.16 µs instead of 6.58 µs. This signal runs across the board. Keep the lower impedance until measurements show a need to change it.

## These estimates screen different risks

The two columns describe an ordinary operating trial and a stress case. The stress can be a high rail, a grounded output, a short edge or a sustained state. The model and action columns identify the assumption. Tests of a held state give power at that state. Compare pulses with a duration limit separately. A brief excess above a steady power rating alone cannot establish damage.

| Use | Study and event assumptions |
|---|---|
| Local rails | 50.4 and 60.3 V on the link, 15.39 and 16.5 V on the drive rail, 15.275 and 16.5 V across the isolated rail, 12 and 14 V for the brake. Trial bounds of 5.5 and 3.6 V for 5 V and logic parts. These are calculation inputs. |
| Switching and sensing | Use local differential voltages. For a shunt step use 72 A and 120 A through 0.5 mΩ. The latter is a doubled 60 A demand. It leaves the open-shunt case unbounded. The 300 Ω reference uses 100 and 101 µA from [AMC23C12](https://www.ti.com/lit/ds/symlink/amc23c12.pdf). Check the [moving switch](../fields/DETECTOR.md) separately. |
| Encoder clock | A 30 mA example gives 9 mW in each 10 Ω output resistor. At 150 mA this becomes 225 mW. [TI AM26LV31E p5, note 2](https://www.ti.com/lit/ds/symlink/am26lv31e.pdf#page=5) limits the short condition to one output for up to one second. Resolve persistent and multiple cable shorts. |
| Logic and analog lines | Assign the entire charging energy C × V² per cycle to the series resistor. Frequency and assumed load appear in each row. This lumped estimate omits reflections, leakage and contention. For a forced short use V²/R. A real output can limit current. |
| Temperature | Use the lower of the 70 °C family and order-sheet ratings. Apply the straight line to zero at 155 °C. Check a separate case at 100 °C. Add nominal tolerance to the maximum drift for a 100 K change. For a series divider bound the ratio with Rmax/Rmin and calculate dissipation at Rmin. For an imposed current use Rmax. The 80% flag is a review priority only. |

No capacitor ripple qualification follows from its DC rating. The [bias curves](BIAS.md) cover the voltage effect on capacitance. The chassis capacitor needs an actual insulation and surge specification. Use transient currents for repetitive drive losses and check the resistor pulse curves before releasing the gate network. A static voltage match alone leaves those questions open.
