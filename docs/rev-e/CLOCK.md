# Fine pulse timing matters most on the low-inductance motors

**Keep a fine timer for demanding current transitions.** Coarser timing recovered nearly all the broader motion score. It lost every qualifying step on four of eight motors. Treat timing as a power-stage requirement. These results alone cannot select a processor.

[Test contract](CLOCK-TEST.md) · [Original controller](PREPARED.md) · [Exact rerun](../../reve/evidence/resolution-prior-modes.csv) · [New devices](../../reve/evidence/resolution-new-modes.csv) · [Motion by motor](../../reve/evidence/resolution-new-motors.csv) · [Steps](../../reve/evidence/resolution-new-raw.csv) · [Experiment](../../reve/lab/resolution.py)

## A cheap timer can preserve the average

A 480 MHz timer generating centered pulses at 60 kHz gives 4,000 intervals from completely off to completely on. Each additional interval changes pulse width by 4.167 ns. At 42 V a single interval changes the leg's average voltage by 10.5 mV. A 20 ns step changes it by about 50 mV. For small inductance, even the short voltage difference affects current. Ignoring winding resistance and the other two phases, 42 V for 20 ns across 10 µH changes current by 84 mA. This is a scale check, not a prediction of the measured three-phase error.

The [Analog Devices TMC4671, p. 67](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC4671.pdf#page=67) describes a 20 ns minimum increment at its example clock. Compare 833 intervals at the same 60 kHz for both models. A real divider at 25 MHz would need a different frequency or period. The experiment holds the plant, observers, full current measurements, 3,150 Hz policy, gate conditions and processor arithmetic constant. It applies the same 8% minimum rounding inward. It isolates a physical consequence of the increment, leaving the actual motor-control IC, its sensor interface and thermal behavior untested.

## Averaging the remainder helps with motion more than steps

The [compiled implementation](../../reve/controller/prepared.h) normally carries the difference between a requested pulse and a generated one into the next period. At the coarse resolution this recovered 17 broad motion tests. The difference between carrying and discarding this amount sometimes reversed on smaller samples. All 1,008 shared baseline motions and 54 step records reproduced the previous 4,000-interval results field for field.

| Width increment and rounding | Torque / 1,344 | 95th percentile RMS error | Settled / 64 | Settled every pulse / 64 |
|---|---:|---:|---:|---:|
| 4.17 ns, retain | 1,294 | 1.54% | 42 | 28 |
| 4.17 ns, discard | 1,293 | 1.55% | 39 | 28 |
| 20.01 ns, retain | 1,286 | 1.61% | 20 | 19 |
| 20.01 ns, discard | 1,269 | 1.77% | 20 | 20 |

Eight confirmation draws, 11700–11707, cover eight motors, three bridge models and seven motions. These are correlated simulations. The [torque rule](PREPARED.md) compares the actual modeled electromagnetic effort with the command. It allows 2% root mean square (RMS) and 5% peak error. Load-side torque remains a separate question.

## Four motors account for every lost step

The [step test](WINDOW.md) demands that both period average and endpoint settle within 2% of each change with at most 15% overshoot. It tests a 1 A increase followed by a 2 A decrease, except for the GBM with a 119 mA increase. The every-pulse test repeats that decision on each of three subperiods. These are steps in winding current. They cannot establish contact-force resolution.

| Motor | Standard attempts | Valid, including headroom | 4.17 ns passes | 20.01 ns passes |
|---|---:|---:|---:|---:|
| M83 | 8 | 8 | 5 | 0 |
| D50 | 8 | 8 | 4 | 0 |
| D63 | 8 | 8 | 5 | 0 |
| MAD | 8 | 8 | 8 | 0 |
| MJ | 8 | 8 | 8 | 8 |
| N34 | 8 | 8 | 8 | 8 |
| GBM | 8 | 4 | 4 | 4 |
| BW | 8 | 0 | 0 | 0 |

All 22 losses with remainder retained appear on the first four [motor models](MOTORS.md). No step went the other way. The BW wheel clipped in the prescribed fixture for every standard and additional quarter-step attempt. Keep those cases as unsupported by this test. The [wheel experiment](WHEEL-CLOSED.md) addresses balancing separately.

**Recommendation.** Reserve adjustable carrier and sampling for motors that need it. Require a real matched current step, sensor noise and gate timing comparison before paying for controller logic on every axis. Keep the [compact candidate](PRICE.md) under comparison where the motor can smooth coarser pulses.
