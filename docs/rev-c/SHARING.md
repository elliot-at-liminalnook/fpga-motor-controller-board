# Equal current paths matter more than one extra capacitor

**Keep separate checks for each capacitor, the whole bank and the supply cable.** In a modeled heavy joint, making one capacitor much easier to reach pushed it from 2.84 A to 4.76 A. Adding a sixth reduced the highest current to 4.08 A, still above the 3.5 A reference. Equalizing the five connections recovered more margin. No geometry or part has passed qualification.

## A small parallel capacitor can amplify current

The [manufacturer-based comparison](../../revc/can_model.py) uses the frequency response Panasonic links from its [EEHZS1J151V page](https://industrial.panasonic.com/ww/products/pt/hybrid-aluminum/models/EEHZS1J151V). The file names **EEHZS1J151P** at 20 °C and zero applied DC voltage. Treat it as a related example. The geometry, voltage bias, temperature, aging and V variant all need confirmation.

This example drives the heavy 8 to 1 joint at 23.2 V, 30 A phase peak and 12 rad/s. The line uses 5 mΩ and 500 nH. The model spreads each ideal transition over 5 ns. All external capacitor leads have 0.5 mΩ. Equal leads add 1 nH to each can. In the unequal example, one stays at 1 nH while the others add 16 nH. The optional ceramic branch represents 4.7 µF effective capacitance, 1 nH and 1.5 mΩ. It is a sensitivity case.

| Connections | Cans | Ceramic | Hottest current referred to 100 kHz | Bank RMS | Ceramic RMS | Heat in hottest can |
|---|---:|---|---:|---:|---:|---:|
| Equal | 5 | Absent | 2.75 A | 13.75 A | 0 | 74 mW |
| Unequal | 5 | Absent | 3.83 A | 13.68 A | 0 | 142 mW |
| Equal | 5 | Present | 2.84 A | 14.21 A | 4.12 A | 77 mW |
| Unequal | 5 | Present | 4.76 A | 15.06 A | 6.62 A | 203 mW |
| Unequal | 6 | Present | 4.08 A | 15.03 A | 6.42 A | 150 mW |
| Unequal | 6 | With 30 mΩ instead | 3.29 A | 13.75 A | 2.13 A | 99 mW |

In the fifth row, the bank takes 5.31 times the applied current at one harmonic near 1.2 MHz. Opposite currents circulate between capacitors. Increasing loss in the ceramic path can suppress that resonance while increasing local heat elsewhere. Replacing or removing high-frequency bypass parts changes transistor switching stress. Keep the [switching test](RAIL-POWER.md) separate and re-evaluate both with an actual interconnect before choosing damping.

### The manufacturer data agree internally

The program recovers impedance from the two-port data using a 50 Ω reference. Independently it solves a one-ampere excitation of the passive network in the same archive. The two descriptions agree to 0.087% in complex impedance at the 401 original frequencies from 100 Hz to 1 GHz. [Selected interpolated frequencies](../../revc/evidence/can-curve.csv) include a real part near 10.0 mΩ at 100 kHz. The two files likely share a source. They cannot verify manufacturing variation.

The [3,600 comparisons](../../revc/evidence/can-model.csv) vary three voltages, five layouts, four cables, five bypass options, two counts, three transition times and both model descriptions. Both descriptions put the same 539 of 1,800 conditions above the numerical reference. The 5 ns subset flags 180 of 600, all with deliberately unequal inductance. These counts describe selected stresses. They say nothing about the frequency of real failures.

- The input is a repeating idealized 60 kHz pulse train. The transition times are zero, 5 or 20 ns. A moving average preserves charge when replacing instantaneous edges with ramps. The program balances heat in all branches at every operating point.
- Doubling the retained harmonics from 2,048 to 4,096 changed the largest single-can result by at most 0.970 mA. Changing model description shifted results by up to 1.528 mA. Mark individual results within 3 mA of 3.5 A as numerically borderline. Three rows fall there. This comparison tolerance does not cover physical variation.
- The reported AC voltage is bandwidth-limited to 245.76 MHz. Doubling the bandwidth changed one ideal-step result by 341 mV RMS and a 5 ns result by 24.5 mV. Do not infer voltage peaks from this model. The ideal step across an inductance has no finite physical rise time.

## The simpler comparison explains what the bank total misses

The [balanced check](../../revc/link_filter.py) combines the exact centered pulse spectrum with a resistive and inductive feeder. Each capacitor has −20% capacitance, a 5 or 20 nH path and half or all of the [resistance proxy](BUS-PULSES.md). The source ranges from 2 to 2,000 nH and 1 to 20 mΩ. These are design variables. Among [2,880 cases](../../revc/evidence/link-filter.csv), the highest five-can ZS result was 15.33–15.35 A against a 15.75 A screen. A very short feed can also carry up to 10.67 A of alternating current in addition to its mean. A wire loss model using only the battery average can miss that heating.

The [time-domain calculation](../../revc/evidence/link-exact.csv) solves a periodic circuit with matrix exponentials. It integrates squared current separately. All 27 selected cases fall within the corresponding 128 and 512 harmonic bounds. At high frequency the branches are all inductive. The integral of squared current missing from the spectrum bounds either branch. The [unequal model](../../revc/sharing.py) tightens this bound using each path's limiting inductance and the minimum fraction of its admittance in the inductive direction. A test checks the tighter bounds against an extended frequency grid.

Rechecking the [252 unequal examples](../../revc/evidence/sharing.csv) gives two answers to different questions.

- Applying the 60 kHz factor to the entire waveform flagged 99 cases where the bank total still fit.
- Dividing each harmonic current by its own frequency factor before summing the squares leaves 61 flags. These same 61 exceed even the unadjusted reference. They include 39 FS, 18 ZS and four ZL cases. The 60 kHz factors are 0.98 for FS and 0.90 for both hybrids. The study holds the factor at one from 100 kHz upward, including beyond tabulated FS and ZL frequencies. This is a modeling assumption. See [sources](datasheet-log.md).

The [processor snapshot](../../revc/evidence/sharing-pulse.csv) gives 3.84 A in a half-resistance ZS unit and 2.46 A in each peer at 23.2 V. Its input is [one 50 µs frame](../../revc/evidence/supply-bin.csv) repeated with 1,800 samples. This checks the imbalance mechanism only. It cannot establish heating over the full cycle.

## Shared timing is useful while both drives are present

Offsetting the two switching timers by one-quarter cycle reduced common ripple from 27.45 to at most 7.67 A on the two matched heavy jobs at 23.2 V. A half-cycle offset left 27.26 A because each centered pattern has two main bursts. The stationary comparison falls from 16.36 to 10.95 A averaged over possible matched angles. A static joint can stay at one angle. The [40 timing comparisons](../../revc/evidence/sharing-carrier.csv) include upper and lower bounds, unrelated rotor angles and the worst relative angle. Direct interval integration independently checks the moving example.

Consider a controlled timer offset for nearby power stages sharing a feeder. Preserve per-drive storage for an open connection, arbitrary motion and lost synchronization. No peak current, short-circuit or simultaneous shutdown credit follows from nominal cancellation.
