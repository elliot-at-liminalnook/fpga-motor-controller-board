# A common phase cutoff costs usable current

**Give each power module a fixed, independently checked winding-current limit.** Under the conditions below a common setting admits 112 of 270 prior motor trials by the current comparison. Matching to motor, speed, ratio and inductance admits 190. An installation must cover every state it can encounter, including drift. These offline matches show the cost of compatibility. They do not justify moving a trip threshold in software.

## The physical comparison uses two currents

A bridge can switch a large current between two motor wires without drawing that current from the battery. The [branch detector](SHOCK.md) cannot replace protection on all three phases. Use one [TI TMCS1133A1AQDVGR](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=8) and two signed comparisons per phase, separate from [feedback](READOUT.md). The detector's 25 mV/A output sits at 2.5 V near rest. Feed the two windows from an independently supervised [REF3450](https://www.ti.com/lit/ds/symlink/ref34.pdf) and a divider. Include independent hard withdrawal and latched manual restart. The [forced-vector test](FORCED.md) still rules out release.

A 72 A comparison peak is a research ceiling inherited from C. The sensor lists 80 A RMS continuous at 25 °C and 44 A at 125 °C under specified mounting. A locked shaft can put all the current on one phase. Verify continuous, pulse and hot limits separately. The device's own overcurrent timing specifies a 120% step, with ±10% threshold error. Reserving that whole step, 250 ns and another 120 ns leaves just 46.37 A before the earliest trip at the fastest slew. A ramp need not have the same response.

## Include the noise the comparator actually sees

The control algorithm averages many readings. The hard stop sees short excursions. [Approximate the published typical spectrum](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=12) from 10 Hz to 10 MHz by straight segments on logarithmic axes, with zero energy outside for this calculation. Before extra filtering the integrated standard deviation is 206 mA. An 85 ns first-order filter gives 174 mA.

Use the [Gaussian crossing calculation](https://bpb-us-e1.wpmucdn.com/sites.mit.edu/dist/6/1408/files/2023/03/15_SIAM.pdf) in the [registered screen](CREST-TEST.md). Divide the integral of frequency squared times power density by the integral of density. Its square root is the mean rate of rising zero crossings. Multiply by exp(−k²/2) for k standard deviations and add the probability already above the level at startup. Sum across both signs, three phases and 48 axes over an hour. For a target below 0.01 expected events on this extreme constant-current comparison the unfiltered reserve is **8.10 standard deviations or 1.67 A**.

Independent synthetic noise at 49.92 million samples per second gave 205.6 mA and 146,646 rising zero crossings against 147,538 expected in 84 ms. At 3.5 standard deviations it gave 311 against about 323. [All samples and levels](../../reve/evidence/crest_noise-tests.csv) check the integration at low thresholds. These short trials cannot measure an eight-deviation tail. Real switching interference, rare disturbances, temperature and lot extremes are unknown. The statistical reserve is a sensitivity even on the late side. Qualification needs a measured independent electrical bound.

## A shorter delay can demand more input

Use a 5 V [TLV3201](https://www.ti.com/lit/ds/symlink/tlv3202.pdf#page=6) at 55 ns and 20 mV overdrive. Compare the [TLV3601](https://www.ti.com/lit/ds/symlink/tlv3601.pdf#page=7) at 4.5 ns and 50 mV overdrive. Overdrive is the extra voltage beyond threshold for which a delay is specified. At 25 mV/A those steps are 0.8 A and 2 A. At 10.78 A/µs the shorter delay recovers only 0.54 A. The faster part also has higher input current. Its finite differential resistance and the behavior on slow ramps still need characterization. The single-unit assembly listings were [$0.86](https://jlcpcb.com/partdetail/C105188) and [$4.58](https://jlcpcb.com/partdetail/C5213958).

For the main screen budget ±1.5% gain, 176.5 mA sensor offset, 10.7 mV comparator allowance, ±0.2% reference and ±0.3% divider legs including drift. Account for signed input current and both reference polarities. Add one 25 mV, 100 ns pickup in each sliding carrier window. Sweep filter time constants from 0 to 1 µs. Charge both the faster pickup response at −15% and lag at +15%. Use 150 ns sensor lag, 120 ns withdrawal and the specified comparator step time. These are test conditions. The [sensor](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=9) gives typical response timing and a different common-mode test. It does not warrant this complete delay on our switching waveform.

For a star winding with equal differential inductance L and isolated neutral, one driven phase sees at most 2/3 of the rail. Bound the ramp magnitude by

```text
slew in A/µs = [(55 V + K × shaft speed) × 2/3 + 0.070 Ω × 72 A] / L in µH
```

K includes an allowance for the strongest magnet and harmonics in these trials. Include possible aiding back voltage and resistance. A unit test reproduces the bound with −72 A opposing current and a reversed shaft. Saliency, a lower saturated inductance, a short between turns or a physical bridge short require other checks.

## A fixed threshold can reject a good actuator

Each entry below maximizes permissible absolute peak before a possible nuisance trip, while the late comparison stays at or below 72 A. “Twice” doubles the entire noise amplitude. “Large pickup” replaces the interference term with 200 mV for 1 µs. The motor labels are [catalog options](MOTORS.md) plus H, the historical fixture. Joint speed is in rad/s.

| Winding, reduction, speed | Minimum µH | Main A | Faster A | 500 ns sensor A | Twice A | Large pickup A |
|---|---:|---:|---:|---:|---:|---:|
| H, 12, 12 | 8.80 | 60.54 | 58.98 | 58.60 | 58.29 | 46.42 |
| D50, 8, 24 | 8.80 | 60.81 | 59.23 | 58.91 | 58.65 | 46.54 |
| D63, 8, 24 | 13.20 | 61.67 | 59.98 | 60.40 | 59.68 | 48.98 |
| M83, 8, 24 | 9.90 | 60.64 | 59.16 | 58.84 | 58.42 | 46.54 |
| M83, 8, 32 | 5.445 | 58.10 | 56.75 | 54.49 | 55.46 | 44.05 |

Removing the noise term and using C's 100 ns filter reproduces [C's 63 A calculation](../rev-c/TRIP-PAIR.md) to 0.000001 A. On M83 across the tested range the best nominal 68 ns setting, 8.25 kΩ and 1.91 kΩ, leaves **0.67 ns** spare. It fits the 1,872 replacement motions by peak only. The [next test](FORCED.md) trades extra current for a larger delay allowance. Check inventory, physical tolerances, startup bias and actual independence before choosing any circuit.

[Search results](../../reve/evidence/crest-settings.csv) · [Mapped trials](../../reve/evidence/crest-jobs.csv.gz) · [Noise calculation](../../reve/lab/crest_noise.py) · [Network search](../../reve/lab/crest.py) · [Reproduction](../../reve/README.md).
