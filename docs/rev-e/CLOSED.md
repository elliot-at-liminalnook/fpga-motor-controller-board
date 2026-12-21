# Check current while the motor moves

**Keep the learned correction as a candidate. It helped at rest and under motion, but the average concealed 97 misses in the 100 Hz band.** This [selection experiment](../../reve/lab/closed.py) puts the correction in the actual feedback loop. For each new simulated device it uses observations from the setup procedure, then applies the saved curve to each raw converter code before summing. The controller never sees the winding integral or the converter errors used to score it.

| Setup | Missed 100 ms mean | Missed low-frequency screen | Missed either / 1,440 |
|---|---:|---:|---:|
| Learn only zero at 25 °C | 124 | 244 | 362 |
| Learn curves with U reference at 25 °C | 52 | 183 | 235 |
| Learn only zero at use temperature | 78 | 164 | 236 |
| Relative curves with a fresh zero | 33 | 96 | 119 |
| Curves with U reference and fresh zero | 0 | 97 | 97 |

All five rows cover identical jobs. None refused here. The last two use the same fitting and quiet process. The outside reference improved mean accuracy but did little to remove fluctuation. Changes in offset or gain shared with the reference can still escape. These are [simulation screens](EVALUATION.md), with no production acceptance.

## Find the variation that the controller cannot see

Every low-frequency miss on the final configuration arose at speed with 1 A on the small P fixture or 10 A on the heavy H fixture. **All the stationary trials passed both screens.** With the shaft turning at 20 rad/s, P missed 68 of its 240 moving cases. Its 100 Hz band reached 4.20 mA against the 1 mA target. H missed 29 out of 240 at 96 rad/s. The M8325s missed none in that baseline.

A winding with seven pole pairs at 96 rad/s turns electrically at 107 Hz. With twenty pole pairs the same mechanical speed gives 306 Hz. Errors fixed to the three channels can show up at the electrical frequency or multiples of it. The 100 ms test has a finite observation window, so even signals just above 100 Hz can contribute appreciably. Do not rank sensors or motors using this difference alone. At speed the M8325s still reached 76.93 mA maximum error in a rolling millisecond.

The [sensitivity runs](../../reve/evidence/closed-sensitivity.csv) apply seven additional changes separately at 25 °C on ±5 or ±50 mA requests at speed. Each cell contains 32 trials. All baseline cells passed. An output hold added 15 reversals on the M8325s. A persistent high-interval error corresponding to the largest [common-voltage hypothesis](READOUT.md) missed the mean on all 32 examples of each heavy motor. Interference of +0.2 A and −0.12 A with 0.2 µs decay missed all 32 small-motor means. The edge offsets alone missed the 100 Hz test on all 32 H trials. No single calibration resolves those failures.

## Separate the known numbers from the device assumptions

- Use 16 paired [selection devices](../../reve/reference/contract.json) numbered 200–215. Share transfer shapes across alternatives. The [physical channel](../../reve/lab/relative.py) uses the challenge family with irregular linearity. Generate a 25 °C [calibration](CALIBRATION.md) on each unit. Test at 0, 25 and 60 °C. A fresh zero presumes real prior evidence of a supported, electrically quiet state.
- Apply [signed corrections](../../reve/controller/linearize.h) at 1/32 of one converter count per channel. Each table uses 24 KiB for three channels and forbids rail codes. A bound on slope and size catches malformed values. Identity, authorization, time of acquisition and a separate reference remain necessary. Simulated 5 V gain-50 shunt paths map to ±10 or ±100 A at the 12-bit rails. The base response is continuous. No data sheet establishes this assumption during switching.
- [The fixture](../../reve/lab/meter.cpp) models a shunt lead of 0.35–1.6 µs on H and M83, one tenth on P. Use an input filter of 1 µs or 0.1 µs, an amplifier lag of 0.15 µs, noise with sample correlation 0.01 and the [previous motor and timing assumptions](DYNAMOMETER.md). Apply 60 kHz repeated centered pulses, timer carry and a 20 kHz update. Accumulate 75 samples and their first time moment. The label 12 in the motion column denotes 20 rad/s motor speed on P and 96 rad/s on both heavy cases.
- Use three shaft cases, two motions, five requests, three temperatures, 16 device realizations and five calibration modes. Add 672 sensitivity cases. In these set a 1 µs hold, correlation 0.80, one converter tick later, the specified transient, a persistent −6.47 mA/V contribution, or edge errors of 10 ns width on U and −10 ns on V around a common 80 ns delay. The final case uses 4,096 mechanical counts and a 0.02 rad electrical offset. Command widths remain ideal otherwise. Current-polarity-driven dead time, thermal history and the end-to-end safety monitor are absent.
- [The analysis](../../reve/lab/closed.py) checks true 100 ms mean and the root mean square contribution of frequency bins from 10 to 100 Hz inclusive in the 2,000 consecutive **true** update means. Deterministic ripple counts as variation. Use ≤1 mA for P and ≤10 mA for the others. Retain all errors over the controller interval, 1 ms and 100 ms together with phase peaks and squared phase currents. A separate NumPy transform and explicit moving average agreed with the compiled spectrum and timing reductions within 10⁻¹⁰ A on three recordings. This compares algorithms on the same traces.

See the [receipt](../../reve/evidence/closed.json), [temperatures](../../reve/evidence/closed.csv), [motion](../../reve/evidence/closed-speed.csv) and [7,872 cases](../../reve/evidence/closed-trials.csv.gz). Rerunning the original 12,096 pulse cases after adding the sensor adapter reproduced every saved result row byte for byte.
