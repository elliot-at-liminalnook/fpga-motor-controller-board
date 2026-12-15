# An electrical calibration helped but still allowed force errors

**Keep the 60 kHz sampling correction as a diagnostic.** Its zero-command misses fell from 40 to 6 of 60 with an exact estimate of the shunt response. It still failed under other speeds, small commands and a 5% estimation error. A static gain calibration cannot establish accuracy under switching.

## The shunt may change the best time to read current

The [timing test](TRIGGER.md) chose eight converter clocks after each timer extremum. An extremum is the top or bottom of the switching timer count. That choice assumed a purely resistive shunt. The [inductance test](INLINE.md) shows why an actual shunt can report a different current during a rapid change. The voltage divided by resistance leads actual current by a term proportional to its slope. An input filter delays it again.

The [joined fixture](JOINED.md) repeats the same 60 kHz experiment with six samples per 50 µs. Each case has a 0.5 mΩ shunt. Its assumed effective inductance is 0.1, 0.25, 0.5, 1.0 or 2.9 nH. A hypothetical buffered filter has a time constant of 0.8, 0.95, 1.05 or 1.2 times inductance divided by resistance. All three timing rules receive the same component data before running the motor.

| Zero demand at approximately +12, +24 and +36 rad/s | Misses of 60 | Worst mean error | Misses below 32 rad/s out of 40 |
|---|---:|---:|---:|
| Original eight-clock timing | 40 | 179.6 mA | 23 |
| Add individual delays and subtract the shunt lead | 26 | 1,591 mA | 16 |
| Calculate the timing for a repeated voltage pulse | 6 | 59.5 mA | 1 |

The [group table](../../revc/evidence/extrema-groups.csv) gives the cases behind each row. Direct addition does badly when the filter retains a large fraction of the last transition. The worst result occurs at the largest inductance. These counts measure this sweep's coverage. They give no estimate of production yield.

## The periodic calculation assumes a small change around half duty

Take a centered rectangular voltage pulse, hold its duty fraction near one half, and integrate its alternating component to obtain winding ripple. Ignore resistance over one carrier cycle. For one filter time constant τ and switching period T, the derivative of the mean at the two sampling instants with respect to duty is proportional to

```text
q = T / (4 τ)
F(τ,t) = τ [1 − q exp(−t/τ) / sinh(q)]
derivative in time units = F(τ,t) − t
```

Here t is the sample delay from the center of each high or low interval. For a shunt lead z, input pole p and amplifier pole a, replace F with `[(z − p) F(p,t) + (a − z) F(a,t)] / (a − p)`. This follows by partial fractions of `(1 + s z) / [(1 + s p)(1 + s a)]`. The [implementation](../../revc/extrema.py) handles equal poles separately. It solves for a zero derivative near the center, adds the nominal 14 ns propagation delay and half the 59.52 ns switching gap, and rounds to the nearest 42 MHz tick.

The [independent calculation](../../revc/test/test_extrema.py) uses 100,000 even harmonics of the switching waveform. It matches the derivative within 0.002 ns for the six test cases, including equal poles and no input filter. This checks the equation. It leaves finite duty swings, direction-dependent switching, voltages during the gap, propagation spread and the amplifier hold to the separate switched test.

## Additional motion exposed the remaining errors

The [216 challenges](../../revc/evidence/extrema.csv) use ±50 mA or 30 A, different angles, speeds near −12, +30 and +48 rad/s and the two larger filter mismatches. The estimator knows the amplifier and filter. It estimates the shunt lead exactly or with a ±5% error. The 32 rad/s split isolates the first two speeds for comparison only.

| Estimated lead | Misses of 72 | Misses of 48 below 32 rad/s | Wrong directions on small commands |
|---|---:|---:|---:|
| 5% low | 20 | 4 | 6 |
| Exact | 20 | 5 | 5 |
| 5% high | 30 | 17 | 6 |

Quantization can make the best trigger move a full tick with a small input change. The [six numerical refinement pairs](../../revc/evidence/extrema-steps.csv) maintained the same grades within 2.73 mA of their original mean. Neither the filter nor the assumed inductance has physical confirmation. The [four-terminal BVR alternative](https://www.isabellenhuette.com/hubfs/Files/Data-sheets/BVR.pdf#page=2) has a published inductance below 3 nH. That value cannot guarantee a specific transfer between its sense terminals after installation.

The discriminating measurement is the complex ratio of sensed voltage to a reference current through a full switching period at temperature, including the actual voltage taps and amplifier. Evaluate a design that can tolerate this uncertainty before requiring every assembled controller to undergo a dynamic calibration. Run `python3 -B -m revc.extrema` to repeat the [recorded sweep](../../revc/evidence/extrema.json).
