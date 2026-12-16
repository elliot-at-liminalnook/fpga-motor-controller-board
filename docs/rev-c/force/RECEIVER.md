# Lower current noise barely changed fingertip accuracy

**Use the lower-noise shunt as a candidate for the finger. Keep the fingertip force sensor.** The quieter current path costs about $0.17 more per motor at the prices below. It adds roughly 35 milliwatts (mW) of heat at a steady 1.4 A torque-producing current. It made the motor current considerably easier to see. It rescued none of the seven failed fast-force trials.

## A scale error would drive 10% too much current

The [normalized comparison](CLOCK.md) represents ±8 A in 80% of the converter codes. That corresponds to 4.883 mA per count. The [proposed circuit](../INLINE.md) gives 150 millivolts per ampere to a 12-bit converter with a 3.3 V reference. One count now means 5.371 mA. That is about **4.12 gram-force (gf)** at the ideal finger leverage. A sign change smaller than one count can emerge from multiple noisy readings. Persistent bias survives averaging.

I deliberately combined the physical signals with the normalized conversion factor. For 1.4 A, the simulated FPGA drove a median 1.540 A. Both primary and redundant sensors share this scale mistake. They can agree while the motor is wrong. The earlier physical Arm model already supplies the right factor. I added that calibration to the moving pressure experiment and the [clocked input logic](OFFSET.md). The change uses 22 signed current units per converter step in place of 20, with the same physical fault thresholds and ±8 A calibrated range. Use independent test currents in any future qualification.

## Increase the sensing resistance where the current permits

The two candidates use the same nominal 150 mV/A gain. Every phase has a second 3 mΩ shunt for equal electrical resistance. Two backup amplifiers read phases U and V. All prices are engineering estimates from the [source log](SOURCES.md#timing-and-current-in-a-finger). They cover the listed current measurement parts. Allow separately for the converters, references, power supplies, connections, filtering, assembly, calibration and protection.

| Per motor | 3 mΩ primary | 15 mΩ primary |
|---|---:|---:|
| Three current amplifiers | INA241A3, 50 V/V | INA241A1, 10 V/V |
| Three primary resistors | Bourns CSS2H-3920K-3L00F | Vishay WSLP2010R0150FEA |
| Primary amplifiers and resistors | $16.37 | $16.53 |
| Three backup resistors and two INA240A2 amplifiers | $12.54 | $12.54 |
| Subtotal | $28.91 | $29.07 |
| Estimated noise of one primary reading | 17.09 mA | 5.43 mA |
| Estimated noise in the combined torque component per update | 5.79 mA | 2.09 mA |
| All six resistors at 1.4 A | 17.64 mW | 52.92 mW |
| All six resistors at 6 A | 324 mW | 972 mW |

The price difference is smaller than the sourcing uncertainty. The 15 mΩ parts total 117 mg before solder. A [larger 1 W alternative](SOURCES.md#timing-and-current-in-a-finger) costs less at the quoted quantity. The smaller 2 W part has more thermal margin. The maximum instantaneous dissipation of one 15 mΩ resistor is 0.54 W at 6 A. The power rating depends on cooling and terminal temperature. Check pulse limits, temperature drift, faults and thermal contact before accepting either part. These conclusions are specific to the small motor.

For balanced phase currents, the sum of their squares is 1.5 times the square of the torque-producing current when the other component is zero. I multiplied that sum by the two series resistances to estimate [heating](../../../revc/force/evidence/receiver_scale.csv). Noise estimates use a one-pole approximation from typical bandwidth, the manufacturer's input noise density divided by resistance, independent channels, six simultaneous groups and half a count of converter noise. Temperature, switching pickup, low-frequency noise, reference coupling and sample correlations could change these figures.

## The quiet circuit still has absolute error

The [receiver model](../../../revc/force/bench/receiver.hpp) uses the existing [phase-terminal circuit](../INLINE.md). It follows changing current and voltage at each switching event. Each primary can hold its output for 1 µs on a transition. The model includes differential inductance and optional matched filtering. It also tries a frozen internal amplifier. These alternatives bound a modeling choice, without claiming the manufacturer's internal design. The model records samples during a hold and counts readings beyond a proposed linear range.

In the [locked tests](../../../revc/force/evidence/receiver.csv) the FPGA at a 1.3 mA command and the 3 mΩ input reversed once out of 12 after an imposed 40 K rise. The 15 mΩ version kept the right sign in all 12. The 1.4 A command still missed by up to 5.43 mA with that quieter path. The test applies the full positive 75 ppm/K shunt coefficient and allows either sign for residual offset. That is a sensitivity case. Actual temperature trajectories and drift signs are unknown.

## All seven models failed the same combinations

I repeated the [rapid changes](BALANCE.md) on devices 0–11 at seed 31201776. Every trial included the separate winding, its driver and cable errors. The force controller had to place the finger, follow 32 changes without knowing the next one, stay in contact and return to the original pressure. Each of 36 combinations ran seven times with different current models. These are paired simulations, not 252 independent devices.

| Starting force and range | Median error with 3 mΩ | With 15 mΩ | With 15 mΩ and clocked FPGA | Largest miss across models | Complete passes with each model |
|---|---:|---:|---:|---:|---:|
| 1 gf ±0.25 gf | 0.068 gf | 0.068 gf | 0.068 gf | 0.445 gf | 12/12 |
| 4 N ±1 gf | 0.115 gf | 0.106 gf | 0.106 gf | 1.259 gf | 9/12 |
| 10.5 N ±1 gf | 0.140 gf | 0.135 gf | 0.133 gf | 1.472 gf | 8/12 |

The medians use the root mean square error between requested force and actual simulated contact force. Limits were 0.10 gf for light contact and 0.25 gf otherwise. The corresponding peak limits were 0.50 and 1 gf. The [summary](../../../revc/force/evidence/receiver_motion.csv) includes the simpler averaged model, removal of random electronic noise, removal of the matching pole and a 40 K increase on the FPGA case. The processor comparison runs the host current function. The clocked comparison runs the [new FPGA arithmetic and raw checks](OFFSET.md). Neither executes the complete product.

- The quiet input cut the median standard deviation of the difference between indicated and actual current from **7.19 to 2.75 mA** at 4 N. This compares the latest available reading with the mean over the newly driven 50 µs interval. It includes real changes in current during the delay. The three failures were still devices 3, 6 and 9. All three pressed against the 2 N/mm surface. Device 3 missed both the average and peak targets. The other two missed only the peak target.
- All four devices on that surface also failed at 10.5 N. They would need [more than 9 mm of travel](../../../revc/force/evidence/coil_driver_cases.csv) in the simpler model. The proposed limit is 8 mm. The secondary winding stayed within its travel.
- No sequence lost contact during the changes. No current checks tripped. No acquired reading exceeded the modelled output range or arrived during a hold. The closest sample was 3.04 µs from a switching edge. These slow movements leave much more time for measurement than a fast rotor might.

[Individual results](../../../revc/force/evidence/receiver_motion_cases.csv) retain the sensor and contact errors separately. Switched trials include 55.6 ns between opposing gate commands, 0.8 nF at each terminal, a nominal 14 ns driver delay and an imposed 5 mA common offset. The primary uses 1 nH transfer inductance. Each input has up to 0.1% additional gain error, 20% pole variation and 1 µV additional offset. The warmer case adds the temperature assumptions above. The noise calculation omits pickup from the second driver into the force bridge. A simultaneous physical recording would be needed to resolve that risk.
