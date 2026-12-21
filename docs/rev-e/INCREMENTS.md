# Resolution survives a load better than the full-range accuracy does

**Keep the small changes as research targets. The original 25 °C calibration fails at scale.** On two synthetic windings all 77,760 pairs changed in the requested direction. Two conditions starting at zero missed the magnitude gate. At the higher operating levels, the same method failed thousands of times on slow current variation. A repeatable change does not establish the right absolute current or the delivered force.

## Under load the largest change error was 2.51%

Use independent steady runs of [the current controller](../../reve/controller/current.h), the [winding solver](../../reve/lab/switched.hpp) and the [prior revised setup](SHAPE.md). A pair compares a step away from the baseline and a return from the changed value. Each condition has 30 randomized pairs. Each row below combines both directions, three temperatures, three devices and 12 electrical starting angles. The load columns include both signs of working current.

| Motor | Electrical Hz | From zero, worst error | From load, worst error | Failed / 648 conditions |
|---|---:|---:|---:|---:|
| P, ±5 mA at 0 or ±1 A | 0 | 20.47% | 2.49% | 2 |
| P | 20 | 16.09% | 0.51% | 0 |
| H, ±50 mA at 0 or ±10 A | 0 | 19.52% | 2.51% | 0 |
| H | 20 | 10.70% | 0.47% | 0 |

The two failures occurred on device 802, a [bit-weight converter](SAR.md), at standstill and 0 °C. At 1.153 electrical rad the −5 mA request gave −6.0057 mA, with paired interval −6.0130 to −5.9984 mA. At 4.294 rad the positive request gave +6.0237 mA, interval +6.0125 to +6.0348 mA. The condition's **mean** determines its magnitude verdict. All 2,592 intervals excluded zero. Every pair had the correct sign. No episode failed the separate mean or noise gates. A rotor-position-dependent error can therefore escape both.

The [independent readback](../../reve/tests/test_increments.py) verifies each episode group against its hash, subtracts the two members, calculates the interval again and cross-checks the verdict with higher-precision bias values. The archived means have nine significant digits. Subtracting rounded values near 10 A can change an increment by up to 0.1 µA. Repeating at full precision left the same two failures. The confidence intervals describe repeated sensing noise on that synthetic setup. The three fixtures do not estimate real manufacturing yield.

## Wider current sweeps exposed slow variation

The [second grid](../../reve/evidence/grid.csv) covers 24 fresh devices, two windings, 12 angles, three temperatures and nine levels at rest or at 20 electrical Hz. Every run completed. Thirty-seven of the 39 misses on the 100 ms mean occurred on the binary converter family. All 6,541 band misses occurred during motion.

| Grid | Trials | Mean misses | Band misses | Largest band value | Largest full vector ripple |
|---|---:|---:|---:|---:|---:|
| P through ±5 A | 15,552 | 29 | 3,184 | 12.05 mA | 15.4 mA |
| H through ±60 A | 15,552 | 10 | 3,357 | 141.97 mA | 509 mA |

Across both motors, commands at half or full range exceeded the trained span in at least one phase at the stationary angles. Those magnitudes account for 6,341 misses among 13,824 trials. The other 17,280 attempts missed 239 times. A separate **quiet** calculation integrated the probabilities of all 4,096 raw codes under an imposed static current. It missed 40 of 15,552 evaluations. It estimates ideal independent white-noise power. A quiet pass cannot test common-voltage coupling or regulation in motion.

At +60 A and 20 electrical Hz, 850 of 864 H cases exceeded the 10 mA band target. The largest observed phase magnitude at a switching boundary reached 62.50 A. The worst rolling 1 ms error was about 294 mA. On P, the controller reached voltage or pulse width limits during startup or the step in all 6,912 half and full requests. Its output remained inside the timer guards. A saturated trial cannot demonstrate unrestricted bandwidth.

Full vector ripple is the root mean square distance of instantaneous rotating current from the two-component mean. For a balanced winding, the mean of the three squared phase currents **summed** and multiplied by 2/3 is the mean squared vector length. Subtract both squared rotating means and take the square root. This includes switching within each interval. The 100 Hz test uses only the torque-producing component after interval averaging. Neither estimates mechanical vibration without a mechanical model.

## Keep the evidence boundaries

[Protocol](INCREMENT-TEST.md) · [Program](../../reve/lab/increments.py) · [Grid receipt](../../reve/evidence/grid.json) · [Angle and scale data](../../reve/evidence/grid-trials.csv.gz) · [Paired receipt](../../reve/evidence/increment.json) · [2,592 condition summaries](../../reve/evidence/increment-trials.csv.gz) · [155,520 individual episodes](../../reve/evidence/increment-pairs.csv.gz).

The model omits actual setup instrumentation, magnet and mechanical hysteresis, friction, applied voltage during dead time, supply noise, rotor observation errors and a heating history. The [outside reference](REFERENCE.md) is unqualified. Full waveform logging and physical checks under [V6](../../VERIFICATION.md#v6--precision-and-dynamics) remain open. The [next test](VOLTAGE-TEST.md) asks whether an independent voltage measurement can reduce extrapolation.
