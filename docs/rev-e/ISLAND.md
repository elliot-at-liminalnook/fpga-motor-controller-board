# Keep the branch cutoff alive while it opens

**An isolated gate driver clears the old voltage-slew conflict in the model. It still needs an independent source of power and a local path for the surge.** Keep the 42 V propulsion input on engineering hold. A charged capacitor also creates [a separate fault before the cable detector trips](SHOCK.md).

## Floating with the switch changes which voltage matters

A pair of opposing silicon transistors can disconnect power in either direction. Both gates must discharge relative to their **shared source**, the middle of the pair. The previous [high-side driver](INTERRUPT.md) had to follow the middle terminal moving negative relative to ground. [Drive the pair locally](ISLAND-TEST.md) with an isolated signal and floating supply. Now the difference across that isolation is the stress to check. The box still needs a separate fuse, latched independent decision path, startup test and manual restart.

[TI UCC5350SBDR](https://www.ti.com/lit/ds/symlink/ucc5350.pdf#page=6) has a specific 9.5 V minimum positive supply compared with the family's usual 13.2 V. A proposed [UCC14130QDWNRQ1](https://www.ti.com/lit/ds/symlink/ucc14130-q1.pdf#page=9) supplies 12 V. Require confirmation of the split-output connections, 12 V timing and supply supervision. Count the power of the isolated converter even during a stationary hold. Its 40 mA no-load maximum at 12 V corresponds to 0.48 W at that operating point. The two switches themselves cost about 6.6 W at 30 A with 3.65 mΩ per hot device. Both losses matter for a many-axis robot.

The [adapter](../../reve/lab/island.py) uses an assumed 12 V source, 22 ns fall, 0.26 Ω sink, two 6.8 Ω gate paths, 22 kΩ bleeds and 4.7 pF combined isolation coupling. It includes separate source and gate inductances, the supplier channels, package and [approximated charge](INTERRUPT.md). The [100 ns transfer and 22 ns fall specifications](https://www.ti.com/lit/ds/symlink/ucc5350.pdf#page=13) apply to 100 pF and 1 nF tests at 15 V respectively. Two actual gates have much more charge. A voltage source is a hypothesis for driver behavior. Only the circuit response after that source starts falling comes from simulation.

| 72 A opening | Peak terminal voltage, external rail short | Local rail short | Time to final 10% current, external / local |
|---|---:|---:|---:|
| Nominal at 25 °C | 56.46 V | 74.63 V | 165 / 165 ns |
| Nominal at 125 °C | 55.99 V | 81.29 V | 182 / 182 ns |
| Long return and hot, slow clamp curve | 71.31 V | **101.63 V** | 265 / 490 ns |
| Unpowered clamp represented by 2.5 V | 52.79 V | 71.60 V | 411 / 454 ns |
| Driver goes open | Switch stays on | Switch stays on | Both still on after 1.02 µs |

With the driver open, current reached 95.8 A by 1.05 µs. The 2.5 V case looks much better. It cannot serve as a guarantee. TI gives a [single active-pull-down test](https://www.ti.com/lit/ds/symlink/ucc5350.pdf#page=12) at 1 A and open output supply. The [CSD19536KTT threshold](https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf#page=3) can already be 2.1 V at 250 µA and 25 °C.

Of [69 circuit attempts](../../reve/evidence/island-options.csv), 67 finished. [18 pairs](../../reve/evidence/island-comparison.csv) agreed within 1 V, 10 ns, 5 µJ, 0.25 V at the driver and gates, 1 A lead and 0.2 A sink. Another pair disagreed on energy after the forward diode disappeared. Both original charge-injection attempts failed. Keep the 29 single-program results separate. [Waveforms](../../reve/evidence/island-waves.csv.gz) record internal and package quantities. Peak values in different columns need not occur together.

## The sensor reference changes whether ordinary braking trips the robot

At 40 A nominal, the [TMCS1133A1AQDVGR input](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=26) needs 0.4 V. The manufacturer's own ±10% comparison uncertainty already takes the early threshold to 36 A. Add the actual external source error, resistor tolerances and a 120 kΩ typical input. These [calculations](../../reve/evidence/reserve-windows.csv) use the 264 fresh cable peaks from the [25% power blend](BEAT.md). They count threshold crossings. A very brief excursion may leave the physical output unchanged.

| Source and top / bottom resistors | Early bound | Late bound | Moves reaching early bound |
|---|---:|---:|---:|
| 5 V ±5%, 1.15 kΩ / 100 Ω ±1% | 33.55 A | 47.02 A | 4 |
| 2.5 V ±0.5%, 1.05 kΩ / 200 Ω ±1% | 35.17 A | 44.91 A | 0 |
| Same, 2 mV pickup at the pin | 34.99 A | 45.13 A | 1 |
| 2.5 V ±0.5%, 1.05 kΩ / 200 Ω ±0.1%, 2 mV | 35.53 A | 44.45 A | 0 |
| Same precision pair, 10 mV pickup | 34.81 A | 45.33 A | 1 |

The ±0.5% proposal starts from the [REF3025E](https://www.ti.com/lit/ds/symlink/ref30.pdf#page=6) ±0.1% initial error, 15 ppm/°C box bound over 165 °C and an allowance for line, load and age. The resistor figures are total assumed errors over use. Check drift as well as purchase tolerance. The precision pair at 2 mV retains only 0.47–0.55 A against those peaks with 60–240 kΩ assumed input. Keep the 50% blend for more room. Verify the threshold with both polarities, the actual board temperature, external fields and common-mode noise. Do not use the analog output's transient rating as a bound on this digital decision.

## An extra microsecond can erase the opening margin

After a step to 120% of threshold, allow 250 ns for detection, 200 ns for separate logic and 100 ns for signal transfer. At the original 52.8 A comparison and 1.812 µH, 42 V can raise the lead current to 65.55 A before gate discharge. Substituting a 3 µs enable-off guarantee [in the same calculation](../../reve/evidence/island-timing.csv) yields 132.77 A and loses the 100 A inductor comparison. This excludes that specific path only. A secondary comparator can have another timing budget.

With the precision divider at 2 mV, wait for 53.34 A, then add 550 ns and the observed 490 ns hot tail. The simple bound is 77.45 A with **973 ns spare** before 100 A. The late interval assumes the same response to a ramp as the specified step. An unpowered sensor, invalid reference, slow open-drain logic, inhibited supply, different ramp response or a saturated coil can break this estimate. A short on the drive can also draw current that never passes through the coil.

## Stored charge needs a blocked return path

The [hold calculation](../../reve/evidence/reserve-times.csv) starts at a proposed independent low-voltage warning. For constant load the time is capacitance times usable voltage divided by current. For a parallel return into a failed rail it falls to RC times the natural logarithm of (initial voltage + IR) divided by (final voltage + IR). Assume 2 µs detection, 0.2 µs logic, 0.1 µs transfer and 1 µs to isolate. Model 30 mA for the observer including 14.5 mA sensor, 2.4 mA driver input and other loads. Model 6 mA for the output including 1.8 mA driver quiescence, bleeds and feedback. Challenge both with three times the load and half the capacitance.

- From 4.5 to 3 V, 0.5 µF at 90 mA lasts 8.33 µs if isolated, 1.63 µs with a 10 Ω return and 20 ns at 0.1 Ω. A circuit requiring 4 V runs out in 2.78 µs even when isolated. Hold up the actual logic and references and withdraw permission before any stage leaves its operating range.
- From 11 to 10 V, 5 µF at 18 mA lasts 278 µs if isolated. The time falls below 0.05 µs into 0.1 Ω. Establish how the regulating module behaves while dying, how much capacitance remains under voltage, which loads can drain it and whether the alarm can signal across the barrier. A direct short on the stored supply defeats this proposal.

These results justify investigating an independent falling-rail veto, blocked auxiliary reservoirs and separate fusing. They establish no fail-safe hardware behavior. See [source identity](../../reve/reference/island.tsv), [sensor data](../../reve/reference/branch.tsv), [pulse comparison](SPILLWAY.md) and [charged-fault study](SHOCK.md).
